"""The hybrid scorecard: what a multi-form rule does in states it was never trained on, as numbers.

One batched run per rule. Every pair of animals (a, b) is tried two ways:
  blend   one seed whose genome is the 50/50 mix of a's and b's codes
  splice  a grown a (left half, W < centre) joined to a grown b (right half)
and every animal alone (`pure`, plus `cut`: grown, then its right half removed, then left to regrow).
Each cell is labelled with the animal whose genome code is nearest its own genome; the fractions of
alive cells per animal are recorded every `every` steps.

Per hybrid run:
  mixed_time  share of recorded steps (after warm-up) in which two or more animals each hold > 15 % of the body
  mixed_end   the last record is mixed
  flips       times the leading animal changes (a chimera whose outcome is "anyone's guess" flips)
  third       largest share reached by an animal that is NEITHER parent (whale out of lizard+jelly)
  bodies      most separate bodies (components > 48 cells) at any record (twins, conjoined pairs split)
  runaway     final cells / the bigger parent's target cells (> 2.5 counts as runaway growth)
  dust        mean stray cells (alpha > 0.03 in components < 16 cells) over records
Per animal: fid = best frame error of the grown pure animal against its own target (last 3 records),
cut_fid the same after the cut has regrown, plus dust.

    python3 Tools/NCA/hybrid7_probe.py --model m.pt --out dir [--forms 7|3] [--steps 600] [--threads 2]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys

import numpy as np
import torch
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nca3d import CA3D, render  # noqa: E402
from hybrid7 import GENOME, GRID, SEED_AT, load_targets, dust_count  # noqa: E402

BIG = (24, 52, 60)
C0 = (12, 26, 30)
OFF = tuple(C0[i] - SEED_AT[i] for i in range(3))


def embed_targets(fr):
    out = np.zeros(fr.shape[:2] + BIG + (4,), np.float32)
    out[:, :, OFF[0]:OFF[0] + GRID[0], OFF[1]:OFF[1] + GRID[1], OFF[2]:OFF[2] + GRID[2]] = fr
    return torch.from_numpy(out)


def seeds(codes):
    x = torch.zeros((len(codes),) + BIG + (16,))
    x[:, C0[0], C0[1], C0[2], 3:] = 1.0
    x[:, C0[0], C0[1], C0[2], list(GENOME)] = torch.as_tensor(np.asarray(codes), dtype=torch.float32)
    return x


def classify(x, codes):
    """-> fractions [B, NF] of alive cells nearest each animal's code, alive counts [B]."""
    g = x[..., list(GENOME)]
    m = x[..., 3] > 0.1
    d = ((g[..., None, :] - codes.view(1, 1, 1, 1, -1, 3)) ** 2).sum(-1)
    lab = d.argmin(-1)
    n = m.flatten(1).sum(1)
    fr = torch.stack([((lab == f) & m).flatten(1).sum(1) for f in range(len(codes))], 1).float()
    return fr / n.clamp(min=1)[:, None], n


def bodies(x, cells=48):
    a = x[..., 3].numpy() > 0.1
    out = []
    for b in range(a.shape[0]):
        lab, n = ndimage.label(a[b], structure=np.ones((3, 3, 3)))
        out.append(int((np.bincount(lab.ravel())[1:] > cells).sum()) if n else 0)
    return np.array(out)


def empty_err(frn=None):
    """Error of an EMPTY grid against each animal's target (best frame), on the probe arena: the unit of rel fid."""
    if frn is None:
        frn = load_targets()[0]
    tg = embed_targets(frn)
    return (tg ** 2).flatten(2).mean(-1).min(1).values.numpy()


def best_err(x, frames):
    """[B,...] x [B,K,...] -> best frame mse per sample."""
    e = ((x[:, None, ..., :4] - frames) ** 2).flatten(2).mean(-1)
    return e.min(1).values


@torch.no_grad()
def probe(model, forms=7, steps=600, grow=300, every=20, threads=2, targets=None):
    torch.set_num_threads(threads)
    frn, codes_np, names = load_targets(targets) if targets else load_targets()
    frn, codes_np, names = frn[:forms], codes_np[:forms], names[:forms]
    codes = torch.from_numpy(codes_np)
    NF = len(names)
    tg = embed_targets(frn)
    cells = (torch.from_numpy(frn[:, 0, ..., 3]) > 0.1).flatten(1).sum(1).float()
    sd = torch.load(model, map_location="cpu")
    ca = CA3D(16, sd["w1"].shape[0], 0.5)
    ca.load_state_dict(sd)
    # grow each pure animal
    x = seeds(codes_np)
    for _ in range(grow):
        x = ca(x)
    grown = x.clone()
    pairs = list(itertools.combinations(range(NF), 2))
    runs, meta = [], []
    for f in range(NF):
        runs.append(grown[f:f + 1]); meta.append(("pure", f, f))
        c = grown[f:f + 1].clone(); c[:, :, :, C0[2]:] = 0
        runs.append(c); meta.append(("cut", f, f))
    for a, b in pairs:
        runs.append(seeds([(codes_np[a] + codes_np[b]) / 2])); meta.append(("blend", a, b))
        s = grown[a:a + 1].clone(); s[:, :, :, C0[2]:] = grown[b:b + 1, :, :, C0[2]:]
        runs.append(s); meta.append(("splice", a, b))
    X = torch.cat(runs)
    rec_f, rec_n, rec_b, rec_d = [], [], [], []
    for t in range(1, steps + 1):
        X = ca(X)
        if t % every == 0:
            fr_, n_ = classify(X, codes)
            rec_f.append(fr_.numpy()); rec_n.append(n_.numpy()); rec_b.append(bodies(X)); rec_d.append(dust_count(X).numpy())
            if t >= steps - 2 * every:
                pass
    Fr, N, Bo, Du = map(np.stack, (rec_f, rec_n, rec_b, rec_d))        # [T, R, ...]
    warm = max(1, 100 // every)
    out = {"model": model, "forms": names, "steps": steps, "runs": []}
    # fidelity: last state vs targets (best frame)
    idx_p = [i for i, m in enumerate(meta) if m[0] in ("pure", "cut")]
    errs = best_err(X[idx_p], tg[[meta[i][1] for i in idx_p]]).numpy()
    for i, m in enumerate(meta):
        kind, a, b = m
        f = Fr[:, i]
        r = {"kind": kind, "a": names[a], "b": names[b], "cells": int(N[-1, i]), "dust": float(Du[:, i].mean()),
             "bodies": int(Bo[warm:, i].max()), "trace": f[:, :].round(3).tolist()[::3]}
        if kind in ("pure", "cut"):
            r["fid"] = float(errs[idx_p.index(i)])
        else:
            mixed = (f[warm:] > 0.15).sum(1) >= 2
            lead = f[warm:].argmax(1)
            others = [k for k in range(NF) if k not in (a, b)]
            r.update(mixed_time=float(mixed.mean()), mixed_end=bool(mixed[-1]), flips=int((np.diff(lead) != 0).sum()),
                     third=float(f[warm:, others].max()) if others else 0.0,
                     third_who=names[others[int(f[warm:, others].max(0).argmax())]] if others else "",
                     runaway=float(N[-1, i] / max(cells[a], cells[b])), winner=names[int(f[-1].argmax())],
                     share=f[-1].round(3).tolist())
        out["runs"].append(r)
    hy = [r for r in out["runs"] if r["kind"] in ("blend", "splice")]
    pu = [r for r in out["runs"] if r["kind"] == "pure"]
    cu = [r for r in out["runs"] if r["kind"] == "cut"]
    e0 = empty_err(frn)
    for r in pu + cu:
        r["rel"] = r["fid"] / float(e0[names.index(r["a"])])     # 1.0 = no better than an empty grid (dead)
    out["score"] = {
        "fid": float(np.mean([r["fid"] for r in pu])), "cut_fid": float(np.mean([r["fid"] for r in cu])),
        "rel": float(np.mean([r["rel"] for r in pu])), "cut_rel": float(np.mean([r["rel"] for r in cu])),
        "rel_each": {r["a"]: round(r["rel"], 3) for r in pu},
        "fid_each": {r["a"]: round(r["fid"], 5) for r in pu},
        "dust_pure": float(np.mean([r["dust"] for r in pu + cu])), "dust_hybrid": float(np.mean([r["dust"] for r in hy])),
        "mixed_time": float(np.mean([r["mixed_time"] for r in hy])), "mixed_end": float(np.mean([r["mixed_end"] for r in hy])),
        "flips": float(np.mean([r["flips"] for r in hy])), "third": float(np.mean([r["third"] > 0.15 for r in hy])),
        "multi_body": float(np.mean([r["bodies"] >= 2 for r in hy])),
        "cut_multi": float(np.mean([r["bodies"] >= 2 for r in cu])),
        "runaway": float(np.mean([r["runaway"] > 2.5 for r in hy])),
        "dead": float(np.mean([r["cells"] < 30 for r in out["runs"]])),
    }
    return out, X, meta, names


def sheet(X, meta, names, path, cols=8):
    ims = []
    for i, m in enumerate(meta):
        im = render(X[i], px=96)
        ims.append(im)
    while len(ims) % cols:
        ims.append(np.ones_like(ims[0]))
    rows = [np.concatenate(ims[r:r + cols], 1) for r in range(0, len(ims), cols)]
    Image.fromarray((np.concatenate(rows, 0) * 255).astype(np.uint8)).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--forms", type=int, default=7); ap.add_argument("--steps", type=int, default=600)
    ap.add_argument("--threads", type=int, default=2); ap.add_argument("--no-sheet", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    out, X, meta, names = probe(a.model, a.forms, a.steps, threads=a.threads)
    json.dump(out, open(os.path.join(a.out, "score.json"), "w"))
    if not a.no_sheet:
        sheet(X, meta, names, os.path.join(a.out, "sheet.png"))
        json.dump([list(map(str, (m[0], names[m[1]], names[m[2]]))) for m in meta], open(os.path.join(a.out, "sheet_index.json"), "w"))
    print(json.dumps(out["score"]))


if __name__ == "__main__":
    main()
