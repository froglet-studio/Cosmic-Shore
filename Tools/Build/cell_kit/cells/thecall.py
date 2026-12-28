"""A tree frog in full voice. The core is its throat, blown out until the light comes through, and the frog is wrapped over the top
and back of it, holding on with all four hands.

The call can be seen: ring after ring of it, going out ahead of the frog and breaking up as it goes. Smaller frogs sit round about
on leaves, each with its own small rings, answering.
"""
import math

import numpy as np

import bodies as B
import detail as D
import land
import room
import world as W

KEY = "thecall"
SEED = 111
NAME = "The Call"
DESCRIPTION = "The core is the glowing throat of a giant tree frog. Ride its call out through ring after ring, loop the great hands, and find the small frogs that answer."
PARTS = {"nucleus": "Trampoline", "membrane": "Kingofthepond", "cytoplasm": ("Pond", "even"), "sky": "Straightthrough"}
ORIGIN = {
    "maker": "a living frog that found a light just the size of its own voice and has been singing with it ever since",
    "today": "a creature makes no sound that does anything",
    "needs": "a call: a ring that goes out through the cell, that every creature of its kind turns toward and answers",
}
Z = W.unit(np.array([0.62, 0.05, 0.78]))                 # the way it faces
Y = W.unit(np.array([0.0, 1.0, 0.0]) - Z * Z[1])
X = np.cross(Y, Z)
HIDE, FLANK, HAND = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def arc(a, r, x=0.0):
    """a radians from straight ahead, up over the top and down the back."""
    return (Z * math.cos(a) + Y * math.sin(a)) * r + X * x


BODY = B.Body(lambda s: arc(0.80 + 2.75 * s, 720 + 45 * math.sin(math.pi * s)),
              [(0, 110), (0.10, 205), (0.22, 262), (0.32, 238), (0.50, 268), (0.72, 236), (0.90, 140), (1, 50)],
              [(0, 40), (0.10, 88), (0.22, 128), (0.32, 122), (0.50, 158), (0.72, 150), (0.90, 95), (1, 40)])


def frog(w):
    w.part = "hide"
    rows = 40

    def dom(s, f, i, k):
        a = abs(f)
        if 1.30 < a < 2.15 and 0.34 < s < 0.86:              # barred flanks
            return W.BLUE if int(s * 34) % 2 else FLANK
        return HIDE
    BODY.lay(w, rows, 45, dom, thick=9, stagger=0.5, skip=lambda s, f, i, k: abs(f) > 2.35 and s < 0.80 or abs(f) > 2.75)
    w.part = "lip"
    for up in (-3, 24):                                      # the wide mouth, shut, in one long line
        P = [BODY.at(0.02 + 0.20 * abs(q) ** 1.6, q * 1.62, 7) - Y * up for q in np.linspace(-1, 1, 40)]
        w.rod(P, 21, 13, 36, W.BLUE if up > 0 else FLANK, normal=lambda p: p)
    w.part = "eye"
    for m in (-1, 1):
        c = BODY.at(0.185, m * 0.86, 34)
        look = W.unit(X * m * 0.9 + Z * 0.55 + Y * 0.35)
        u, v = W.tangent_pair(look)
        for i in range(6):                                   # a ball of rings with an upright slit
            a = 0.20 + 0.33 * i
            r = 84 * math.sin(a)
            n = max(5, int(math.tau * r / 31))
            for k in range(n):
                f = k * math.tau / n
                o = u * math.cos(f) + v * math.sin(f)
                q = look * math.cos(a) + o * math.sin(a)
                slit = abs(q @ np.cross(look, Y)) < 0.15 and i < 3
                w.plate(c + q * 84, q, np.cross(look, o), (28, 9, math.tau * r / n * 0.86), W.BLUE if slit else (HAND if i < 4 else HIDE))
    for m in (-1, 1):
        w.part = "nostril"
        w.ring(BODY.at(0.035, m * 0.45, 6), BODY.out(0.035, m * 0.45), 12, 10, 9, 6, W.BLUE, face="axis")


def limb(w, P, sizes, rows, dom, name):
    C = B.bezier(P, 50)
    n = len(C) - 1
    body = B.Body(lambda s: C[min(n, int(s * n))] + (C[min(n, int(s * n) + 1)] - C[min(n, int(s * n))]) * ((s * n) % 1), sizes)
    w.part = name
    body.lay(w, rows, 34, dom, thick=8, stagger=0.5)
    return C


def hand(w, c, ahead, n_toes, long, spread):
    """Long toes spread flat on the throat, each ending in a round disc."""
    up = W.unit(c)
    ahead = W.unit(ahead - up * (ahead @ up))
    side = np.cross(up, ahead)
    w.part = "toe"
    for k in range(n_toes):
        a = ((k + 0.5) / n_toes - 0.5) * spread
        g = ahead * math.cos(a) + side * math.sin(a)
        L = long * (1 - 0.22 * abs(a))
        P = [B.over(up, g, t * L / 470, 482 - 14 * t + 34 * math.sin(math.pi * t)) for t in np.linspace(0.06, 1, 8)]
        w.rod(P, 29, 24, 31, HAND, normal=lambda p: p, taper=lambda t: 1.1 - 0.35 * t)
        e = P[-1] + W.unit(P[-1] - P[-2]) * 26
        nn = W.unit(e)
        x, y = W.tangent_pair(nn)
        for r, m in ((15, 5), (38, 10)):
            for q in range(m):
                f = q * math.tau / m
                o = x * math.cos(f) + y * math.sin(f)
                w.plate(e + o * r + nn * (10 - 0.006 * r * r), nn + o * r * 0.012, o, (math.tau * r / m * 0.82, 10, 21), W.BLUE if r > 20 and q % 5 == 0 else HAND)


def limbs(w):
    for m in (-1, 1):
        s = BODY.at(0.33, m * 1.95, -20)                     # the arms come round either side of the throat
        elbow = arc(1.2, 560, m * 560)
        wrist = W.unit(Z * 0.55 + Y * -0.02 + X * m * 0.84) * 520
        limb(w, [s, elbow, elbow * 1.05, wrist * 1.15, wrist], [(0, 62), (0.45, 42), (0.8, 38), (1, 31)], 16, lambda q, f, i, k: W.BLUE if i % 5 == 4 else FLANK, "arm")
        hand(w, wrist, Z * 0.5 - X * m * 0.6 - Y * 0.75, 4, 250, 1.7)
        hip = BODY.at(0.80, m * 1.75, -30)                   # the legs folded: thigh out, shin back in, the long foot forward
        knee = arc(3.4, 560, m * 850)
        heel = arc(3.5, 660, m * 330)
        limb(w, [hip, hip + X * m * 160, knee], [(0, 92), (0.4, 84), (1, 48)], 11, lambda q, f, i, k: W.BLUE if i % 4 == 3 else FLANK, "thigh")
        ank = W.unit(-Y * 0.72 - Z * 0.52 + X * m * 0.52) * 535
        limb(w, [knee, knee * 0.9 - Y * 160, ank * 1.2, ank], [(0, 50), (0.4, 47), (1, 31)], 14, lambda q, f, i, k: W.BLUE if i % 4 == 3 else FLANK, "shin")
        hand(w, ank, Z * 0.8 - Y * 0.6 + X * m * 0.1, 5, 300, 1.5)


VOICE = W.unit(Z * 0.93 - Y * 0.37)


def throat(w):
    """The skin of the throat, stretched so thin that it is only its own folds, all running from chin to chest."""
    w.part = "throat"
    u, v = W.tangent_pair(Y)
    for k in range(26):
        f = k * math.tau / 26
        o = u * math.cos(f) + v * math.sin(f)
        P = [(Y * math.cos(a) + o * math.sin(a)) * (442 + 4 * math.sin(9 * a + k)) for a in np.linspace(0.35, 2.80, 30)]
        w.rod(P, 11 + 9 * (k % 2), 8, 39, lambda i, n, k=k: W.BLUE if (i + k) % 6 == 0 else (HAND, FLANK)[k % 2], normal=W.unit, taper=lambda t: 0.5 + 0.7 * math.sin(math.pi * min(1, max(0, t))))
        if k % 2 == 0:
            for a in (0.9, 1.6, 2.3):
                d = Y * math.cos(a) + (u * math.cos(f + 0.12) + v * math.sin(f + 0.12)) * math.sin(a)
                w.sow(d * 424, d, (W.BED, W.CLIMB)[(k // 2 + int(a * 2)) % 2])


def rings(w, c, axis, radii, wide, teams, cone, seed, step=40):
    """Rings of sound: each a circle on a ball about c, broken in more and more places the further out it is."""
    rng = np.random.default_rng(seed)
    u, v = W.tangent_pair(axis)
    for q, r in enumerate(radii):
        for a in cone:
            R = r * math.sin(a)
            n = max(8, int(math.tau * R / step))
            gaps = rng.uniform(0, math.tau, 2 + q)
            for i in range(n):
                f = (i + 0.5) * math.tau / n
                if q > 1 and any(abs((f - g + math.pi) % math.tau - math.pi) < 0.10 + 0.055 * q for g in gaps):
                    continue
                o = u * math.cos(f) + v * math.sin(f)
                d = axis * math.cos(a) + o * math.sin(a)
                w.plate(c + d * r, d, np.cross(axis, o), (wide * (1 - 0.07 * q), 9, math.tau * R / n * 0.86), W.BLUE if i % 9 == 0 else teams[q % len(teams)])


def small(w, d, turn, G, team, k):
    """An answering frog on its leaf."""
    r = 1010
    up = -d                                                  # they sit on the far side and face in
    u, v = W.tangent_pair(d)
    z = u * math.cos(turn) + v * math.sin(turn)
    b = np.cross(up, z)
    at = lambda f, s, h: d * r + (z * f + b * s + up * h) * G
    w.part = "leaf"
    for i in range(-5, 6):
        t = i / 5.6
        half = 92 * (1 - t * t) ** 0.8
        for m in (-1, 1):
            n = max(1, int(half * G / 34))
            for j in range(n):
                q = (j + 0.5) / n * half
                w.plate(at(34 * i, m * (q + 4), -28 - 0.002 * q * q - 0.0011 * (34 * i) ** 2), up + b * m * 0.25, z + b * m * 0.5, (33 * G, 5, half / n * G * 0.9), W.BLUE if j == n - 1 and n > 1 else W.TEAMS[(team + 1) % 3])
    w.part = "small frog"
    t = W.TEAMS[team]
    for i, (f, wide, tall) in enumerate(((-62, 22, 18), (-36, 40, 32), (-8, 46, 38), (22, 42, 36), (48, 38, 27), (70, 22, 15))):
        n = max(6, int(math.tau * (wide + tall) / 2 * G / 30))
        for q in range(n):
            a = (q + 0.5 * (i % 2)) * math.tau / n
            w.plate(at(f, wide * math.sin(a), 12 + 0.22 * f + tall * math.cos(a)), b * math.sin(a) / wide + up * math.cos(a) / tall, z + up * 0.2, (math.tau * (wide + tall) / 2 / n * 0.85 * G, 6, 25 * G), t)
    for m in (-1, 1):
        w.ring(at(48, 25 * m, 56), b * m + z * 0.4, 10 * G, 10 * G, 9 * G, 6, W.BLUE, face="out")
        w.rod([at(-46, 34 * m, 6), at(-10, 82 * m, 18), at(-58, 74 * m, -12), at(-8, 92 * m, -18)], 15 * G, 13 * G, 27 * G, t, normal=up)
        w.rod([at(34, 34 * m, 6), at(44, 62 * m, 0), at(66, 58 * m, -18)], 12 * G, 11 * G, 23 * G, t, normal=up)
    sac = at(84, 0, -2)
    for g in W.fibonacci(20):
        w.plate(sac + g * 25 * G, g, W.tangent_pair(g)[0], (17 * G, 4, 17 * G), W.BLUE)
    w.part = "answer"
    rings(w, sac, W.unit(z * 0.75 + up * 0.65), [62 * G, 96 * G, 130 * G], 13, [t], (0.55, 1.0), 40 + k, 24)
    w.sow(at(-120, 0, -20), up, W.BASKET)


def answering(w):
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 40, 0.42):
        if not rm.free(d * 1000, 120, 20) or d @ VOICE > 0.80:
            continue
        small(w, d, rng.uniform(0, math.tau), rng.uniform(0.92, 1.2), (2, 1, 2, 0)[n % 4], n)
        rm.see()
        n += 1
        if n >= 15:
            break


def build(w):
    frog(w)
    limbs(w)
    throat(w)
    w.part = "call"
    rings(w, np.zeros(3), VOICE, [590, 690, 790, 890, 990, 1090], 46, [HAND, FLANK, HAND], (0.30, 0.56, 0.82), SEED)
    answering(w)
    B.plots(w, W.LEDGE, 9, parts=("hide",))
    B.plots(w, W.BASKET, 9, air=(620, 860))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)
    land.first(w, "eye", "nostril", "lip")


SHOTS = {
    "whole": {"pos": (W.unit(Z * 0.70 + X * 0.72 + Y * 0.20) * 1240).tolist(), "target": (Y * 120 - Z * 60).tolist(), "fov": 88},
    "face": {"pos": (W.unit(Z + Y * 0.42 + X * 0.10) * 1240).tolist(), "target": (Y * 330).tolist(), "fov": 82},
    "back": {"pos": (W.unit(-Z * 0.7 + X * 0.65 + Y * 0.35) * 1240).tolist(), "target": (-Z * 140).tolist(), "fov": 84},
    "call": {"pos": (W.unit(VOICE + X * 0.2) * 560).tolist(), "target": (W.unit(VOICE + X * 0.55 + Y * 0.2) * 1100).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Charge"), ("Dragonfly", "Time"), ("Dragonfly", "Mass"), ("Beetle", "Space"), ("Wisp", "Time"))]
HIVES = []
