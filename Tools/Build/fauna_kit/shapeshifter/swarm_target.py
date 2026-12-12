"""The shape a tadpole swarm takes before it becomes a giant: the giant's own silhouette, as a grid of cells with one
tadpole a cell. Built from the colony's stations and its members' wire, so a change to the colony changes its swarm.

  python3 swarm_target.py sheet /tmp/ss/swarm/targets.png      every target, to look at
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
for p in (KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import colony as CO      # noqa: E402
import forms as FO       # noqa: E402

H, W = 32, 48            # the grid: rows (up), columns (along the body)
PER_CRYSTAL = 20
GIANTS = {"whale": {"view": "top"}, "volvox": {"view": "top", "shell": True, "inner": ("daughter",)}}      # view: which two axes the swarm's sheet shows
_MESH = {}


def part_mesh(part):
    if part not in _MESH:
        form = next(f for f in FO.part_forms() if f["key"] == part)
        _MESH[part] = FO.mesh_of(form)[0]
    return _MESH[part]


def world_points(key, c):
    """Every member's wire vertices in the colony's frame, and which member each belongs to."""
    pts, who = [], []
    for i, st in enumerate(CO.stations(key, c)):
        m = np.array(CO.quat_matrix(st["q"]))
        v = part_mesh(st["part"]) * st["s"] @ m.T + np.array(st["p"])
        pts.append(v)
        who.append(np.full(len(v), i))
    return np.concatenate(pts), np.concatenate(who)


def _raster(P, who, ax, span, centre, fine, pick=None):
    a, b = P[:, ax[0]], P[:, ax[1]]
    col_f = ((a - centre[0]) / span + W / 2) * fine
    row_f = (-(b - centre[1]) / span + H / 2) * fine
    ok = (col_f >= 0) & (col_f < W * fine) & (row_f >= 0) & (row_f < H * fine)
    if pick is not None:
        ok &= pick
    img = np.zeros((H * fine, W * fine), bool)
    mem = np.full((H * fine, W * fine), -1)
    img[row_f[ok].astype(int), col_f[ok].astype(int)] = True
    mem[row_f[ok].astype(int), col_f[ok].astype(int)] = who[ok]
    return img, mem


def _solid(img, close):
    return ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(img, close), iterations=close)[close:-close, close:-close])


def _hull(img):
    """The convex hull of a drawing, filled: a ball of members seen from above is a disc, however few members."""
    from scipy.spatial import ConvexHull
    pts = np.argwhere(img)
    hull = ConvexHull(pts)
    rr, cc = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    out = np.ones(img.shape, bool)
    for a, b, c0 in np.c_[hull.equations[:, 0], hull.equations[:, 1], hull.equations[:, 2]]:
        out &= a * rr + b * cc + c0 <= 1e-9
    return out


def target(key, c=None, cells=None, view=None, fine=8, close=6):
    """(alpha H x W in 0..1, member H x W, info). `cells` is how many cells the body should cover: one a tadpole, so
    the colony's prism count. The members' wire is closed into a solid outline (a closing of `close` fine pixels, holes
    filled), and the whole body is drawn at the scale at which that outline covers `cells` cells: its proportions are
    the colony's own. A colony with a `shell` (the Volvox, a hollow ball) keeps only a band inside the hull of its
    wall, as thick as it takes, and its inner members whole, moved back until they touch the rear wall: a Volvox's
    daughters begin as cells of the rear wall and are let go into the hollow later, and a swarm grown from one cell
    has to be one piece. The body is then slid so the seed cell lies on it."""
    col = CO.load_colony(key).COLONY
    c = c or col["crystals"][1]
    cells = cells or c * PER_CRYSTAL
    opt = GIANTS.get(key, {})
    view = view or opt.get("view", "top")
    sts = CO.stations(key, c)
    P, who = world_points(key, c)
    ax = {"side": (2, 1), "top": (2, 0)}[view]            # columns: along the body (z, head to the right); rows: y or x
    a, b = P[:, ax[0]], P[:, ax[1]]
    full = max((a.max() - a.min()) / (W - 4), (b.max() - b.min()) / (H - 4))
    centre = ((a.max() + a.min()) / 2, (b.max() + b.min()) / 2)
    inner = np.array([st.get("role") in opt.get("inner", ()) for st in sts])[who] if opt.get("shell") else None

    def draw(span, band):
        if inner is None:
            img, mem = _raster(P, who, ax, span, centre, fine)
            s = _solid(img, close)
        else:
            wall, mem = _raster(P, who, ax, span, centre, fine, ~inner)
            core, mem2 = _raster(P, who, ax, span, centre, fine, inner)
            sw = _hull(wall)
            ring = sw & ~ndimage.binary_erosion(sw, iterations=band)
            sc = _solid(core, close)
            for k in range(0, W * fine, 2):                 # the daughter starts as a bud on the rear wall
                if (np.roll(sc, -k, 1) & ring).sum() >= fine * fine:
                    break
            s = ring | np.roll(sc, -k, 1)
            mem = np.where(np.roll(mem2, -k, 1) >= 0, np.roll(mem2, -k, 1), mem)
        alpha = s.reshape(H, fine, W, fine).mean((1, 3))
        return alpha, mem, int((alpha > 0.5).sum())

    best = None
    for band in ([0] if inner is None else range(3 * fine, 6 * fine, 2)):     # a wall under three cells thick is too thin a path for the automaton's signals
        lo, hi = full, full * 4
        for _ in range(18):                                  # a larger span draws the body smaller
            mid = (lo + hi) / 2
            alpha, mem, n = draw(mid, band)
            if best is None or abs(n - cells) < abs(best[2] - cells) or (abs(n - cells) == abs(best[2] - cells) and mid < best[3]):
                best = (alpha, mem, n, mid, band)
            lo, hi = (mid, hi) if n > cells else (lo, mid)
        if inner is None or best[2] == cells:
            break
    alpha, mem, n, span, band = best
    idx = ndimage.distance_transform_edt(mem < 0, return_distances=False, return_indices=True)
    near = mem[idx[0], idx[1]]                              # every fine pixel's nearest member
    member = np.zeros((H, W), int)
    for r in range(H):
        for q in range(W):
            blk = near[r * fine:(r + 1) * fine, q * fine:(q + 1) * fine].ravel()
            member[r, q] = np.bincount(blk[blk >= 0]).argmax()
    rr, cc = np.nonzero(alpha > 0.9)                        # slide the body so the seed cell is well inside it
    k = np.argmin((rr - H // 2) ** 2 + (cc - W // 2) ** 2)
    dr, dc = H // 2 - rr[k], W // 2 - cc[k]
    alpha, member = np.roll(alpha, (dr, dc), (0, 1)), np.roll(member, (dr, dc), (0, 1))
    return alpha.astype(np.float32), member, {"key": key, "crystals": c, "cells": n, "want": cells, "u_per_cell": float(span),
                                               "centre": [float(centre[0] - dc * span), float(centre[1] + dr * span)], "view": view,
                                               "band": band, "members": len(sts)}


def rgba(alpha, member, n_members):
    """Premultiplied RGBA: the body's cells take a colour by which member they will become (head warm, tail cool)."""
    t = member / max(1, n_members - 1)
    rgb = np.stack([0.95 - 0.6 * t, 0.55 + 0.25 * np.sin(math.pi * t), 0.45 + 0.5 * t], -1)
    return np.concatenate([rgb * alpha[..., None], alpha[..., None]], -1).astype(np.float32)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        from PIL import Image
        rows = []
        for key in sys.argv[3:] or list(GIANTS):
            for view in ("top",):
                a, m, info = target(key, view=view)
                print(info, flush=True)
                im = rgba(a, m, int(m.max()) + 1)
                im[H // 2, W // 2, :3] = 1
                rows.append(np.kron((im[..., :3] * 255).astype(np.uint8), np.ones((10, 10, 1), np.uint8)))
        Image.fromarray(np.concatenate(rows, 0)).save(sys.argv[2])
