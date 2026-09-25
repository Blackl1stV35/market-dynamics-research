# Problem 28 -- claims frozen BEFORE any code was run (2026-09-25)

Purpose: "crack the math before the experiment". Everything below was derived by hand from the
source paper (Moallemi-Robinson-Zhu, arXiv 2607.17428v2, read in the v2 PDF text and the v2 HTML
LaTeX) before any numerical script was written. Code only tests these statements; if a script
contradicts one, the statement is retracted in the note, never silently edited here.

Notation. w = 1/G^2, (E_b): V'' + b w V = 0 on (0,1). rho(V) = sup_p (-G^2 V''/V) in (0,inf].
E0 = int_0^{1/2} p w dp, E1 = int_{1/2}^1 (1-p) w dp (each in (0,inf]).
b* = inf over C_c^inf(0,1)\0 of int phi'^2 / int w phi^2 (Rayleigh bottom).
A_all = {V in C[0,1] cap C^2(0,1): V(0)=V(1)=0, V>0}  (the class printed in Theorem 10).
A_E   = A_all cap {int V'^2 < inf}  (finite Dirichlet energy = H^1_0 cap C^2, V>0).
Assumption 3 (G continuous, G>0 inside, locally Lipschitz, liminf G/p>0, liminf G/(1-p)>0) is used
only through: w continuous positive and p^2 w, (1-p)^2 w bounded near the ends (so Hardy applies).

## P0. What the printed Theorem 10 says and why it is false as printed
P0a. Printed: for every eigenpair (b,V*) of Def. 9 and every V in A_all: rho(V) >= b, equality iff V
     is a positive multiple of V*.  (HTML alttext read: "\sup ... \geq \beta", "with equality iff".)
P0b. The printed statement already implies eigenvalue uniqueness; the paper's own remark after
     Theorem 11 ("some volatility profiles can have a family of admissible eigenpairs") contradicts it.
P0c. G=p(1-p) (the paper's logistic example, b=1/4, V*=2 sqrt(p(1-p))): for every a in (0,1),
     V_a = p^a (1-p)^(1-a) is in A_all, concave, and G^2 V_a'' = -a(1-a) V_a exactly, so
     rho(V_a) = a(1-a) < 1/4 for a != 1/2.  (Survey's V_k = cosh(kx)/cosh(x/2) = V_{1/2+k} + V_{1/2-k}.)
     Hence inf_{A_all} rho = 0 (a->0), not attained.  The survey's counterexample is CORRECT against the
     printed statement.  It does NOT show the authors' intended theorem is false: see P2.
P0d. Appendix B.5 sign slip is real: for -V'' = (c/p^2) V the exponents are (1 +- sqrt(1-4c))/2, not
     (1 +- sqrt(1+4c))/2.  For 0<c<=1/4 BOTH exponents are positive, so "V(0)=0" does not select the
     principal solution.  (The printed exponents solve +V'' = (c/p^2) V.)  Theorem 11 (existence) is
     still true; the mechanism that would give uniqueness is exactly what the slip hides.
P0e. B.6 proof gaps: (i) integration by parts needs V V' -> 0 at both ends (false for V_a; for
     V=sqrt(p(1-p)) the boundary term [V V'] tends to -1, so int (-V'')V - int V'^2 -> 1 in the limit);
     (ii) needs V in H^1_0, but NO uniform pool of the logistic profile is in H^1_0 (V_a' ~ p^(a-1) or
     (1-p)^(-a), int V_a'^2 = inf for every a in (0,1), including the CPMM a=1/2 by a log);
     (iii) "the eigenfunction realises the H^1_0 Rayleigh infimum" is false there: b*=1/4 is not attained.
P0f. Lemma 16's use of "critical form / unique ground state" is not valid in general: for the paper's own
     "most exciting game" profile G=sin(pi p)/pi, b*=1/4, Q_{b*} is SUBCRITICAL (no solution principal at
     both ends), and the paper's V* is a nonprincipal (sqrt(p) log(1/p)) solution.  The lemma's
     STATEMENT (a positive C[0,1] solution vanishing at both ends exists) stays true.

## T1. Classification (1-D)  [all of G in Assumption 3; b>0 is forced by Def. 9]
Lemma 1 (endpoint dichotomy). b>0, V>0 solves (E_b) near 0. Then V is concave, V(0+) exists in [0,inf).
 (a) If E0 = inf: V(0+)=0 and V'(0+)=+inf for EVERY positive solution (so the Dirichlet condition
     V(0)=0 is void).  (b) If E0<inf: there is a solution y0 ~ p (y0'(0+)=1); a solution vanishes at 0
     iff it is a multiple of y0; all others tend to a nonzero limit.  Same at 1 with E1.
Theorem 1. Let b* be as above (0 < b* < inf).
 (R-R) E0,E1<inf: exactly one uniform pair up to scale, b=b*=first Dirichlet eigenvalue, V in H^1_0,
       V ~ p, ~(1-p).
 (mixed) exactly one of E0,E1 infinite: admissible eigenvalues = (0,b*]; for each b a single ray (the
       solution vanishing at the regular end); V'(end)=+inf at the Hardy end.
 (H-H) E0=E1=inf: admissible eigenvalues = (0,b*]; every positive solution of (E_b), b<=b*, is admissible;
       for b<b* they form a 2-dim cone (projectively an interval) [black box: principal-solution theory];
       at b=b* one ray (critical) or a 2-dim cone (subcritical), both occur.
 No admissible V exists for b>b*.  Every uniform pool of a Hardy-type profile has unbounded reserves
 X(p)=V+(1-p)V' -> inf, so "finite reserves" cannot be the intended class for the paper's own examples.
Explicit: G=p(1-p): b*=1/4, V = A p^a(1-p)^(1-a) + B p^(1-a)(1-p)^a, A,B>=0, b=a(1-a), a in (0,1/2];
 G=phi(Phi^-1(p)) (Gaussian score): b*=1, V(z)=e^{-z^2/4}[A D_{b-1}(z)+B D_{b-1}(-z)], and by Widder
 V=(1/Gamma(1-b)) int_0^inf e^{-(z+t)^2/2} t^{-b} dt; G=sin(pi p)/pi: b*=1/4, subcritical at b*,
 V=sqrt(sin pi p)[A P^{-mu}_{-1/2}(cos pi p)+B P^{-mu}_{-1/2}(-cos pi p)], mu=sqrt(1/4-b),
 paper's V* = (2/pi) sqrt(sin pi p)[K(sin(pi p/2))+K(cos(pi p/2))].

## T2. Where the printed Theorem 10 is true / false
 (a) E0,E1<inf (absorbed BM G=1, Wright-Fisher G^2=p(1-p)): printed theorem TRUE on all of A_all
     (Wronskian proof, no energy assumption).
 (b) E0=inf or E1=inf: printed theorem FALSE for every eigenpair (eigenvalues fill (0,b*]);
     inf_{A_all} rho = 0, not attained.  This covers logistic, Gaussian-score, most-exciting-game.

## T3. Repair 1: finite Dirichlet energy
 For every V in A_E: rho(V) >= b*.  Equality iff V is the (unique up to scale) H^1_0 ground state, which
 exists iff b* is attained.  Non-attainment for logistic and most-exciting game; attained for G=1, WF,
 Gaussian score (V=phi(Phi^-1(p)) is in H^1_0).  inf_{A_E} rho = b* under hypothesis (H) (some positive
 solution psi at b* with int psi^{2d} psi'^2<inf for some d>0; V=psi^{1+d} gives rho<=(1+d)b*);
 (H) verified for logistic and most-exciting game; general case NOT proved.

## T4. Repair 2: domination by a ground state
 If phi>0 solves (E_c) with int^0 phi^-2 = int^1 phi^-2 = inf (principal at both ends; then c=b*), then for
 every V in A_all with V/phi bounded: rho(V) >= b*, equality iff V = const*phi.  For the logistic profile
 phi=sqrt(p(1-p)): the CPMM is the exact minimiser in {V <= C sqrt(p(1-p))}.  (A_E is a subset of this
 class for the logistic profile; there the infimum is not attained -- the two classes give two verdicts.)

## K. K outcomes (partial; flagged)
 K-a. No continuous martingale with values in the K-simplex (K>=3), terminal values at >=3 vertices, can be
      confined to a C^2 curve: a confined martingale moves on a straight segment, which contains at most
      2 vertices.  So the survey's item (iv) ("rank-1 buckets = 1-D Sturm-Liouville") is false as stated.
 K-b. Gaussian ladder (thresholds c_1<...<c_{K-1}, S_T~N): uniformity on the reachable surface is equivalent
      to V(pi(s,t)) = (T-t)^{b/2} U(s,t), U a backward-heat solution; positive U = Widder integrals of a
      positive measure nu.  Concrete uniform pools (b=1): V = sum_j m_j phi(Phi^-1(p_1+...+p_j)), m_j>0
      (concave, positive, vanish at all vertices).  K=2 recovers the Gaussian-score cone.
 K-c. Neutral Wright-Fisher A = diag(p) - p p^T: -tr(A Hess V) = 2V for V = sum_{i<j} c_ij p_i p_j;
      concave iff C (zero diagonal) is negative semidefinite on 1-perp (K=3: sqrt(c_ij) obey the triangle
      inequalities).  On every edge A reduces to the 1-D WF problem, so for concave V in C^2(closed simplex),
      rho(V) >= 2 (from T2(a) on an edge with nonzero trace), attained.  Uniqueness up to scale needs an
      extra exchangeability assumption (c_ij equal).  Full uniqueness for C^2(closed simplex): NOT proved.

## Black boxes (not re-proved here)
 BB1 principal-solution / cone theory (Hartman, ODE, ch. XI) -- only for the 2-dim cone statement in H-H.
 BB2 Hardy inequality; compactness of H^1_0 -> L^2(w) when E0,E1<inf; Rayleigh minimiser exists.
 BB3 Widder's representation of positive solutions of the heat equation on a strip.
 BB4 parabolic-cylinder and Ferrers/Legendre special-function facts (numerically verified, not proved).
