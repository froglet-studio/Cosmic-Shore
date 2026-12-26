"""Seven animals in one 3D NCA: the hybrid rule (hybrid3d.py) grown from three animals to seven, with a
heavy penalty on dust.

What changes from hybrid3d.py (the incumbent, h1 step 4000):
- FORMS: lizard, whale, jelly + humpback, dragonfly, sea nettle, porcupinefish (hybrid7_targets.py).
- GENOME is dense: the same three channels 13-15, each animal a corner of the unit cube (lizard 100, whale 010,
  jelly 001 as before; humpback 110, dragonfly 101, nettle 011, puffer 111). So a mix of two incumbent animals
  now lies on the way to a third, and the 16-channel cell (and the lab's WASM kernel) is unchanged.
- Each step trains a random subset of `forms_per_step` animals (7 x 2 samples per step would double the cost).
- DUST: two penalties on top of the shape loss.
    * outside: alpha^2 on cells farther than `dust_dilate` voxels from anywhere the animal ever is (union of its
      frames), weighted `dust_w` per cell (the shape loss is a 4-channel mean, so dust_w 10 makes a stray cell
      cost ~40x a misplaced one).
    * speck: alpha^2 on every cell of a connected component (alpha > 0.03, 26-connected) smaller than
      `speck_cells`, at every checked snapshot; target-free, so it also applies to hybrids (below).
- HYBRID HYGIENE (`hyg_per_step`, default 0 = off): extra samples from a pool of hybrids (`hyg_pool`; each starts as
  a blended seed or a graft of two grown animals and ages across steps, 1 in 4 draws replaced), trained with the
  speck penalty only (and, if `hyg_size_w`, a penalty on growing past 1.6x the bigger parent). Their SHAPE is
  never trained: whatever the rule makes of a mix is still its own answer; only dust and runaway growth cost.

    python3 Tools/NCA/hybrid7.py train --out /mnt/project-files/hybrid3d/h7/m1 \
        --init /mnt/project-files/hybrid3d/h1/model_04000.pt --threads 3 --pool-cache /home/claude/pool_m1.pt
    python3 Tools/NCA/hybrid7.py train --out ... --resume
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import sys
import time
from dataclasses import dataclass, asdict, field

import numpy as np
import torch
import torch.nn.functional as F
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nca3d import CA3D, frame_mse, rollout_checkpointed, sphere_damage, render  # noqa: E402
from PIL import Image  # noqa: E402

GENOME = (13, 14, 15)
GRID = (22, 44, 44)
SEED_AT = (11, 22, 22)
TARGETS = os.path.join(HERE, "results", "hybrid7", "targets.npz")   # built by hybrid7_targets.py


def load_targets(path=TARGETS):
    z = np.load(path)
    return z["frames"].astype(np.float32), z["codes"].astype(np.float32), [str(n) for n in z["names"]]


def make_seed(code, C=16, grid=GRID, at=SEED_AT):
    code = torch.as_tensor(np.asarray(code), dtype=torch.float32)
    x = torch.zeros((len(code),) + tuple(grid) + (C,))
    x[:, at[0], at[1], at[2], 3:] = 1.0
    x[:, at[0], at[1], at[2], list(GENOME)] = code
    return x


def speck_mask(x, thr=0.03, cells=16):
    """[B,D,H,W,C] -> float mask [B,D,H,W] of cells in components smaller than `cells` (no grad)."""
    a = x[..., 3].detach().cpu().numpy() > thr
    out = np.zeros(a.shape, np.float32)
    st = np.ones((3, 3, 3))
    for b in range(a.shape[0]):
        lab, n = ndimage.label(a[b], structure=st)
        if n <= 1:
            continue
        sz = np.bincount(lab.ravel())
        small = sz < cells
        small[0] = False
        out[b] = small[lab]
    return torch.from_numpy(out)


def dust_count(x, thr=0.03, cells=16):
    """Stray cells: alive (alpha > thr) cells in components smaller than `cells`, per sample."""
    return speck_mask(x, thr, cells).flatten(1).sum(1)


@dataclass
class Config7:
    init: str = ""
    targets: str = TARGETS
    genome_w: float = 1.0
    dust_w: float = 10.0
    dust_dilate: int = 2
    speck_w: float = 10.0
    speck_cells: int = 16
    hyg_per_step: int = 0
    hyg_size_w: float = 0.0
    hyg_floor_w: float = 0.0       # hybrids shrinking below hyg_floor x the bigger parent cost this (a blob is no chimera)
    hyg_floor: float = 0.4
    hidden: int = 128              # > checkpoint's hidden: widened function-preservingly (new units output zero)
    hyg_replace: float = 0.25      # share of hybrid pool samples replaced per draw (lower = hybrids age longer)
    forked_from: dict = field(default_factory=dict)   # {"run", "step"}: checkpoints up to step are the parent's copies
    hyg_pool: int = 48
    forms_per_step: int = 4
    per_form: int = 2
    damage_per_form: int = 1
    reseed_p: float = 0.34       # 1.0 = hybrid3d's policy (worst always reseeded: pool age ~2 draws, overgrowth past ~300 steps untrained)
    damage_p: float = 0.5
    form_norm: bool = True       # weigh each animal's shape loss by 1 / (error of an empty grid on it): faint animals
    norm_switch_step: int = 0    # (dragonfly, nettle) otherwise learn that dying costs almost nothing; m1/m2 switched mid-run
    policy_switch_step: int = 0  # before this step the old policy (always reseed + damage) is used; m1 switched at 1150, m2 at 900
    pool_per_form: int = 96
    period: int = 8
    window: int = 5
    min_seed_check: int = 64
    clock_steps: int = 300
    clock_min_iter: int = 96
    clock_max_iter: int = 128
    lr: float = 1e-3
    lr_drop_step: int = 3000
    steps: int = 4000
    min_iter: int = 64
    max_iter: int = 96
    fire_rate: float = 0.5
    blowup_factor: float = 20.0
    seed: int = 0
    threads: int = 3
    pool_cache: str = ""


def load_widened(ca, sd):
    """Load a checkpoint into ca; if ca has more hidden units, the extra ones get small random inputs and ZERO
    outputs, so the rule computes exactly what the checkpoint did (the hold). Returns True if it widened."""
    h0 = sd["w1"].shape[0]
    if h0 == ca.hidden:
        ca.load_state_dict(sd); return False
    assert h0 < ca.hidden
    with torch.no_grad():
        for k, v in ca.state_dict().items():
            if k == "w1":
                v[:h0] = sd[k]; v[h0:] = sd[k].std() * torch.randn_like(v[h0:])
            elif k == "b1":
                v[:h0] = sd[k]; v[h0:] = 0
            elif k == "w2":
                v[:, :h0] = sd[k]; v[:, h0:] = 0
            else:
                v.copy_(sd[k])
    print(f"[h7] widened hidden {h0} -> {ca.hidden}", flush=True)
    return True


def train(cfg: Config7, out_dir: str, resume: bool = False):
    os.makedirs(out_dir, exist_ok=True)
    start = 0
    if resume:
        keep = {"threads": cfg.threads, "pool_cache": cfg.pool_cache}
        cfg = Config7(**{**asdict(cfg), **json.load(open(os.path.join(out_dir, "config.json"))), **keep})
        start = json.load(open(os.path.join(out_dir, "state.json")))["step"]
    else:
        json.dump(asdict(cfg), open(os.path.join(out_dir, "config.json"), "w"), indent=2)
    torch.set_num_threads(cfg.threads)
    torch.manual_seed(cfg.seed + start)
    rng = np.random.default_rng(cfg.seed + start)
    frn, codes_np, names = load_targets(cfg.targets)
    fr = torch.from_numpy(frn)                                         # [F, K, D, H, W, 4]
    codes = torch.from_numpy(codes_np)
    NF, K = fr.shape[:2]
    union = (fr[..., 3] > 0.02).any(1).float()                          # [F, D, H, W]
    k = 2 * cfg.dust_dilate + 1
    near = F.max_pool3d(union[:, None], k, 1, cfg.dust_dilate)[:, 0]
    outside = 1.0 - near                                                # where the animal never is
    e0 = (fr ** 2).flatten(2).mean(-1).min(1).values                     # [F] empty-grid error per animal
    fw = e0.mean() / e0                                                  # dragonfly x12, nettle x6, jelly x0.45
    ca = CA3D(16, cfg.hidden, cfg.fire_rate)
    src = os.path.join(out_dir, "model.pt") if resume else cfg.init
    widened = bool(src) and load_widened(ca, torch.load(src))
    opt = torch.optim.Adam(ca.parameters(), lr=cfg.lr, eps=1e-7)
    sched = torch.optim.lr_scheduler.MultiStepLR(opt, [cfg.lr_drop_step], 0.1)
    seeds = make_seed(codes_np)
    P = cfg.pool_per_form
    pool = seeds.repeat_interleave(P, 0).half()
    J, Pd = cfg.window, cfg.period
    shift = torch.arange(J)
    log, rollbacks, good = [], 0, None
    hpool = hpa = hpb = None
    cells_t = (fr[:, 0, ..., 3] > 0.1).flatten(1).sum(1).float().numpy()
    t0 = time.time()
    if resume:
        st = json.load(open(os.path.join(out_dir, "state.json")))
        rollbacks = st.get("rollbacks", 0)
        if os.path.isfile(os.path.join(out_dir, "opt.pt")) and not widened:
            opt.load_state_dict(torch.load(os.path.join(out_dir, "opt.pt")))
            for g in opt.param_groups:     # the saved lr already carries the drop; replaying the schedule would drop it twice
                g["lr"] = g["initial_lr"] = cfg.lr
        for _ in range(start):
            sched.step()
        log = list(np.load(os.path.join(out_dir, "loss.npy")))[:start + 1]
        if start >= cfg.clock_steps and cfg.pool_cache and os.path.isfile(cfg.pool_cache):
            pool = torch.load(cfg.pool_cache)
        elif start >= cfg.clock_steps:
            with torch.no_grad():
                for b in range(0, NF * P, 16):
                    n = min(16, NF * P - b)
                    x = seeds[(torch.arange(b, b + n) // P)]
                    for _ in range(int(rng.integers(150, 300))):
                        x = ca(x)
                    pool[b:b + n] = x.half()
        print(f"[h7] resumed at {start} (lr {opt.param_groups[0]['lr']:.1e}, {(time.time() - t0) / 60:.1f}m)", flush=True)
        t0 = time.time()

    for step in range(start + 1 if resume else 0, cfg.steps + 1):
        clock = step < cfg.clock_steps
        fsel = np.sort(rng.choice(NF, min(cfg.forms_per_step, NF), replace=False))
        form = torch.from_numpy(np.repeat(fsel, cfg.per_form))
        B = len(form)
        if clock:
            idx = None
            x0 = seeds[form].clone()
            n = int(rng.integers(cfg.clock_min_iter, cfg.clock_max_iter + 1))
        else:
            idx = np.concatenate([f * P + rng.choice(P, cfg.per_form, replace=False) for f in fsel])
            x0 = pool[idx].float()
            seeded = [False] * len(fsel)
            with torch.no_grad():
                for j, f in enumerate(fsel):
                    sl = slice(j * cfg.per_form, (j + 1) * cfg.per_form)
                    e = frame_mse(x0[sl], fr[f]).min(1).values
                    o = torch.argsort(e, descending=True).numpy() + j * cfg.per_form
                    x0[sl], idx[sl] = x0[o].clone(), idx[o]
                    old_policy = step < cfg.policy_switch_step
                    if old_policy or rng.random() < cfg.reseed_p:                     # worst -> seed (not always: samples must AGE
                        x0[j * cfg.per_form] = seeds[f]                 # or long-horizon growth is never trained)
                        seeded[j] = True
                    if cfg.damage_per_form and (old_policy or rng.random() < cfg.damage_p):
                        d = cfg.damage_per_form
                        x0[(j + 1) * cfg.per_form - d:(j + 1) * cfg.per_form] *= sphere_damage(d, *GRID, rng)
            n = int(rng.integers(cfg.min_iter, cfg.max_iter + 1))
        H = cfg.hyg_per_step if not clock else 0
        if H:                                                           # mixed-genome bodies: hygiene only
            def fresh(k):                                               # k new hybrids: a blended seed or a graft
                pa = rng.integers(0, NF, k); pb = (pa + rng.integers(1, NF, k)) % NF
                t = rng.uniform(0.25, 0.75, k).astype(np.float32)
                xh = make_seed((1 - t[:, None]) * codes_np[pa] + t[:, None] * codes_np[pb])
                g = rng.random(k) < 0.5
                if g.any():
                    with torch.no_grad():
                        xa = pool[torch.from_numpy(pa[g] * P + rng.integers(0, P, int(g.sum())))].float()
                        xb = pool[torch.from_numpy(pb[g] * P + rng.integers(0, P, int(g.sum())))].float()
                        xa[:, :, :, GRID[2] // 2:] = xb[:, :, :, GRID[2] // 2:]
                        xh[torch.from_numpy(g)] = xa
                return xh, pa, pb
            if hpool is None:                                           # a pool, so hybrids AGE across steps:
                hpool, hpa, hpb = fresh(cfg.hyg_pool)                   # runaway growth takes hundreds of steps
                hpool = hpool.half()
            hidx = rng.choice(cfg.hyg_pool, H, replace=False)
            xh = hpool[hidx].float()
            pa, pb = hpa[hidx].copy(), hpb[hidx].copy()
            new = rng.random(H) < cfg.hyg_replace
            if new.any():
                xn, na, nb = fresh(int(new.sum()))
                xh[torch.from_numpy(new)] = xn; pa[new] = na; pb[new] = nb
                hpa[hidx[new]] = na; hpb[hidx[new]] = nb
            x0 = torch.cat([x0, xh])
            big = torch.from_numpy(np.maximum(cells_t[pa], cells_t[pb]))
            cap = big * 1.6
            floor = big * cfg.hyg_floor

        checks = [n - (J - 1 - j) * Pd for j in range(J)]
        x, snaps = rollout_checkpointed(ca, x0, n, set(checks))
        born = torch.tensor([(c // Pd) % K for c in checks])
        sv = torch.tensor([float(c >= cfg.min_seed_check) for c in checks])
        kk = (torch.arange(K)[:, None] + shift[None]) % K
        losses = []
        for j, f in enumerate(fsel):
            sl = slice(j * cfg.per_form, (j + 1) * cfg.per_form)
            err = torch.stack([frame_mse(s[sl], fr[f]) for s in snaps], 1)
            seed_cost = (err[:, shift, born] * sv).sum(-1) / sv.sum().clamp(min=1)
            if clock:
                lf = seed_cost
            else:
                cost = err[:, shift[None, :].expand(K, J), kk].mean(-1)
                free = cost[torch.arange(cost.shape[0]), cost.detach().argmin(1)]
                lf = torch.cat([seed_cost[:1], free[1:]]) if seeded[j] else free
            losses.append(lf)
        if cfg.form_norm and step >= cfg.norm_switch_step:
            shape_loss = torch.cat([l * fw[f] for f, l in zip(fsel, losses)]).mean()
        else:
            shape_loss = torch.cat(losses).mean()
        gl = torch.zeros(()); dl = torch.zeros(()); sp = torch.zeros(()); hz = torch.zeros(())
        out_b = outside[form]
        for s in snaps:
            sm = s[:B]
            if cfg.genome_w:
                m = (sm[..., 3:4] > 0.1).float()
                tgt = codes[form].view(B, 1, 1, 1, 3)
                gl = gl + (((sm[..., list(GENOME)] - tgt) ** 2) * m).sum() / m.sum().clamp(min=1) / 3
            a = sm[..., 3].clamp(min=0)
            dl = dl + ((a ** 2) * out_b).flatten(1).mean(1).mean()
        if cfg.speck_w:                                                  # specks: last two snapshots, all samples
            for s in snaps[-2:]:
                msk = speck_mask(s, cells=cfg.speck_cells)
                sp = sp + ((s[..., 3].clamp(min=0) ** 2) * msk).flatten(1).mean(1).mean()
            sp = sp / 2
        if H and (cfg.hyg_size_w or cfg.hyg_floor_w):
            alive = torch.sigmoid((x[B:, ..., 3] - 0.1) * 40).flatten(1).sum(1)
            hz = cfg.hyg_size_w * (F.relu(alive - cap) / cap).mean() + cfg.hyg_floor_w * (F.relu(floor - alive) / floor).mean()
        nS = len(snaps)
        loss = shape_loss + cfg.genome_w * gl / nS * 0.01 + cfg.dust_w * dl / nS + cfg.speck_w * sp + hz * 0.01

        L = float(loss.detach())
        recent = [v for v in log[-50:] if math.isfinite(v)]
        med = float(np.median(recent)) if len(recent) >= 10 else float("inf")
        extinct = not bool((x.detach()[:B, ..., 3] > 0.1).any())
        if not math.isfinite(L) or L > cfg.blowup_factor * med or extinct:
            rollbacks += 1
            if good is not None:
                ca.load_state_dict(good[0]); opt.load_state_dict(good[1])
            print(f"[h7] step {step}: loss {L:.4g} (median {med:.4g}) extinct={extinct} -> rollback {rollbacks}", flush=True)
            log.append(med if math.isfinite(med) else (log[-1] if log else 1.0))
            sched.step()
            continue
        opt.zero_grad(set_to_none=True)
        loss.backward()
        for prm in ca.parameters():
            if prm.grad is not None:
                prm.grad /= prm.grad.norm() + 1e-8
        opt.step()
        sched.step()
        xd = x.detach()[:B]
        with torch.no_grad():
            bad = ~torch.isfinite(xd).flatten(1).all(1) | (xd.abs().flatten(1).amax(1) > 50) | \
                  ~(xd[..., 3] > 0.1).flatten(1).any(1)
            if bool(bad.any()):
                xd = xd.clone(); xd[bad] = seeds[form[bad]]
        if clock:
            for j, f in enumerate(fsel):                                 # fill the pool as clock samples arrive
                pick = rng.integers(0, P, P // 8) + f * P
                pool[pick] = xd[j * cfg.per_form + rng.integers(0, cfg.per_form, len(pick))].half()
        else:
            pool[idx] = xd.half()
            if H:
                xh_ = x.detach()[B:]
                dead = ~torch.isfinite(xh_).flatten(1).all(1) | (xh_.abs().flatten(1).amax(1) > 50) | ~(xh_[..., 3] > 0.1).flatten(1).any(1)
                xh_ = xh_.clone(); xh_[dead] = 0
                hpool[torch.from_numpy(hidx)] = xh_.half()
                if bool(dead.any()):                                    # a dead hybrid is replaced next time it is drawn
                    dd = hidx[dead.numpy()]
                    xn, na, nb = fresh(len(dd)); hpool[torch.from_numpy(dd)] = xn.half(); hpa[dd] = na; hpb[dd] = nb
            if cfg.pool_cache and step % 100 == 0:
                torch.save(pool, cfg.pool_cache + ".tmp"); os.replace(cfg.pool_cache + ".tmp", cfg.pool_cache)
        log.append(L)
        if step % 25 == 0:
            good = ({k_: v.clone() for k_, v in ca.state_dict().items()}, copy.deepcopy(opt.state_dict()), step)
            spi = (time.time() - t0) / (step - start + 1)
            per = {names[f]: round(float(l.mean()), 5) for f, l in zip(fsel, losses)}
            dust_n = float(dust_count(xd).mean())
            json.dump({"step": step, "steps": cfg.steps, "phase": "clock" if clock else "pool", "loss": L, "shape": per,
                       "genome": float(gl) / nS, "outside": float(dl) / nS, "speck": float(sp), "dust_cells": dust_n,
                       "hyg_size": float(hz), "s_per_it": round(spi, 2), "eta_h": round((cfg.steps - step) * spi / 3600, 2),
                       "rollbacks": rollbacks, "pid": os.getpid(), "updated": time.strftime("%Y-%m-%d %H:%M:%S")},
                      open(os.path.join(out_dir, "status.json"), "w"), indent=1)
            print(f"[h7] {'clock' if clock else 'pool '} {step:5d} loss {L:.5f} " +
                  " ".join(f"{k_[:3]}={v:.4f}" for k_, v in per.items()) +
                  f" g={float(gl) / nS:.3f} out={float(dl) / nS:.5f} sp={float(sp):.5f} dust={dust_n:.1f} hz={float(hz):.2f} {spi:.2f}s/it", flush=True)
            torch.save({k_: v for k_, v in ca.state_dict().items()}, os.path.join(out_dir, "model.tmp")); os.replace(os.path.join(out_dir, "model.tmp"), os.path.join(out_dir, "model.pt"))
            torch.save(opt.state_dict(), os.path.join(out_dir, "opt.tmp")); os.replace(os.path.join(out_dir, "opt.tmp"), os.path.join(out_dir, "opt.pt"))
            np.save(os.path.join(out_dir, "loss.npy"), np.array(log))
            json.dump({"step": step, "rollbacks": rollbacks}, open(os.path.join(out_dir, "state.json"), "w"))
        if step % 250 == 0 or step == cfg.steps:
            ims = [render(xd[i], px=80) for i in range(0, B, cfg.per_form)]
            Image.fromarray((np.concatenate(ims, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, f"batch_{step:05d}.png"))
            if step % 500 == 0:
                torch.save(ca.state_dict(), os.path.join(out_dir, f"model_{step:05d}.pt"))
    return ca


def bench(threads, iters=6, **kw):
    import tempfile
    cfg = Config7(threads=threads, steps=iters, clock_steps=0, **kw)
    t = time.time()
    train(cfg, tempfile.mkdtemp())
    print(f"bench threads={threads} {kw}: {(time.time() - t) / (iters + 1):.2f} s/it (incl. setup)")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bench"); b.add_argument("--threads", type=int, default=3); b.add_argument("--hyg", type=int, default=0)
    t = sub.add_parser("train")
    t.add_argument("--out", required=True); t.add_argument("--resume", action="store_true")
    for f, v in asdict(Config7()).items():
        t.add_argument("--" + f.replace("_", "-"), type=type(v), default=v)
    a = ap.parse_args()
    if a.cmd == "bench":
        bench(a.threads, hyg_per_step=a.hyg)
    else:
        cfg = Config7(**{f: getattr(a, f) for f in asdict(Config7())})
        train(cfg, a.out, a.resume)


if __name__ == "__main__":
    main()
