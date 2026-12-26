"""Draw a plant prism by prism and write it as the table FigureFlora.cs grows (FloraFigure, version 1).

    f = Figure()
    stalk = f.rod([(0, -4, 0), (0, -30, 0)], 3, 3, 5)      # a prism per step along a curve
    f.root(...)                                             # which prisms grow straight from the crystal
    f.finish()                                              # flush, connected, ordered outward; raises when it cannot be

The crystal is at the origin and +y is up. A prism's local z is its long axis, y its face normal, x its width, and sizes
are full extents (the cell kit's conventions, world.py). Nobody writes the limbs: `finish` grows them, each prism from
the neighbour that reaches it from the crystal by the shortest steps, so the limbs run through the body as its veins.

One drawing serves the four elements (FloraFigure.Spread / Shape): `element` gives the prisms each one lays, and
`problems` proves for the drawing what then holds for all four. It is drawn as the Time plant.
"""
from __future__ import annotations

import heapq
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.join(HERE, "cell_kit") not in sys.path:
    sys.path.insert(0, os.path.join(HERE, "cell_kit"))
import world as W  # noqa: E402

TAU = 2 * math.pi
MAGIC, VERSION = 0x47494646, 1
# FloraElementalForm.MassAxisScale, ElementalArmour's reach and clearances, FloraFigure.SpaceSpread
MASS_BOX, SHIELD, SPACE_SPREAD = 0.64, 3.0, 2.0
MASS_SPREAD = MASS_BOX * SHIELD
SEAT, SWING = 2.55, 11.85 * 1.05
SMALLEST = 0.5


def polar(r, a, y=0.0):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


class Figure:
    def __init__(self):
        self.c, self.R, self.s, self.part, self.first = [], [], [], [], []
        self.parent = self.wave = None
        self.foot = 0.0            # how far the crystal stands above the ground
        self.faces = False         # True: the form has a front, and stands with its z level instead of turned at random
        self.pace = 1.0            # seconds a ring, against the usual; a long thin form has many rings

    # ── drawing ──
    def add(self, at, R, size, part="body", root=False):
        self.c.append(np.asarray(at, float))
        self.R.append(np.asarray(R, float))
        self.s.append(np.maximum(SMALLEST, np.asarray(size, float)))
        self.part.append(part)
        self.first.append(root)
        return len(self.c) - 1

    def plate(self, at, normal, along, size, part="body", root=False):
        """A flat prism: size = (width, thickness, length), its face along `normal`, its length along `along`."""
        return self.add(at, W.frame(along, normal), size, part, root)

    def rod(self, points, width, height, step, normal=None, fill=0.9, taper=None, part="stalk", root=False, closed=False):
        """A prism per step along a curve. `normal` is a vector or a function of the point; `taper(t)` scales the section."""
        p = np.asarray(points, float)
        p = W.resample(np.vstack([p, p[:1]]) if closed else p, step)
        out = []
        for k in range(len(p) - 1):
            ab, mid = p[k + 1] - p[k], (p[k] + p[k + 1]) / 2
            f = taper((k + 0.5) / (len(p) - 1)) if taper else 1.0
            out.append(self.add(mid, W.frame(ab, normal(mid) if callable(normal) else normal),
                                (width * f, height * f, np.linalg.norm(ab) * fill), part, root and k == 0))
        return out

    def skin(self, at, nu, nv, thick, fill=0.88, part="cap", closed=True, keep=None, across=False, stagger=False):
        """Tiles over a surface at(u, v), u and v in 0..1: u goes round, v goes out. Each is as big as its patch.
        `across` lays the long axis round instead of out."""
        out = []
        for j in range(nv):
            n = nu(j) if callable(nu) else nu
            v, dv = (j + 0.5) / nv, 0.5 / nv
            for i in range(n):
                u, du = (i + (0.5 if closed else 0.5) + (0.5 * (j % 2) if stagger else 0)) / n, 0.5 / n
                if keep and not keep(u, v, i, j):
                    continue
                a, b = np.subtract(at(u + du, v), at(u - du, v)), np.subtract(at(u, v + dv), at(u, v - dv))
                normal = np.cross(b, a)
                # the inner edge is the narrow one, and it decides the width that clears
                inner = np.linalg.norm(np.subtract(at(u + du, v - dv * fill), at(u - du, v - dv * fill)))
                wide = min(np.linalg.norm(a), max(inner, np.linalg.norm(a) * 0.55))
                size = (wide * fill, thick, np.linalg.norm(b) * fill)
                if across:
                    out.append(self.plate(at(u, v), normal, a, (size[2], thick, size[0]), part))
                else:
                    out.append(self.plate(at(u, v), normal, b, size, part))
        return out

    # ── finishing ──
    def arrays(self):
        return np.array(self.c), np.array(self.R), np.array(self.s)

    def clips(self):
        C, R, s = self.arrays()
        pairs = W.near_pairs(C, np.linalg.norm(s / 2, axis=1))
        return pairs[W.overlaps(C, R, s / 2, pairs) > 0] if len(pairs) else pairs

    def drop(self, gone):
        for name in ("c", "R", "s", "part", "first"):
            setattr(self, name, [x for i, x in enumerate(getattr(self, name)) if i not in gone])

    def clear_heart(self, need):
        """Take away whatever stands nearer the crystal than `need`."""
        C, R, s = self.arrays()
        self.drop({i for i in range(len(C)) if box_distance(C[i], R[i], s[i]) < need})

    def settle(self, rounds=14, shrink=0.9):
        """Flush: in a clipping pair the LATER prism yields, by shrinking and at last by leaving."""
        near = None
        for turn in range(rounds + 6):
            if near is None:          # shrinking moves nothing, so the pairs that can ever meet are found once
                C, R, s = self.arrays()
                near = W.near_pairs(C, np.linalg.norm(np.maximum(s, SMALLEST) / 2, axis=1))
            bad = near[W.overlaps(C, R, np.array(self.s) / 2, near) > 0] if len(near) else near
            if not len(bad):
                return
            losers = set(np.unique(bad[:, 1]).tolist())
            if turn < rounds:
                for i in losers:
                    self.s[i] = np.maximum(SMALLEST, self.s[i] * shrink)
            else:
                self.drop(losers)
                near = None

    def connect(self, reach):
        """Each prism's limb: the shortest-step path from the crystal over neighbours no further than `reach` apart."""
        C = np.array(self.c)
        n = len(C)
        D = np.linalg.norm(C[:, None] - C[None], axis=2)
        near = [np.where((D[i] <= reach) & (D[i] > 0))[0] for i in range(n)]
        cost = np.full(n, np.inf)
        self.parent = np.full(n, -1)
        heap = []
        for i in range(n):
            if self.first[i]:
                cost[i] = 0.0
                heap.append((0.0, i))
        heapq.heapify(heap)
        while heap:
            d, i = heapq.heappop(heap)
            if d > cost[i]:
                continue
            for j in near[i]:
                e = d + D[i, j] ** 1.6
                if e < cost[j]:
                    cost[j], self.parent[j] = e, i
                    heapq.heappush(heap, (e, j))
        lost = [i for i in range(n) if not np.isfinite(cost[i])]
        if lost:
            raise SystemExit(f"{len(lost)} prisms are out of the body's reach ({reach} u): "
                             f"{[(self.part[i], np.round(C[i], 1).tolist()) for i in lost[:4]]}")
        self.wave = np.zeros(n, int)
        for i in np.argsort(cost, kind="stable"):
            if self.parent[i] >= 0:
                self.wave[i] = self.wave[self.parent[i]] + 1

    def finish(self, reach=9.0, heart=None, foot=None):
        """Flush, connected and ordered outward. `heart` clears the crystal's room first. `foot` is the crystal's height
        when the form's lowest point is not where it stands (one that bends down with the ground)."""
        if heart:
            self.clear_heart(heart)
        self.settle()
        self.connect(reach)
        order = np.argsort(self.wave, kind="stable")
        back = np.empty(len(order), int)
        back[order] = np.arange(len(order))
        for name in ("c", "R", "s", "part", "first"):
            col = getattr(self, name)
            setattr(self, name, [col[i] for i in order])
        self.parent = np.array([back[p] if p >= 0 else -1 for p in self.parent[order]])
        self.wave = self.wave[order]
        self.foot = float(-min((np.array(self.c[i]) - np.abs(self.R[i]) @ (self.s[i] / 2))[1] for i in range(len(self.c))))
        if foot is not None:
            self.foot = float(foot)
        return self

    def problems(self):
        """What would be wrong in the game, for any of the four elements."""
        out = []
        C, R, s = self.arrays()
        if len(self.clips()):
            out.append(f"{len(self.clips())} pairs of prisms clip")
        room = min(box_distance(C[i], R[i], s[i]) for i in range(len(C)))
        need = max(SEAT, SWING / MASS_SPREAD)
        if room < need:
            out.append(f"the crystal has {room:.2f} u of room; the Mass crystal's swing needs {need:.2f}")
        if any(p >= i for i, p in enumerate(self.parent)) or (np.diff(self.wave) < 0).any():
            out.append("the table is not in growing order")
        return out


def box_distance(c, R, s):
    """From the crystal to the nearest point of a box."""
    q = np.abs(R.T @ -c) - s / 2
    return float(np.linalg.norm(np.maximum(q, 0)))


def element(name, pos, size):
    """(positions, sizes) as FloraFigure.Spread and Shape lay them for this element."""
    if name == "Mass":
        return pos * MASS_SPREAD, size * MASS_BOX
    if name == "Space":
        thin = 1 / math.sqrt(SPACE_SPREAD)
        return pos * SPACE_SPREAD, size * [thin, thin, SPACE_SPREAD]
    return pos, size


# ── the table ──

def encode(f):
    C, R, s = f.arrays()
    q = W.quaternion(R)
    out = [struct.pack("<IHHif", MAGIC, VERSION, int(f.faces), len(C), f.foot)]
    out += [struct.pack("<10f2i", *C[i], *q[i], *s[i], int(f.parent[i]), int(f.wave[i])) for i in range(len(C))]
    return b"".join(out)


def decode(data):
    magic, version, flags, n, foot = struct.unpack_from("<IHHif", data)
    assert magic == MAGIC and version == VERSION and len(data) == 16 + 48 * n
    rec = np.frombuffer(data, np.dtype([("f", "<f4", 10), ("i", "<i4", 2)]), n, 16)
    return {"pos": rec["f"][:, :3].astype(float), "quat": rec["f"][:, 3:7].astype(float),
            "size": rec["f"][:, 7:].astype(float), "parent": rec["i"][:, 0], "wave": rec["i"][:, 1], "foot": foot, "faces": bool(flags & 1)}


def drawings():
    """Every drawn species: {name: (drawing, one line[, the player's description])}, from each *_figures.py beside this file.
    A new plant is a new module or a new row in one; there is no list of modules to edit, so two branches never meet in one."""
    import glob
    import importlib
    import os
    out = {}
    for path in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*_figures.py"))):
        module = importlib.import_module(os.path.basename(path)[:-3])
        for name, row in module.SPECIES.items():
            if name in out:
                raise SystemExit(f"{os.path.basename(path)}: {name} is drawn twice")
            out[name] = row
    return out
