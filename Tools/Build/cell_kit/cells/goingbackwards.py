"""One photograph of a tank of something cold, with everything that went through it that afternoon.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goingbackwards"
SEED = 3162
NAME = "One of Them Is Going the Wrong Way"
DESCRIPTION = "They have a tank of something very cold that is just about to boil, and it would like somebody else to start. So whatever goes through it leaves a line of bubbles, and they take the photograph, and look at it for a year. There is a big magnet on, which bends the little ones round and round until they stop. Look for the places where two spirals begin at one point with nothing leading up to it. One goes round to the left and one to the right. They are the same thing in every way except that one of them is, as far as anybody can tell, going backwards in time. Nobody has found out where it thinks it has been."
ORIGIN = {
    "maker": "very small things in a very great hurry",
    "today": "a bubble wherever one of them touched anything",
    "needs": "curls that close on themselves as they run out of go",
}
G0 = 456.0
H = W.frame([0.30, 0.52, 0.80], [-0.24, 0.86, -0.45])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS



def track(w, P, wide, hue, gap=1):
    """A ribbon of flat bubbles along a path, standing on edge to the curl."""
    for i in range(0, len(P) - 1, gap):
        v = P[i + 1] - P[i]
        c = (P[i] + P[i + 1]) / 2
        r = np.linalg.norm(c)
        if r < G0 + 22 or r > 1108:
            continue
        n = np.cross(v, AXIS)
        if np.linalg.norm(n) < 1e-6:
            n = X
        w.plate(c, n, v, (wide * (1 - 0.35 * i / len(P)), 10, np.linalg.norm(v) * 0.92), hue)


AXIS = Y                          # which way the magnet points


def curl(p, v, r0, way, rise, turns=3.6, step=30.0):
    """Tighter and tighter as it slows, and always drifting along the magnet."""
    flat = W.unit(v - AXIS * (v @ AXIS))
    side = np.cross(AXIS, flat) * way
    c = p + side * r0
    P, q, r = [p], 0.0, r0
    a0 = -side
    while q < math.tau * turns and r > 11:
        q += min(0.5, max(step * r / r0, 15) / r)
        r = r0 * (1 - q / (math.tau * turns)) ** 0.8
        o = a0 * math.cos(q) + flat * math.sin(q)
        # the centre moves so that the outside of each turn stays on the last
        P.append(c + o * r + AXIS * rise * q / math.tau * (1 - 0.35 * q / (math.tau * turns)) + side * 0.18 * (r0 - r))
    return np.array(P)


PAIRS = (                          # where, which way it was going, how big, how steep
    ((-700, -120, 480), (1.0, 0.0, 0.25), 235, 118), ((640, 250, 480), (-0.3, 0.0, -1.0), 205, -122),
    ((60, 640, 330), (0.9, 0.0, 0.5), 215, 72), ((-330, -650, -240), (-0.4, 0.0, 1.0), 225, -78),
    ((330, -330, -760), (-1.0, 0.0, 0.2), 215, 112), ((-690, 380, -390), (0.7, 0.0, -0.7), 190, 96),
)


def pairs(w):
    for k, (p, v, r, rise) in enumerate(PAIRS):
        p, v = np.array(p, float), W.unit(np.array(v, float))
        w.part = "pair"
        for way, hue in ((1, A), (-1, C)):
            track(w, curl(p + AXIS * 4 * way, v, r * (1.0 if way > 0 else 0.86), way, rise * way), 40, hue)
        w.part = "vertex"
        s = np.cross(AXIS, v)
        for j in range(5):
            a = math.tau * j / 5
            o = s * math.cos(a) + AXIS * math.sin(a)
            w.plate(p - v * 26 + o * 21, o, np.cross(v, o), (15, 9, 26), B)


def beam(w):
    """What was sent in on purpose: eleven, side by side, hardly bending at all."""
    w.part = "beam"
    for k in range(11):
        z = (k - 5) * 62.0
        y = 515 + 26 * math.sin(2.1 * k) + 30 * (abs(k - 5) < 3) if k % 2 else -(515 + 30 * (abs(k - 5) < 3))
        t = np.linspace(-1080, 1080, 58)
        P = np.stack([t, np.full_like(t, y), z + 0.00016 * (t + 1080) ** 2 * (1 if k % 2 else -1) * 0.35], 1)
        track(w, P, 22, B if k % 3 else W.BLUE)
    w.part = "hit"                                                # and the one that hit something
    for h, (c, sign) in enumerate(((np.array([120.0, 575, 40]), 1), (np.array([-160.0, -580, -30]), -1))):
        for j in range(11):
            a = math.tau * j / 11 + 0.2
            v = W.unit(X * 0.75 + Z * math.cos(a) * 0.75 + Y * sign * (0.55 + 0.5 * math.sin(a)))
            bend = 0.0007 * (1 if j % 2 else -1) * (1 + j % 3)
            P, p = [c], c
            for g in range(20):
                v = W.unit(v + np.cross(AXIS, v) * bend * 34)
                p = p + v * 34
                P.append(p)
            track(w, np.array(P), 26, (B, A, B, C)[j % 4])
        for d in W.fibonacci(14):
            d = np.asarray(d, float)
            w.plate(c + d * 27, d, W.tangent_pair(d)[0], (19, 10, 19), C)


def strays(w):
    """Small ones knocked loose, that went round twice and gave up."""
    w.part = "stray"
    for k in range(26):
        d = np.asarray(W.fibonacci(26)[k], float)
        p = d * (610 + 330 * ((k * 0.618) % 1))
        track(w, curl(p, W.unit(np.cross(d, AXIS + X * 0.1)), 40 + 26 * (k % 3), 1 if k % 3 else -1, 16, 2.4, 22), 17, W.BLUE if k % 4 else B)


def crosses(w):
    """Marks on the glass, to measure from."""
    w.part = "cross"
    for d in W.fibonacci(22):
        d = np.asarray(d, float)
        s, f = W.tangent_pair(d)
        for g in (-1, 1):
            w.plate(d * 1096 + s * 27 * g, d, s, (13, 8, 46), W.BLUE)
            w.plate(d * 1096 + f * 27 * g, d, f, (13, 8, 46), W.BLUE)


def cast(w):
    """The people who have to look at it for a year."""
    w.part = "people"
    for k, d in enumerate(W.fibonacci(13)):
        d = np.asarray(d, float)
        if abs(d @ Y) > 0.92:
            continue
        s, f = W.tangent_pair(d)
        aim = s * math.cos(2 * k) + f * math.sin(2 * k)
        person(w, d * (G0 + 4), d, aim, W.BLUE, (A, B, C)[k % 3], ((2.4, 0.3), (1.3, 1.3), (0.3, 2.9))[k % 3], 1.15)
        c = d * (G0 + 66) + W.unit(aim - d * (aim @ d)) * 38
        w.plate(c, W.unit(aim) - d * 0.8, d, (30, 5, 38), (C, A, B)[k % 3])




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """The photograph of it, ruled in squares."""
    ball(w, 36, 13, lambda lat, q: ((B, 4) if int(q / (math.tau / 36)) % 6 == 0 and abs(lat) < 1.2 or abs(abs(lat) - 0.55) < 0.06 else (W.BLUE, 0)))


def build(w):
    cast(w)
    pairs(w)
    beam(w)
    strays(w)
    crosses(w)
    core(w)
    land.first(w, "people", "vertex", "pair", "hit", "beam", "stray", "cross", "core")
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




_p = [np.array(p, float) for p, v, r, h in PAIRS]
SHOTS = {
    "whole": look(Y * 420 + Z * 960 + X * 130, X * 0, 112, Y),
    "pair": look(_p[0] * 0.92 - X * 250 + Y * 330 + Z * 60, _p[0] + X * 120, 98, Y),
    "inside": look(_p[1] - Z * 160 + X * 190 + Y * 60, _p[1] - Z * 150 + X * 170 - Y * 300, 108, Z),
    "hit": look(-X * 420 + Y * 800 + Z * 190, X * 330 + Y * 640, 100, Y),
    "beam": look(-X * 960 + Y * 560 + Z * 60, X * 200 + Y * 540, 100, Y),
    "above": look(Y * 1060 + X * 200, -Z * 160, 112, X),
}
PARTS = {"nucleus": "Ladder", "membrane": "Snails", "cytoplasm": ("Rod", "layers"), "sky": "Letter"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Mass", 2), ("YetiCrab", "Space", 4), ("Siskin", "Charge", 4), ("Saiga", "Time", 4), ("StarMole", "Charge", 4))]
HIVES = []
