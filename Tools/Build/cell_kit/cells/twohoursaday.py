"""A lighthouse being built on a rock that is only there for two hours a day.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twohoursaday"
SEED = 4230
NAME = "You Have Got Until Twenty to Four"
DESCRIPTION = "A lighthouse being built on a rock that is only there for two hours a day. The rest of the time it is sea. They row out, and they put on one stone, and each one is cut like a piece of a puzzle so that it can't be pulled out again. Then somebody shouts and they pick up the anvil and run. The blacksmith's fire has gone out four times this morning. One of the boats has just come loose, and there are thirty-two of them and two boats."
ORIGIN = {
    "maker": "a rock that had sunk forty ships",
    "today": "stones, cut like a puzzle",
    "needs": "the tide to be late, for once",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


TOPS = 64.0


def out(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def shore(d):
    return d @ UP < -0.42 + 0.06 * math.sin(4 * math.atan2(d @ S, d @ F))


def rise(d):
    r = out(d)
    if r < 0.62:
        a = math.atan2(d @ S, d @ F)
        edge = 0.44 + 0.05 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)
        k = min(1.0, max(0.0, (edge + 0.10 - r) / 0.12))
        return R - 6 + (TOPS + 6) * k * k * (3 - 2 * k) + 4 * math.sin(23 * d @ F) * k
    if shore(d):
        return R + 26 + 8 * math.sin(7 * d @ F + 4 * d @ S)
    return R - 8 + 15 * math.sin(8 * d @ F + 3 * d @ S) + 9 * math.sin(10 * d @ S - 5 * d @ UP)


def course(w, c, u, r, n, hue, half=1.0, off=0.0, lid=1, part="stone"):
    # every one holds on to the next one
    a, b = W.tangent_pair(u)
    for i in range(n):
        if (i + 0.5) / n > half:
            break
        g = math.tau * (i + off) / n
        o = a * math.cos(g) + b * math.sin(g)
        t = np.cross(u, o)
        w.part = part
        long = math.tau * r / n
        w.plate(c + o * r + u * 17, W.unit(o + u * 0.10), t, (33, 13, long * 0.93), hue[i % len(hue)])
        if lid:
            w.plate(c + o * (r - 27) + u * 31, u, t, (40, 8, long * 0.76), hue[(i + 1) % len(hue)])
            w.plate(c + o * (r - 66) + u * 31, u, t, (30, 8, long * (0.70 if i % 2 else 0.34)), hue[i % len(hue)])


def tower(w):
    base = UP * (R + TOPS + 4)
    rs = (150, 137, 127, 119, 113)
    for h in range(5):
        course(w, base + UP * 35 * h, UP, rs[h], 18, (C, W.BLUE) if h % 2 else (C, C, B), 0.62 if h == 4 else 1.0, 0.5 * (h % 2), 1 if h >= 3 else 0)
    # three legs, and one stone
    top = base + UP * 420 + F * 30
    w.part = "crane"
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        foot = base + (F * math.cos(a) + S * math.sin(a)) * 212 - UP * 2
        v = top - foot
        for j in range(6):
            stick(w, foot + v * j / 6, foot + v * (j + 1) / 6, 12, 12, B if j % 2 else A)
    for j in range(4):
        stick(w, top - UP * 38 * j, top - UP * 38 * (j + 1), 6, 6, W.BLUE)
    s0 = top - UP * 176
    w.part = "swinging"
    for o, g, z in ((F, S, 62), (-F, S, 62), (S, F, 48), (-S, F, 48), (UP, F, 60), (-UP, F, 60)):
        w.plate(s0 + o * (24 if o @ UP == 0 else 18), o, g, (34 if o @ UP == 0 else 48, 8, z * 0.8), C)
    person(w, base + UP * 172 + F * 78 - S * 40, UP, W.unit(-F + S), A, B, (2.7, 2.5), 0.86)
    for i in range(5):
        a = 2.6 + 0.42 * i
        person(w, base + UP * 140 + (F * math.cos(a) + S * math.sin(a)) * 74, UP, W.unit(F * 0.8 + S * math.sin(i)), (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (1.6, 1.6) if i % 2 else (2.5, 0.6), 0.76)


def rock(w):
    # pick up the anvil and run
    for i in range(16):
        a = math.tau * i / 16 + 0.17
        d = spot(a, 0.43 + 0.02 * (i % 2))
        f = turned(d, (F * math.cos(a) + S * math.sin(a)) if i % 4 else UP)
        person(w, d * (rise(d) + 6), d, f, (B, A, W.BLUE)[i % 3], (A, W.BLUE, B)[i % 3], ((0.4, 0.4), (2.6, 2.6), (1.4, 1.4), (0.3, 2.4))[i % 4], 0.74)
    d = spot(0.75, 0.405)
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    w.part = "anvil"
    w.plate(c + d * 14, d, f, (22, 26, 26), B)
    w.plate(c + d * 33, d, f, (20, 11, 48), A)
    w.part = "fire"
    e = c + s * 56
    hoop(w, e + d * 16, d, f, 20, 6, 30, 8, (B,), -0.2)
    for j in range(5):
        o = f * math.cos(1.3 * j) + s * math.sin(1.3 * j)
        w.plate(e + d * (48 + 5 * (j % 2)) + o * 8, W.unit(o + d * 0.2), W.unit(d - o * 0.2), (14, 6, 36), C)
    w.part = "smoke"
    for j in range(7):
        p = e + d * (92 + 26 * j) + f * (4 * j * j) + s * 12 * math.sin(j)
        hoop(w, p, W.unit(d + f * 0.15 * j), f, 11 + 4 * j, 5, 22, 6, (W.BLUE,), 0.2)


def boat(w, c, d, f, hue, trim, n):
    s = np.cross(d, f)
    w.part = "boat"
    for i in range(6):
        r = (13, 25, 30, 29, 21, 8)[i]
        for m in (-1, 1):
            w.plate(c + f * (i - 2.5) * 33 + s * m * r + d * 17, W.unit(s * m - d * 0.4 + f * 0.16 * (i - 2.5)), W.unit(f - s * m * 0.16 * (i - 2.5)), (31, 8, 33), hue)
        if 0 < i < 5:
            w.plate(c + f * (i - 2.5) * 33 + d * 7, d, f, (r * 1.5, 7, 32), W.BLUE)
    for i in range(n):
        e = c + f * (i - (n - 1) / 2) * 42 + d * 16
        person(w, e, d, -f, trim, hue, (1.2, 1.2), 0.62)
        w.part = "oar"
        for m in (-1, 1):
            stick(w, e + d * 32 + s * m * 22, e + s * m * 92 - d * 16, 7, 7, trim)


def boats(w):
    d = spot(2.6, 0.80)
    boat(w, d * (rise(d) + 4), d, turned(d, UP), A, C, 3)
    d = spot(-0.7, 0.98)                                          # come back. Come back
    boat(w, d * (rise(d) + 4), d, W.unit(turned(d, F + S * 0.4)), B, C, 0)
    for q, (a, r) in enumerate(((1.4, 1.2), (4.0, 1.35))):        # the one with the stones on
        d = spot(a, r)
        f = turned(d, np.cross(d, UP))
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "ship"
        for i in range(8):
            r2 = (30, 38, 41, 42, 41, 36, 26, 10)[i]
            for m in (-1, 1):
                for h in range(2):
                    w.plate(c + f * (i - 3.5) * 39 + s * m * (r2 + 5 * h) + d * (12 + 32 * h), W.unit(s * m - d * 0.2 + f * 0.1 * max(0, i - 4)), W.unit(f - s * m * 0.1 * max(0, i - 4)), (31, 9, 38), (C, A)[q] if h else B)
            w.plate(c + f * (i - 3.5) * 39 + d * 38, d, f, (r2 * 1.7, 7, 38), W.BLUE)
        for x in (-70, 62):
            w.part = "mast"
            for h in range(4):
                w.plate(c + f * x + d * (68 + 54 * h), f, d, (12, 12, 52), B)
            w.part = "sail"
            for h in range(3):
                for m in (-1, 1):
                    w.plate(c + f * (x + 14) + s * m * (29 - 5 * h) + d * (104 + 50 * h), W.unit(f + d * 0.2 - s * m * 0.2), s, (47, 7, 54 - 10 * h), W.BLUE if h % 2 else (A, C)[q])


def yard(w):
    # they put it all together over here first, to see if it fits
    for q in range(9):
        a = math.tau * q / 8
        d = -UP if q == 8 else W.unit(-UP * 0.72 + F * math.cos(a) * 0.62 + S * math.sin(a) * 0.62)
        c = d * (rise(d) + 6)
        r = 104 if q == 8 else 84 - 4 * (q % 4)
        course(w, c, d, r, 14 if q == 8 else 11, (C, W.BLUE) if q % 2 else (C, B), 1.0, 0.0, 1, "spare")
        if q < 8:
            p = W.unit(d + W.unit(-UP - d * (-UP @ d)) * 0.24)
            person(w, p * (rise(p) + 5), p, turned(p, d - p), (A, B)[q % 2], W.BLUE, (0.4, 1.5), 0.8)

    def paint(d, i, h):
        if out(d) < 0.60 and rise(d) > R + 14:
            return ("rock", B if (i + h) % 3 else W.BLUE, False, 0)
        if shore(d):
            return ("sand", W.BLUE if (i + h) % 2 else C, (i + 2 * h) % 3 == 0, 0)
        k = math.sin(8 * d @ F + 3 * d @ S) + 0.6 * math.sin(10 * d @ S - 5 * d @ UP)
        return ("sea", A if k > 0.9 else B if k < -1.0 else W.BLUE, (i + 2 * h) % 4 == 0 and out(d) > 0.9, 0)
    ground(w, rise, 50, paint)
    w.part = "foam"
    for i in range(34):
        a = math.tau * i / 34
        d = spot(a, 0.63 + 0.03 * math.sin(5 * a))
        w.plate(d * (R + 17), W.unit(d + turned(d, -UP) * 0.5), np.cross(d, turned(d, UP)), (21, 7, 48), A if i % 3 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    rock(w)
    boats(w)
    yard(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "man", "anvil", "fire", "swinging", "crane", "oar", "boat", "smoke", "mast", "sail", "ship", "stone", "spare", "foam", "rock", "sand", "sea", "core")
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




SHOTS = {
    "whole": look(F * 640 + S * 420 + UP * 820, UP * 600, 104, UP),
    "work": look(UP * (R + 330) - F * 260 - S * 190, UP * (R + 210) + F * 30, 104, UP),
    "puzzle": look(UP * (R + 470) + F * 120 - S * 60, UP * (R + 210), 104, F),
    "boat": look(spot(2.6, 1.05) * (R + 90), UP * (R + 150), 104, UP),
    "yard": look(-UP * 860 + F * 300, -UP * 480, 104, F),
    "far": look(-F * 860 - S * 420 + UP * 420, UP * 360, 104, UP),
}
PARTS = {"nucleus": "Lightkeepers", "membrane": "Breakers", "cytoplasm": ("Tideline", "streams"), "sky": "Heavysea"}
FLORA = [
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Time", 4), ("Haliclystus", "Space", 4), ("Aurelia", "Charge", 4), ("BoxJelly", "Mass", 4), ("SlipperLobster", "Space", 4))]
HIVES = []
