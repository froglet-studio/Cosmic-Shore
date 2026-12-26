"""The cytoplasm's motes: one small solid each, about 4,200 of them in a cell, and four ways of strewing them.

The game points every mote's +z at the crystal and stretches it with distance (SnowChanger.ShardLaw), which is how a pilot
finds the crystal, so every shape here has a front and is longer than it is wide. Shapes are drawn at the size the motes
at the cell's edge have, in world units; `mesh` takes the stretch back out."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M

FAR = np.array([3.5833, 3.5833, 13.8333])          # a mote's scale at the membrane: SnowChanger.ShardLaw at distance 1
SIZE = 1.5                                         # drawn to scale with one another below, then all made this much bigger


def outward(s):
    return s if M.volume(s) > 0 else s[:, ::-1]


def splinter():
    ring = np.array([[0.85, -0.3, 0], [-0.25, 0.8, 0.5], [-0.6, -0.55, -0.4]])
    return np.concatenate([np.stack([ring, np.roll(ring, -1, 0), np.broadcast_to([0.1, 0, 7.5], (3, 3))], 1),
                           np.stack([np.roll(ring, -1, 0), ring, np.broadcast_to([-0.2, 0.1, -3.2], (3, 3))], 1)])


def leaf():
    f = lambda s, q: [q * 1.9 * math.sin(math.pi * s ** 0.8) ** 0.85 + 0, 0.75 * abs(q) * math.sin(math.pi * s) + 1.5 * (s - 0.4) ** 2, -5 + 10 * s]
    return outward(M.sheet(f, (0.02, 0.3, 0.62, 1.0), (-1, 0, 1), 0.16))


def samara():
    """A sycamore's one-winged seed: a nut in front, one long blade behind."""
    wing = lambda s, q: [0.25 + 1.1 * s + (q + 1) * 0.5 * 2.3 * math.sin(math.pi * (0.12 + 0.76 * s)), 0.3 * (q + 1) * s, 2.2 - 9.5 * s]
    nut = M.join(M.place(M.icosphere(0)[0][M.icosphere(0)[1]], scale=(1.0, 0.7, 1.5), at=(0, 0, 3.2)))
    return M.join(outward(nut), outward(M.sheet(wing, (0, 0.5, 1), (-1, 1), 0.2)))


def pappus():
    """A dandelion's seed: the seed leads, the parachute follows."""
    out = [M.spike((0, 0, 3.2), (0, 0, 6.2), 0.42, 4), M.spike((0, 0, 3.4), (0, 0, -2.4), 0.13, 3)]
    for a in np.arange(7) * 2 * math.pi / 7:
        out.append(M.spike((0, 0, -2.2), (2.9 * math.cos(a), 2.9 * math.sin(a), -4.0 - 0.5 * math.cos(3 * a)), 0.12, 3))
    return M.join(*out)


def snowflake():
    out = [M.spike((0, 0, -0.2), (0, 0, 2.6), 0.34, 4)]
    for a in np.arange(6) * math.pi / 3:
        d = np.array([math.cos(a), math.sin(a), 0])
        out.append(M.spike(d * 0.05, d * 3.1, 0.24, 3))
        for b in (-1, 1):
            e = np.array([math.cos(a + b * math.pi / 3), math.sin(a + b * math.pi / 3), 0])
            out.append(M.spike(d * 1.5, d * 1.5 + e * 1.05, 0.15, 3))
    return M.join(*out)


def grain():
    """Blown sand: a pinch of cut grains, not one."""
    rng = np.random.default_rng(5)
    out = []
    for i in range(6):
        at = rng.normal(size=3) * np.array([9, 9, 17])
        r = rng.uniform(0.45, 1.0)
        c = M.loop(4, r, r * 0.75, turn=rng.uniform(0, 1))
        for tip, flip in (((0, 0, r * 1.9), False), ((0, 0, -r * 1.2), True)):
            f = np.stack([c, np.roll(c, -1, 0), np.broadcast_to(tip, c.shape)], 1)
            out.append((f[:, ::-1] if flip else f) + at)
    return M.join(*out)


def spore():
    """A round body with blunt studs."""
    v, t = M.icosphere(0)
    out = [v[t] * 1.15]
    for d in v:
        out.append(M.spike(d * 0.95, d * 2.2, 0.36, 3))
    return M.join(*out)


def barb():
    out = [M.spike((0, 0, 1.0), (0, 0, 6.0), 0.75, 3)]
    for a in np.arange(3) * 2 * math.pi / 3:
        out.append(M.spike((0.2 * math.cos(a), 0.2 * math.sin(a), 2.6), (2.1 * math.cos(a), 2.1 * math.sin(a), -4.4), 0.42, 3))
    return M.join(*out)


def helix():
    t = np.linspace(0, 1, 11)
    a = t * 2 * math.pi * 1.6
    r = 1.7 * (1 - 0.75 * t)
    return M.tube(np.column_stack([r * np.cos(a), r * np.sin(a), -5.5 + 11 * t]), 0.62, 0.5, up=(0, 0, 1), sides=3, taper=lambda s: 1.15 - s)


def ring():
    """A hoop on three lines, drawn along by its nose: look through it and you are looking at the crystal."""
    a = np.arange(9) * 2 * math.pi / 9
    hoop = M.tube(np.column_stack([2.3 * np.cos(a), 2.3 * np.sin(a), 0 * a - 2.4]), 0.42, 0.9, up=(0, 0, 1), sides=3, closed=True)
    return M.join(hoop, *(M.spike((2.3 * math.cos(b), 2.3 * math.sin(b), -2.3), (0, 0, 5.6), 0.16, 3) for b in a[::3]))


def petal():
    """One petal, cupped, with a notch in its rim."""
    f = lambda s, q: [q * 2.9 * math.sin(math.pi * (0.06 + 0.62 * s)) ** 1.1, 1.1 * q * q * (1 - 0.3 * s) + 1.3 * s * s, 4.4 - 8.6 * s + 0.9 * s * (1 - abs(q))]
    return outward(M.sheet(f, (0, 0.35, 0.7, 1), (-1, 0, 1), 0.16))


def feather():
    """Down: a quill, and a vane that has split."""
    vane = lambda a, b, w: M.sheet(lambda s, q: [q * w * math.sin(math.pi * (0.1 + 0.8 * s)), 0.35 * abs(q) + 0.9 * (a + (b - a) * s) ** 2 / 25,
                                                 a + (b - a) * s - 1.3 * abs(q)], (0, 0.5, 1), (-1, 0, 1), 0.14)
    return M.join(M.spike((0, 0, -4.5), (0, 0, 6.6), 0.2, 3), outward(vane(2.8, -1.2, 1.5)), outward(vane(-1.6, -5.8, 1.7)))


def minnow():
    ring = lambda z, h, w: np.array([[w, 0, z], [0, h, z], [-w, 0, z], [0, -h * 0.85, z]])
    body = M.skin([ring(-3.4, 0.28, 0.14), ring(0.2, 1.45, 0.62), ring(3.2, 1.05, 0.55), ring(5.4, 0.2, 0.15)])
    tail = M.skin([ring(-5.9, 1.55, 0.08), ring(-3.2, 0.2, 0.12)])
    return M.join(outward(body), outward(tail))


def drop():
    """A drop drawn out by its fall."""
    rings = [M.loop(5, r, turn=0.3) + np.array([0, 0, z]) for z, r in ((-6.5, 0.08), (-1.5, 0.55), (2.2, 1.2), (3.7, 1.0), (4.6, 0.35))]
    return outward(M.skin(rings))


def ash():
    """A curl of burnt paper."""
    f = lambda s, q: [2.3 * math.sin(2.6 * (s - 0.5)) * (1 + 0.2 * q), 2.3 * math.cos(2.6 * (s - 0.5)) - 1.6 + 0.4 * q * s, q * (3.1 - 1.2 * abs(s - 0.4)) + 1.4 * s]
    return outward(M.sheet(f, (0, 0.33, 0.66, 1), (-1, 0.1, 1), 0.16))


def burr():
    """A seed that wants to be carried: a long body and hooked spines."""
    out = [M.spike((0, 0, -2.6), (0, 0, 4.6), 0.95, 5, shoulder=0.45)]
    for i in range(9):
        a, z = i * 2.4, -2.0 + 0.55 * i
        d = np.array([math.cos(a), math.sin(a), 0])
        out.append(M.spike(d * 0.5 + (0, 0, z), d * 2.7 + (0, 0, z - 1.0), 0.2, 3))
    return M.join(*out)


SHARDS = {"Splinter": splinter, "Leaf": leaf, "Samara": samara, "Pappus": pappus, "Snowflake": snowflake, "Grain": grain,
          "Spore": spore, "Barb": barb, "Helix": helix, "Ring": ring, "Petal": petal, "Feather": feather, "Minnow": minnow,
          "Drop": drop, "Ash": ash, "Burr": burr}


def mesh(name):
    return SHARDS[name]() * SIZE / FAR


# ── how they are strewn: the twin of CytoplasmLayout.Density in the game ──────────────────────

LAYOUTS = {"even": 0, "streams": 1, "layers": 2, "clumps": 3}
KEEP = 0.04                                          # the share of the empty places that still gets motes
TRIES = 20


def density(layout, p):
    """How likely a mote is to stay at p (n, 3), in membrane radii."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    if layout == "streams":                          # strands: where two slow waves are both still
        a = np.sin(4.1 * x + 1.7 * np.sin(2.3 * y + 0.4)) + np.sin(3.3 * z + 1.9 * np.sin(1.9 * x + 2.0))
        b = np.sin(3.7 * y + 1.6 * np.sin(2.1 * z + 1.1)) + np.sin(2.9 * x + 1.8 * np.sin(2.6 * y + 0.7))
        d = np.exp(-(a * a + b * b) * 6)
    elif layout == "layers":                         # shells within shells, each one rolling
        r = np.sqrt(x * x + y * y + z * z)
        w = r + 0.05 * (np.sin(5.3 * x + 1) + np.sin(4.7 * y + 2) + np.sin(5.9 * z))
        d = np.exp(-(np.sin(w * 11.0) ** 2) * 14)
    elif layout == "clumps":
        c = np.sin(7.1 * x + 1.3 * np.sin(3 * y)) * np.sin(6.3 * y + 1.3 * np.sin(3 * z)) * np.sin(6.9 * z + 1.3 * np.sin(3 * x))
        d = np.clip((c - 0.35) / 0.35, 0, 1) ** 2
    else:
        return np.ones(len(p))
    return KEEP + (1 - KEEP) * d


def field(layout, count, seed=1, radius=1200.0):
    rng = np.random.default_rng(seed)
    out = np.zeros((count, 3))
    open_ = np.arange(count)
    for _ in range(TRIES):
        v = rng.normal(size=(len(open_), 3))
        q = v / np.linalg.norm(v, axis=1, keepdims=True) * rng.random((len(open_), 1)) ** (1 / 3)
        out[open_] = q
        open_ = open_[rng.random(len(open_)) >= density(layout, q)]
        if not len(open_):
            break
    return out * radius


def laid(name, layout="even", crystal=(0, 0, 0), spacing=120, radius=1200.0):
    """Every mote's triangles in a cell, by the game's shard law."""
    count = int(round(4 / 3 * math.pi * radius ** 3 / spacing ** 3))
    p = field(layout, count, radius=radius)
    to = np.asarray(crystal, float) - p
    n = np.linalg.norm(to, axis=1)
    d = np.clip(n / radius, 0, 1)
    z = to / np.maximum(n, 1e-6)[:, None]
    up = np.where(np.abs(z[:, 1:2]) < 0.999, [[0.0, 1, 0]], [[1.0, 0, 0]])
    x = np.cross(up, z)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    F = np.stack([x, np.cross(z, x), z], 2)
    xy = d * 10 / 3 + 0.25
    size = np.column_stack([xy, xy, d * 10 + 0.25 + xy - 0.0])
    s = mesh(name)
    return (np.einsum("nij,tcj,nj->ntci", F, s, size) + p[:, None, None]).reshape(-1, 3, 3)
