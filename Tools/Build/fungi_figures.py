"""The glowing fungi, drawn: one function per species, each returning a finished flora_figure.Figure.

The designs are the fourteen bioluminescent fungi grown in the ecology lab (Tools/NCA); each is redrawn here as prisms
that carry its one recognisable feature, with the crystal as the light inside it. Garden sized: 30 to 60 u across, and a
cell sizes its own with PlantScale.

    python3 Tools/Build/fungi_figures.py [species ...] [--elements]    # pictures, and each figure's numbers
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora_figure import TAU, Figure, W, element, polar  # noqa: E402

UP = np.array([0.0, 1, 0])
ROOM = 6.6       # what the crystal needs around it (flora_figure.problems)


def staves(f, path, n, radius, width, step, twist=0.0, thick=0.9, part="stalk", first=False, swell=None):
    """A hollow stalk: n staves round a curve path(t), so it reads as a stem and not as a solid post."""
    ts = np.linspace(0, 1, 24)
    length = np.linalg.norm(np.diff([path(t) for t in ts], axis=0), axis=1).sum()
    m = max(1, int(round(length / step)))
    for k in range(m):
        t0, t1 = k / m, (k + 1) / m
        mid = (t0 + t1) / 2
        g = swell(mid) if swell else 1.0
        go = W.unit(np.subtract(path(t1), path(t0)))
        x, y = W.tangent_pair(go)
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n + twist * mid
            o = x * math.cos(a) + y * math.sin(a)
            L = np.linalg.norm(np.subtract(path(t1), path(t0)))
            f.plate(np.asarray(path(mid)) + o * radius * g, o, go, (width * g, thick, L * 0.9), part, first and k == 0)


def lantern_cap():
    """The classic mushroom, lit from inside: a round cap over a wheel of tall gills, a stem with a torn ring."""
    f = Figure()
    R, H, base = 19.0, 11.5, -2.0
    dome = lambda u, v: polar(R * math.sin(0.17 + 1.42 * v), u * TAU, base + H * math.cos(0.17 + 1.42 * v))
    counts = [8, 14, 20, 26, 30]
    f.skin(dome, lambda j: counts[j], 5, 0.8, fill=0.9)
    for k in range(40):                     # gills: every other one runs all the way in
        a = k * TAU / 40
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for r0, r1, drop in ((7.4, 12.2, 5.2), (12.6, 17.6, 3.6)):
            if r0 < 8 and k % 2:
                continue
            f.plate(o * (r0 + r1) / 2 + UP * (base - 0.4 - drop / 2 + 1.0), side, o, (drop, 0.5, r1 - r0), "gill", r0 < 8 and k % 4 == 0)
    stem = lambda t: np.array([1.6 * math.sin(2.4 * t), -8.2 - 32 * t, 1.2 * math.sin(3.1 * t)])
    staves(f, stem, 6, 2.5, 2.0, 5.0, 0.9, first=True, swell=lambda t: 0.85 + 0.5 * t ** 3)
    for k in range(12):                     # the torn ring
        a = k * TAU / 12
        o = polar(1, a)
        f.plate(np.array([1.1, -18.2, 1.0]) + o * 5.6 - UP * 0.8, W.unit(UP + o * 0.45), W.unit(o - UP * 0.45), (2.3, 0.6, 3.6), "ring")
    return f.finish(9.5, heart=ROOM)


def great_cap():
    """The mushroom a cell is built round: a broad scaled dome, three rings of gills to fly between, a fluted stem."""
    f = Figure()
    R, H, base = 36.0, 15.0, -1.0

    def dome(u, v):
        t = 0.12 + 1.45 * v
        return polar(R * math.sin(t), u * TAU, base + H * math.cos(t) + 3.0 * math.exp(-(v / 0.22) ** 2))
    counts = [8, 14, 20, 26, 32, 38, 42, 46, 48]
    f.skin(dome, lambda j: counts[j], 9, 0.8, fill=0.92, stagger=True)
    for k in range(48):                     # gills: every second and every fourth run further in
        a = k * TAU / 48
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for r0, r1, drop, every in ((7.6, 16.4, 8.4, 4), (17.0, 25.4, 7.2, 2), (26.0, 34.4, 5.0, 1)):
            if k % every == 0:
                f.plate(o * (r0 + r1) / 2 + UP * (base - 0.6 - drop / 2), side, o, (drop, 0.5, r1 - r0), "gill", every == 4)
    stem = lambda t: np.array([4.0 * math.sin(2.2 * t), -11.0 - 58 * t, 3.0 * math.sin(3.0 * t)])
    staves(f, stem, 10, 5.4, 2.7, 7.0, 0.8, thick=1.1, first=True, swell=lambda t: 0.9 + 0.65 * t ** 3)
    for row, (y, r) in enumerate(((-25.0, 9.4), (-27.6, 13.4))):      # the skirt
        n = 18 + 8 * row
        for k in range(n):
            o = polar(1, (k + 0.5 * row) * TAU / n)
            f.plate(np.array([1.9, y, 2.0]) + o * r, W.unit(UP + o * 0.6), W.unit(o - UP * 0.6), (2.3, 0.6, 4.0), "skirt")
    for k in range(34):                     # scales standing off the dome
        v = math.sqrt((k + 1.5) / 40)
        u = k * W.GOLDEN / TAU
        at = dome(u, v)
        n = W.unit(at / [R * R, H * H, R * R] - [0, base / (H * H), 0])
        f.plate(at + n * 1.7, n, W.unit(polar(1, u * TAU) - n * float(np.dot(n, polar(1, u * TAU)))), (3.0, 1.3, 3.0), "scale")
    return f.finish(12.0, heart=ROOM)


def lattice_cage():
    """The basket stinkhorn: a round cage of thick pitted bars, open all over, with the crystal hanging in the middle."""
    f = Figure()
    phi = (1 + 5 ** 0.5) / 2
    verts = []
    for a, b, c in ((0, 1, 3 * phi), (1, 2 + phi, 2 * phi), (phi, 2, 2 * phi + 1)):
        for sa in (1, -1):
            for sb in (1, -1):
                for sc in (1, -1):
                    v = (a * sa, b * sb, c * sc)
                    for s in range(3):
                        verts.append(tuple(round(v[(i + s) % 3], 6) for i in range(3)))
    verts = np.array(sorted(set(verts)))
    # turned so a pentagon is on top
    axis = W.unit(np.array([0, 1, phi]))
    F = W.frame(np.array([1.0, 0, 0]), axis)
    verts = verts @ F
    verts = W.unit(verts) * 17.5 * [1, 1.16, 1]
    D = np.linalg.norm(W.unit(verts)[:, None] - W.unit(verts)[None], axis=2)
    near = np.sort(D, 1)[:, 1:4].max(1).max() + 0.06
    for i in range(60):
        for j in range(i + 1, 60):
            if D[i, j] > near:
                continue
            a, b = verts[i], verts[j]
            mid = (a + b) / 2
            out = W.unit(mid)
            go = W.unit(b - a)
            L = np.linalg.norm(b - a)
            f.plate(mid + out * 0.45, out, go, (2.5, 1.5, L * 0.66), "bar", abs(mid[1]) < 4.5)
            f.plate(mid + out * 2.0, out, go, (0.9, 1.3, L * 0.80), "ridge")
    for v in verts:                         # a boss where three bars meet
        f.plate(v + W.unit(v) * 0.3, W.unit(v), UP, (2.0, 2.0, 2.0), "boss")
    for k in range(6):                      # the torn egg it burst from
        a = k * TAU / 6
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for t, w in ((0.0, 4.2), (1.0, 5.2), (2.0, 3.0)):
            f.plate(o * (5.0 + 3.9 * t) + UP * (-23.8 + 1.0 * t + 1.1 * t * t), W.unit(UP - o * (0.25 + 0.4 * t)),
                    W.unit(o + UP * (0.25 + 0.4 * t)), (w, 0.8, 3.7), "egg")
    return f.finish(8.5, heart=ROOM)


def morel():
    """The honeycomb morel: a tall egg of deep pits between thin standing walls, hollow, on a pale stem."""
    f = Figure()
    n, rows, H = 11, 11, 34.0

    def skin(u, v):
        r = 13.0 * math.sin(math.pi * (0.10 + 0.86 * v) ** 0.82) ** 0.75
        return polar(r, u * TAU, 22 - H * v)

    out = lambda p: W.unit(np.array([p[0], 0.35 * p[1] - 1.0, p[2]]))
    for j in range(rows + 1):
        for i in range(n):
            u, v = (i + 0.5 * (j % 2)) / n, j / rows
            for d in (-0.5, 0.5):
                if j == rows:
                    break
                a, b = skin(u, v), skin(u + d / n, (j + 1) / rows)
                mid = (a + b) / 2
                o, go = out(mid), W.unit(b - a)
                L = np.linalg.norm(b - a)
                depth = 3.0
                f.add(mid + o * depth * 0.2, W.frame(go, np.cross(go, o)), (depth, 0.6, L * 0.86), "wall", j == 6 and d > 0 and i % 2 == 0)
    stem = lambda t: np.array([0.9 * math.sin(3 * t), -14.5 - 19 * t, 0.0])
    staves(f, stem, 7, 4.2, 2.9, 4.8, 0.5, swell=lambda t: 0.85 + 0.35 * t * t)
    return f.finish(9.5, heart=ROOM)


def trumpet():
    """The chanterelle: a deep ruffled funnel to fly into, thin ridges running down its outside, the light in its throat."""
    f = Figure()

    def horn(u, v, off=0.0):
        r = 7.9 + 16.5 * v ** 1.9 + off
        wave = v ** 2.2
        y = -6 + 24 * v ** 0.8 + 3.4 * wave * math.sin(5 * u * TAU) - 4.5 * v ** 5
        return polar(r + 1.7 * wave * math.sin(5 * u * TAU + 1.2), u * TAU, y)

    counts = [12, 14, 18, 24, 30, 36]
    f.skin(horn, lambda j: counts[j], 6, 0.8, fill=0.9)
    for k in range(20):                     # the ridges: false gills, forking toward the lip
        u = k / 20
        for v0, v1 in ((0.03, 0.26), (0.28, 0.5), (0.52, 0.72)):
            a, b = horn(u, v0, 1.7), horn(u, v1, 1.7)
            go = W.unit(b - a)
            side = polar(1, u * TAU + math.pi / 2)
            f.add((a + b) / 2 - UP * 0.5, W.frame(go, side), (1.9, 0.5, np.linalg.norm(b - a) * 0.92), "ridge", False)
    tube = lambda t: np.array([1.5 * math.sin(2.6 * t) , -8.2 - 25 * t, 1.1 * math.sin(2 * t)])
    staves(f, tube, 8, 5.2, 3.2, 5.0, 0.7, swell=lambda t: 1.12 - 0.62 * math.sin(min(1, t * 1.25) * math.pi / 2) + 0.35 * t ** 6)
    for i, p in enumerate(f.part):
        f.first[i] = p == "cap" and i < 12 and i % 2 == 0
    return f.finish(9.5, heart=ROOM)


def devils_fingers():
    """The octopus stinkhorn: six long arms that rise from a split egg, arch over and curl at the tips, studded inside."""
    f = Figure()
    for k in range(6):
        a = k * TAU / 6
        o, side = polar(1, a), polar(1, a + math.pi / 2)

        arm = lambda t: 0.16 + 4.1 * t ** 2.3                # its heading turns from up, to over, to back under
        p, pts = o * 8.8 - UP * 3.0, []
        n = 17
        for j in range(n):
            t = j / (n - 1)
            th = arm(t)
            go = W.unit(o * math.sin(th) + UP * math.cos(th) + side * 0.16 * math.sin(3 * t))
            L = 4.4 - 1.9 * t
            pts.append((p.copy(), go, L, t))
            p = p + go * L
        for j, (q, go, L, t) in enumerate(pts):
            back = W.unit(np.cross(side, go))
            wide = 3.4 * (1 - 0.72 * t)
            f.plate(q + go * L / 2, back, go, (wide, 1.0, L * 0.86), "arm", j == 0)
            if 0 < j < n - 1:                            # the studs along the inner face, in pairs
                for m in (-1, 1):
                    f.add(q + go * L * 0.5 - back * 1.55 * (1 - 0.3 * t) + side * m * wide * 0.27, W.frame(go, back),
                          (wide * 0.36, 1.5 * (1 - 0.4 * t), L * 0.42), "stud")
        for t in range(3):                               # the egg, split between the arms
            b = a + math.pi / 6
            e = polar(1, b)
            f.plate(e * (6.2 + [0.6, 3.0, 3.6][t]) + UP * (-9.6 + [0, 3.0, 6.6][t]), W.unit(e - UP * [1.6, 0.6, -0.1][t]),
                    W.unit(UP + e * [1.6, 0.6, -0.1][t]), ([3.6, 5.6, 3.6][t], 0.8, 3.7), "egg")
    return f.finish(10.0, heart=ROOM)


def pagoda():
    """Tiered caps on one stem, wide at the foot and small at the top, each with a hanging fringe, the light on the spire."""
    f = Figure()
    f.foot = 0
    for k in range(5):                                    # a cradle of five ribs that holds the crystal
        a = k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for t in range(3):
            th = [2.5, 1.75, 1.0][t]
            q = o * 8.0 * math.sin(th) + UP * 8.0 * math.cos(th)
            f.plate(q, W.unit(q), np.cross(side, W.unit(q)), (1.6, 0.8, 5.2), "cradle", t == 0)
    y = -13.0
    for tier, (R, n) in enumerate(((9.5, 16), (14.5, 24), (20.0, 32), (26.0, 40))):
        cap = lambda u, v, R=R, y=y: polar(2.6 + (R - 2.6) * v, u * TAU, y - R * 0.38 * v ** 1.8)
        rings = 2 + tier
        f.skin(cap, lambda j, n=n, rings=rings: max(8, int(round(n * (0.35 + 0.65 * (j + 1) / rings) / 2) * 2)), rings, 0.8, fill=0.9)
        for k in range(n):                                # the fringe, long and short by turns
            a = (k + 0.5) * TAU / n
            L = (2.4 if k % 2 else 4.4) * (0.7 + 0.12 * tier)
            f.plate(polar(R - 0.4, a, y - R * 0.38 - 0.9 - L / 2), polar(1, a), UP, (1.1, 0.6, L), "fringe")
        below = y - (8.0 + 2.2 * tier)
        staves(f, lambda t, y=y, below=below: np.array([0, y - 1.4 + (below + 1.6 - y) * t, 0]), 4, 1.4, 1.5, 4.0, 0.4, thick=0.8)
        y = below
    f.rod([(0, -8.6, 0), (0, -12.6, 0)], 1.8, 1.8, 4, part="spire", root=True)
    return f.finish(10.0, heart=ROOM)


def ghost_bells():
    """A tuft of little bells on long bowed stems, each at its own height: the crystal lights the foot they share."""
    f = Figure()
    lean = [(0.05, 44, 7.4), (0.42, 36, 6.6), (0.55, 28, 5.8), (0.48, 40, 6.2), (0.62, 22, 5.2), (0.5, 33, 7.0), (0.66, 26, 5.4)]
    for k, (tilt, H, R) in enumerate(lean):
        a = 0.4 + k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)

        def stem(t, o=o, side=side, tilt=tilt, H=H):
            return o * (7.4 + (0 if tilt < 0.1 else 1) * H * tilt * t ** 1.5) * (1 if tilt >= 0.1 else 1 - 0.7 * t) + UP * (-5 + H * t) + side * 2.2 * math.sin(math.pi * t)
        pts = [stem(t) for t in np.linspace(0, 1, 20)]
        f.rod(pts, 1.3, 1.3, 4.6, normal=o, part="stalk", root=True, taper=lambda t: 1.25 - 0.45 * t)
        top = stem(1.0)
        up = W.unit(UP + o * tilt * 0.55)
        x, z = W.tangent_pair(up)

        def bell(u, v, top=top, up=up, x=x, z=z, R=R):
            r = R * (math.sin(0.25 + 1.15 * v) ** 1.1 + 0.16 * v ** 6)
            c, s = math.cos(u * TAU), math.sin(u * TAU)
            return top + up * (3.4 - 1.25 * R * v ** 1.7) + (x * c + z * s) * r
        ribs = 12 if R > 6 else 10
        f.skin(bell, ribs, 4, 0.6, fill=0.86)
        f.plate(top + up * 4.0, up, x, (1.9, 1.0, 1.9), "nib")
    for k in range(9):                                    # the foot: a low tuft of roots
        a = k * TAU / 9
        o = polar(1, a)
        f.plate(o * 9.2 - UP * 6.6, W.unit(UP + o * 0.4), W.unit(o - UP * 0.4), (1.8, 0.8, 5.0), "root", True)
    return f.finish(12.0, heart=ROOM)


def shelf_stair():
    """Bracket fungi climbing a hollow trunk: half-moon shelves that wind up it like a stair, banded with growth lines."""
    f = Figure()
    rows = 13
    for j in range(rows):                                 # the trunk: an open weave of staves, the light inside it
        for i in range(9):                                # wound the other way from the shelves, every third stave proud
            a = TAU * (i + 0.18 * j) / 9
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            f.plate(o * (8.3 + (0.7 if i % 3 == 0 else 0)) + UP * (-27 + 4.6 * j), o, W.unit(UP + side * 0.24),
                    (2.0 if i % 3 else 1.3, 1.2, 4.3), "trunk", j in (5, 6) and i % 3 == 1)
    for k in range(9):
        a0, y = k * 1.22, -24 + 6.3 * k
        size = 1.0 - 0.045 * k
        for band, (r, n) in enumerate(((11.6, 5), (15.4, 8), (19.0, 11), (22.2, 14))):
            r = 9.4 + (r - 9.4) * size
            half = 0.62 + 0.10 * band
            for i in range(n):
                a = a0 + half * (2 * (i + 0.5) / n - 1)
                edge = abs(2 * (i + 0.5) / n - 1)
                rr = r * (1 - 0.16 * edge ** 3) if band > 1 else r
                o = polar(1, a)
                wide = 2 * half * rr / n * 0.88
                sag = -0.012 * (rr - 9.4) ** 2 + (0.5 if band % 2 else 0)
                f.plate(o * rr + UP * (y + sag), W.unit(UP + o * 0.024 * (rr - 9.4)), W.unit(o - UP * 0.024 * (rr - 9.4)),
                        (wide, 1.5 - 0.25 * band, 3.1 * size), "shelf")
    return f.finish(9.0, heart=ROOM)


def earthstar():
    """The earthstar: a round paper globe with a pursed mouth, sitting on six split rays that curl back under it."""
    f = Figure()
    globe = lambda u, v: polar(10.5 * math.sin(0.35 + 2.35 * v) ** 0.9, u * TAU, 10.8 * math.cos(0.35 + 2.35 * v) + 1.0)
    counts = [10, 14, 18, 18, 14, 10]
    f.skin(globe, lambda j: counts[j], 6, 0.8, fill=0.82)
    for k in range(8):                                    # the mouth: a beak of eight teeth
        a = k * TAU / 8
        o = polar(1, a)
        f.plate(o * 2.5 + UP * 13.4, W.unit(o + UP * 0.35), W.unit(UP - o * 0.35), (1.5, 0.6, 3.6), "mouth")
    for k in range(6):                                    # the rays: broad at the split, to a point, curling under
        a = (k + 0.5) * TAU / 6
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        p = o * 7.0 - UP * 10.4
        for j in range(7):
            t = j / 6
            th = -0.42 + 1.75 * t ** 1.3
            go, L = o * math.cos(th) - UP * math.sin(th), 3.9 - 1.1 * t
            wide = min(0.98 * np.hypot(p[0], p[2]), 12.5 * (1 - t) ** 0.7 + 1.0)
            q = p + go * L / 2
            for m in (-1, 1):                             # split down the middle, a shallow keel
                f.plate(q + side * m * wide * 0.25, W.unit(np.cross(side, go)), go, (wide * 0.46, 0.8, L * 0.9), "ray")
            p = p + go * L
    for i, p in enumerate(f.part):
        f.first[i] = p == "cap" and (i % 4 == 0)
    return f.finish(9.5, heart=ROOM)


HANGS = set()     # species a cell plants on a ceiling: main draws them upside down, as they are met

# species -> (drawing, one line: the feature that names it)
SPECIES = {
    "LanternCap": (lantern_cap, "a round cap over a wheel of tall gills, lit from inside, on a stem with a torn ring"),
    "GreatCap": (great_cap, "a broad scaled dome over three rings of gills, on a tall fluted stem with a skirt"),
    "LatticeCage": (lattice_cage, "a round open cage of thick ridged bars with the crystal hanging in the middle"),
    "Morel": (morel, "a tall hollow egg of honeycomb pits between thin standing walls, on a pale stem"),
    "Trumpet": (trumpet, "a deep ruffled funnel with ridges down its outside and the light in its throat"),
    "DevilsFingers": (devils_fingers, "six studded arms that rise from a split egg, arch over and curl at the tips"),
    "Pagoda": (pagoda, "four tiered caps with hanging fringes on one stem, the light cradled on the spire"),
    "GhostBells": (ghost_bells, "a tuft of little bells on long bowed stems over one lit foot"),
    "ShelfStair": (shelf_stair, "half-moon shelves winding up a hollow trunk like a stair"),
    "Earthstar": (earthstar, "a paper globe with a pursed mouth on six rays that curl back under it"),
}


def life(f, name="Time"):
    """The drawing as a cell-kit Life, its limbs as wires."""
    import lifeforms as L
    C, R, s = f.arrays()
    pos, size = element(name, C, s)
    kind = np.full(len(pos), W.DANGER if name == "Charge" else W.SHIELDED if name == "Mass" else W.PLAIN)
    a = np.array([pos[p] if p >= 0 else np.zeros(3) for p in f.parent])
    return L.Life(pos, R, size, kind, (a, pos))


def main(argv):
    import tempfile
    import look
    import render_card_backgrounds as rcb
    from PIL import Image
    keys = [a for a in argv if not a.startswith("-")] or list(SPECIES)
    forms = ("Time", "Charge", "Mass", "Space") if "--elements" in argv else ("Time",)
    out = os.environ.get("CELL_LOOK_DIR", os.path.join(tempfile.gettempdir(), "cell_looks"))
    os.makedirs(out, exist_ok=True)
    cards = []
    bad = 0
    for k, key in enumerate(keys):
        f = SPECIES[key][0]()
        C, _R, s = f.arrays()
        span = C.max(0) - C.min(0)
        roots = int((f.parent < 0).sum())
        print(f"{key:14} {len(C):4} prisms, {span.round(0)} u, foot {f.foot:.1f}, {f.wave.max() + 1} rings, {roots} limbs from the "
              f"crystal, volume {np.prod(s, 1).sum():,.0f}, parts { {p: f.part.count(p) for p in dict.fromkeys(f.part)} }")
        for p in f.problems():
            bad += 1
            print("   FAIL " + p)
        for name in forms:
            body = life(f, name)
            size = np.ptp(body.pos, axis=0).max()
            mid = (body.pos.max(0) + body.pos.min(0)) / 2
            up = -UP if key in HANGS else UP
            mid = mid * [0, up[1], 0] if key in HANGS else mid
            rows = look.seat(body, np.zeros(3), up=up, dom=W.TEAMS[k % 3])
            rows += look.rows(np.zeros((1, 3)), np.eye(3)[None], np.full((1, 3), 2.4), W.BLUE, W.SUPER)
            for view, d in (("side", (0.9, 0.22, 0.55)), ("low", (0.6, -0.62, 0.62)), ("top", (0.55, 0.85, 0.5))):
                if name != "Time" and view != "side":
                    continue
                cam = {"pos": (mid + W.unit(np.array(d)) * size * 1.45).tolist(), "target": mid.tolist(), "fov": 50}
                cards.append({"name": f"fig_{key}_{name}_{view}", "width": 520, "height": 520, "supersample": 2, "camera": cam,
                              "look": dict(rcb.CELL_LOOK), "layers": [{"kind": "prisms", "rows": rows}]})
    with tempfile.TemporaryDirectory() as tmp:
        rcb.run({"palette": rcb.palette(), "cards": cards}, tmp, [])
        paths = []
        for c in cards:
            with open(os.path.join(tmp, c["name"] + ".rgb"), "rb") as fh:
                img = Image.frombytes("RGB", (c["width"], c["height"]), fh.read())
            paths.append(os.path.join(out, c["name"] + ".png"))
            img.save(paths[-1])
    print(look.sheet(paths, os.path.join(out, "fungi_figures.png"), 6 if len(forms) > 1 else min(6, len(paths)),
                     [c["name"][4:] for c in cards], width=420))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
