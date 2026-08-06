/* Problem 8 -- smoothed nested (bicausal) OT solver.
 *
 * design.md §3.4 item 1: the second and last kernel this project writes from
 * scratch.  The justification there is *overhead*, not arithmetic: the whole
 * study's nested-OT flop count is ~92 s, but the control flow is a 60-deep
 * backward recursion over conditioning cells with irregular access, i.e. ~10^8
 * Python-interpreter iterations -- ~26 h of doing nothing on a 92-second
 * computation.  POT has no bicausal solver and the adapted-OT literature's
 * reference code is not written for 10^5 evaluations.
 *
 * WHAT IS COMPUTED.  Two empirical path laws -- N simulated paths and K
 * realised block paths, both of length T -- are given the *adapted empirical*
 * treatment of Backhoff-Bartl-Beiglbock-Wiesel (quantise the conditioning path
 * onto a grid) with the *smoothing* of Larsson-Park-Wiesel (both measures are
 * convolved with an isotropic Gaussian of fixed width sigma before they get
 * here; that is done on the host, since it is one `randn` and adds nothing to
 * the recursion).
 *
 * THE GRID IS A COMMON VALUE GRID, NOT A PER-PROCESS RANK GRID, and that is not
 * a detail.  The first implementation used B equal-count bins computed
 * separately for each process; it returned 180 against an analytic 292.8 on the
 * Brownian ground truth of gate V2, because binning each process by its own
 * quantiles normalises away exactly the scale difference the distance is
 * measuring -- two paths in "bin 3" of a high-vol and a low-vol law sit at
 * different values, so the accumulating (x-y)^2 is mis-tracked.  The grid used
 * here is instead the B equal-count quantiles of the POOLED (N+K) sample at
 * each time step: one common set of thresholds, so bin indices are comparable
 * across the two processes, and "adaptive" means the thresholds track the
 * empirical spread as the paths diffuse.  A useful side effect is a hard bound
 * on the work per cell -- each pooled bin holds exactly M = (N+K)/B points split
 * n + k = M between the two processes, so n*k <= M^2/4.
 *
 * The conditioning is depth-1 in the quantised state (the bin at time t), not
 * the full quantised history.  That is a Markov coarsening of the adapted
 * empirical measure and is stated as such rather than claimed to be the full
 * construction.
 *
 * The backward recursion is then, for t = T-2 ... 0,
 *
 *   V_t(c, c') = min_{pi in Pi(mu_t^c, nu_t^{c'})}  sum_{p,q} pi_{pq} [
 *                    (x^p_{t+1} - y^q_{t+1})^2 + V_{t+1}(b(x^p_{t+1}), b(y^q_{t+1})) ]
 *                + eps * KL(pi | mu (x) nu)
 *
 * over paths p whose bin at time t is c and paths q whose bin at time t is c',
 * solved by log-domain Sinkhorn with uniform marginals.  This is a bicausal
 * coupling of the *quantised* processes, hence an upper bound on the
 * unquantised bicausal cost, which survey §2.2 explicitly permits ("AW_p or a
 * computable upper bound of it").  The top level (a full N x K coupling with
 * cost (x_0-y_0)^2 + V_0) is done on the host: it is one batched Sinkhorn per
 * event and does not fit the per-cell shared-memory layout.
 *
 * NOTE ON THE DESIGN'S OWN ARITHMETIC.  p8_design_arithmetic.py §4 costs the
 * recursion as T * BINS * NB * NB, i.e. B cells per step.  A bicausal coupling
 * of two *separately* quantised processes has a value function on PAIRS of
 * conditioning states, so the true count is B^2 cells per step -- 8x the
 * design's figure.  8 x 92 s is still four orders of magnitude below the
 * generator, so the design's conclusion ("not a compute consideration") is
 * unaffected; the count is corrected here rather than silently followed.
 *
 * Launch shape: one block per (event, c, c'); grid.x = B*B, grid.y = events.
 * One kernel launch per time step (the recursion is sequential in t).
 */
#include <cuda_runtime.h>
#include <math_constants.h>

#define MAXNK 11000       /* n*k per cell, bounded by the 48 KB shared-memory limit */

__device__ __forceinline__ float blk_max(float v, float *buf, int tid, int nt) {
    buf[tid] = v;
    __syncthreads();
    for (int s = nt >> 1; s > 0; s >>= 1) {
        if (tid < s) buf[tid] = fmaxf(buf[tid], buf[tid + s]);
        __syncthreads();
    }
    float r = buf[0];
    __syncthreads();
    return r;
}

__device__ __forceinline__ float blk_sum(float v, float *buf, int tid, int nt) {
    buf[tid] = v;
    __syncthreads();
    for (int s = nt >> 1; s > 0; s >>= 1) {
        if (tid < s) buf[tid] += buf[tid + s];
        __syncthreads();
    }
    float r = buf[0];
    __syncthreads();
    return r;
}

extern "C" __global__ void k_nested_step(
    const float *__restrict__ X, const float *__restrict__ Y,
    const int *__restrict__ PX, const int *__restrict__ OX, const int *__restrict__ BX,
    const int *__restrict__ PY, const int *__restrict__ OY, const int *__restrict__ BY,
    const float *__restrict__ Vnext, float *__restrict__ Vcur,
    int N, int K, int T, int B, int t, float eps, int iters)
{
    extern __shared__ float sm[];
    const int e = blockIdx.y;
    const int cell = blockIdx.x, c = cell / B, cp = cell % B;
    const int tid = threadIdx.x, nt = blockDim.x;

    const int o_x = OX[((size_t)e * T + t) * (B + 1) + c];
    const int n = OX[((size_t)e * T + t) * (B + 1) + c + 1] - o_x;
    const int o_y = OY[((size_t)e * T + t) * (B + 1) + cp];
    const int k = OY[((size_t)e * T + t) * (B + 1) + cp + 1] - o_y;
    if (n == 0 || k == 0) {
        if (tid == 0) Vcur[((size_t)e * B + c) * B + cp] = 0.0f;
        return;
    }

    float *C = sm;                  /* n*k */
    float *f = C + n * k;           /* n   */
    float *g = f + n;               /* k   */
    float *red = g + k;             /* nt  */

    /* ---- cost matrix ---- */
    for (int idx = tid; idx < n * k; idx += nt) {
        const int p = idx / k, q = idx % k;
        const int ip = PX[((size_t)e * T + t) * N + o_x + p];
        const int jq = PY[((size_t)e * T + t) * K + o_y + q];
        const float xn = X[((size_t)e * N + ip) * T + t + 1];
        const float yn = Y[((size_t)e * K + jq) * T + t + 1];
        const int bx = BX[((size_t)e * T + t + 1) * N + ip];
        const int by = BY[((size_t)e * T + t + 1) * K + jq];
        const float d = xn - yn;
        C[idx] = d * d + Vnext[((size_t)e * B + bx) * B + by];
    }
    for (int p = tid; p < n; p += nt) f[p] = 0.0f;
    for (int q = tid; q < k; q += nt) g[q] = 0.0f;
    __syncthreads();

    /* ---- log-domain Sinkhorn, uniform marginals ---- */
    const float lin = -logf((float)n), lik = -logf((float)k);
    for (int it = 0; it < iters; ++it) {
        for (int p = tid; p < n; p += nt) {
            float m = -CUDART_INF_F;
            for (int q = 0; q < k; ++q) m = fmaxf(m, (g[q] - C[p * k + q]) / eps);
            float s = 0.0f;
            for (int q = 0; q < k; ++q) s += __expf((g[q] - C[p * k + q]) / eps - m);
            f[p] = -eps * (m + __logf(s) + lik);
        }
        __syncthreads();
        for (int q = tid; q < k; q += nt) {
            float m = -CUDART_INF_F;
            for (int p = 0; p < n; ++p) m = fmaxf(m, (f[p] - C[p * k + q]) / eps);
            float s = 0.0f;
            for (int p = 0; p < n; ++p) s += __expf((f[p] - C[p * k + q]) / eps - m);
            g[q] = -eps * (m + __logf(s) + lin);
        }
        __syncthreads();
    }
    /* ---- transport cost <pi, C> (entropy term excluded) ---- */
    float acc = 0.0f;
    for (int idx = tid; idx < n * k; idx += nt) {
        const int p = idx / k, q = idx % k;
        acc += __expf((f[p] + g[q] - C[idx]) / eps + lin + lik) * C[idx];
    }
    acc = blk_sum(acc, red, tid, nt);
    if (tid == 0) Vcur[((size_t)e * B + c) * B + cp] = acc;
}

extern "C" __declspec(dllexport) int p8_nested_step(
    const float *X, const float *Y,
    const int *PX, const int *OX, const int *BX,
    const int *PY, const int *OY, const int *BY,
    const float *Vnext, float *Vcur,
    int E, int N, int K, int T, int B, int t, float eps, int iters,
    int threads, int maxn, int maxk)
{
    if ((size_t)maxn * maxk > MAXNK) return -101;
    dim3 grd(B * B, E), blk(threads);
    size_t shm = ((size_t)maxn * maxk + maxn + maxk + threads) * sizeof(float);
    if (shm > 48000) return -102;
    k_nested_step<<<grd, blk, shm>>>(X, Y, PX, OX, BX, PY, OY, BY, Vnext, Vcur,
                                     N, K, T, B, t, eps, iters);
    return (int)cudaGetLastError();
}

extern "C" __declspec(dllexport) int p8_nested_sync(void) {
    return (int)cudaDeviceSynchronize();
}
