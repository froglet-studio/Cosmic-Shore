"""A sailing ship held fast in the frozen sea, with its crew out on the ice playing football until it lets go.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nilnilonice"
SEED = 4110
NAME = "They Are Waiting for It to Let Go"
DESCRIPTION = "The ice has got hold of the ship and will not give it back until the spring. There are goals made of oars, a referee, seventy dogs in houses made of snow, and somebody on the mast looking for the sea."
ORIGIN = {
    "maker": "a ship that was only going to be there for the summer",
    "today": "ice, as far as anybody can see from the top of the mast",
    "needs": "a ball, made out of a sock",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.27], [0.91, 0.03, -0.41])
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
L, S = X, Z                                                       # L is along the ship
R = 464.0
TILT = W.unit(UP + S * 0.30)                                      # it has got hold of one side more than the other
SIDE = W.unit(np.cross(L, TILT))
SIDE = SIDE if SIDE @ S > 0 else -SIDE
BASE = UP * 474 + S * 6


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (L * math.cos(b) + S * math.sin(b)) * math.sin(a)) * r


def run(w, p, q, wide, team, face, step=56, thick=None):
    v = q - p
    n = max(1, round(np.linalg.norm(v) / step))
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, turned(W.unit(v), face), W.unit(v), (wide, thick or wide, np.linalg.norm(v) / n * 0.95), team)


def deck(x):
    return 118 + 44 * (x / 250) ** 2


def wide(x):
    return 74 * (1 - abs(x / 262) ** (3.4 if x < 0 else 2.2))


def on(x, y, h):
    return BASE + L * x + SIDE * y + TILT * h


def ship(w):
    n = 13
    for i in range(n):
        x = -240 + 480 * (i + 0.5) / n
        for m in (-1, 1):
            for j in range(4):
                h0, h1 = deck(x) * j / 4, deck(x) * (j + 1) / 4
                f0, f1 = 0.46 + 0.54 * (j / 4) ** 0.6, 0.46 + 0.54 * ((j + 1) / 4) ** 0.6
                a = [on(x + e * 18, m * max(5.0, wide(x + e * 18)) * f, h) for e in (-1, 1) for f, h in ((f0, h0), (f1, h1))]
                v, q = (a[2] + a[3] - a[0] - a[1]) / 2, (a[1] + a[3] - a[0] - a[2]) / 2
                g = W.unit(np.cross(v, q))
                w.part = "hull"
                w.plate(sum(a) / 4, g if g @ (SIDE * m) > 0 else -g, W.unit(v), (np.linalg.norm(q) * 0.95, 9, np.linalg.norm(v) * 0.95), C if j < 3 else W.BLUE)
        if wide(x) > 24:
            w.part = "deck"
            w.plate(on(x, 0, deck(x) - 12), TILT, L, (wide(x) * 1.65, 7, 35), B if i % 2 else W.BLUE)
    for k, (x, H) in enumerate(((-150, 330), (0, 395), (150, 350))):
        w.part = "mast"
        run(w, on(x, 0, deck(x) - 6), on(x, 0, deck(x) + H), 15, B, SIDE, 56)
        for j, (h, half) in enumerate(((0.34, 122), (0.62, 96), (0.86, 66))):
            for i in range(4):
                y = (i - 1.5) * half / 2
                w.part = "yard"
                w.plate(on(x + 11, y, deck(x) + H * h), L, SIDE, (9, 9, half / 2 * 0.95), W.BLUE)
                w.part = "sail"
                w.plate(on(x + 13, y, deck(x) + H * h - 15), W.unit(L + TILT * 0.4), SIDE, (19, 14, half / 2 * 0.88), A)
        for m in (-1, 1):                                         # ropes, all with frost on
            for e in (-1, 0, 1):
                w.part = "rope"
                run(w, on(x + e * 34, m * wide(x + e * 34), deck(x)), on(x, m * 5, deck(x) + H * 0.84), 5, W.BLUE, L, 58)
    w.part = "mast"
    run(w, on(225, 0, deck(225) + 4), on(372, 0, deck(225) + 78), 13, B, SIDE, 50)
    for p, q in ((on(368, 0, deck(225) + 76), on(150, 0, deck(150) + 310)), (on(150, 0, deck(150) + 250), on(0, 0, 118 + 385)), (on(0, 0, 118 + 260), on(-150, 0, deck(150) + 300))):
        w.part = "rope"
        run(w, p, q, 5, W.BLUE, SIDE, 58)
    w.part = "nest"                                               # he has been looking for the sea since January
    for j in range(6):
        g = math.tau * j / 6
        o = L * math.cos(g) + SIDE * math.sin(g)
        w.plate(on(0, 0, 118 + 398) + o * 21, o, TILT, (23, 5, 26), C)
    person(w, on(0, 0, 118 + 388), TILT, L, A, B, (2.4, 2.2), 0.82)
    for h in range(2):
        w.part = "funnel"
        for j in range(6):
            g = math.tau * j / 6
            o = L * math.cos(g) + SIDE * math.sin(g)
            w.plate(on(-76, 0, deck(76) + 24 + 46 * h) + o * 17, o, TILT, (19, 6, 44), A if h else W.BLUE)


GOAL = at(0.92, math.pi / 2)


def pitch(w):
    d = GOAL
    f = turned(d, L)
    s = np.cross(d, f)
    p = lambda x, y, h=0.0: W.unit(d * R + f * x + s * y) * (R + 3 + h)
    for e in (-1, 1):                                             # goals made of oars
        x = e * 215
        w.part = "goal"
        for m in (-1, 1):
            run(w, p(x, m * 46), p(x, m * 46, 82), 9, C, f, 41)
        run(w, p(x, -46, 84), p(x, 46, 84), 9, C, f, 46)
        for i in range(5):
            w.plate(p(x + e * 16, -36 + 18 * i, 40), f, d, (3.5, 3.5, 80), W.BLUE)
        w.part = "man"
        person(w, p(x - e * 12, 6), W.unit(p(x, 0)), -f * e, A if e > 0 else C, B, (2.3, 2.3), 0.78)
    for k in range(18):
        x, y = 175 * math.sin(2.4 * k + 0.6), 82 * math.sin(4.1 * k + 1)
        u = W.unit(p(x, y))
        b = p(38, 14) - p(x, y)
        w.part = "man"
        person(w, p(x, y), u, turned(u, b), A if k % 2 else C, (B, W.BLUE)[k % 2], ((1.0, 0.4), (0.3, 1.4), (2.0, 0.8))[k % 3], 0.74)
    w.part = "ball"
    w.plate(p(38, 14, 34), d, f, (17, 17, 17), B)
    w.part = "man"
    person(w, p(20, -48), d, s, B, B, (2.9, 0.5), 0.95)
    for i in range(12):                                           # the lines. They used the cook's red cabbage
        t = (i + 0.5) / 12
        for m in (-1, 1):
            w.part = "line"
            w.plate(p(-215 + 430 * t, m * 112, 1), W.unit(p(-215 + 430 * t, m * 112)), f, (9, 7, 34), B)
            if i < 6:
                w.plate(p(m * 215, -112 + 224 * (i + 0.5) / 6, 1), W.unit(p(m * 215, -112 + 224 * (i + 0.5) / 6)), s, (9, 7, 35), B)
    for k in range(13):                                           # the crowd is penguins. They think that it is over there
        c = p(-200 + 33 * k, 148 + 14 * (k % 2))
        u = W.unit(c)
        g = turned(u, -s + f * math.sin(3 * k))
        w.part = "penguin"
        w.plate(c + u * 22, g, u, (22, 19, 40), B)
        w.plate(c + u * 21 + g * 10, g, u, (13, 5, 31), W.BLUE)
        w.plate(c + u * 48, g, u, (15, 15, 14), B)
        w.plate(c + u * 47 + g * 13, u, g, (6, 5, 13), C)


def dogs(w):
    for k in range(26):
        b = -math.pi / 2 + 1.25 * math.sin(2.3 * k) * 0.98
        a = 0.86 + 0.13 * (k % 5)
        d = at(a, -2.75 + 2.35 * (k + 0.5) / 26)
        f = turned(d, UP * 0.4 + L * math.sin(k))
        s = np.cross(d, f)
        c = d * (R + 1)
        w.part = "kennel"
        for j in range(5):
            g = 1.0 + 1.07 * (j + 0.5) * 1.0
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(c + o * 23 + d * 14, W.unit(o + d * 0.35), d, (27, 7, 29), W.BLUE)
        w.plate(c + d * 34 - f * 3, d, f, (33, 9, 33), W.BLUE if k % 2 else A)
        w.part = "dog"
        q = c + f * (20 if k % 3 else 46)
        w.plate(q + d * 18, d, f, (15, 16, 33), C if k % 2 else B)
        w.plate(q + d * 31 + f * 20, f, d, (14, 16, 14), C if k % 2 else B)
        w.plate(q + d * 29 + f * 31, d, f, (7, 7, 10), W.BLUE)
        for m in (-1, 1):
            w.plate(q + d * 41 + f * 18 + s * m * 5, f, d, (5, 4, 9), W.BLUE)
        w.plate(q + d * 30 - f * 20, f, W.unit(d - f * 0.4), (5, 5, 21), W.BLUE)


def ice(w):
    for r, (a, n) in enumerate(((0.36, 15), (0.47, 19))):         # and this is what is holding it
        for i in range(n):
            b = math.tau * (i + 0.5 * r) / n + 0.1 * math.sin(5 * i)
            q = a * (1.40 if abs(math.cos(b)) > 0.8 else 1.0)
            d = at(q, b)
            o = turned(d, UP)
            g = W.unit(d * 0.62 + o * (0.7 if i % 3 else -0.5) + np.cross(d, o) * 0.5 * math.sin(4 * i))
            v = turned(g, d)
            H = 62 + 42 * math.sin(2.9 * i + r) ** 2
            w.part = "ridge"
            w.plate(d * (R + H * 0.34), g, v, (54, 15, H), W.BLUE if (i + r) % 3 else A)
    for k in range(20):
        a = 1.35 + 1.5 * ((k * 0.618) % 1.0)
        d = at(a, 2.399963 * k)
        o = turned(d, UP + S * 0.1)
        for j in range(4):
            x = np.cross(d, o)
            g = W.unit(d * 0.5 + o * math.cos(1.7 * j + k) + x * math.sin(1.7 * j + k))
            w.part = "ridge"
            w.plate(W.unit(d * R + x * (j - 1.5) * 42) * (R + 19), g, turned(g, d), (43, 13, 58), W.BLUE if j % 2 else A)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        crack = abs(math.sin(5 * math.atan2(d @ S, d @ L) + 2.5 * math.sin(4 * a))) < 0.16
        if a > 1.15 and crack:
            return ("sea", B, False, 0)
        return ("floe", W.BLUE if (i // 2 + 2 * h) % 9 else A, a > 0.6 and d @ GOAL < 0.80 and (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ship(w)
    pitch(w)
    dogs(w)
    ice(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "ball", "goal", "penguin", "man", "dog", "nest", "sail", "rope", "yard", "mast", "funnel", "line", "hull", "deck", "kennel", "ridge", "floe", "sea", "core")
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
    "whole": look(S * 760 + L * 420 + UP * 740, UP * 640 + S * 90, 104, UP),
    "match": look(GOAL * 610 - L * 330 + UP * 20, GOAL * 500 + L * 40, 104, GOAL),
    "mast": look(on(-20, 40, 520), on(150, 30, 60), 104, UP),
    "side": look(at(0.72, 4.45, 600), UP * 690, 104, UP),
    "dogs": look(at(1.42, 4.2, 600), at(0.85, 4.75, 500), 104, UP),
    "far": look(-S * 700 - L * 520 + UP * 700, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Crockery", "membrane": "Icebergtall", "cytoplasm": ("Rink", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Time", 4), ("BlanketOctopus", "Charge", 4), ("CombJelly", "Space", 4), ("Haliclystus", "Mass", 4), ("Zalophus", "Space", 2))]
HIVES = []
