"""
[REFEREE-2 2026-09-25 docstring correction; comment-only, no executable line changed.]
"Theorem A" below is Theorem 1 of the note (renamed). "The central empirical test" is the
first-draft framing and is superseded: the read-out `b_i` measured here is the RAW decoder
column, which is gauge-dependent (Theorem 1); after the gauge fix of Experiment 4 the same AEs'
contamination equals PCA's (note, sections 7.2 and 7.4). This script is a raw-read-out
experiment; its contamination numbers are not evidence that autoencoders lose the sparse
structure.
Experiment 2 (the central empirical test): fit a small *unconstrained* nonlinear
autoencoder (bottleneck = 2 = true r, disjoint-per-stock nonlinear decoder head, no
orthogonality/whitening constraint on the bottleneck -- i.e. exactly the architecture
class Theorem A's gauge argument applies to) to the SAME sparse-weak-factor DGP as
Experiment 1, from several random initializations, and compare its "weak-factor loading"
contamination against PCA's, on the SAME simulated data (paired comparison).

Architecture (a lightweight instance of Shen-Xiu's disjoint-output-decoder AE class):
  encoder: Linear(N -> H) -> Tanh -> Linear(H -> 2)                      [rho]
  bottleneck standardization: z_std_k = (z_k - mean_t z_k) / std_t(z_k)  [per-coordinate
      only -- NOT a full whitening; cross-coordinate correlation is left completely
      free, which is exactly the gauge direction Theorem A's shear construction uses]
  decoder, per stock i: phi_i(z_std) = a_i + b_i . z_std + c_i * tanh(d_i . z_std)  [ϕ]

Read-out: after training, b_i (aligned to the true factor ordering/sign via correlation
with F0, exactly as in Experiment 1 -- an evaluation-only step, never used in training)
is the AE's direct analogue of PCA's lambda_tilde_i, in the same units (both multiply a
unit-variance-per-coordinate bottleneck/factor). Contamination is measured exactly as in
Experiment 1: median |b_i2| on stocks that are on the strong support but off the weak
support (true weak loading is exactly zero there).
"""
import json
import time
import numpy as np
import torch
import torch.nn as nn

from p22_common import simulate_dgp, pca_estimate, contamination_stat, align_and_orient

torch.set_num_threads(2)

ALPHA1, ALPHA2 = 0.9, 0.6
SIGMA_E = 0.4
T = 1500
N_GRID = [200, 500, 1500]
N_SEEDS = 5
HIDDEN = 32
EPOCHS = 1500
LR = 5e-3
WEIGHT_DECAY_NONLIN = 1e-4  # small, standard L2 penalty on the nonlinear-head params only


class DisjointDecoderAE(nn.Module):
    def __init__(self, N, hidden):
        super().__init__()
        self.enc1 = nn.Linear(N, hidden)
        self.enc2 = nn.Linear(hidden, 2)
        self.a = nn.Parameter(torch.zeros(N))
        self.b = nn.Parameter(torch.randn(N, 2) * 0.1)
        self.c = nn.Parameter(torch.randn(N) * 0.1)
        self.d = nn.Parameter(torch.randn(N, 2) * 0.5)

    def encode(self, Xt):  # Xt: (T,N) -> z: (T,2)
        h = torch.tanh(self.enc1(Xt))
        z = self.enc2(h)
        return z

    def standardize(self, z):
        mu = z.mean(dim=0, keepdim=True)
        sd = z.std(dim=0, keepdim=True) + 1e-6
        return (z - mu) / sd, mu, sd

    def decode(self, z_std):  # z_std: (T,2) -> Xhat: (T,N)
        lin = z_std @ self.b.T  # (T,N)
        nl_arg = z_std @ self.d.T  # (T,N)
        nl = self.c[None, :] * torch.tanh(nl_arg)
        return self.a[None, :] + lin + nl

    def forward(self, Xt):
        z = self.encode(Xt)
        z_std, mu, sd = self.standardize(z)
        Xhat = self.decode(z_std)
        return Xhat, z_std


def train_one(X, seed, epochs=EPOCHS, hidden=HIDDEN, lr=LR):
    N, T_ = X.shape
    torch.manual_seed(seed)
    Xt = torch.tensor(X.T, dtype=torch.float32)  # (T,N)
    model = DisjointDecoderAE(N, hidden)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    for ep in range(epochs):
        opt.zero_grad()
        Xhat, z_std = model(Xt)
        recon = ((Xhat - Xt) ** 2).mean()
        reg = WEIGHT_DECAY_NONLIN * ((model.c ** 2).sum() + (model.d ** 2).sum())
        loss = recon + reg
        loss.backward()
        opt.step()
    with torch.no_grad():
        Xhat, z_std = model(Xt)
        final_mse = ((Xhat - Xt) ** 2).mean().item()
    return model, z_std.detach().numpy(), final_mse


def run():
    results = {"alpha1": ALPHA1, "alpha2": ALPHA2, "sigma_e": SIGMA_E, "T": T,
               "n_seeds": N_SEEDS, "hidden": HIDDEN, "epochs": EPOCHS, "lr": LR,
               "weight_decay_nonlin": WEIGHT_DECAY_NONLIN, "by_N": {}}

    for N in N_GRID:
        entry = {"pca": [], "ae": []}
        for seed in range(N_SEEDS):
            t0 = time.time()
            dgp = simulate_dgp(N, T, ALPHA1, ALPHA2, SIGMA_E, seed=5000 * N + seed)
            X = dgp["X"]
            strong_only = np.setdiff1d(dgp["supp1"], dgp["supp2"])

            # PCA on this exact dataset
            Ftilde, Lambda_tilde, eigvals = pca_estimate(X, r=2)
            perm_p, signs_p, _ = align_and_orient(Ftilde, dgp["F0"])
            Lambda_tilde_o = Lambda_tilde[:, perm_p] * signs_p[None, :]
            pca_mse = float(np.mean((Lambda_tilde_o @ (Ftilde[:, perm_p] * signs_p[None, :]).T - X) ** 2))
            pca_contam = contamination_stat(Lambda_tilde_o[:, 1], set(dgp["supp2"].tolist()),
                                             strong_only, dgp["Lambda0"][:, 0])

            # AE on the SAME dataset
            model, z_std, final_mse = train_one(X, seed=seed)
            perm_a, signs_a, corr_a = align_and_orient(z_std, dgp["F0"])
            b = model.b.detach().numpy()
            b_o = b[:, perm_a] * signs_a[None, :]
            ae_contam = contamination_stat(b_o[:, 1], set(dgp["supp2"].tolist()),
                                            strong_only, dgp["Lambda0"][:, 0])

            dt = time.time() - t0
            print(f"N={N:5d} seed={seed}  PCA: mse={pca_mse:.4f} contam={pca_contam['median']:.4f}  |  "
                  f"AE: mse={final_mse:.4f} contam={ae_contam['median']:.4f}  "
                  f"corr(diag)={np.diag(corr_a[perm_a] if False else corr_a)}  ({dt:.1f}s)")

            entry["pca"].append(dict(mse=pca_mse, contam=pca_contam))
            entry["ae"].append(dict(mse=final_mse, contam=ae_contam,
                                     align_corr=corr_a.tolist(), perm=perm_a.tolist(),
                                     signs=signs_a.tolist()))
        results["by_N"][str(N)] = entry

    with open("results/p22_exp2_ae_gauge.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nWrote results/p22_exp2_ae_gauge.json")


if __name__ == "__main__":
    run()
