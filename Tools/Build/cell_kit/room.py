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
import numpy as np
from scipy.spatial import cKDTree

import arenas
import world as W

REACH = arenas.CLEAR + 3.2 * arenas.VOXEL       # arenas.Room.grid errs on the safe side by up to about this much
FIELDS = ("c", "R", "s", "dom", "kind", "tag")


def _gaps(C, R, H, p):
    """Distance from one point to every box."""
    d = np.abs(np.einsum("nji,nj->ni", R, p - C)) - H
    return np.linalg.norm(np.maximum(0, d), axis=1)


def open_starts(w, most=0.03):
    """Remove the prisms in the way of the cheapest start rings. Returns {part: how many went}."""
    C, R, S = np.array(w.c), np.array(w.R), np.array(w.s)
    H = S / 2 * np.where(np.array(w.kind) >= W.SHIELDED, W.SHIELD_REACH * 2 / 3, 1.0)[:, None]
    ball = np.linalg.norm(H, axis=1)
    tree, reach = cKDTree(C), REACH + ball.max() + 0.01         # only the prisms that could matter are measured
    gone = np.zeros(len(C), bool)
    seen = {}

    def hit(p):
        key = tuple(np.round(p, 1))
        if key not in seen:
            near = np.array(sorted(tree.query_ball_point(p, reach)), int)
            near = near[((C[near] - p) ** 2).sum(1) < (REACH + ball[near]) ** 2]
            seen[key] = near[_gaps(C[near], R[near], H[near], p) < REACH] if len(near) else near
        return seen[key]

    for n in range(arenas.PILOTS, 0, -1):                       # the fullest field first: the smaller ones may reuse its windows
        best = None
        for r in arenas.RADII:
            for t in arenas.TURNS:
                way = [hit(p) for p in arenas.turned(arenas.formation(n), t) * r]
                cost = sum(int((~gone[i]).sum()) for i in way)
                if best is not None and cost >= best[0]:        # the first step already costs more than a whole ring
                    continue
                ids = np.unique(np.concatenate([hit(p) for p in arenas.track(arenas.turned(arenas.formation(n), t), r)]))
                ids = ids[~gone[ids]] if len(ids) else ids.astype(int)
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
