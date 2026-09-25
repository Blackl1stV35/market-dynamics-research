"""
[REFEREE-2 2026-09-25 docstring correction; comment-only, no executable line changed.]
"Theorem A" below is Theorem 1 of the note (renamed). The question asked below ("does whitening
restore near-sparsity preservation") was answered NO for the raw read-out (Lemma 4': an exact
O(r) symmetry survives whitening) and the AEs here did not reach the rank-2 fit (mean MSE
0.379-0.389 vs the rank-1 floor 0.363). A post-hoc gauge fix (Experiment 4, note section 7.4B)
brings their contamination to 0.11-0.17 (PCA 0.13-0.19). "Whitening residual" values reported
by this script sit at the ddof=1 floor sqrt(2)/T, not at a measured penalty tightness. See the
note's corrections C10 and C11.
Experiment 3 (conditional-rescue test, limited/illustrative scope -- see note's
Section on honest limitations): does adding an explicit whitening penalty on the
bottleneck (forcing (1/T) Z_std'Z_std -> I_2, i.e. restricting the encoder's own
residual gauge freedom from GL(2) down to approximately O(2), exactly mirroring PCA's
own F'F/T=I_r normalization) restore near-sparsity preservation, and if so, up to how
much decoder nonlinearity?

Same DGP and architecture as Experiment 2, but:
  (a) an explicit soft whitening penalty lambda_wh * || (1/T) Z_std'Z_std - I_2 ||_F^2
      is added to the training loss (in addition to the per-coordinate standardization
      already built into standardize(), which only fixes marginal variances -- this
      penalty additionally suppresses the cross-correlation / shear degree of freedom
      that Theorem A's construction specifically exploits);
  (b) the nonlinear decoder branch is scaled by an explicit, swept multiplier DELTA:
      phi_i(z) = a_i + b_i.z + DELTA * c_i * tanh(d_i.z), with c_i,d_i still free/trained
      but their aggregate contribution capped by DELTA.

Fixed N=500, single DGP realization family, several seeds per DELTA. Reports, at each
DELTA: the realized whitening residual (did the penalty actually hold?), the realized
nonlinear-share of predicted variance (an actual, not nominal, measure of "how nonlinear"
the fitted decoder ended up), the reconstruction MSE, and the weak-factor contamination
stat -- to see whether contamination stays PCA-like small for small DELTA and grows as
DELTA increases (a phase-transition read, deliberately modest in scope: one N, one
(alpha1,alpha2) pair, few seeds -- flagged explicitly as illustrative, not a full sweep).
"""
import json
import numpy as np
import torch
import torch.nn as nn

from p22_common import simulate_dgp, pca_estimate, contamination_stat, align_and_orient

torch.set_num_threads(2)

ALPHA1, ALPHA2 = 0.9, 0.6
SIGMA_E = 0.4
N = 500
T = 1200
N_SEEDS = 3
HIDDEN = 32
EPOCHS = 1200
LR = 5e-3
WEIGHT_DECAY_NONLIN = 1e-4
LAMBDA_WH = 80.0
DELTA_GRID = [0.0, 0.5, 1.0, 2.0]


class WhitenedAE(nn.Module):
    def __init__(self, N, hidden, delta):
        super().__init__()
        self.enc1 = nn.Linear(N, hidden)
        self.enc2 = nn.Linear(hidden, 2)
        self.a = nn.Parameter(torch.zeros(N))
        self.b = nn.Parameter(torch.randn(N, 2) * 0.1)
        self.c = nn.Parameter(torch.randn(N) * 0.1)
        self.d = nn.Parameter(torch.randn(N, 2) * 0.5)
        self.delta = delta

    def encode(self, Xt):
        h = torch.tanh(self.enc1(Xt))
        return self.enc2(h)

    def standardize(self, z):
        mu = z.mean(dim=0, keepdim=True)
        sd = z.std(dim=0, keepdim=True) + 1e-6
        return (z - mu) / sd

    def decode(self, z_std):
        lin = z_std @ self.b.T
        nl_arg = z_std @ self.d.T
        nl = self.delta * self.c[None, :] * torch.tanh(nl_arg)
        return self.a[None, :] + lin + nl, lin, self.delta * self.c[None, :] * torch.tanh(nl_arg)

    def forward(self, Xt):
        z = self.encode(Xt)
        z_std = self.standardize(z)
        Xhat, lin, nl = self.decode(z_std)
        return Xhat, z_std, lin, nl


def whitening_penalty(z_std):
    T_ = z_std.shape[0]
    cov = (z_std.T @ z_std) / T_
    return ((cov - torch.eye(2)) ** 2).sum()


def train_one(X, seed, delta, epochs=EPOCHS, hidden=HIDDEN, lr=LR):
    N_, T_ = X.shape
    torch.manual_seed(seed)
    Xt = torch.tensor(X.T, dtype=torch.float32)
    model = WhitenedAE(N_, hidden, delta)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    for ep in range(epochs):
        opt.zero_grad()
        Xhat, z_std, lin, nl = model(Xt)
        recon = ((Xhat - Xt) ** 2).mean()
        wh = whitening_penalty(z_std)
        reg = WEIGHT_DECAY_NONLIN * ((model.c ** 2).sum() + (model.d ** 2).sum())
        loss = recon + LAMBDA_WH * wh + reg
        loss.backward()
        opt.step()
    with torch.no_grad():
        Xhat, z_std, lin, nl = model(Xt)
        final_mse = ((Xhat - Xt) ** 2).mean().item()
        cov = (z_std.T @ z_std / T_).numpy()
        wh_resid = float(np.linalg.norm(cov - np.eye(2)))
        var_lin = float(lin.var().item())
        var_nl = float(nl.var().item())
        nl_share = var_nl / (var_lin + var_nl + 1e-12)
    return model, z_std.detach().numpy(), final_mse, wh_resid, nl_share, cov


def run():
    results = {"alpha1": ALPHA1, "alpha2": ALPHA2, "sigma_e": SIGMA_E, "N": N, "T": T,
               "n_seeds": N_SEEDS, "hidden": HIDDEN, "epochs": EPOCHS, "lr": LR,
               "lambda_wh": LAMBDA_WH, "weight_decay_nonlin": WEIGHT_DECAY_NONLIN,
               "delta_grid": DELTA_GRID, "by_delta": {}}

    for delta in DELTA_GRID:
        runs = []
        for seed in range(N_SEEDS):
            dgp = simulate_dgp(N, T, ALPHA1, ALPHA2, SIGMA_E, seed=9000 + 17 * seed)
            X = dgp["X"]
            strong_only = np.setdiff1d(dgp["supp1"], dgp["supp2"])
            model, z_std, final_mse, wh_resid, nl_share, cov = train_one(X, seed=seed, delta=delta)
            perm_a, signs_a, corr_a = align_and_orient(z_std, dgp["F0"])
            b = model.b.detach().numpy()
            b_o = b[:, perm_a] * signs_a[None, :]
            ae_contam = contamination_stat(b_o[:, 1], set(dgp["supp2"].tolist()),
                                            strong_only, dgp["Lambda0"][:, 0])
            print(f"delta={delta:.1f} seed={seed}  mse={final_mse:.4f}  wh_resid={wh_resid:.4f}  "
                  f"nl_share={nl_share:.4f}  contam={ae_contam['median']:.4f}  "
                  f"align_corr_diag~{np.abs(corr_a).max(axis=1)}")
            runs.append(dict(mse=final_mse, wh_resid=wh_resid, nl_share=nl_share,
                              contam=ae_contam, align_corr=corr_a.tolist()))
        results["by_delta"][str(delta)] = runs

    with open("results/p22_exp3_whitening_sweep.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nWrote results/p22_exp3_whitening_sweep.json")


if __name__ == "__main__":
    run()
