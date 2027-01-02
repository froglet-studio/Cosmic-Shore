"""Striped hills: every layer of the ground a different colour, and rain has cut through all of them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "coloureditin"
SEED = 3193
NAME = "Somebody Has Coloured Them In"
DESCRIPTION = "It used to be the bottom of a lake, and then a forest, and then a lake again, and then ash, and each of them left a layer, and no two of them left the same colour. Then it was all pushed up and the rain got at it. That is what it says on the board. It does not look like that. It looks as if somebody small was left alone here for an afternoon with a very large box of crayons and has gone round every hill, keeping carefully inside the lines. Fly up a gully and see all the stripes go by. The crayons are still lying about, as a matter of fact, and one of them has had its paper picked off."
ORIGIN = {
    "maker": "nine kinds of mud, laid down one at a time",
    "today": "soft hills with nothing growing on them to hide the stripes",
    "needs": "rain, a little, and then a long time without any",
}
G0 = 456.0
H = W.frame([0.42, 0.52, 0.74], [-0.30, 0.84, -0.46])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

_big, _small = land.noise(3193, 3.3), land.noise(77, 9.5)
LEVELS = 21
TALL = 430.0


def high(d):
    """Sharp crests with round feet, and small gullies down their sides."""
    d = np.asarray(d, float)
    n = _big(d)
    crest = np.clip(1.08 - np.abs(n) * 0.95, 0, 1.2) ** 1.7
    return np.clip(crest * (0.88 + 0.13 * _small(d)) , 0, 1.15)


def slope(d, u):
    """How steep it is, going the way u."""
    e = 0.012
    return (high(W.unit(d + u * e)) - high(W.unit(d - u * e))) / (2 * e)


STRIPES = "bcacbbacabcbacacbabcab"


def hills(w):
    V, _F = land.ball()
    H = high(V)
    w.part = "stripe"
    for k in range(LEVELS):
        at = 0.045 + (k + 0.5) / LEVELS * 0.98
        r = G0 + 14 + TALL * at
        rise = TALL * 0.98 / LEVELS
        for run in land.lines(H, at):
            long = land.span(run) * r
            if long < 70:
                continue
            mid, go, size = land.even(run, max(3, round(long / 46)))
            for d, v, s in zip(mid, go, size):
                u = np.cross(d, v)
                g = float(slope(d, u))
                if g < 0:
                    u, g = -u, -g
                g = g * TALL / r                                  # up per along
                run_ = min(58.0, rise / max(g, 0.15))
                up = W.unit(u * run_ + d * rise)
                n = W.unit(np.cross(v, up))
                n = n if n @ d > 0 else -n
                letter = STRIPES[k % len(STRIPES)]
                hue = {"a": A, "b": W.BLUE, "c": C}[letter] if k % 6 != 4 else B
                w.plate(d * r, n, v, (min(66.0, math.hypot(run_, rise) * 0.94), 13, s * r * 1.02), hue)


def ground(d):
    return G0 + 18 + TALL * float(high(d))


def crayons(w):
    """Longer than a bus, each lying where it was dropped."""
    crest = [d for d in np.asarray(W.fibonacci(400), float) if 0.70 < high(d) < 0.95]
    spots = []
    for d in crest:
        if all(d @ e < 0.45 for e in spots):
            spots.append(d)
        if len(spots) == 7:
            break
    for k, d in enumerate(spots):
        s, f = W.tangent_pair(d)
        a = 2.1 * k
        v = s * math.cos(a) + f * math.sin(a)
        v = W.unit(v + d * 0.55)
        x = W.unit(np.cross(v, d))
        y = np.cross(v, x)
        r = 27.0
        c = d * (ground(d) + 70)
        hue = (C, A, B)[k % 3]
        w.part = "crayon"
        for g in range(9):
            for j in range(8):
                q = math.tau * j / 8
                o = x * math.cos(q) + y * math.sin(q)
                band = g in (1, 6)
                bare = k == 0 and g > 4
                w.plate(c + v * (g - 4) * 31 + o * (r - 5 * bare), o, v, (math.tau * r / 8 * (0.96 - 0.16 * bare), 7, 29), W.BLUE if band and not bare else hue)
        for g in range(4):
            q0 = r * (0.80 - 0.21 * g)
            for j in range(6):
                q = math.tau * j / 6
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + v * (144 + 15 * g) + o * q0, o + v * 0.7, v - o * 0.7, (max(7, q0 * 1.0), 7, 18), hue)
        w.part = "people"
        for z in (-1, 1):                                         # and those who are carrying on with it
            e = W.unit(d + s * 0.13 * z + f * 0.06)
            person(w, e * (ground(e) + 6), e, s * -z, (A, B, C)[(k + z) % 3], (B, C, A)[(k + z) % 3], ((1.4, 1.4), (2.5, 0.4))[z > 0], 1.05)


def beds_(w):
    k = 0
    for d in np.asarray(W.fibonacci(420), float):
        if high(d) < 0.16:
            w.sow(d * (G0 + 6), d, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
            k += 1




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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    crayons(w)
    hills(w)
    core(w)
    land.first(w, "people", "crayon", "stripe", "core")
    beds_(w)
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




_low = [d for d in np.asarray(W.fibonacci(900), float) if high(d) < 0.10]
def valley(k, fov=104):
    """From the floor of a gully, looking along it."""
    d = _low[k % len(_low)]
    s, f = W.tangent_pair(d)
    way = max((s * math.cos(q) + f * math.sin(q) for q in np.linspace(0, math.tau, 24)), key=lambda e: -sum(float(high(W.unit(d + e * t))) for t in (0.15, 0.3, 0.45)))
    return look(d * 545 - way * 40, W.unit(d + way * 0.8) * 640, fov, d)


SHOTS = {
    "whole": look(X * 760 + Y * 560 + Z * 560, X * 0, 108, Y),
    "gully": valley(5),
    "gully2": valley(len(_low) // 2),
    "crest": look(-Z * 960 + Y * 330 + X * 90, -Z * 560 - Y * 260 + X * 300, 104, Y),
    "low": valley(len(_low) - 9, 108),
    "over": look(-X * 860 - Y * 420, -X * 420 + Z * 460, 104, Y),
}
PARTS = {"nucleus": "Agate", "membrane": "Strata", "cytoplasm": ("Playroom", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Symphysodon", "Mass", 4), ("Tapejara", "Space", 2), ("Beaver", "Time", 2), ("Hydrochoerus", "Charge", 4), ("Yi", "Space", 4))]
HIVES = []
