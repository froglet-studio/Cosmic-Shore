"""A rocket coming back, backwards, on its own fire, to stand up on a small flat ship in the middle of the sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "eightminutesago"
SEED = 4350
NAME = "Everybody Lean a Bit to the Left"
DESCRIPTION = "Eight minutes ago it went up, and here is the bottom half of it coming back. It is as tall as a church tower and it is coming down backwards on its own fire, and the place where it has to stand is a flat ship with a cross painted on it, which is going up and down. There is nobody on the ship. They are all on another ship, a long way off, with their fingers crossed and leaning. The legs only come out at the very end. The last one fell over, and so did the one before, and the one before that went into the sea very neatly, next to the ship. Two halves of the nose are coming down by parachute, and a boat with a big net is running about underneath to catch them. A pelican was sitting on the cross. It has thought again."
ORIGIN = {
    "maker": "a man who was tired of throwing them away",
    "today": "a flat ship with a cross on it, going up and down",
    "needs": "eight minutes with your fingers crossed",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


DECK = 34.0


def rise(d):
    x, z = flat(d)
    return R + 7 + 8 * math.sin(0.034 * x + 0.8 * math.sin(0.015 * z)) * math.sin(0.021 * z + 0.4)


def tall(y):
    """the middle of the rocket, which is leaning a little, y up it"""
    return G(26 - 0.085 * y, DECK + 146 + y, -14 + 0.05 * y)


def rocket(w):
    v = W.unit(tall(400) - tall(0))
    n = 15
    for h in range(n):
        y = 26 + 24.5 * h
        w.part = "body"
        if h == 9:
            continue                                              # the way in
        hoop(w, tall(y), v, F, 37, 10, 23, 6, (B, B) if h % 4 else (W.BLUE, C))
    for k in range(9):                                            # nine engines, and today three of them
        a = math.tau * k / 8
        r = 0 if k == 8 else 23
        w.part = "bell"
        o = F * math.cos(a) + S * math.sin(a)
        hoop(w, tall(2) + o * r, v, F, 7, 5, 17, 4, (C,), 0.35)
    for k in range(4):                                            # the legs, which came out just now
        a = math.tau * k / 4 + 0.6
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "leg"
        foot = tall(-34) + o * 122
        stick(w, tall(24) + o * 45, foot, 13, 9, C)
        stick(w, tall(112) + o * 44, (tall(24) + o * 45) * 0.32 + foot * 0.68 + v * 9, 8, 8, C)
        w.plate(foot - v * 7, v, o, (26, 7, 26), W.BLUE)
        w.part = "fin"
        t = np.cross(v, o)
        c = tall(372) + o * 66
        for g in range(4):
            w.plate(c + t * (13 * g - 19.5), t, o, (30, 4, 42), C)
        for g in (-1, 1):
            w.plate(c + o * 23 * g, o, t, (30, 4, 50), C)
    w.part = "steam"
    for k in range(7):
        a = 2.4 * k
        w.plate(tall(392) + v * 13 * k + F * (54 + 9 * k) * math.cos(a) + S * (54 + 9 * k) * math.sin(a), W.unit(F * math.cos(a) + v), v, (17, 9, 17), W.BLUE)


def fire(w):
    v = W.unit(tall(400) - tall(0))
    for h in range(7):
        t = h / 6
        w.part = "fire"
        c = tall(-14 - 17.5 * h)
        hoop(w, c, v, F, 17 + 11 * math.sin(2.6 * t) + 9 * t, 8, 17, 5, (C, A) if h % 2 else (C,), 0.1)
    for k in range(26):                                           # and out along the deck, and over the side
        a = math.tau * k / 26
        o = F * math.cos(a) + S * math.sin(a)
        for m in range(4):
            r = 58 + 36 * m
            w.part = "smoke"
            w.plate(G(26 + r * math.cos(a), DECK + 15 + 7 * m * m * 0.7 + 7 * math.sin(3 * k + m), -14 + r * math.sin(a)), W.unit(UP - o * 0.3 * m), o, (11 + 6 * m, 8, 28), W.BLUE if (k + m) % 3 else C)


def ship(w):
    w.part = "cross"
    for i in range(-3, 4):
        for g in (-1, 1):
            if i or g > 0:
                v = W.unit(F + S * 0.8 * g)
                w.plate(G(0, DECK + 9, 0) + v * 26 * i, UP, v, (15, 5, 24), C)
    for i in range(24):
        a = math.tau * i / 24
        w.plate(G(104 * math.cos(a), DECK + 9, 104 * math.sin(a)), UP, -F * math.sin(a) + S * math.cos(a), (12, 5, 26), C)
    w.part = "deck"
    for i in range(8):
        for j in range(6):
            w.plate(G(-168 + 48 * i, DECK, -115 + 46 * j), UP, F, (45, 9, 47), B if (i + j) % 7 else W.BLUE)
    w.part = "hull"
    for i in range(8):
        for g in (-1, 1):
            w.plate(G(-168 + 48 * i, DECK - 22, 134 * g), S * g, F, (42, 8, 46), W.BLUE if i % 2 else B)
    for j in range(6):
        for g in (-1, 1):
            w.plate(G(190 * g, DECK - 22, -115 + 46 * j), F * g, S, (42, 8, 44), W.BLUE if j % 2 else B)
    for g in (-1, 1):                                             # nobody is in here
        w.part = "box"
        for h in range(2):
            w.plate(G(166 * g, DECK + 18 + 24 * h, 98 * g), UP, F, (40, 22, 40), (W.BLUE, C)[h])
        stick(w, G(166 * g, DECK + 54, 98 * g), G(166 * g, DECK + 128, 98 * g), 5, 5, C)
        w.plate(G(166 * g, DECK + 140, 98 * g), W.unit(UP - F * g), S, (28, 5, 28), B)


def craft(w, x, z, a, long, wide, hue, decks):
    """a ship, and the way to stand on it: P(along, up, across)"""
    d, f0, s0 = axes(x, z)
    f = f0 * math.cos(a) + s0 * math.sin(a)
    s = np.cross(d, f)
    c = at(x, z, 12)
    P = lambda i, y, j: c + f * i + d * y + s * j
    w.part = "side"
    for i in range(6):
        t = -1 + 0.4 * i
        b = wide / 2 * (1 - 0.35 * max(0, t) ** 2)
        for g in (-1, 1):
            w.plate(P(long / 2 * 0.84 * t, 18, b * g), W.unit(s * g - d * 0.2), f, (34, 7, long / 6), hue)
    w.plate(P(long / 2 + 12, 22, 0), W.unit(f - d * 0.2), s, (36, 8, wide * 0.55), hue)
    w.part = "planks"
    for i in range(4):
        w.plate(P(long * (-0.36 + 0.24 * i), 30, 0), d, f, (wide * 0.84, 6, long * 0.23), W.BLUE)
    w.part = "bridge"
    for h in range(decks):
        for g in (-1, 1):
            w.plate(P(-long * 0.24, 47 + 28 * h, g * wide * 0.28), s * g, f, (25, 6, long * (0.3 - 0.05 * h)), W.BLUE)
            w.plate(P(-long * 0.24 + g * long * (0.15 - 0.025 * h), 47 + 28 * h, 0), f * g, s, (25, 6, wide * 0.48), hue)
        w.plate(P(-long * 0.24, 61.5 + 28 * h, 0), d, f, (wide * 0.72, 4, long * 0.34), hue)
    return d, f, s, P


def watchers(w):
    d, f, s, P = craft(w, 446, 90, 1.35, 300, 74, C, 2)
    for k in range(20):                                           # all leaning
        i, j = -10 + 15.5 * (k % 10), -14 + 28 * (k // 10)
        person(w, P(i, 34, j), W.unit(d - f * 0.38), s, (A, B, W.BLUE)[k % 3], (W.BLUE, C, B)[(k // 2) % 3], (2.5, 2.5) if k % 4 == 1 else (1.3, 1.3), 0.44)
    for k in range(5):
        person(w, P(-105 + 16 * k, 94, 0), W.unit(d - f * 0.38), s, (B, A)[k % 2], C, (1.3, 2.7), 0.44)
    for m, (x, z, a, hue) in enumerate(((-330, 300, 0.6, B), (120, -420, 2.6, C), (-470, -210, 1.9, B))):
        d, f, s, P = craft(w, x, z, a, 170, 52, hue, 1)
        for k in range(8):
            person(w, P(4 + 9 * k, 34, 11 * (-1) ** k), d, s, (A, W.BLUE, C)[k % 3], (C, B)[k % 2], (2.2, 0.5), 0.42)


def nose(w):
    # two halves of it, on their way down, and a boat with a net
    for k, (x, z, y, a) in enumerate(((-250, 96, 300, 0.4), (-330, -90, 210, 1.7))):
        d, f0, s0 = axes(x, z)
        f = f0 * math.cos(a) + s0 * math.sin(a)
        s = np.cross(d, f)
        c = at(x, z, y)
        w.part = "half"
        for i in range(4):
            r = 32 * (1, 1, 0.8, 0.45)[i]
            for j in range(5):
                q = math.pi * (j + 0.5) / 5
                o = s * math.cos(q) - d * math.sin(q)
                w.plate(c + f * (27 * i - 40) + o * r, o, f, (math.pi * r / 5 * 0.96, 6, 26), B if i % 2 else C)
        w.part = "silk"
        top = c + d * 150
        for j in range(5):
            o = W.unit(f * (j - 2) * 0.42 + d)
            for i in range(3):
                n = W.unit(o + s * (i - 1) * 0.2)
                w.plate(top + o * 78 - d * 60 + s * 33 * (i - 1) - d * 5 * (i - 1) ** 2, n, s, (30, 4, 31), A if (i + j) % 2 else W.BLUE)
        w.part = "string"
        for j in (-1, 1):
            for i in (-1, 1):
                stick(w, c + f * 24 * j + s * 20 * i, top + f * 52 * j - d * 6 + s * 32 * i, 2.6, 2.6, W.BLUE)
    d, f, s, P = craft(w, -300, 40, 0.3, 150, 50, A, 1)
    w.part = "net"
    for i in range(5):
        for j in range(4):
            y = 118 + 7 * ((i - 2) ** 2 + (j - 1.5) ** 2)
            if (i + j) % 2:
                w.plate(P(38 * (i - 2), y, 38 * (j - 1.5)), d, f, (4, 4, 40), C)
            w.plate(P(38 * (i - 2) + 19, y, 38 * (j - 1.5)), d, s, (4, 4, 40), C)
    for i in (-1, 1):
        for j in (-1, 1):
            stick(w, P(44 * i, 34, 18 * j), P(76 * i, 146, 56 * j), 6, 6, B)


def the_one_before(w):
    d, f, s = axes(330, -270)
    c = at(330, -270, 6)
    v = W.unit(f * 0.8 + d * 0.62)
    w.part = "wreck"
    for h in range(6):
        hoop(w, c + v * (10 + 26 * h), v, s, 35, 9, 24, 6, (B, C) if h % 3 else (W.BLUE, B), 0, 0.2 * h)
    d, f, s = axes(208, 176)                                      # it has thought again
    c = at(208, 176, 150)
    w.part = "pelican"
    w.plate(c, W.unit(d + f * 0.2), f, (15, 12, 34), W.BLUE)
    w.plate(c + f * 27 + d * 9, s, f, (9, 9, 24), C)
    for g in (-1, 1):
        w.plate(c + s * 28 * g + d * 8, W.unit(d - s * g * 0.4), s, (17, 4, 40), W.BLUE)


def yachts(w):
    def clear(d, x, z):
        if d @ UP < -0.93:
            return True
        return d @ UP > 0.25 and (math.hypot(x, z) < 330 or math.hypot(x + 320, z) < 230 or math.hypot(x - 446, z - 90) < 210 or math.hypot(x - 330, z + 270) < 150 or math.hypot(x + 330, z - 300) < 130 or math.hypot(x - 120, z + 420) < 130 or math.hypot(x + 470, z + 210) < 130)

    def put(k, d, x, z):
        f = turned(d, UP + F * math.sin(3 * k) + S * math.cos(5 * k))
        s = np.cross(d, f)
        c = d * (R + 16)
        hue = (B, C, W.BLUE)[k % 3]
        w.part = "side"
        for g in (-1, 1):
            w.plate(c + s * 12 * g + d * 9, W.unit(s * g - d * 0.4), f, (17, 5, 62), hue)
        w.part = "mast"
        stick(w, c + d * 8, c + d * 128, 4, 4, C)
        w.part = "sail"
        for h in range(4):
            m = 50 - 11 * h
            w.plate(c + d * (32 + 23 * h) - f * (m / 2 + 4), W.unit(s + d * 0.1), f, (21, 4, m), hue)
            if h < 3:
                w.plate(c + d * (28 + 21 * h) + f * (m * 0.4 + 5), W.unit(s + d * 0.1), f, (19, 4, m * 0.7), W.BLUE if hue is not W.BLUE else B)
    spread(w, 78, clear, put)


def sea(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > 0.3 and abs(x) < 176 and abs(z) < 118:
            return None
        low = d @ W.unit(F - UP * 0.35) + 0.05 * math.sin(6 * (d @ S))   # the sun is nearly down
        return ("sea", (A if low < 0.1 else B if low < 0.52 else C) if rise(d) < R + 12 else W.BLUE, d @ UP < 0.8 and (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    watchers(w)
    ship(w)
    rocket(w)
    fire(w)
    nose(w)
    the_one_before(w)
    yachts(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    watchers(w)
    ship(w)
    rocket(w)
    fire(w)
    nose(w)
    the_one_before(w)
    yachts(w)
    sea(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "pelican", "string", "cross", "bell", "net", "fin", "leg", "body", "wreck", "half", "silk", "fire", "box", "deck", "hull", "planks", "bridge", "side", "mast", "sail", "steam", "smoke", "sea", "core", "core")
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
    "whole": look(F * 560 + S * 960 + UP * 780, UP * 680, 104, UP),
    "beside": look(G(180, 150, 190), G(10, 230, -14), 104, UP),
    "inside": look(tall(64), tall(420), 112, F),
    "down": look(G(130, 470, -90), G(0, 40, 0), 104, F),
    "watching": look(at(500, 210, 110), at(180, 0, 170), 104, axes(446, 90)[0]),
    "nose": look(at(-420, 190, 220), at(-280, 10, 220), 104, UP),
}
PARTS = {"nucleus": "Rockets", "membrane": "Shipanddolphins", "cytoplasm": ("Spaceflight", "even"), "sky": "Launchpads"}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CombJelly", "Time", 4), ("Murex", "Charge", 4), ("Solaster", "Mass", 4), ("Uca", "Space", 4), ("Cucumaria", "Charge", 4))]
HIVES = []
