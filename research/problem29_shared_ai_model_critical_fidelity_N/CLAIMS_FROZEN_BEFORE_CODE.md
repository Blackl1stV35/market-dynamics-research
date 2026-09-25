# Problem 29 -- claims frozen BEFORE any code is run (written 2026-09-25 after reading the source paper, before scripts p29_*.py exist)

Everything here was derived by hand from the source text (Cao and Hu, arXiv 2601.01279v3 PDF and HTML, read in full for
the model, Table 1, Lemmas 1-2, Props 1-4 and the appendix proofs of Props 1, 3, 4). The scripts are written after this file is
committed and are allowed to falsify any line. If a claim fails it is recorded as a result, not edited away here.

## Notation (mine, not the paper's)
* `N >= 2` sellers, `n = N-1` rivals per seller. Latent mode `M in {H,L}`, `P(M=H) = theta`. Fidelity `rho in (1/2,1)`, `t = 2 rho - 1`.
  Given `M`, the recommendations `S_1..S_N` are i.i.d. with `P(S_i = M) = rho` (so `P(S_i = H | M=H) = rho`, `P(S_i=H | M=L) = 1-rho`).
* Payoff to a seller who plays `a in {H,L}` when `m in {0..n}` of its rivals play `H`: `Pi_N(a; m)`. (The paper's `l` = number of rivals at `L` is `n - m`.)
  Paper, `N = 2`: `Pi(H;1)=2r, Pi(H;0)=r, Pi(L;1)=2+r, Pi(L;0)=2`, `1<r<2`.
* `pH(theta) = theta rho + (1-theta)(1-rho)`, `pL = 1 - pH`. Posterior weights `wH(theta) = P(M=H | S_1=H) = theta rho / pH`, `wL(theta) = P(M=H | S_1=L) = theta (1-rho)/pL`.
* Bernstein polynomial of degree `n`: `B_a(q) = sum_m Pi_N(a;m) C(n,m) q^m (1-q)^(n-m)` (expected payoff of an `a`-seller when each rival is at `H` independently with prob. `q`).
* Drift: `Delta_N(theta;rho) = E[pi | S=H, theta] - E[pi | S=L, theta]`, the paper's `Delta(theta)` for the N-seller game, with the retrainer's IPW estimator applied to every one of the `N` sellers (my extension; the paper's Lemma 1 goes through verbatim because `pH(theta)` does not depend on `N`).
* Three numbers: `g(q) = B_H(q) - B_L(q)`, `D0 = g(1-rho)`, `a = B_H(rho) - B_H(1-rho)`, `b = B_L(rho) - B_L(1-rho)`.
* `F_N(rho) = sup_{theta in [0,1]} Delta_N(theta;rho)` and `rho_c(N) = inf{ rho in (1/2,1) : F_N(rho) > 0 }` ("first fidelity at which a region where `H` outperforms `L` exists"). At `N = 2` this is the paper's `rho_c(r)`.

## Standing assumptions I add (all of them; none is in the paper for N>2)
* (D) `Pi_N(L;m) > Pi_N(H;m)` for every `m` (L strictly dominant; the paper's `1<r<2` at `N=2`).
* (P) `Pi_N(H;n) > Pi_N(L;0)` (all-H Pareto-superior to all-L).
* (Mon) `Pi_N(a;.)` nondecreasing in `m` for `a=H,L` (a rival's higher price weakly raises my profit). It is used only to get `a,b >= 0`.
* (E) N-seller retraining: per round a fresh mode; the retrainer sees all `N` pairs `(S_i, pi_i)` of each of `b` rounds and averages `D_i = pi_i (1{S_i=H}/pH - 1{S_i=L}/pL)`; same log-odds recursion, same step sizes as the paper.
* (Norm) payoffs are rescaled so that `sup |h'| <= 1` in the log-odds ODE (only used in item D2; `rho_c` is invariant to positive rescaling of payoffs).
* Black boxes: (BB1) Bernstein/Jensen monotonicity for convex functions (proved inline below, not cited); (BB2) Danskin/envelope theorem and the implicit function theorem; (BB3) the paper's own proofs of Props 3 and 4 as printed, reused by inspection (I do not re-prove the martingale barrier argument).

## Claims

**C0 (premise).** The paper is duopoly-only; Table 1 and `rho_c(r) = (1 + sqrt((2-r)/r))/2` are as in the survey; my hand re-derivation gives
`Delta_2(theta;rho) = -(2-r) + r t^2 (1-y)/(1-t^2 y)` with `y = (2 theta - 1)^2` (symmetric about `1/2`), which reproduces the paper's `s(rho,r)`, `theta_pm = 1/2 +- (1/2) sqrt(1-s)`, `rho_c(1.5)=0.7887`, `theta_pm(0.85)=0.154, 0.846`, `pHH(theta_+)=0.614`, per-seller payoff `2.74` (their Example 1). The survey's proposition numbers (4.2, 4.3, 4.5, 4.7) are the arXiv HTML numbering; the PDF numbers the same results Prop 1-4.

**C1 (representation).** For every `N`, `Delta_N = D0 + wH(theta) a - wL(theta) b`. For fixed `rho in (1/2,1)` the functions `1, wH, wL` are linearly independent on `(0,1)`, so the drift as a function of `theta` is determined by, and determines, the triple `(D0, a, b)`.
Also `Delta_N = E_{muH}[g] + (wH - wL)(B_L(rho) - B_L(1-rho))` with `wH - wL = theta(1-theta) t /(pH pL)`, where `muH` puts mass `wH` at `q=rho` and `1-wH` at `q=1-rho`.

**C2 (Theorem A, class for N-independence, answers (a)).** Let `Pi_2` be a duopoly payoff and `Pi_N` an N-seller symmetric payoff. Then `Delta_N(theta;rho) = c_N Delta_2(theta;rho)` for all `theta in (0,1), rho in (1/2,1)` (some `c_N>0`) iff `B_a^N = c_N B_a^2 + h_N` for `a=H,L` with one common polynomial `h_N` satisfying `h_N(q) = h_N(1-q)`. Equivalently `Pi_N(a;m) = c_N [ alpha_a + beta_a m/(N-1) ] + psi_N(m)` with `psi_N(m) = psi_N(N-1-m)` (same for both own actions). In particular the pairwise-averaged class `Pi_i = (1/(N-1)) sum_{j != i} u(S_i,S_j)` (the survey's family) has `Delta_N == Delta_2` for every `N`, so the whole large-batch ODE, `theta_pm`, all basins and `rho_c` are `N`-independent (`rho_c = (1+sqrt((2-r)/r))/2` for Table 1). The un-normalised additive class `Pi_N(a;m) = alpha_a + beta_a m` (each rival adds a fixed externality) is NOT N-independent (`a`,`b` scale like `N-1`).

**C3 (closed form, Lemma C).** With `a, b >= 0` (not both 0): `Delta_N(.;rho)` is strictly concave in `theta`. In `z = pH(theta) in [1-rho, rho]`: `Delta_N = D0 + [a rho + b(1-rho)]/t - (rho(1-rho)/t)[a/z + b/(1-z)]`. Hence `Delta_N = 0` is the quadratic `kappa z^2 + (b-a-kappa) z + a = 0`, `kappa = [t D0 + a rho + b(1-rho)]/(rho(1-rho))`, giving closed-form `theta_pm` for every N-seller payoff (it reproduces the paper's (13) at N=2). The unconstrained maximiser is `z* = sqrt(a)/(sqrt(a)+sqrt(b))`; if `z* in [1-rho, rho]` then `F_N = D0 + (rho sqrt(a) - (1-rho) sqrt(b))^2 / t`, otherwise `F_N = max(Delta_N(0), Delta_N(1)) = max(g(1-rho), g(rho)) < 0` under (D).

**C4 (dynamics).** Under (D),(P),(Mon): `Delta_N(0+) = g(1-rho) < 0`, `Delta_N(1-) = g(rho) < 0`, `Delta_N(theta;1) = Pi(H;n) - Pi(L;0) > 0`; `{Delta_N > 0}` is empty or an open interval `(theta_-,theta_+)`; equilibria of `theta' = theta(1-theta) Delta_N` are `{0, theta_-, theta_+, 1}` with `0, theta_+` attracting, `theta_-, 1` repelling; `rho_c(N) in (1/2,1)` exists, `F_N(rho_c) = 0`, `F_N <= 0` on `(1/2, rho_c]`, and `rho_c(N)` = the first fidelity at which an attracting interior equilibrium exists. Prop 2's regimes (low / critical / high / perfect fidelity) hold verbatim, with `rho_c(N)` replacing `rho_c(r)` PROVIDED `F_N > 0` on all of `(rho_c, 1)` (I do not prove this in general; see "Not claimed").

**C5 (Theorem B, sign of `d rho_c / dN`, answers (b)).** Take mean-field-scaled payoffs `Pi_N(a;m) = phi_a(m/n)`, `phi_a in C^2[0,1]`, fixed in `N`, satisfying (D),(P).
 1. (exact, general) `Delta_N - Delta_inf = E_{muH}[e_H] - E_{muL}[e_L]` with `e_a = B_a - phi_a` (Bernstein errors) and `muL` weight `wL` at `rho`, `1-wL` at `1-rho`. If `phi` convex then `e >= 0` and `B_N phi` is nonincreasing in `N` (Jensen/exchangeability proof). If `Delta_{N+1} >= Delta_N` pointwise then `rho_c(N+1) <= rho_c(N)`; if `<=` then `>=`.
 2. (exact, opposed curvature) `phi_H` convex and `phi_L` concave => `Delta_N` nonincreasing in `N`, `rho_c(N)` nondecreasing, `rho_c(N) <= rho_c(inf)` ("more sellers protect"). `phi_H` concave and `phi_L` convex => the reverse ("more sellers amplify").
 3. (exact, quadratic class) `phi_a(x) = A_a + B_a x + C_a x^2`: `Delta_N = Delta_inf + rho(1-rho)(C_H - C_L)/(N-1)` for all `theta`, so `F_N = F_inf + rho(1-rho)(C_H-C_L)/(N-1)`, and `rho_c(N)` is strictly increasing in `N` iff `C_H > C_L`, strictly decreasing iff `C_H < C_L`, constant iff `C_H = C_L`. Both signs occur inside (D),(P),(Mon), including with both curvatures positive: **the sign is set by differential curvature, not by convexity itself**.
 4. (asymptotic, general smooth) At a transversal first crossing `rho_inf` of `F_inf` with interior maximiser `theta*`: `rho_c(N) = rho_inf - K*/(2 F_inf'(rho_inf)) (1/(N-1)) + O(N^-2)`, `K* = rho(1-rho) [ E_{muH} phi_H'' - E_{muL} phi_L'' ]` evaluated at `(theta*, rho_inf)` (so sign of `d rho_c/dN` at large `N` = sign of `K*`). Equivalent split: `K*/(rho(1-rho)) = E_{muH}[phi_H''-phi_L''] + (wH-wL)(phi_L''(rho) - phi_L''(1-rho))` (own-action curvature gap + correlation x skewness).
 5. Logit: for the mean-field logit `phi_a = K_a/(c + x e_H + (1-x) e_L)` (both convex), item 4 gives two competing terms of opposite sign, so no universal sign; for the exact N-seller logit the own-share term adds a second channel (explicit `1/N`) not captured by curvature, and the sign can depend on how the outside option is scaled with `N`. Exact numbers to be computed (survey parameters were not recorded, so its logit numbers cannot be reproduced; mine replace them).

**C6 (Theorem C, mean-field limit, answers (c)).** For `phi_a in C[0,1]`: `sup_{theta,rho} |Delta_N - Delta_inf| <= 2 max_a ||B_N phi_a - phi_a||_inf` hence `F_N -> F_inf` uniformly; `Delta_inf(theta;rho) = D0 + wH a - wL b` with `a,b,D0` built from `phi_a` at the two points `rho` and `1-rho` only (the fraction of `H`-sellers concentrates at `rho` in mode `H`, at `1-rho` in mode `L`). If `F_inf` changes sign once on `(1/2,1)` then `rho_c(N) -> rho_inf`; for `phi in C^2`, `|B_N phi - phi| <= ||phi''||/(8 (N-1))`. Additive class: `rho_inf = rho_c(2)`.

**C7 (Theorem D, finite batch, answers (d)).** Under (D),(P),(Mon),(E),(Norm): Props 3 and 4 of the paper hold for every `N >= 2` with `rho_c(N)`, `theta_pm(N,rho)` in place of the duopoly objects, because their proofs use only (i) the sign pattern of the drift (one interior positive interval), (ii) a uniform bound on the per-round score (here `|R_N| <= max|Pi| / (1-rho)`, uniform in `N`) which gives Hoeffding sub-Gaussian noise with proxy `O(1/b)` independent of `N`, (iii) Lipschitz drift. Nonconvergence to `theta_-` needs noise nondegeneracy at `theta_-` (assumed). The batch noise per round does NOT vanish with `N`: `Var(R_N | theta) -> theta(1-theta) delta^2` with `delta = E[D_1|M=H] - E[D_1|M=L] > 0` generically, because the `N` observations in a round share one mode. So the effective sample size is the number `b` of rounds, not `N b`, and larger `N` does not shrink the `1/sqrt(b)` transition region below a positive floor. Even for the additive class (`Delta_N == Delta_2`) the finite-`b` selection probability is `N`-dependent through `Var(R_N)`.

## Not claimed (open or unproved at freeze time)
* `F_N > 0` on all of `(rho_c(N),1)` (monotonicity of the collusive region in `rho`) for general N-seller payoffs: not proved; numerics only.
* A LOWER bound `>= c/sqrt(b)` on the width of the selection region (the paper proves only an upper bound); not proved.
* Anything about real dealers, real markets, or the paper's context-dependent-recommendation question.
* That the N-seller payoff extension of Table 1 is "the" right one: every N-seller payoff is my modelling choice; results are class statements.
