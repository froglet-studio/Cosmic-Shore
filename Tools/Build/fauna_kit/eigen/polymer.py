#!/usr/bin/env python3
"""SPINDLES AS POLYMERS of cytoplasm shards: the rules the page's cell runs, and their calibration.

    python3 polymer.py calibrate      # a single strand against Dogterom-Leibler; diffusive capture against the exact
                                      # hitting probability of a sphere (the two oracles)
    python3 polymer.py cell [seed]    # a whole body growing out of a cell's shard field, living, dying back into it

Garrett, 2026-12-11: "i would love for the spindle substance to multiply from and morph from shards, and have these
spindles decay into shards to replace the current shard spawning on death ... cellular biology that emerges is welcome
to join in. these structures are looking like organelles that belong."

The cell biology this borrows is the MICROTUBULE: a polymer of tubulin subunits that grows at its plus end while
subunits are free, switches at random to rapid shrinking (a CATASTROPHE) and back (a RESCUE): dynamic instability
(Mitchison and Kirschner 1984). Microtubules radiate from a centrosome, and they make the mitotic SPINDLE.
Here: a shard is a subunit; a strand of the mesh genome is a polymer of NSEG shards; the heart crystal is the
centrosome that nucleates the trunk; a limb can only nucleate once its parent has grown past its join; the genome is
the template a strand polymerizes along (it says WHERE the next shard docks, never whether one is there).

    growth  : a growing strand takes one free shard per step with probability k_on * (free shards / field)
    shrink  : a shrinking strand gives one shard back to the field per step with probability k_off
    switch  : growing -> shrinking with f_cat a step, shrinking -> growing with f_res
    life    : f_cat low, f_res high (strands hold near full length); death: f_cat 1, f_res 0 (all shards return)

THE ORACLE (calibration before anything new is trusted): with a constant supply, an unbounded polymer under these
rules is the Dogterom-Leibler two-state model; in its bounded regime (v_g f_res < v_s f_cat) the length is
exponentially distributed with mean  v_g v_s / (v_s f_cat - v_g f_res). `calibrate` checks the simulator against it.
Substance is conserved exactly: free shards + shards in strands is the same number at every step.
"""
import math
import sys

import numpy as np


def single(vg, vs, fcat, fres, steps=400000, seed=0):
    """One unbounded strand at constant supply, discrete time: per step it grows one shard with prob vg (growing) or
    loses one with prob vs (shrinking); switches with fcat / fres. Returns the time-averaged length."""
    rng = np.random.default_rng(seed)
    n, grow, tot = 0, True, 0.0
    r = rng.random((steps, 2))
    for t in range(steps):
        if grow:
            if r[t, 0] < vg:
                n += 1
            if r[t, 1] < fcat:
                grow = False
        else:
            if n > 0 and r[t, 0] < vs:
                n -= 1
            if n == 0 or r[t, 1] < fres:
                grow = True                                             # a strand at zero is re-nucleated
        tot += n
    return tot / steps


def dogterom_leibler(vg, vs, fcat, fres):
    return vg * vs / (vs * fcat - vg * fres)


def calibrate():
    rows, worst = [], 0.0
    for vg, vs, fcat, fres in [(0.3, 0.8, 0.02, 0.01), (0.5, 0.9, 0.01, 0.002), (0.2, 0.6, 0.005, 0.004), (0.4, 0.7, 0.03, 0.03)]:
        sim = np.mean([single(vg, vs, fcat, fres, seed=s) for s in range(3)])
        th = dogterom_leibler(vg, vs, fcat, fres)
        err = abs(sim - th) / th
        worst = max(worst, err)
        rows.append((vg, vs, fcat, fres, round(th, 2), round(sim, 2), f"{100 * err:.1f}%"))
    for r in rows:
        print("v_g %.2f v_s %.2f f_cat %.3f f_res %.3f  model %6.2f  simulated %6.2f  off %s" % r)
    print("worst", f"{100 * worst:.1f}%", "PASS" if worst < 0.08 else "FAIL", "(bar: within 8%; the discrete-step model differs slightly from the continuous one)")
    return worst


def capture(a=1.0, r0=2.0, R=8.0, step=0.5, n=20000, seed=0):
    """SEARCH AND CAPTURE: a free shard diffuses (Gaussian steps of rms `step`) until a strand tip (an absorbing sphere
    of radius a) catches it or it wanders past R. Between two positions the path may have touched the sphere unseen;
    the Brownian-bridge chance exp(-2 d1 d2 / sigma^2) (d = distances outside the sphere, sigma the per-axis step)
    counts that, which is what lets the page take steps as large as half the capture radius. Returns (simulated
    capture probability, exact): a walker from r0 hits the sphere before R with (1/r0 - 1/R) / (1/a - 1/R)."""
    rng = np.random.default_rng(seed)
    p = np.zeros((n, 3))
    p[:, 0] = r0
    alive, hit, s = np.ones(n, bool), 0, step / math.sqrt(3)
    r_prev = np.linalg.norm(p, axis=1)
    while alive.any():
        p[alive] += rng.normal(0, s, (alive.sum(), 3))
        r = np.linalg.norm(p, axis=1)
        d1, d2 = np.maximum(r_prev - a, 0), np.maximum(r - a, 0)
        h = alive & ((r < a) | (rng.random(n) < np.exp(-2 * d1 * d2 / s ** 2)))
        hit += h.sum()
        alive &= ~h
        alive &= ~(r > R)
        r_prev = r
    return hit / n, (1 / r0 - 1 / R) / (1 / a - 1 / R)


def calibrate_capture():
    worst = 0.0
    for r0, R, step in [(2.0, 8.0, 0.5), (1.5, 6.0, 0.5), (4.0, 10.0, 0.5), (2.0, 8.0, 0.25)]:
        sim, th = capture(r0=r0, R=R, step=step)
        err = abs(sim - th) / th
        worst = max(worst, err)
        print(f"start {r0:.1f} radii out, edge {R:.0f}, step {step:.2f} radius  exact {th:.4f}  simulated {sim:.4f}  off {100 * err:.1f}%")
    print("worst", f"{100 * worst:.1f}%", "PASS" if worst < 0.03 else "FAIL", "(bar: within 3%, 20,000 walkers each)")
    return worst


def cell(seed=0, ns=32, nseg=9, parent=None, field=600, steps=3000, die_at=2000, k_on=0.6, k_off=0.8, fcat=0.004, fres=0.08, join=None):
    """A whole body polymerizing out of a field. parent[s] (-1 for the trunk), join[s] the fraction along the parent
    a strand needs before it can nucleate. Returns the history of (free shards, shards per strand)."""
    rng = np.random.default_rng(seed)
    parent = parent if parent is not None else [-1] + [0] * (ns - 1)
    join = join if join is not None else [0.0] + list(rng.random(ns - 1))
    n = np.zeros(ns, int)
    grow = np.ones(ns, bool)
    free = field
    hist = []
    for t in range(steps):
        dead = t >= die_at
        fc, fr = (1.0, 0.0) if dead else (fcat, fres)
        for s in rng.permutation(ns):
            p = parent[s]
            can = p < 0 or n[p] >= max(1, math.ceil(join[s] * nseg))     # a limb nucleates on what is there
            if grow[s]:
                if can and n[s] < nseg and free > 0 and rng.random() < k_on * free / field:
                    n[s] += 1
                    free -= 1
                if rng.random() < fc:
                    grow[s] = False
            else:
                if n[s] > 0 and rng.random() < k_off:
                    n[s] -= 1
                    free += 1
                if rng.random() < fr:
                    grow[s] = True
            if p >= 0 and n[p] < math.ceil(join[s] * nseg) and n[s] > 0:  # its parent shrank below the join: it falls back
                grow[s] = False
        assert free + n.sum() == field, "substance is not conserved"
        hist.append((free, n.copy()))
    return hist


if __name__ == "__main__":
    if sys.argv[1] == "calibrate":
        calibrate()
        calibrate_capture()
    elif sys.argv[1] == "cell":
        h = cell(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
        for t in (0, 50, 200, 500, 1000, 1999, 2050, 2200, 2999):
            free, n = h[t]
            print(f"step {t:5d} free shards {free:4d}  in strands {n.sum():4d}  strands at full length {(n == 9).sum():2d}/32  trunk {n[0]}")
