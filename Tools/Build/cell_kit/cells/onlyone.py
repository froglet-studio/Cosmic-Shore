"""A fingertip, and the only one like it there has ever been.

The ridges come up before birth. The skin underneath grows faster than the skin on top, so it buckles, and it buckles in rings round three pads that are
already going down. Where the rings of one meet the rings of another there is a corner with three sides that nobody planned. Along every crest is a row of
pores. Across it all runs one straight line, from a bread knife, forty years ago, and the ridges on either side of it never quite met again.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyone"
SEED = 983
NAME = "Only One of These"
DESCRIPTION = "The tip of a finger, as wide as the world. Its ridges run in rings round three whorls, with a valley between each pair, and sweat stands on the crests. One old scar cuts straight across them all. Ride a valley round and round, or take the scar."
ORIGIN = {
    "maker": "a hand that was still growing, and skin that had nowhere to go but up",
    "today": "every cell of a kind is built the same, prism for prism",
    "needs": "a cell that comes up a little differently each time it is made, and is known by it",
}
DROP, SIDE, CREST = W.TEAMS
CREST_AT, GAP = 985.0, 0.172                                               # the print faces in, so that you are inside it
WHORLS = np.array([W.unit(np.array(v, float)) for v in ((0.55, 0.62, 0.72), (-0.95, 0.10, 0.10), (0.35, -0.86, -0.42))])
CUT = W.unit(np.array([0.50, -0.36, 0.79]))                               # the scar is the great circle square to this
TURN = 0.62


def lift(d):
    """How many ridges out from the nearest whorl a direction is. The rings of a whorl are drawn out one way, and they blend where they meet."""
    out = []
    for i, c in enumerate(WHORLS):
        x, y = W.tangent_pair(c)
        a = 0.9 * i + TURN
        u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        far = np.arccos(np.clip(d @ c, -1, 1))
        e, f = d @ u, d @ v
        k = np.sqrt((1.22 * e * e + 0.80 * f * f) / np.maximum(e * e + f * f, 1e-9))
        out.append(far * k)
    out = np.array(out)
    soft = -np.log(np.exp(-out * 7.0).sum(0)) / 7.0
    wave = 0.035 * np.sin(5 * d[..., 0] + 3 * d[..., 1]) + 0.03 * np.sin(6 * d[..., 2] - 4 * d[..., 0])
    slip = 0.055 * np.tanh((d @ CUT) * 60)                                # one side of the scar healed a little higher than the other
    return (soft + wave + slip) / GAP


def slope(d):
    x, y = W.tangent_pair(d)
    h = 0.004
    g = np.array([lift(W.unit(d + v * h)) - lift(W.unit(d - v * h)) for v in (x, y)]) / (2 * h)
    return x * g[0] + y * g[1]


def ridges():
    """Every ridge as a line of directions, found by walking along the places where `lift` is a whole number and a half."""
    seeds = W.fibonacci(2600)
    levels = lift(seeds)
    out = []
    step = 0.060
    for lv in np.arange(math.floor(levels.min()) + 0.5, levels.max(), 1.0):
        near = seeds[np.abs(levels - lv) < 0.22]
        here = np.zeros((0, 3))
        for d in near:
            for _ in range(4):
                g = slope(d)
                d = W.unit(d - g * (lift(d) - lv) / max(g @ g, 1e-6))
            if abs(lift(d) - lv) > 0.05 or (len(here) and (here @ d).max() > math.cos(0.075)):
                continue
            line = [d]
            for way in (1, -1):
                p, side = d, []
                for _ in range(260):
                    g = slope(p)
                    if np.linalg.norm(g) < 0.9:
                        break
                    q = W.unit(p + W.unit(np.cross(p, g)) * way * step)
                    q = W.unit(q - g * (lift(q) - lv) / max(g @ g, 0.8))
                    if len(side) > 8 and (np.array(side[:-6]) @ q).max() > math.cos(step * 0.55):    # gone round a ring that never meets its start
                        break
                    side.append(q)
                    p = q
                    if len(side) > 4 and q @ d > math.cos(step * 0.95):
                        break
                if way == 1:
                    shut = len(side) > 4 and side[-1] @ d > math.cos(step * 0.95)
                    line = line + side + ([d] if shut else [])
                    if shut:
                        break
                else:
                    line = side[::-1] + line
            line = np.array(line)
            here = np.concatenate([here, line])
            if len(line) > 3:
                out.append(line)
    return out


RIDGES = ridges()


def build(w):
    rng = w.rng
    crest = []
    for n, line in enumerate(RIDGES):
        pts = np.asarray(W.resample(line * CREST_AT, 76))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            g = b - a
            long = np.linalg.norm(g)
            u = W.unit(a + b)
            if abs(u @ CUT) < 0.062:                                      # the scar goes through everything
                continue
            t = g / long
            s = np.cross(t, u)
            w.part = "crest"
            for e in (-1, 1):
                w.plate(u * (CREST_AT - 2) + s * e * 15, W.unit(-u + s * e * 0.5), t, (29, 8, long * 0.96), W.BLUE if (i + n) % 9 == 4 else CREST)
            for e in (-1, 1):
                for m in range(2):
                    w.part = ("side", "root")[m]                          # the living skin is underneath
                    r = CREST_AT + 26 + 50 * m
                    out = 33 + 6 * m
                    w.plate(u * r + s * e * out, W.unit(s * e - u * 0.14), t, (47, 5, long * 0.95), W.BLUE if m == 1 and (i + n) % 4 == 0 else (SIDE, DROP)[m])
            if i % 4 == n % 4:
                crest.append((u, t, s))
    w.part = "scar"                                                       # new skin, smooth and tight, laid down along the cut
    x, y = W.tangent_pair(CUT)
    n = 92
    for i in range(n):
        q = math.tau * i / n
        u = x * math.cos(q) + y * math.sin(q)
        t = -x * math.sin(q) + y * math.cos(q)
        if i % 4 == 0:
            for e in (-1, 1):
                w.plate(W.unit(u + CUT * e * 0.052) * (CREST_AT + 92), W.unit(CUT * -e - u * 0.5), t, (30, 6, 150), W.BLUE)
        if i % 6 == 3:
            w.plate(u * (CREST_AT - 16), u, CUT, (30, 8, 150), DROP)            # and the marks of the stitches
    w.part = "drop"
    order = rng.permutation(len(crest))
    for k, i in enumerate(order[:150]):
        u, t, s = crest[i]
        r = 17 + 13 * rng.random() ** 2
        c = u * (CREST_AT - 16 - r * 0.8)
        for o in W.fibonacci(12):
            if o @ u > 0.75:
                continue
            a, _b = W.tangent_pair(o)
            w.plate(c + o * r * 0.92, o, a, (r * 0.88, r * 0.18, r * 0.88), W.BLUE if o @ u < -0.85 else DROP)
    for i in order[150:235]:                                              # and some that have let go
        u, t, s = crest[i]
        c, r = u * (560 + 340 * rng.random()), 15 + 9 * rng.random()
        for o in W.fibonacci(8):
            a, _b = W.tangent_pair(o)
            w.plate(c + o * r * 0.92, o, a, (r * 1.02, r * 0.2, r * 1.02), DROP)
    for k in range(24):
        u, t, s = crest[order[-1 - k]]
        w.sow(u * (CREST_AT - 10), -u, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "drop", "crest")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_x, _y = W.tangent_pair(CUT)
_t = W.tangent_pair(WHORLS[0])[0]
_v = W.unit(WHORLS[1] + W.tangent_pair(WHORLS[1])[0] * 0.33)
SHOTS = {
    "whole": eye(W.unit(-WHORLS[0] + _t * 0.75) * 900, W.unit(WHORLS[0] - _t * 0.10) * 700, 108),
    "whorl": eye(WHORLS[1] * 430 + _t * 60, WHORLS[1] * 1000, 112),
    "scar": eye(_x * 900, W.unit(_x + _y * 0.7) * 1010, 100, -_x),
    "valley": eye(W.unit(_v + 0.045 * W.tangent_pair(WHORLS[1])[0]) * 1000, W.unit(WHORLS[1] + W.tangent_pair(WHORLS[1])[1] * 0.42) * 1010, 104, -_v),
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Dust", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Isopod", "Mass"), ("Plume", "Time"))]
HIVES = []
