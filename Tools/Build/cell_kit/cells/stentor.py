"""A stentor, the pond's own trumpet, with the core in its bell; and four more on the same stem, each a step further into losing its temper.

It is one cell and has no brain. In 1906 somebody sat at a microscope and kept puffing grains of red dye at one. First it bent out of the way. Then it blew
the grains back. Then it shut itself up like a fist. Then it let go and swam off to live somewhere else. Nobody has explained how a thing with nothing to
think with can lose patience in the right order.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stentor"
SEED = 1101
NAME = "Not Today, Thank You"
DESCRIPTION = "A stentor, a living trumpet from a pond, with the core in its bell and supper spinning in at the top. Ride the current down over the rim, go round the crown of oars, and slip out between the stripes of its side. Four more on the same stem have been bothered by somebody. One leans away, one blows, one has shut like a fist, and one has let go and is leaving."
ORIGIN = {
    "maker": "a stem in a still pond, and somebody with a dropper",
    "today": "it is laid whole, five animals at five moments of one bad mood",
    "needs": "a rooted creature that answers the same nuisance differently each time, first leaning, then shutting, then leaving",
}
FOOD, SKIN, CROWN = W.TEAMS
AX = W.unit([0.30, 0.38, 0.87])                                           # which way the trumpet opens
X, Y = W.tangent_pair(AX)
LIP, FOOT, WIDE = 640.0, 1085.0, 735.0


def girth(z):
    """A trumpet: a stalk, a belly round the core, and a bell that opens all at once."""
    t = (z + FOOT) / (LIP + FOOT)
    belly = 520 * math.exp(-((z - 20) / (1300 if z > 20 else 475)) ** 2)
    bell = 330 * max(0.0, (z - 120) / (LIP - 120)) ** 1.7 + 40 * max(0.0, z / LIP)
    return max(50 + 60 * t, belly) + bell


SCALE = WIDE / girth(LIP)


def axis(z):
    """The stalk leans a little, as anything rooted does."""
    s = max(0.0, (-z - 380) / 700)
    return AX * z + X * 150 * s * s


def spot(z, a, lift=0.0):
    return axis(z) + (X * math.cos(a) + Y * math.sin(a)) * (girth(z) * SCALE + lift)


def face(z, a):
    e = 5.0
    u = W.unit(spot(z + e, a) - spot(z - e, a))
    v = -X * math.sin(a) + Y * math.cos(a)
    n = W.unit(np.cross(v, u))
    o = X * math.cos(a) + Y * math.sin(a)
    return spot(z, a), (n if n @ o > 0 else -n), u


def little(w, line, wide, skin, crown, open_=1.0, stripes=7, tuft=True):
    """Another one, drawn along `line` from its foot to its lip."""
    P = W.resample(np.array(line, float), 33)
    n = len(P)
    T = [W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)]
    x = W.tangent_pair(T[0])[0]
    rim = None
    w.part = "small"
    for i in range(n):
        x = W.unit(x - T[i] * (x @ T[i]))
        y = np.cross(T[i], x)
        t = i / (n - 1)
        r = wide * (0.13 + 0.42 * math.sin(math.pi * min(t / 1.25, 1)) ** 1.6 + open_ * 0.55 * t ** 5)
        k = stripes if r > 0.36 * wide else 4
        if r < 24:
            w.plate(P[i], x, T[i], (30, 30, 30), skin)
            rim = (P[i], x, y, r)
            continue
        for g in range(k):
            a = math.tau * g / k
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(P[i] + o * r, o, T[i], (math.tau * r / k * 0.60, 12, 30), skin)
        rim = (P[i], x, y, r)
    c, x, y, r = rim
    w.part = "tuft"
    if tuft:
        k = max(int(math.tau * r / 26), 8)
        for g in range(k):
            a = math.tau * g / k
            o = x * math.cos(a) + y * math.sin(a)
            v = -x * math.sin(a) + y * math.cos(a)
            d = W.unit(T[-1] + o * 0.7 + v * 0.5 * math.sin(4 * a))
            w.plate(c + o * (r + 12) + d * 34, v, d, (15, 9, 46), crown)
    return c, T[-1], r


def build(w):
    # the skin: stripes from foot to lip, a coloured one and then a way through
    w.part = "stripe"
    z = -FOOT + 30
    j = 0
    while z < LIP - 12:
        r = girth(z) * SCALE
        _, _, u = face(z, 0)
        slant = max(abs(u @ AX), 0.30)
        n = 18 if r > 430 else 9 if r > 150 else 6
        share = 0.52 if r > 430 else 0.60
        across = math.tau * r / n * share
        k = 2 if across > 84 else 1
        for g in range(n):
            for m in range(k):
                a = math.tau * (g + share * ((m + 0.5) / k - 0.5)) / n + 0.10 * math.sin(z / 260)
                p, nn, u = face(z, a)
                w.plate(p, nn, u, (across / k * 0.94, 10, 43), SKIN)
        z += 47 * slant
        j += 1
    # its own fur, a row of hairs down both edges of every stripe, leaning over in waves
    w.part = "fur"
    for g in range(18):
        for side in (-1, 1):
            for j in range(34):
                z = -150 + 21.5 * j + 10 * (g % 2)
                a = math.tau * (g + side * 0.285) / 18 + 0.10 * math.sin(z / 260)
                p, nn, u = face(z, a)
                lean = W.unit(nn + u * 0.75 * math.sin(z / 62 + 0.7 * g) + np.cross(nn, u) * 0.25 * side)
                w.plate(p + lean * 31, u, lean, (7, 6, 40), W.BLUE)
    # one pale cord down the middle of every other way
    w.part = "cord"
    for g in range(0, 18, 1):
        L = [spot(z, math.tau * (g + 0.5) / 18 + 0.10 * math.sin(z / 260), -20) for z in np.linspace(20, LIP - 20, 40)]
        if g % 3 == 0:
            w.rod(np.array(L), 9, 9, 46, W.BLUE, fill=0.95)
    # the floor of the bell: grooves winding in toward the throat, with the core lying in the middle like a pearl
    w.part = "floor"
    for g in range(16):
        L = []
        for s in np.linspace(0, 1, 26):
            r = WIDE - 58 - 262 * s
            a = math.tau * g / 16 + 1.15 * s
            L.append(AX * (LIP - 26 - 88 * math.sin(s * math.pi / 2)) + (X * math.cos(a) + Y * math.sin(a)) * r)
        w.rod(np.array(L), 62, 9, 44, FOOD, normal=AX, taper=lambda t: 1 - 0.38 * t, fill=0.94)
    w.part = "rim"
    w.ring(AX * (LIP + 6), AX, WIDE + 6, 26, 30, 110, W.BLUE, fill=0.97)
    # the crown: hundreds of oars on the lip, beating in waves, and winding in down the throat
    w.part = "oar"
    N = 150
    for i in range(N):
        a = math.tau * i / N
        o = X * math.cos(a) + Y * math.sin(a)
        v = -X * math.sin(a) + Y * math.cos(a)
        q = math.sin(9 * a)
        d = W.unit(AX * 1.0 + o * (0.42 + 0.30 * q) + v * 0.42 * math.cos(9 * a))
        b = AX * (LIP + 26) + o * (WIDE + 6)
        long = 122 + 30 * q
        for h in range(3):
            w.plate(b + d * (18 + long * (h + 0.5) / 3) + o * 4 * h * h, v, d, (29 - 5 * h, 19, long / 3 * 0.93), CROWN)
    # the throat: the crown winds in off the lip and goes down one side
    mouth = 0.55
    o0 = X * math.cos(mouth) + Y * math.sin(mouth)
    L = []
    for s in np.linspace(0, 1, 90):
        r = 96 - 30 * s
        a = mouth + math.pi + 3.2 * math.tau * s
        c = AX * (LIP - 30 - 430 * s) + o0 * (585 - 25 * s)
        L.append(c + (o0 * math.cos(a) + np.cross(AX, o0) * math.sin(a)) * r)
    w.part = "throat"
    w.rod(np.array(L), 44, 22, 36, CROWN, fill=0.92, normal=lambda p: p - (AX * (p @ AX) + o0 * 570))
    # what it thinks with, if it thinks: a string of beads down one side, and the core is the largest
    w.part = "bead"
    for i in range(9):
        z = -430 - 58 * i if i > 3 else 250 - 0 * i
        if i <= 3:
            a = mouth + 2.2 + 0.42 * i
            z = 300 - 210 * i
            c = axis(z) + (X * math.cos(a) + Y * math.sin(a)) * max(girth(z) * SCALE - 84, 0)
        else:
            z = -470 - 92 * (i - 4)
            c = axis(z)
        if np.linalg.norm(c) < 480:
            c = W.unit(c) * 480
        for d in W.fibonacci(26):
            w.plate(c + d * 37, d, W.tangent_pair(d)[0], (24, 20, 24), CROWN)
    # the current: three winds of water running in over the lip, thick with supper
    w.part = "current"
    for g in range(3):
        L = []
        for s in np.linspace(0, 1, 70):
            r = 560 - 330 * s
            a = math.tau * g / 3 + 0.4 + 4.6 * s
            L.append(AX * (985 - 285 * s ** 0.8 - 40 * math.sin(3 * s)) + (X * math.cos(a) + Y * math.sin(a)) * r)
        L = W.resample(np.array(L), 30)
        w.rod(L, 11, 11, 30, W.BLUE, fill=0.95)
        w.part = "supper"
        for i in range(5, len(L) - 3, 4):
            u = W.unit(L[i + 1] - L[i - 1])
            s, q = W.tangent_pair(u)
            b = 2.4 * i
            o = s * math.cos(b) + q * math.sin(b)
            c = L[i] + o * 46
            for m in range(4):
                v = u * math.cos(m * math.pi / 2) + np.cross(o, u) * math.sin(m * math.pi / 2)
                w.plate(c + v * 13, v, o, (20, 14, 34), FOOD)
        w.part = "current"
    # the stem it stands on, bent round the back of the world, with a leaf at each end
    w.part = "stem"
    Z = np.cross(AX, X)
    foot = axis(-FOOT)
    back = W.unit(foot)
    way = W.unit(Y - back * (Y @ back))
    stem = [(back * math.cos(t) + way * math.sin(t)) * 1132 for t in np.linspace(-1.95, 1.95, 120)]
    for k in range(5):
        a0 = math.tau * k / 5
        L = []
        for i, p in enumerate(stem):
            r = W.unit(p)
            side = np.cross(r, W.unit(stem[min(i + 1, 119)] - stem[max(i - 1, 0)]))
            a = a0 + 0.05 * i
            L.append(p + (r * math.cos(a) + side * math.sin(a)) * 27)
        w.rod(np.array(L), 25, 12, 46, FOOD, normal=None, fill=0.93)
    w.part = "leaf"
    for t0, lean in ((-1.5, 1), (-0.95, -1), (0.62, 1), (1.12, -1), (1.7, 1)):
        p = back * math.cos(t0) + way * math.sin(t0)
        u = -back * math.sin(t0) + way * math.cos(t0)
        side = np.cross(p, u) * lean
        for i in range(13):
            s = i / 12
            half = 78 * math.sin(math.pi * (0.10 + 0.90 * s)) ** 0.8
            q = W.unit(p + side * (0.06 + 0.52 * s) + u * 0.20 * s * s)
            f = W.unit(side - q * (side @ q))
            c = q * (1128 - 36 * math.sin(math.pi * s))
            x = np.cross(q, f)
            w.plate(c, q, f, (12, 14, 40), W.BLUE)
            for e in (-1, 1):
                w.plate(c + x * e * (10 + half / 2), W.unit(q + x * e * 0.25), f, (half, 9, 40), FOOD)
    # hornwort, growing up all round: a green stem with a whorl of forked needles at every joint
    for i, az in enumerate((14, 48, 116, 146, 204, 232, 262, 288, 340)):
        az = math.radians(az)
        top = 0.75 - 0.18 * (i % 3)
        L = []
        for t in np.linspace(-0.92, top, 60):
            b = az + 0.16 * math.sin(3.1 * t + 1.7 * i)
            q = AX * math.sin(t) + (X * math.cos(b) + Y * math.sin(b)) * math.cos(t)
            L.append(q * (1035 + 50 * math.sin(4.2 * t + 2.3 * i)))
        L = W.resample(np.array(L), 29)
        w.part = "weed"
        w.rod(L, 13, 13, 29, FOOD, fill=0.94)
        w.part = "needle"
        for j in range(2, len(L) - 1, 3):
            u = W.unit(L[j + 1] - L[j - 1])
            a, b = W.tangent_pair(u)
            near = 1 - 0.55 * j / len(L)
            for m in range(7):
                q = math.tau * (m + 0.5 * (j % 2)) / 7
                o = a * math.cos(q) + b * math.sin(q)
                v = np.cross(u, o)
                e = W.unit(o + u * 0.45)
                w.plate(L[j] + e * (12 + 26 * near), v, e, (8, 8, 46 * near), FOOD)
                for f in (-1, 1):
                    h = W.unit(e + v * 0.42 * f + u * 0.35)
                    w.plate(L[j] + e * (12 + 53 * near) + h * 23 * near, v, h, (6, 6, 40 * near), W.BLUE if (j // 3) % 4 == 0 else FOOD)
    # supper on its way down: bubbles of pond water between the skin and the core, each with something in it
    w.part = "bubble"
    for i in range(14):
        z = 380 - 46 * i
        a = 2.4 * i + 0.7
        c = axis(z) + (X * math.cos(a) + Y * math.sin(a)) * (girth(z) * SCALE - 62)
        if np.linalg.norm(c) < 474:
            continue
        x, y = W.tangent_pair(W.unit(c))
        for ax, rr in ((W.unit(c), 44), (x, 36)):
            w.ring(c, ax, rr, 9, 9, 13, W.BLUE, fill=0.95)
        for d in W.fibonacci(8):
            w.plate(c + d * 13, d, W.tangent_pair(d)[0], (14, 10, 14), FOOD)
    # the other four, each one step further into its temper
    def root(t):
        return (back * math.cos(t) + way * math.sin(t)) * 1090

    def reach(t, long, bend=0.0, to=None):
        p = root(t)
        inn = -W.unit(p)
        s_ = np.cross(inn, way) if to is None else to
        return [p + inn * long * s + W.unit(s_) * bend * long * s * s for s in np.linspace(0, 1, 24)]
    face_ = W.unit(np.cross(back, way))
    little(w, reach(0.66, 520, 0.62, face_), 235, SKIN, CROWN, stripes=8)                                   # it leans away
    c, d, r = little(w, reach(-0.66, 480, 0.12, -face_), 245, FOOD, CROWN, stripes=8)                           # it blows
    w.part = "puff"
    for i, e in enumerate(W.fibonacci(150)):
        if e @ d > 0.62 and i % 3 < 2:
            q = c + e * (190 + 62 * (i % 3))
            w.plate(q, e, W.tangent_pair(e)[0], (17, 17, 26), SKIN)
    p = root(-1.30)                                                                                     # it shuts
    inn = -W.unit(p)
    w.part = "fist"
    w.rod(np.array([p + inn * s for s in (0, 40, 80)]), 34, 34, 36, SKIN, fill=0.95)
    for e in W.fibonacci(170):
        long = 128 * (1 + 0.10 * (e @ inn))
        side = np.cross(e, inn)
        if np.linalg.norm(side) < 0.12:
            continue
        w.plate(p + inn * 205 + e * long, e, W.unit(np.cross(side, e)), (31, 15, 38), SKIN)
    a = W.unit(way * 0.93 - back * 0.20 + face_ * 0.32)                                                 # it leaves
    u = W.unit(np.cross(a, W.unit(back + 0.3 * face_)))
    little(w, [a * 930 + u * s for s in np.linspace(-230, 230, 20)], 200, SKIN, CROWN, 0.45)
    w.part = "wake"
    for g in range(3):
        L = [a * 930 - u * (235 + 260 * s) + (W.unit(a) * math.cos(7 * s + g * 2.1) + np.cross(u, a) * math.sin(7 * s + g * 2.1)) * (18 + 62 * s) for s in np.linspace(0, 1, 26)]
        w.rod(np.array(L), 8, 8, 30, W.BLUE, fill=0.7, taper=lambda t: 1 - 0.5 * t)
    k = 0
    for i in range(24):
        t = -1.7 + 3.4 * ((i * 0.618) % 1)
        p = back * math.cos(t) + way * math.sin(t)
        s = np.cross(p, -back * math.sin(t) + way * math.cos(t)) * (1 if i % 2 else -1)
        w.sow(p * 1096 + s * 8, -p, (W.BED, W.LEDGE)[i % 2]) if i % 4 < 2 else w.sow(*(lambda f: (f[0] - f[1] * -20, f[1]))(face(-200 + 34 * i, 1.0 + 2.4 * i)), (W.CLIMB, W.WATER)[i % 2])
    land.first(w, "rim", "oar", "throat", "bead", "supper", "tuft", "cord")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(W.unit(X * 0.62 + Y * -0.62 + AX * -0.30) * 1165, AX * 20, 112, AX),
    "crown": eye(W.unit(AX * 0.88 + X * -0.62 + Y * 0.1) * 1165, AX * 420, 98, W.unit(AX)),
    "lip": eye(AX * 745 + (X * math.cos(3.3) + Y * math.sin(3.3)) * 590, AX * 640 + (X * math.cos(4.7) + Y * math.sin(4.7)) * 560, 100, AX),
    "stem": eye(W.unit(-AX * 0.62 - X * 0.75 + Y * 0.1) * 1140, AX * -480 + X * 200, 108, AX),
}
PARTS = {"nucleus": "Koipond", "membrane": "Oneleg", "cytoplasm": ("Plankton", "streams"), "sky": "Reedtip"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Hydra", "Charge"), ("Vorticella", "Mass"), ("Daphne", "Space"), ("Tadpole", "Time"), ("Spore", "Charge"))]
HIVES = []
