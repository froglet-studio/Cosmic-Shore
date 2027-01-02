"""Room for the pilots to start in a cell whose walls go all the way round.

arenas.py wants, for every count of 1 to 9 pilots, one ring where each pilot has clear air round them and ahead. An open
cell has one without trying. A closed one (a nest, a coil, a shell) has none, and `cell.py write` stops. Then call this
LAST in the cell's build():

    import room
    room.open_starts(w)

It looks at every ring arenas.py would try, picks the ones that cost the fewest prisms, shares openings between the
counts, and takes out only the prisms in the way. What is left looks like a few small windows. If it takes more than a
percent or two of the cell, leave a gap in the design instead.
"""
import functools

import numpy as np
from scipy.spatial import cKDTree

import arenas
import world as W

REACH = arenas.CLEAR + 3.2 * arenas.VOXEL       # arenas.Room.grid errs on the safe side by up to about this much
FIELDS = ("c", "R", "s", "dom", "kind", "tag")


def _gaps(C, R, H, P):
    """Distance from each point to the box beside it in the list."""
    d = np.abs(np.einsum("nji,nj->ni", R, P - C)) - H
    return np.linalg.norm(np.maximum(0, d), axis=1)


@functools.lru_cache(1)
def _spots():
    """(how many spots there are, and for 1..PILOTS pilots each ring's spot numbers). Points a tenth of a unit apart are one
    spot. The rings are the same for every cell, so this is worked out once a process."""
    points = [p for _pairs, p in arenas.rings()]
    keys = np.rint(np.concatenate([p.reshape(-1, 3) for p in points]).round(1) * 10).astype(int)
    unique, number = np.unique(keys, axis=0, return_inverse=True)
    parts = np.split(number.reshape(-1), np.cumsum([p.shape[0] * p.shape[1] for p in points])[:-1])
    return len(unique), [part.reshape(p.shape[:2]) for part, p in zip(parts, points)]


def open_starts(w, most=0.03):
    """Remove the prisms in the way of the cheapest start rings. Returns {part: how many went}."""
    C, R, S = np.array(w.c), np.array(w.R), np.array(w.s)
    H = S / 2 * np.where(np.array(w.kind) >= W.SHIELDED, W.SHIELD_REACH * 2 / 3, 1.0)[:, None]
    ball = np.linalg.norm(H, axis=1)
    tree, reach = cKDTree(C), REACH + ball.max() + 0.01         # only the prisms that could matter are measured
    gone = np.zeros(len(C), bool)
    count, rings_of = _spots()
    seen = [None] * count                                       # the prisms in the way at each spot
    at = np.full((count, 3), np.nan)                            # where a spot is measured: the first of its points looked at

    def visit(spots, points):
        new = np.isnan(at[spots, 0])
        if new.any():
            first, i = np.unique(spots[new], return_index=True)
            at[first] = points[new][i]

    def hits(spots):
        new = [k for k in dict.fromkeys(spots.tolist()) if seen[k] is None]
        if new:
            P = at[new]
            found = tree.query_ball_point(P, reach)
            size = np.fromiter(map(len, found), int, len(new))
            near = np.fromiter((i for f in found for i in f), int, size.sum())
            who = np.repeat(np.arange(len(new)), size)
            keep = ((C[near] - P[who]) ** 2).sum(1) < (REACH + ball[near]) ** 2
            near, who = near[keep], who[keep]
            keep = _gaps(C[near], R[near], H[near], P[who]) < REACH
            near, who = near[keep], who[keep]
            for k, ids in zip(new, np.split(near, np.searchsorted(who, np.arange(1, len(new))))):
                seen[k] = ids
        return [seen[k] for k in spots.tolist()]

    for n in range(arenas.PILOTS, 0, -1):                       # the fullest field first: the smaller ones may reuse its windows
        best = None
        pairs, points = arenas.rings()[n - 1]
        spots = rings_of[n - 1]
        for k, (r, _t) in enumerate(pairs):
            if best is not None and best[0] == 0:               # nothing is cheaper than free; the rest only count as looked at
                visit(spots[k:, :n].reshape(-1), points[k:, :n].reshape(-1, 3))
                break
            visit(spots[k, :n], points[k, :n])                  # a track's first n points are where its pilots stand
            cost = np.count_nonzero(~gone[np.concatenate(hits(spots[k, :n]))])
            if best is not None and cost >= best[0]:            # the first step already costs more than a whole ring
                continue
            visit(spots[k], points[k])
            ids = np.unique(np.concatenate(hits(spots[k])))
            ids = ids[~gone[ids]]
            if best is None or (len(ids), abs(r - arenas.HOME)) < (best[0], best[1]):
                best = (len(ids), abs(r - arenas.HOME), ids)
        gone[best[2]] = True
    if gone.mean() > most:
        raise SystemExit(f"clear starts would cost {gone.sum()} of {len(gone)} prisms: leave a gap in the design instead")
    parts = {}
    for i in np.flatnonzero(gone):
        parts[w.tag[i]] = parts.get(w.tag[i], 0) + 1
    for name in FIELDS:
        col = getattr(w, name)
        setattr(w, name, [col[i] for i in np.flatnonzero(~gone)])
    return parts
