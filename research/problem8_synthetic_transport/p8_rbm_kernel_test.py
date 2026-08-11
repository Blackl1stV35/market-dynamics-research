"""Correctness + throughput test for the native exact-RBM enumerator.

Correctness: the fused CUDA kernel is checked against a dense torch reference
(which materialises the full 2^{n_h} x n_v tensor and is therefore only usable
at small n_h) on random parameters at several scales and temperatures.

Throughput: measures ms/gradient at the design's n_h ladder so §3.6's table can
be confirmed or corrected on the actual hardware -- and so the Q0 budget is a
measurement rather than an estimate.
"""
from __future__ import annotations

import json
import pathlib
import time

import torch

from p8_rbm import ExactEnumerator, exact_reference

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)


def check(n_v, n_h, scale, seed=0):
    g = torch.Generator(device="cpu").manual_seed(seed)
    a = (scale * torch.randn(n_v, generator=g)).cuda()
    b = (scale * torch.randn(n_h, generator=g)).cuda()
    W = (scale * torch.randn(n_v, n_h, generator=g)).cuda()
    en = ExactEnumerator(n_v, n_h)
    lz, vm, hm, vh = en.expectations(a, b, W)
    lz0, vm0, hm0, vh0 = exact_reference(a, b, W)
    return {
        "n_v": n_v, "n_h": n_h, "scale": scale,
        "logZ": lz, "logZ_ref": lz0, "d_logZ": abs(lz - lz0),
        "d_v": float((vm - vm0).abs().max()),
        "d_h": float((hm - hm0).abs().max()),
        "d_vh": float((vh - vh0).abs().max()),
    }


def bench(n_v, n_h, reps=5):
    g = torch.Generator(device="cpu").manual_seed(1)
    a = (0.1 * torch.randn(n_v, generator=g)).cuda()
    b = (0.1 * torch.randn(n_h, generator=g)).cuda()
    W = (0.1 * torch.randn(n_v, n_h, generator=g)).cuda()
    en = ExactEnumerator(n_v, n_h)
    en.expectations(a, b, W); torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(reps):
        en.expectations(a, b, W)
    torch.cuda.synchronize()
    ms = 1e3 * (time.perf_counter() - t0) / reps
    return {"n_h": n_h, "ms_per_gradient": ms,
            "h_for_5000_steps": 5000 * ms / 3.6e6}


if __name__ == "__main__":
    res = {"correctness": [], "throughput": []}
    for n_v, n_h, sc in [(16, 8, 0.5), (16, 8, 2.0), (64, 12, 0.1),
                         (64, 12, 0.5), (64, 15, 0.3), (37, 13, 0.8)]:
        r = check(n_v, n_h, sc)
        res["correctness"].append(r)
        print(f"n_v={n_v:3d} n_h={n_h:2d} s={sc:<4} "
              f"|dlogZ|={r['d_logZ']:.3e} |dv|={r['d_v']:.3e} "
              f"|dh|={r['d_h']:.3e} |dvh|={r['d_vh']:.3e}", flush=True)
    for n_h in (16, 20, 25, 28, 30):
        r = bench(64, n_h, reps=5 if n_h <= 25 else 2)
        res["throughput"].append(r)
        print(f"n_h={n_h:2d}: {r['ms_per_gradient']:9.3f} ms/grad -> "
              f"{r['h_for_5000_steps']:.2f} h per 5000-step run", flush=True)
    (OUT / "rbm_kernel_test.json").write_text(json.dumps(res, indent=2))
