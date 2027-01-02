"""Six men on a raft made of logs, in the middle of the biggest sea, with a parrot.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theparrotisasailor"
SEED = 4154
NAME = "Nobody Has Asked the Parrot"
DESCRIPTION = "They wanted to show that it could be done. It is nine logs and some rope, and there is not a nail in it. It has a hut, and a sail with a face on it, and a parrot. It has been ninety days. They do not steer, they just go where it is going. In the morning they pick the flying fish up off the deck and have them for breakfast. There is a shark underneath, the size of the raft, and it only seems to want to look. Come in over the waves, round the sail, and then go underneath and see who else has come along."
ORIGIN = {
    "maker": "the middle of the biggest sea there is",
    "today": "nine logs, some rope, and not one nail",
    "needs": "somebody to ask the parrot",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.04, 0.39])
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
R = 458.0
TOP = 726.0                                                       # that is the top of the sea. All of this is underneath
CAP = 0.98


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def swell(d):
    x, z = math.atan2(d @ F, d @ UP), d @ S
    r = math.acos(max(-1, min(1, d @ UP)))
    calm = 1 - math.exp(-(r / 0.30) ** 2)
    return TOP + calm * (34 * math.sin(9.5 * x + 1.4 * math.sin(3 * z)) + 11 * math.sin(17 * z + 4 * x))


def top(w):
    n = 15
    for h in range(n):
        r0, r1 = CAP * (h + 0.0) / n, CAP * (h + 1.0) / n
        r = (r0 + r1) / 2
        m = max(4, round(math.tau * math.sin(r) * TOP / 66))
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            if h < 2:
                continue                                          # the raft is there
            d = spot(a, r)
            p = d * swell(d)
            e1, e2 = spot(a, r + 0.02), spot(a + 0.03 / math.sin(r), r)
            u = W.unit(np.cross(e1 * swell(e1) - p, e2 * swell(e2) - p))
            u = u if u @ d > 0 else -u
            v = turned(u, e1 - d)
            crest = swell(d) > TOP + 22
            w.part = "crest" if crest else "wave"
            w.plate(p, u, v, (math.tau * math.sin(r) * TOP / m * 0.90, 9, CAP / n * TOP * 0.93), W.BLUE if crest else A)


def raft(w):
    c = UP * (TOP + 14)
    for i in range(9):                                            # the middle one is the longest. It is a sort of nose
        z = (i - 4) * 27
        L = 300 - 13 * abs(i - 4)
        for j in range(4):
            w.part = "log"
            w.plate(c + S * z + F * ((j - 1.5) * L / 4 + (18 - 5 * abs(i - 4))), UP, F, (24, 24, L / 4 * 0.96), C if i % 2 else B)
    for j in range(5):
        w.part = "rope"
        w.plate(c + UP * 18 + F * (j - 2) * 62, UP, S, (13, 9, 236), W.BLUE)
    h = c - F * 62 + UP * 20                                      # a hut, with everything in it
    for m in (-1, 1):
        for i in range(3):
            w.part = "hut"
            w.plate(h + S * m * 50 + F * (i - 1) * 30 + UP * 27, S, F, (48, 6, 28), W.BLUE if i != 1 else B)
        w.plate(h + S * m * 28 + UP * 65, W.unit(UP + S * m * 0.5), F, (66, 8, 112), C)
        if m < 0:
            w.plate(h + F * m * 46 + UP * 27, F, S, (48, 6, 94), B)
    for m in (-1, 1):                                             # two legs for a mast
        a, b = c + F * 40 + S * m * 74 + UP * 12, c + F * 40 + UP * 268
        for i in range(5):
            w.part = "mast"
            w.plate(a + (b - a) * (i + 0.5) / 5, F, W.unit(b - a), (13, 13, 50), W.BLUE)
    y = c + F * 58 + UP * 160
    for i in range(6):
        for j in range(5):                                        # a sail with a face on it
            x, v = (i - 2.5) * 37, (j - 2) * 37
            r = math.hypot(x, v)
            face = r < 74
            eye = abs(abs(x) - 18.5) < 2 and j == 3
            mouth = j == 1 and abs(x) < 30
            belly = 27 * (1 - (x / 130) ** 2) * (1 - (v / 110) ** 2)
            w.part = "sail"
            w.plate(y + S * x + UP * v + F * belly, W.unit(F + S * x / 260 + UP * v / 260), UP, (34, 6, 34), B if eye or mouth else C if face else W.BLUE)
    w.part = "mast"
    w.plate(y + UP * 101, UP, S, (13, 13, 244), B)
    o = c + UP * 292 + F * 40                                     # nobody has asked him
    K = 1.15
    f = W.unit(F + S * 0.4)
    s = np.cross(UP, f)
    w.part = "parrot"
    for m in (-1, 1):
        w.plate(o + (UP * 26 + s * m * 10) * K, W.unit(s * m + f * 0.4), UP, (24 * K, 9 * K, 46 * K), A)
        w.plate(o + (UP * 24 + s * m * 19 - f * 7) * K, s, W.unit(UP + f * 0.35), (20 * K, 6 * K, 50 * K), C)
        w.plate(o + (UP * 64 + s * m * 13 + f * 5) * K, s, UP, (10 * K, 5 * K, 10 * K), W.BLUE)
    w.plate(o + UP * 62 * K, UP, f, (25 * K, 27 * K, 28 * K), A)
    w.plate(o + (UP * 58 + f * 21) * K, f, W.unit(UP - f * 0.4), (12 * K, 14 * K, 24 * K), C)
    for i in range(3):
        w.plate(o + (-UP * (16 + 17 * i) - f * (17 + 8 * i) + s * (i - 1) * 5) * K, f, W.unit(UP + f * 0.4), (11 * K, 6 * K, 44 * K), (B, A, C)[i])
    MEN = [(108, 60, 0.5, 1.4), (116, -58, -0.6, 1.9), (-128, 40, 3.0, 1.2), (-126, -48, 2.6, 0.7), (10, 88, 1.5, 2.8), (8, -90, -1.5, 0.6)]
    for k, (x, z, a, arm) in enumerate(MEN):
        w.part = "man"
        g = F * math.cos(a) + S * math.sin(a)
        person(w, c + F * x + S * z + UP * 13, UP, g, (C, A, W.BLUE, B, C, A)[k], (B, W.BLUE, C)[k % 3], (arm, arm if k % 2 else 0.5), 0.78)
    for i in range(6):                                            # a long oar at the back, which does nothing
        w.part = "mast"
        w.plate(c - F * (120 + 34 * i) + UP * (52 - 12 * i) + S * 9, S, W.unit(F + UP * 0.36), (9, 9, 35), W.BLUE if i < 5 else C)
    for i in range(7):                                            # breakfast
        p = c + F * (170 + 24 * math.sin(3 * i)) + S * (i - 3) * 46 + UP * (52 + 32 * math.sin(1.7 * i))
        v = W.unit(-F + UP * 0.6 * math.cos(1.7 * i) + S * 0.2)
        w.part = "flyer"
        w.plate(p, S, v, (13, 11, 40), A)
        for m in (-1, 1):
            w.plate(p + S * m * 19 + UP * 4, W.unit(UP - S * m * 0.3), W.unit(S * m - v * 0.5), (16, 4, 34), W.BLUE)


def shark(w):
    """it only seems to want to look"""
    PR = [(-1.0, 6), (-0.82, 14), (-0.55, 32), (-0.2, 50), (0.15, 56), (0.45, 52), (0.72, 40), (0.92, 22)]
    c = UP * 590 + S * 20
    f = W.unit(F + S * 0.35)
    u = UP
    s = np.cross(u, f)
    L = 212.0
    for i in range(len(PR) - 1):
        x0, r0 = PR[i]
        x1, r1 = PR[i + 1]
        sway = lambda x: s * 26 * math.sin(2.6 * x + 0.8) * (1 - x) * 0.6
        p, q = c + f * x0 * L + sway(x0), c + f * x1 * L + sway(x1)
        v = W.unit(q - p)
        e = np.cross(u, v)
        r = (r0 + r1) / 2
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = W.unit(e * math.cos(g) + u * math.sin(g))
            w.part = "shark"
            w.plate((p + q) / 2 + o * r, o, v, (math.tau * r / 8 * 0.90, 8, np.linalg.norm(q - p) * 0.95), W.BLUE if math.sin(g) < -0.3 else B)
        if i in (3, 4, 5):
            for t in range(3):
                for m in (-1, 1):                                 # spots, all over
                    w.part = "spot"
                    w.plate((p + q) / 2 + W.unit(e * m + u * 0.9) * (r + 7) + v * (t - 1) * 20, W.unit(e * m + u * 0.9), v, (10, 4, 10), A)
    t = c - f * L + s * 26 * math.sin(-1.8) * 1.2
    for m in (-1, 1):
        w.part = "fin"
        w.plate(t - f * 26 + u * m * 40, s, W.unit(u * m - f * 0.6), (32, 7, 84), B)
        w.plate(c + f * 52 + s * m * 88 - u * 26, W.unit(u + s * m * 0.4), W.unit(s * m - f * 0.7), (44, 8, 92), B)
        w.part = "fin"
    w.plate(c - f * 34 + u * 74, s, W.unit(u - f * 0.6), (50, 7, 50), B)
    w.part = "shark"
    for i in range(5):
        w.plate(c + f * (L * 0.95) + s * (i - 2) * 15 - u * 3, f, s, (13, 9, 13), C)
    for i in range(5):                                            # and some that live on it
        for m in (-1, 1):
            w.part = "pilotfish"
            p = c + f * (150 - 44 * i) + s * m * (96 + 9 * math.sin(3 * i)) - u * (14 - 22 * (i % 2))
            w.plate(p, s, f, (13, 8, 30), C if i % 2 else A)
            w.plate(p - f * 20, s, W.unit(u), (9, 4, 16), W.BLUE)


def below(w):
    for k in range(7):                                            # squid, that come up at night to have a look too
        a = math.tau * k / 7 + 0.3
        d = spot(a, 0.52 + 0.10 * math.sin(3 * k))
        c = d * 590
        f = turned(d, spot(a, 0.8) - d)
        s = np.cross(d, f)
        w.part = "squid"
        for h in range(3):
            for j in range(5):
                g = math.tau * j / 5
                o = f * math.cos(g) + s * math.sin(g)
                r = (17, 15, 8)[h]
                w.plate(c + d * 25 * h + o * r, W.unit(o + d * 0.2 * h), d, (r * 1.15, 5, 24), C if k % 2 else B)
        for j in range(6):
            g = math.tau * j / 6
            o = f * math.cos(g) + s * math.sin(g)
            for i in range(2):
                w.plate(c - d * (24 + 27 * i) + o * (12 + 8 * i), o, W.unit(-d + o * 0.35 * (-1) ** (i + j)), (6, 4, 27), W.BLUE if i else (C if k % 2 else B))
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(d @ q > math.cos(0.225) for q in SEEN) or z > 0.93:
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, F if abs(d @ F) < 0.9 else S)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 1.0 if z > 0.3 else 1.5
        if n % 3 == 0:
            for j in range(5):
                g = math.tau * j / 5 + n
                o = f * math.cos(g) + s * math.sin(g)
                for h in range(3):
                    w.part = "coral"
                    w.plate(c + (d * (17 + 29 * h) + o * (8 + 13 * h)) * H, W.unit(o + d * 0.2), W.unit(d + o * 0.45), (13 * H, 12 * H, 28 * H), C if n % 2 else B)
        elif n % 3 == 1:
            for j in range(4):
                for h in range(4):
                    g = math.tau * j / 4 + n
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "weed"
                    w.plate(c + o * 23 * H + (d * (17 + 28 * h) + s * 9 * math.sin(1.4 * h + n)) * H, W.unit(o), W.unit(d + s * 0.4 * math.cos(1.4 * h + n)), (17 * H, 4, 27 * H), A)
        else:
            for j in range(8):
                g = math.tau * j / 8
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "coral"
                w.plate(c + (o * 30 + d * 24) * H, W.unit(o + d * 0.9), W.unit(np.cross(d, o)), (30 * H, 9, 22 * H), B if n % 2 else C)

    def paint(d, i, h):
        return ("bed", (W.BLUE, C, B, C)[(i // 2 + h) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    raft(w)
    shark(w)
    top(w)
    below(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "parrot", "flyer", "man", "sail", "hut", "rope", "mast", "log", "spot", "shark", "fin", "pilotfish", "squid", "crest", "wave", "coral", "weed", "bed", "core")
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
    "whole": look(F * 560 + S * 380 + UP * 1010, UP * 740, 104, UP),
    "raft": look(UP * (TOP + 150) + F * 330 + S * 130, UP * (TOP + 110), 104, UP),
    "parrot": look(UP * (TOP + 370) + F * 200 + S * 110, UP * (TOP + 300), 104, UP),
    "under": look(UP * 565 + F * 330 - S * 60, UP * 610, 104, UP),
    "log": look(UP * (TOP + 88) - F * 210 + S * 96, UP * (TOP + 70) + F * 120, 104, UP),
    "far": look(F * -900 + S * 560 + UP * 380, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Barrels", "membrane": "Dinghies", "cytoplasm": ("Castaway", "streams"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harlequin", "Charge", 4), ("CoconutCrab", "Space", 4), ("Murex", "Time", 4), ("SlipperLobster", "Mass", 4), ("Tursiops", "Charge", 2))]
HIVES = []
