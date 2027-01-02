"""One wall that has two sides, two mazes, and no way from the one to the other.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "samewall"
SEED = 3220
NAME = "They Live on Either Side of It"
DESCRIPTION = "There is only one wall in here. It has no edges and no corners and it goes everywhere, and there is a maze on this side of it and a maze on that side of it, the same shape and just as big, and no door between them. You can fly for a week in the one and never see the other. The one on the orange side has started singing in the evenings, because it sounds so good. The one on the blue side has noticed that the wall sings. They have both put their hand on it, in the same place, twice. Butterflies make their green out of this, only very much smaller, and nobody has ever told them how. Fly in through any hole you like, but do look what colour the wall is first."
ORIGIN = {
    "maker": "a skin that has settled wherever it is pulled the least",
    "today": "one sheet that cuts all the room there is into two halves",
    "needs": "a wall with nothing in it that is straight",
}
G0 = 456.0
CELL = 560.0                      # how far before it begins again
H = W.frame([0.36, 0.74, 0.57], [0.80, -0.55, 0.21])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

K = math.tau / CELL
OFF = np.array([0.6, 1.3, 2.2])


def gyroid(p):
    q = np.asarray(p, float) * K + OFF
    s, c = np.sin(q), np.cos(q)
    return s[..., 0] * c[..., 1] + s[..., 1] * c[..., 2] + s[..., 2] * c[..., 0]


def lean(p):
    q = np.asarray(p, float) * K + OFF
    s, c = np.sin(q), np.cos(q)
    return np.array([c[0] * c[1] - s[2] * s[0], c[1] * c[2] - s[0] * s[1], c[2] * c[0] - s[1] * s[2]])


def wall(w):
    """Laid in courses, each of them where the wall cuts one round sheet of air."""
    V, _F = land.ball()
    step = 62.0
    for k in range(10):
        r = 508 + step * k
        for i, run in enumerate(land.lines(gyroid(V * r), 0.0)):
            long = land.span(run) * r
            if long < 90:
                continue
            mid, go, size = land.even(run, max(4, round(long / 77)))
            for j, (d, v, s) in enumerate(zip(mid, go, size)):
                p = d * r
                n = W.unit(lean(p))
                v = W.unit(v - n * (v @ n))
                rise = np.linalg.norm(np.cross(n, d))             # one when it stands up, nothing when it lies flat
                wide = min(132.0, step / max(rise, 0.2) * 0.95)
                for z, part, hue in ((1, "orange", (C, B, C, B, C)[k % 5]), (-1, "blue", (A, W.BLUE, A, A, W.BLUE)[k % 5])):
                    w.part = part
                    w.plate(p + n * z * 7.5, n, v, (wide, 8, s * r * 0.96), hue)


def sides():
    """The place on the wall where the two of them stand, and which way is through it."""
    best = None
    for d in np.asarray(W.fibonacci(3000), float):
        for r in (700.0, 740.0, 780.0):
            p = d * r
            f = abs(float(gyroid(p)))
            if f < 0.05:
                n = W.unit(lean(p))
                flat = abs(n @ d)
                if best is None or flat < best[0]:
                    best = (flat, p, n, d)
    return best[1:]


P0, N0, D0 = sides()


def two(w):
    """Both of them, leaning on it, back to back."""
    f = W.unit(N0 - D0 * (N0 @ D0))
    s = np.cross(D0, f)
    for z, hue, hat in ((1, B, A), (-1, C, B)):
        c = P0 + f * z * 74 - D0 * 60
        w.part = "people"
        person(w, c, D0, -f * z, hue, hat, (1.55, 0.3), 1.35)
        w.part = "ledge"                                          # something to sit out on
        for x in (-1, 0, 1):
            w.plate(c - D0 * 8 + s * x * 42, D0, s, (92, 10, 40), W.BLUE if x else hue)
        w.part = "pot"
        q = c + s * 52
        for j in range(6):
            a = math.tau * j / 6
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(q + o * 11 + D0 * 14, o, D0, (11, 4, 24), C if z < 0 else A)
            w.plate(q + o * 14 + D0 * 44, o - D0 * 0.4, D0 + o * 0.6, (12, 4, 34), A if z < 0 else B)


def lamps(w):
    """One in every room, orange in the orange ones and blue in the blue."""
    w.part = "lamp"
    out = []
    for d in np.asarray(W.fibonacci(900), float):
        for r in (590.0, 760.0, 930.0):
            p = d * r
            g = float(gyroid(p))
            if abs(g) > 1.42 and all(np.linalg.norm(p - q) > 190 for q in out):
                out.append(p)
                u = W.unit(p)
                for e in W.fibonacci(14):
                    e = np.asarray(e, float)
                    w.plate(p + e * 15, e, W.tangent_pair(e)[0], (12, 5, 12), (C if g > 0 else A))
                w.plate(p + u * 38, W.tangent_pair(u)[0], u, (5, 5, 40), B)




def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 34, 12, lambda lat, q: ((C, 0) if gyroid((Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)) * 480) > 0.9 else (W.BLUE, 0)))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    two(w)
    lamps(w)
    wall(w)
    core(w)
    land.first(w, "people", "pot", "ledge", "lamp", "orange", "blue", "core")
    beds(w, G0 - 4)
    room.open_starts(w)




def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




_f = W.unit(N0 - D0 * (N0 @ D0))
_s = np.cross(D0, _f)


def rooms(sign, count):
    out = []
    for d in np.asarray(W.fibonacci(900), float):
        for r in (640.0, 800.0, 940.0):
            if float(gyroid(d * r)) * sign > 1.40 and all(np.linalg.norm(d * r - q) > 320 for q in out):
                out.append(d * r)
    return out[:count]


_o, _b = rooms(1, 5), rooms(-1, 5)
SHOTS = {
    "whole": look(Y * 1130 + X * 150, X * 40, 108, Z),
    "two": look(P0 + _s * 250 + D0 * 60 + _f * 20, P0 - _s * 60, 100, D0),
    "orange": look(_o[1] + W.unit(_o[1]) * 40, _o[1] + W.tangent_pair(W.unit(_o[1]))[0] * 200, 112, W.unit(_o[1])),
    "blue": look(_b[1] + W.unit(_b[1]) * 40, _b[1] + W.tangent_pair(W.unit(_b[1]))[1] * 200, 112, W.unit(_b[1])),
    "orange2": look(_o[3] * 1.05, _o[3] * 0.8 - W.tangent_pair(W.unit(_o[3]))[1] * 240, 112, W.unit(_o[3])),
    "near": look(X * 900 + Z * 640, X * 300 - Z * 100, 104, Y),
}
PARTS = {"nucleus": "Signposts", "membrane": "Hands", "cytoplasm": ("Redrag", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("PeacockSpider", "Time", 4), ("Opisthocomus", "Space", 4), ("Centrocercus", "Charge", 4), ("Toucan", "Time", 4))]
HIVES = []
