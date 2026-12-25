"""The band room under the stage: guitars you can fly into, drums with one skin off, trumpets hung from the roof and harps to thread."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "bandroom"
SEED = 233
NAME = "The Band Room"
DESCRIPTION = "The room under the stage where the band leaves everything. Go in at a guitar by its round hole, through a drum that has lost a skin, down the bell of a trumpet, or between the strings of a harp. Gongs hang at the back, and nobody has told the cicadas to stop."
ORIGIN = {
    "maker": "built to be played: every thing in here is a hollow with a way for the sound to get out",
    "today": "a trail hums as a wing skims it; these are the things that hum was borrowed from",
    "needs": "a prism that sounds its own note when a wing brushes it, low for the long ones and high for the short",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1104.0
AXIS = W.unit(np.array([-0.18, 0.94, 0.29]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def strings(w, a, b, across, n, gap, wide=6):
    """n strings from a to b, side by side."""
    f = W.tangent_pair(W.unit(b - a))[0]
    for k in range(n):
        o = across * (k - (n - 1) / 2) * gap
        w.rod([a + o, b + o], wide, wide, 66, W.BLUE, normal=f, fill=0.97)


def waist(t):
    """Half the width of a guitar at t of the way up its body: a broad belly, a waist, and shoulders."""
    return np.interp(t, (0, 0.05, 0.14, 0.27, 0.40, 0.54, 0.64, 0.76, 0.87, 0.95, 1), (36, 92, 132, 146, 130, 92, 90, 108, 108, 78, 36))


def guitar(w, d, face, team, H=372, deep=100):
    """A guitar standing on its foot: a hollow body with a round hole, and strings from the bridge to the pegs."""
    side = np.cross(d, face)
    foot = d * 462
    p = lambda x, t, z: foot + side * x + d * H * t + face * z
    t = np.linspace(0, 1, 60)
    edge = [p(waist(a), a, 0) for a in t] + [p(-waist(a), a, 0) for a in t[::-1]]
    c = foot + d * H * 0.45
    w.part = "rim"
    w.ring(p(0, 0.585, deep / 2 + 6), face, 58, 14, 15, 12, W.BLUE)
    w.part = "guitar"
    w.rod(edge, deep, 11, 44, team, closed=True, normal=lambda q: W.unit((q - c) + side * ((q - c) @ side) * 0.4), fill=0.92)
    w.part = "guitar"
    for e, z in ((1, deep / 2 + 4), (-1, -deep / 2 - 4)):      # the front, and the back
        for y in np.arange(18, H - 6, 34.0):
            a = waist((y) / H) - 7
            n = max(1, int(round(2 * a / 42)))
            for b in range(n):
                x = -a + 2 * a * (b + 0.5) / n
                if math.hypot(x, y - 0.585 * H) < (74 if e > 0 else 52):
                    continue                                   # in at the hole, and out where the back has split
                w.plate(p(x, y / H, z), face, d, (2 * a / n * 0.92, 9, 31), team)
    neck = p(0, 1, deep / 2 - 8)
    for j in range(6):
        w.plate(neck + d * (20 + 42 * j), face, d, (44, 17, 39), team)
    for j in range(2):
        w.plate(neck + d * (276 + 38 * j) - face * 8 * j, face, d, (66, 15, 35), team)
        for e in (-1, 1):
            w.add(neck + d * (276 + 38 * j) + side * e * 50 - face * 8 * j, W.frame(side, face), (13, 13, 24), W.BLUE, W.SHIELDED)
    w.plate(p(0, 0.25, deep / 2 + 15), face, side, (17, 13, 96), W.BLUE)
    strings(w, p(0, 0.27, deep / 2 + 26), neck + d * 252 + face * 22, side, 4, 13)


def drum(w, c, axis, R, deep, team, skin):
    """A drum: a coloured shell, a pale hoop at each end, cords laced between them, and a skin on one end or none."""
    u, v = W.tangent_pair(axis)
    n = max(12, int(round(math.tau * R / 46)))
    n += n % 2
    w.part = "rim"
    for e in (-1, 1):
        w.ring(c + axis * e * deep / 2, axis, R + 13, 17, 15, n, W.BLUE, fill=0.92)
    for b in range(n):                                         # the lacing goes up and down all the way round
        f0, f1 = math.tau * b / n, math.tau * (b + 1) / n
        s = 1 if b % 2 else -1
        a = c + (u * math.cos(f0) + v * math.sin(f0)) * (R + 16) - axis * s * (deep / 2 - 14)
        z = c + (u * math.cos(f1) + v * math.sin(f1)) * (R + 16) + axis * s * (deep / 2 - 14)
        w.plate((a + z) / 2, W.unit((a + z) / 2 - c), W.unit(z - a), (8, 7, np.linalg.norm(z - a) * 0.84), W.BLUE)
    w.part = "drum"
    rows = max(2, int(round(deep / 42)))
    for a in range(rows):
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c + o * R + axis * deep * ((a + 0.5) / rows - 0.5), o, axis, (math.tau * R / n * 0.91, 9, deep / rows * 0.90), team)
    if skin:
        k = int(R / 40)
        for x in range(-k, k + 1):
            for y in range(-k, k + 1):
                if math.hypot(x, y) * 40 < R - 20:
                    q = math.hypot(x, y) * 40 < R * 0.42
                    w.plate(c + axis * (deep / 2 + 4) + (u * x + v * y) * 40, axis, u, (37, 7, 37), team if q else W.BLUE)


def trumpet(w, c, go, up, team, S=1.0):
    """A trumpet. go is the way it points; its bell is wide enough to land in."""
    side = np.cross(go, up)
    turned(w, c, go, [(0, 17), (120, 20), (170, 30), (208, 54), (228, 96), (234, 118)], lambda t, f: team, course=34, pane=36)
    P = [c - go * 4, c - go * 150, c - go * 196 - up * 26, c - go * 205 - up * 58, c - go * 190 - up * 90, c - go * 150 - up * 112,
         c + go * 96 - up * 112, c + go * 126 - up * 100, c + go * 126 - up * 66, c + go * 92 - up * 56, c - go * 300 - up * 56]
    w.rod(P, 25, 25, 42, team, normal=side, fill=0.93)
    for j in range(3):                                         # three valves, and their buttons
        q = c + go * (-86 + 48 * j) - up * 58 + side * 0
        for e in (-1, 1):
            w.add(q + up * e * 34, W.frame(up, go), (33, 33, 50), W.BLUE)
        w.add(q + up * 84, W.frame(up, go), (12, 12, 36), W.BLUE)
        w.add(q + up * 108, W.frame(up, go), (27, 27, 9), W.BLUE, W.SHIELDED)
    w.ring(c - go * 316 - up * 56, go, 24, 20, 11, 7, W.BLUE)


def harp(w, d, face, team):
    """A harp as tall as a tower: a pillar, a bowed neck, and strings far enough apart to fly between."""
    side = np.cross(d, face)
    foot = d * 460 - side * 120
    p = lambda x, y: foot + side * x + d * y
    w.part = "harp"
    w.rod([p(0, 0), p(0, 420)], 34, 34, 52, team, normal=face, fill=0.93)
    sound = [p(18 + 250 * t, 6 + 215 * t) for t in np.linspace(0, 1, 12)]
    w.rod(sound, 58, 40, 48, team, normal=face, fill=0.93, taper=lambda t: 1.25 - 0.45 * t)
    neck = [p(x, y) for x, y in ((0, 432), (48, 462), (100, 446), (150, 392), (205, 330), (252, 300), (278, 268), (272, 232))]
    w.rod(neck, 40, 30, 44, team, normal=face, fill=0.93)
    w.ring(p(-6, 470), face, 26, 18, 18, 9, W.BLUE)
    X = np.array([(q - foot) @ side for q in neck]); Y = np.array([(q - foot) @ d for q in neck])
    for x in range(30, 252, 27):
        lo, hi = 6 + 215 * (x - 18) / 250 + 34, float(np.interp(x, X[:-1], Y[:-1])) - 24
        if hi - lo > 40:
            w.rod([p(x, lo), p(x, hi)], 9, 9, 64, W.BLUE, normal=face, fill=0.97)


def gong(w, d, face, team):
    """A gong on two cords from the roof, ringed in colour, with a boss in the middle."""
    side = np.cross(d, face)
    c = d * 905
    for r, n, z, t in ((112, 20, 0, team), (76, 14, 5, W.BLUE), (42, 8, 9, team)):
        w.ring(c + face * z, face, r, 34, 9, n, t, face="axis")
    w.add(c + face * 16, W.frame(d, face), (34, 24, 34), W.BLUE, W.SHIELDED)
    w.ring(c, face, 136, 11, 26, 22, W.BLUE)
    for e in (-1, 1):
        w.rod([c + side * e * 70 + d * 128, c + side * e * 70 + d * (WALL - 912)], 8, 8, 34, W.BLUE, normal=face, fill=0.95)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


GUITARS = choose(6, 0.95, lambda d: True, 300)
HARPS = choose(4, 1.2, lambda d: all(angle(d, g) > 0.62 for g in GUITARS), 900)
stood = GUITARS + HARPS
FLOOR = choose(9, 0.50, lambda d: all(angle(d, g) > 0.46 for g in stood), 900)
MOUTHS = [(d, 0.21) for d in choose(5, 0.95, lambda d: all(angle(d, g) > 0.30 for g in stood), 900)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in MOUTHS)
TRUMPETS = choose(9, 0.52, lambda d: off(d, 0.12) and all(angle(d, g) > 0.34 for g in stood), 1200)
GONGS = choose(7, 0.42, lambda d: off(d, 0.08) and all(angle(d, g) > 0.30 for g in stood) and all(angle(d, t) > 0.42 for t in TRUMPETS), 1500)


def build(w):
    for i, d in enumerate(GUITARS):
        guitar(w, d, line(d, i * 2.2), GOLD)
    for i, d in enumerate(HARPS):
        harp(w, d, line(d, i * 1.4 + 0.5), (JADE, RUBY)[i % 2])
    for i, d in enumerate(FLOOR):                              # big drums on their sides to fly through, and small ones stood up
        if i % 3 != 2:
            drum(w, d * 600, line(d, i * 1.9), 122, 128, RUBY, False)
        else:
            drum(w, d * 512, d, 80, 84, RUBY, True)
            for e in (-1, 1):                                  # the sticks, left where they were
                a = d * 572 + line(d, i + 1.57) * e * 20
                w.part = "rim"
                w.rod([a - line(d, i + e * 0.2) * 90, a + line(d, i + e * 0.2) * 96], 12, 12, 60, W.BLUE, normal=d, fill=0.96)
    w.part = "trumpet"
    for i, d in enumerate(TRUMPETS):
        go = W.unit(line(d, i * 2.6) - d * 0.35)
        up = W.unit(d - go * (d @ go))
        trumpet(w, d * 880, go, up, JADE)
        for z in (-130, 84):
            w.rod([d * 880 + go * z + up * 18, d * (WALL - 8) + line(d, i * 2.6) * z], 8, 8, 40, W.BLUE, normal=np.cross(up, go), fill=0.95)
    w.part = "gong"
    for i, d in enumerate(GONGS):
        gong(w, d, line(d, i * 1.1), (GOLD, RUBY, JADE)[i % 3])
    w.part = "mouth"
    for m, a in MOUTHS:
        n = int(math.tau * math.sin(a) * WALL / 58)
        for k in range(n):
            d = W.unit(m * math.cos(a) + line(m, math.tau * k / n) * math.sin(a))
            w.plate(d * (WALL - 6), d, d - m * math.cos(a), (51, 40, 70), W.BLUE)
    w.part = "wall"                                            # padded, in diamonds, so that nobody upstairs can hear
    rows = 46
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 78)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not off(d, 0.07):
                continue
            w.plate(d * (WALL + 14), W.unit(d + AXIS * 0.10 * (-1) ** a), W.unit(np.cross(AXIS, d)), (67, 13, math.tau * math.cos(la) * WALL / n * 0.91), W.BLUE)
    w.part = "floor"                                           # boards
    for la in np.arange(-1.5, 1.51, 0.125):
        n = max(3, int(round(math.tau * math.cos(la) * 440 / 74)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.125) % 2)) / n)
            w.plate(d * 435, d, W.unit(np.cross(AXIS, d)), (50, 8, math.tau * math.cos(la) * 440 / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in stood + FLOOR) > 0.30]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 85)):
        w.sow(clear[j] * 441, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if off(x, 0.1) and all(angle(x, p) > 0.2 for p in TRUMPETS + GONGS)][:44]:
        w.sow(d * (WALL - 12), -d, W.WATER)
    Q.first(w, "rim")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_g, _gf = GUITARS[2], line(GUITARS[2], 4.4)
_h, _hf = HARPS[1], line(HARPS[1], 1.9)
_t, _tf = TRUMPETS[4], line(TRUMPETS[4], 10.4)
_r, _rf = FLOOR[0], line(FLOOR[0], 0)
SHOTS = {
    "whole": eye(at(0.7, 2.0) * 1070, at(0.0, 1.4) * 420, None, 96),
    "guitar": eye(_g * 830 + _gf * 400 - np.cross(_g, _gf) * 150, _g * 700, _g, 84),
    "harp": eye(_h * 700 + _hf * 420, _h * 690, _h, 84),
    "trumpet": eye(_t * 770 + _tf * 330 - np.cross(_t, _tf) * 300, _t * 830, _t, 80),
    "drum": eye(_r * 620 + _rf * 330 + np.cross(_r, _rf) * 80, _r * 600, _r, 84),
}
PARTS = {"nucleus": "Armillary", "cytoplasm": ("Dust", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 1.2},
    {"species": "LanternCap", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.2},
    {"species": "MossBeard", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Firefly", "Time"), ("Cicada", "Charge"), ("Harvestman", "Space"), ("Cicada", "Mass"))]
HIVES = []
