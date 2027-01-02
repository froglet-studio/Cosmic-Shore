"""A theatre that floats down a river and stops at every town, with music coming out of the roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "allthewaydowntheriver"
SEED = 4290
NAME = "You Can Hear It Coming Two Bends Away"
DESCRIPTION = "It is a whole theatre on a raft, three floors of white railings with a stage in the middle, and a little steamer behind to push it. The music comes first. Somebody is playing the steam whistles on the roof, so loud that dogs three fields away sit down and join in, and by the time it comes round the bend the entire town is on the bank in clean shirts. Tonight the villain is going to be shouted at. Fly down the river with it, in over the heads at the back, and across the stage behind the scenery"
ORIGIN = {
    "maker": "an actor who could not afford a theatre",
    "today": "a raft, a stage, and very loud whistles",
    "needs": "a bend with a town round it",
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


WET = 0.33


def bank(d):
    return abs(d @ S) - 0.05 * math.sin(3 * math.atan2(d @ F, d @ UP) + (1.0 if d @ S > 0 else 2.6))


def rise(d):
    return R + 4 + 34 * smooth(WET, WET + 0.05, bank(d)) + 16 * smooth(0.5, 0.9, bank(d)) * (1 + math.sin(7 * d @ F + 3 * d @ UP))


def box(w, x, z, h, a, b, c, hue):
    d, f, s = axes(x, z)
    w.plate(at(x, z, h), d, f, (b, c, a), hue)


def theatre(w):
    for j in range(10):                                           # the raft that it all stands on
        x = 50 * (j - 4.5)
        w.part = "hull"
        for m in (-1, 1):
            d, f, s = axes(x, m * 104)
            w.plate(at(x, m * 104, 26), s, f, (34, 10, 48), C)
        w.part = "deck"
        for z in (-70, 0, 70):
            box(w, x, z, 46, 48, 66, 8, W.BLUE)
        w.part = "roof"
        for z in (-86, -29, 29, 86):
            box(w, x, z, 268 + (0 if abs(z) > 40 else 12), 48, 56, 8, B if j % 2 else W.BLUE)
        if j < 8:
            w.part = "deck"
            for h in (118, 190):
                for m in (-1, 1):
                    box(w, x, m * 84, h, 48, 40, 7, W.BLUE)
        w.part = "post"
        for m in (-1, 1):
            for h in (82, 154, 228):
                d, f, s = axes(x + 25, m * 100)
                w.plate(at(x + 25, m * 100, h), s, d, (10, 10, 60), W.BLUE)
            w.part = "rail"
            for h in (72, 144, 216):
                d, f, s = axes(x, m * 106)
                w.plate(at(x, m * 106, h), s, f, (15, 6, 38), C if h != 144 else A)
            w.part = "post"
    w.part = "whistle"                                            # you play it standing well back
    for j in range(11):
        x = -110 + 21 * j
        d, f, s = axes(x, 0)
        tall = 34 + 5 * j
        hoop(w, at(x, 0, 290 + tall / 2), d, f, 8, 6, tall, 5, (C,))
        if j % 2 == 0:
            w.part = "steam"
            for g in range(4):
                w.plate(at(x - 14 * g, 12 * math.sin(2.2 * g + j), 300 + tall + 30 * g), W.unit(d + s * math.sin(g + j)), f, (18 + 9 * g, 10 + 3 * g, 20 + 9 * g), W.BLUE)
            w.part = "whistle"
    d, f, s = axes(-150, 0)
    person(w, at(-150, 0, 288), d, f, A, C, (1.0, 1.0), 0.95)
    w.part = "flag"
    for x in (-220, 220):
        d, f, s = axes(x, 0)
        stick(w, at(x, 0, 280), at(x, 0, 400), 7, 7, C)
        for g in range(3):
            w.plate(at(x - 17 - 27 * g, 5 * math.sin(2 * g), 380), s, f, (34 - 4 * g, 5, 26), (A, W.BLUE, B)[g])


def stage(w):
    # boo
    w.part = "stage"
    for j in range(3):
        for z in (-56, 0, 56):
            box(w, 130 + 38 * j, z, 68, 36, 54, 12, C)
    for m in (-1, 1):
        for h in range(5):
            d, f, s = axes(112, m * 88)
            w.part = "curtain"
            w.plate(at(112, m * (84 - 5 * abs(h - 1.5)), 96 + 34 * h), f, d, (38, 12, 33), B)
        for h in range(4):
            d, f, s = axes(112, m * 60)
            w.plate(at(114, m * (56 - 9 * h if h > 1 else 60), 228 - 9 * h), f, d, (24, 9, 24), B)
    d, f, s = axes(206, 0)
    w.part = "scene"
    for z in range(-2, 3):
        for h in range(4):
            sky_ = h > 1
            w.plate(at(212, 38 * z, 92 + 38 * h), f, d, (36, 7, 36), (W.BLUE if sky_ else A) if (z, h) != (1, 3) else C)
    for h in range(3):
        w.plate(at(190, -48, 90 + 28 * h), f, d, (62 - 18 * h if h == 2 else 58, 6, 26), W.BLUE if h < 2 else B)
    for x, z, hue, hat, arm, k in ((150, 30, B, W.BLUE, (2.4, 0.9), 1.15), (158, -26, A, C, (1.9, 1.9), 1.0), (176, 62, C, B, (0.4, 1.4), 1.0)):
        d, f, s = axes(x, z)
        person(w, at(x, z, 74), d, -f, hue, hat, arm, k)
    d, f, s = axes(150, 30)
    w.part = "hat"
    hoop(w, at(150, 30, 196), d, f, 12, 7, 24, 5, (B,))
    for j in range(6):                                            # hissing is allowed
        x = 74 - 40 * j
        for z in (-62, -31, 0, 31, 62):
            d, f, s = axes(x, z)
            if (j, z) != (3, 0):
                person(w, at(x, z, 50), d, f, (A, W.BLUE, C, B)[(j + z // 31) % 4], (C, B, W.BLUE)[(2 * j + z // 31) % 3], ((0.4, 0.4), (2.3, 2.3), (0.9, 2.2))[(j + z) % 3], 0.62)
    for j in range(7):
        for m in (-1, 1):
            for h in (122, 194):
                x = 62 - 48 * j
                if (j + h) % 3 == 0 or x < -230:
                    continue
                d, f, s = axes(x, m * 80)
                person(w, at(x, m * 80, h), d, W.unit(f - s * m), (B, C, A)[j % 3], (W.BLUE, A)[j % 2], (0.5, 2.0), 0.6)


def pusher(w):
    for j in range(5):
        x = -290 - 34 * j
        q = 62 - 5 * max(0, j - 2)
        for m in (-1, 1):
            d, f, s = axes(x, m * q)
            w.part = "hull"
            w.plate(at(x, m * q, 24), s, f, (34, 9, 32), B)
            if j < 4:
                w.part = "cabin"
                w.plate(at(x, m * 42, 76), s, f, (50, 8, 31), W.BLUE)
        w.part = "deck"
        box(w, x, 0, 46, 32, 2 * q - 12, 8, W.BLUE)
        if j < 4:
            box(w, x, 0, 106, 32, 96, 8, C)
    w.part = "funnel"
    for m in (-1, 1):
        d, f, s = axes(-300, 30 * m)
        for h in range(4):
            hoop(w, at(-300, 30 * m, 126 + 36 * h), d, f, 13 if h < 3 else 20, 7, 34, 7, (C,) if h != 2 else (W.BLUE,))
        w.part = "steam"
        for g in range(5):
            w.plate(at(-318 - 30 * g, 30 * m + 9 * math.sin(2 * g), 286 + 15 * g), W.unit(d + s * math.sin(g * m)), f, (24 + 10 * g, 16, 26 + 8 * g), W.BLUE)
        w.part = "funnel"
    w.part = "wheel"                                              # the great red wheel at the back
    c = at(-486, 0, 50)
    d, f, s = axes(-486, 0)
    for m in (-46, 0, 46):
        hoop(w, c + s * m, s, d, 54, 12, 9, 9, (C,))
    for j in range(12):
        g = math.tau * (j + 0.5) / 12
        v = d * math.cos(g) + f * math.sin(g)
        for m in (-23, 23):
            w.plate(c + s * m + v * 58, v, s, (24, 8, 34), C)
    for j in range(9):
        for z in (-54, 0, 54):
            w.part = "foam"
            box(w, -580 - 34 * j, z * (1 + 0.13 * j) + 8 * math.sin(3 * j + z), 10, 24, 34, 9, W.BLUE)


def town(w):
    edge = WET + 0.06
    n = 78
    for m in (-1, 1):
        for i in range(n):
            t = math.tau * i / n
            if i % 13 == 6:
                continue
            y = edge + 0.02 + 0.05 * ((i * 0.618) % 1.0) + 0.05 * math.sin(3 * t + (1.0 if m > 0 else 2.6))
            d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * m * y)
            person(w, d * (rise(d) + 4), d, turned(d, -S * m + (UP * math.sin(t) - F * math.cos(t)) * 0.1), (W.BLUE, C, W.BLUE, B)[i % 4], (B, W.BLUE, C)[i % 3], ((2.4, 2.4), (0.4, 2.2), (0.5, 0.5))[i % 3], 0.95 if i % 5 else 0.6)
            if i % 9 == 4:                                        # and a dog, singing
                e = W.unit(d + S * m * 0.07)
                f = turned(e, -S * m)
                c = e * (rise(e) + 4)
                w.part = "dog"
                w.plate(c + e * 24, W.unit(e - f * 0.6), f, (20, 18, 40), C)
                w.plate(c + e * 50 + f * 17, W.unit(e - f * 1.4), W.unit(f + e), (15, 14, 28), C)
                w.plate(c + e * 9 + f * 17, f, e, (14, 7, 18), C)
    made = []
    k = 0
    for i in range(330):
        z = 1 - 2 * (i + 0.5) / 330
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if bank(d) < WET + 0.22 or any(d @ e > 0.955 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -S * math.copysign(1, d @ S))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 5 == 0:
            w.part = "tree"
            stick(w, c, c + d * 70, 13, 13, C)
            for h in range(3):
                hoop(w, c + d * (72 + 30 * h), d, f, 44 - 9 * h, 8, 33, 9, (A,), 0.4 if h else -0.2)
            continue
        hue = (W.BLUE, B, W.BLUE, C)[k % 4]
        tall = 2 + (k % 7 == 0)
        w.part = "window"
        for h in range(tall):
            for g in (-1, 1):
                w.plate(c + f * 39 + s * g * 20 + d * (27 + 44 * h), f, d, (17, 5, 25), A if hue != C else B)
        w.part = "house"
        for g in (-1, 1):
            w.plate(c + f * g * 31 + d * 22 * tall, f, d, (84, 9, 43 * tall), hue)
            w.plate(c + s * g * 40 + d * 22 * tall, s, d, (52, 9, 43 * tall), hue)
        w.part = "roof"
        for g in (-1, 1):
            w.plate(c + f * g * 20 + d * (44 * tall + 15), W.unit(d + f * g * 0.8), s, (52, 8, 94), C if hue != C else B)


def river(w):
    def paint(d, i, h):
        if bank(d) < WET:
            return ("river", A, (i + 3 * h) % 4 == 0 and abs(d @ S) < 0.2 and d @ UP < 0.4, 0)
        return ("shore" if bank(d) < WET + 0.05 else "grass", C if bank(d) < WET + 0.05 else B if (i + 2 * h) % 4 == 0 else W.BLUE, bank(d) > WET + 0.1 and (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stage(w)
    theatre(w)
    pusher(w)
    town(w)
    river(w)
    core(w)
    air.fill(w, "note", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "man", "curtain", "scene", "stage", "whistle", "rail", "post", "flag", "dog", "window", "funnel", "wheel", "hull", "cabin", "deck", "roof", "steam", "tree", "house", "foam", "river", "shore", "grass", "core")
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
    "whole": look(F * 560 + S * 640 + UP * 1010, UP * 560, 104, UP),
    "stalls": look(at(-150, 14, 150), at(170, 0, 120), 104, UP),
    "roof": look(at(300, 190, 400), at(-60, 0, 250), 104, UP),
    "bank": look(at(120, 330, 190), at(-20, 0, 170), 104, UP),
    "wheel": look(at(-700, 60, 170), at(-440, 0, 120), 104, at(-560, 0, 0)),
    "far": look(-F * 860 - S * 420 + UP * 640, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Fans", "cytoplasm": ("Fanfare", "streams"), "sky": "Attheplugend"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cacatua", "Space", 4), ("Parasaurolophus", "Time", 2), ("Velociraptor", "Mass", 2), ("Lyrebird", "Charge", 4), ("Tadpole", "Space", 4))]
HIVES = []
