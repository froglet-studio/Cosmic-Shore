"""A note held so long that it has a shape: one skin that swells and dips in five-fold order, drawn in the lines where it moves alike.

The skin crosses the room from deep hollows near the core to swellings under the wall. Where it does not move at all the loose mass has
gathered in pale ridges, as sand does on a ringing plate. Columns of standing sound run out through twelve of the swellings, and the
core rings with a higher note of its own.
"""
import math

import numpy as np

import land
import detail
import world as W

KEY = "resonance"
SEED = 257
NAME = "Resonance"
DESCRIPTION = "One long note that has taken a shape. Follow the pale ridges where nothing moves, dive through a hollow, and ride a column of standing sound out from the core."
ORIGIN = {
    "maker": "one sound, held, that shook loose mass until it lay only where the sound was still",
    "today": "mass does not move with sound, and the music of a cell touches nothing in it (ECOSYSTEM 41.3.3)",
    "needs": "a nucleus that hums, and loose mass that walks away from where the hum is strong",
}
G = (1 + 5 ** 0.5) / 2
TILT = W.frame([0.42, 0.55, 0.72], [0.6, -0.5, 0.2])
FIVES = np.array([TILT @ W.unit(np.array(v, float)) for v in ((0, 1, G), (0, 1, -G), (0, -1, G), (0, -1, -G), (1, G, 0), (1, -G, 0), (-1, G, 0), (-1, -G, 0),
                                                              (G, 0, 1), (G, 0, -1), (-G, 0, 1), (-G, 0, -1))])
MIDDLE, SWING = 775.0, 255.0


def legendre(n, x):
    return np.polynomial.legendre.legval(x, [0] * n + [1])


def tone(d, n):
    """The note of order n that has the symmetry of twelve points: n = 6, 10, 12 ... Scaled so that it stays within one."""
    d = np.atleast_2d(d)
    f = sum(legendre(n, np.clip(d @ v, -1, 1)) for v in FIVES)
    return f / PEAK[n]


PEAK = {}
_V = W.fibonacci(6000)
for _n in (6, 10, 12, 16):
    PEAK[_n] = float(np.abs(sum(legendre(_n, np.clip(_V @ v, -1, 1)) for v in FIVES)).max())


def note(d):
    return 0.62 * tone(d, 10) + 0.62 * tone(d, 6)


def skin(d):
    return MIDDLE + SWING * float(np.clip(note(d)[0], -1.15, 1.25))


def lie(d, e=0.01):
    """The way the skin faces at d."""
    u, v = W.tangent_pair(d)
    a, b = W.unit(d + u * e), W.unit(d + v * e)
    p = d * skin(d)
    return W.unit(np.cross(a * skin(a) - p, b * skin(b) - p))


def membrane(w):
    V, _F = land.ball(6)
    H = note(V)
    levels = (0.0, 0.18, -0.18, 0.38, -0.38, 0.60, -0.58, 0.84, 1.06)
    for level in levels:
        still = level == 0.0
        w.part = "still" if still else "skin"
        for i, run in enumerate(land.lines(H, level)):
            if land.span(run) < 0.16:
                continue
            r = MIDDLE + SWING * level
            C, G_, L = land.even(run, max(6, round(land.span(run) * r / 50)))
            for j, (c, g, l) in enumerate(zip(C, G_, L)):
                face = lie(c)
                if still:                                       # sand, heaped where the skin is at rest
                    w.plate(c * r, face, g, (17, 15, l * r * 0.90), W.BLUE)
                    continue
                near = int((FIVES @ c).argmax())
                strong = abs(level) > 0.4
                w.plate(c * r, face, g, (23 if strong else 30, 6, l * r * 0.88), W.TEAMS[near % 3] if level > 0 else W.TEAMS[(near + 1) % 3])


def columns(w):
    """Sound standing in a pipe: rings that swell and close again, closer together the farther out they are."""
    w.part = "column"
    for k, v in enumerate(FIVES):
        for j, h in enumerate(np.linspace(480, 1110, 19)):
            wide = 34 + 36 * abs(math.sin(math.pi * (h - 470) / 131))
            n = max(8, round(math.tau * wide / 34))
            at_rest = wide < 42
            w.ring(v * h, v, wide, 9 if at_rest else 14, 6, n, W.BLUE if at_rest else W.TEAMS[(k + 1) % 3])
        w.sow(v * 1090, v, W.BASKET)


def core(w):
    V, _F = land.ball(6)
    H = tone(V, 12)
    w.part = "core"
    for q, level in enumerate((0.0, 0.24, -0.24)):
        for run in land.lines(H, level):
            if land.span(run) < 0.12:
                continue
            C, G_, L = land.even(run, max(5, round(land.span(run) * 440 / 44)))
            for c, g, l in zip(C, G_, L):
                near = int((FIVES @ c).argmax())
                w.plate(c * (440 + (9 if q == 0 else 0)), c, g, (22 if q else 13, 6, l * 440 * 0.86), W.BLUE if q == 0 else W.TEAMS[(near + (level > 0)) % 3])


def dust(w):
    """Grains thrown up over the loudest places, still in the air: small stacks that turn."""
    w.part = "grain"
    for i, d in enumerate(W.fibonacci(120)):
        t = float(note(d)[0])
        r = skin(d) + (70 if t < 0.2 else -90) * (1 + 0.5 * math.sin(i))
        if not 480 < r < 1120 or (FIVES @ d).max() > math.cos(0.12):
            continue
        u, v = W.tangent_pair(d)
        for s in range(4):
            a = 0.6 * s + i
            w.plate(d * (r + 12 * s), d, u * math.cos(a) + v * math.sin(a), (9, 5, 24 - 4 * s), W.TEAMS[i % 3] if s % 2 else W.BLUE)


def build(w):
    columns(w)
    membrane(w)
    core(w)
    dust(w)
    for i, d in enumerate(W.fibonacci(54)):
        if (FIVES @ d).max() > math.cos(0.16):
            continue
        n = lie(d)
        w.sow(d * skin(d) + n * 10, n, (W.LEDGE, W.CLIMB, W.WATER)[i % 3])
        if i % 2:
            w.sow(d * 450, d, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, skin=W.TEAMS[0], column=W.TEAMS[2], core=W.TEAMS[1], grain=W.TEAMS[1])


def over(d, up):
    d = W.unit(d)
    return d * (skin(d) + up)


def view(a, up, b, up2, fov=84):
    a, b = TILT @ np.array(a, float), TILT @ np.array(b, float)
    p = over(a, up)
    return {"pos": p.tolist(), "target": over(b, up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "ridge": view((0.5, 0.2, 1), 90, (0.1, 0.75, 0.6), 0),
    "hollow": view((1, 1, 0.75), 190, (1, 1, 1.3), -80, 88),
    "column": {"pos": (FIVES[0] * 600 + W.tangent_pair(FIVES[0])[0] * 150).tolist(), "target": (FIVES[0] * 900).tolist(), "fov": 92, "up": W.tangent_pair(FIVES[0])[1].tolist()},
    "inside": view((0, 0.4, 1), -190, (0.7, 0.4, 0.8), -60, 90),
}
PARTS = {"nucleus": "Cello", "membrane": "Symphony", "cytoplasm": ("Sonata", "layers"), "sky": "Eclipse"}
FLORA = [
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StarMoss", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 9, "cap": 13, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Anemone", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.9},
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salp", "Space"), ("Swift", "Charge"), ("Silkmoth", "Time"), ("Ray", "Mass"), ("Glasscud", "Space"), ("Copepod", "Time"))]
HIVES = []
