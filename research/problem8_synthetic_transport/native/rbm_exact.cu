/* Problem 8, Arm Q0 -- exact RBM negative-phase enumerator.
 *
 * design.md §3.4 item 2: one of exactly two kernels this project is allowed to
 * write from scratch.  Justification, restated so the code carries it:
 *
 *   log p~(h) = b.h + sum_i softplus(a_i + (W h)_i),   Z = sum_h p~(h)
 *
 * enumerating all 2^{n_h} hidden configurations.  The naive PyTorch route
 * materialises a 2^{n_h} x n_v tensor (8.6 GB at n_h = 25, 275 GB at n_h = 30)
 * and dies; the chunked PyTorch route survives but streams that array through
 * DRAM several times per gradient across separate add / softplus / sigmoid /
 * sum kernels, so it is bandwidth-bound.  Fusing add + softplus + sigmoid +
 * reduction into one pass, with the per-configuration operands in registers and
 * the shared T table L2-resident, removes that traffic.
 *
 * Factorisation: split h = (h_A, h_B), n_A + n_B = n_h, and precompute
 *     TA[k,i] = a_i + (W_A h_A(k))_i      (2^{n_A} x n_v)
 *     TB[l,i] =       (W_B h_B(l))_i      (2^{n_B} x n_v)
 * so A_i(k,l) = TA[k,i] + TB[l,i] costs one add rather than an n_h-length dot
 * product.  That is what turns the kernel from flop-bound (2^{n_h} n_h n_v) into
 * the 2^{n_h} n_v of design §3.6's table.
 *
 * ONE kernel, run twice with the A/B roles swapped.  Each call streams every
 * configuration once and returns, for its outer index k,
 *     Mk[k]     = max_l  log p~(k,l)                     (online maximum)
 *     Sk[k]     = sum_l  exp(log p~(k,l) - Mk[k])
 *     Uacc[k,i] = sum_l  exp(log p~ - Mk[k]) sigma(A_i(k,l))
 * so the *same* pass yields both the partition function and the unnormalised
 * conditional statistics -- no separate logZ pass.  The host forms
 *     logZ      = logsumexp_k (Mk + log Sk)
 *     P[k]      = Sk[k] exp(Mk[k] - logZ)
 *     M[k,i]    = Uacc[k,i] exp(Mk[k] - logZ)
 * and then, exactly,
 *     <v_i>     = sum_k M[k,i]
 *     <h_j>     = H_A[:,j].P_A (j in A)   |  H_B[:,j].P_B (j in B)
 *     <v_i h_j> = (M^T H_A)[i,j]          |  (N^T H_B)[i,j]
 * with (N, P_B) the swapped-role call.  The online maximum makes every
 * exponential argument <= 0, so the enumeration cannot overflow at any
 * temperature and underflows only where the term is genuinely negligible.
 *
 * KPB outer indices per block amortise the inner table's loads, which are the
 * only memory traffic in the inner loop.
 *
 * Build: native/build.py.  Called from Python via ctypes on raw torch device
 * pointers, i.e. inside torch's own primary CUDA context.
 */
#include <cuda_runtime.h>
#include <math_constants.h>

/* softplus and sigmoid from one exponential:
 *   e = exp(-|x|);  softplus(x) = max(x,0) + log1p(e)
 *                   sigmoid(x)  = x >= 0 ? 1/(1+e) : e/(1+e)
 * __logf(1+e) rather than log1pf(e): e <= 1 here, so 1+e carries 6e-8 relative
 * error and the induced absolute error in softplus is <= ~1e-7 -- three orders
 * below the float32 accumulation error the enumerator already has.  Checked
 * against a dense torch reference in p8_rbm_kernel_test.py.
 */
__device__ __forceinline__ void sp_sig(float x, float &sp, float &sg) {
    const float e = __expf(-fabsf(x));
    const float r = __frcp_rn(1.0f + e);
    sp = fmaxf(x, 0.0f) + __logf(1.0f + e);
    sg = (x >= 0.0f) ? r : e * r;
}

__device__ __forceinline__ float warp_sum(float v) {
#pragma unroll
    for (int o = 16; o > 0; o >>= 1) v += __shfl_down_sync(0xffffffffu, v, o);
    return v;
}

template <int VPT, int KPB>
__global__ void k_sweep(
    const float *__restrict__ TA, const float *__restrict__ TB,
    const float *__restrict__ bA, const float *__restrict__ bB,
    int nv, int nBc,
    float *__restrict__ Mk, float *__restrict__ Sk, float *__restrict__ Uacc)
{
    extern __shared__ float sh[];
    const int lane = threadIdx.x, ty = threadIdx.y, TY = blockDim.y;
    const int NV32 = 32 * VPT, k0 = blockIdx.x * KPB;
    float *sm_m = sh;                                   /* KPB*TY */
    float *sm_s = sm_m + KPB * TY;                      /* KPB*TY */
    float *sm_a = sm_s + KPB * TY;                      /* KPB*TY*NV32 */

    float ta[KPB][VPT], acc[KPB][VPT], m[KPB], s[KPB], bak[KPB];
#pragma unroll
    for (int c = 0; c < KPB; ++c) {
#pragma unroll
        for (int r = 0; r < VPT; ++r) {
            const int i = lane + 32 * r;
            ta[c][r] = (i < nv) ? TA[(size_t)(k0 + c) * nv + i] : 0.0f;
            acc[c][r] = 0.0f;
        }
        bak[c] = bA[k0 + c];
        m[c] = -CUDART_INF_F;
        s[c] = 0.0f;
    }

    for (int l = ty; l < nBc; l += TY) {
        const float *tb = TB + (size_t)l * nv;
        float tbv[VPT];
#pragma unroll
        for (int r = 0; r < VPT; ++r) {
            const int i = lane + 32 * r;
            tbv[r] = (i < nv) ? tb[i] : 0.0f;
        }
        const float bbl = bB[l];
#pragma unroll
        for (int c = 0; c < KPB; ++c) {
            float sp = 0.0f, sg[VPT], s1;
#pragma unroll
            for (int r = 0; r < VPT; ++r) {
                sg[r] = 0.0f;
                if (lane + 32 * r < nv) { sp_sig(ta[c][r] + tbv[r], s1, sg[r]); sp += s1; }
            }
            sp = warp_sum(sp);
            sp = __shfl_sync(0xffffffffu, sp, 0);
            const float lp = bak[c] + bbl + sp;
            float w;
            if (lp > m[c]) {
                const float sc = __expf(m[c] - lp);
                s[c] *= sc;
#pragma unroll
                for (int r = 0; r < VPT; ++r) acc[c][r] *= sc;
                m[c] = lp;
                w = 1.0f;
            } else {
                w = __expf(lp - m[c]);
            }
            s[c] += w;
#pragma unroll
            for (int r = 0; r < VPT; ++r) acc[c][r] += w * sg[r];
        }
    }

#pragma unroll
    for (int c = 0; c < KPB; ++c) {
        if (lane == 0) { sm_m[c * TY + ty] = m[c]; sm_s[c * TY + ty] = s[c]; }
#pragma unroll
        for (int r = 0; r < VPT; ++r)
            sm_a[((size_t)c * TY + ty) * NV32 + lane + 32 * r] = acc[c][r];
    }
    __syncthreads();
    if (ty == 0) {
#pragma unroll
        for (int c = 0; c < KPB; ++c) {
            float mm = -CUDART_INF_F;
            for (int u = 0; u < TY; ++u) mm = fmaxf(mm, sm_m[c * TY + u]);
            float ss = 0.0f;
#pragma unroll
            for (int r = 0; r < VPT; ++r) {
                const int i = lane + 32 * r;
                if (i >= nv) continue;
                float t = 0.0f;
                for (int u = 0; u < TY; ++u)
                    t += sm_a[((size_t)c * TY + u) * NV32 + i] * __expf(sm_m[c * TY + u] - mm);
                Uacc[(size_t)(k0 + c) * nv + i] = t;
            }
            if (lane == 0) {
                for (int u = 0; u < TY; ++u)
                    ss += sm_s[c * TY + u] * __expf(sm_m[c * TY + u] - mm);
                Mk[k0 + c] = mm; Sk[k0 + c] = ss;
            }
        }
    }
}

extern "C" __declspec(dllexport) int p8_rbm_sweep(
    const float *TA, const float *TB, const float *bA, const float *bB,
    int nv, int nAc, int nBc, float *Mk, float *Sk, float *Uacc, int TY)
{
    const int vpt = (nv + 31) / 32;
    const int kpb = (nAc % 4 == 0 && nAc >= 4) ? 4 : 1;
    dim3 blk(32, TY), grd(nAc / kpb);
    size_t shm = ((size_t)2 * kpb * TY + (size_t)kpb * TY * 32 * vpt) * sizeof(float);
    if (vpt == 1) {
        if (kpb == 4) k_sweep<1, 4><<<grd, blk, shm>>>(TA, TB, bA, bB, nv, nBc, Mk, Sk, Uacc);
        else          k_sweep<1, 1><<<grd, blk, shm>>>(TA, TB, bA, bB, nv, nBc, Mk, Sk, Uacc);
    } else {
        if (kpb == 4) k_sweep<2, 4><<<grd, blk, shm>>>(TA, TB, bA, bB, nv, nBc, Mk, Sk, Uacc);
        else          k_sweep<2, 1><<<grd, blk, shm>>>(TA, TB, bA, bB, nv, nBc, Mk, Sk, Uacc);
    }
    return (int)cudaGetLastError();
}

extern "C" __declspec(dllexport) int p8_sync(void) {
    return (int)cudaDeviceSynchronize();
}
