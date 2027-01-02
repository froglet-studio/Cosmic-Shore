"""Two seals under the ice, one each side of the core, singing at each other, and a hole over the top to breathe through.

People on the ice can hear it through their boots.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "iceseals"
SEED = 1405
NAME = "Is That You or the Wireless"
DESCRIPTION = "There's six feet of ice, and under that it's green, and they're down there making a noise like a spaceship. It goes chirp, and then it goes peeow, and there's one that starts at the top and falls all the way to the bottom like somebody dropping a planet. The people who live in the hut upstairs lie in bed and listen to it coming through the floor. A band borrowed some of it once. He's got one hole, and it's his, he's scraped it open with his front teeth every day since May, and when his teeth are gone that'll be that. He's telling somebody. She's half a mile off and it might be next door. She's thought about it, and gone wheep. He's so pleased that he's upside down."
SUBJECT = "A pair of Weddell seals calling to each other under the ice by a breathing hole."
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Icebergtall", "cytoplasm": ("Hauledout", "even"), "sky": "Icecave"}
ORIGIN = {
    "maker": "living seals, and ice thick enough to walk on",
    "today": "two creatures who are keeping in touch",
    "needs": "a green sea with a white lid on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SONG, ICE, SEAL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def seal(w, pts, k, part, over):
    P = curve(pts, 600, 960, 27); n = len(P); tube_(w, P, [(0, 40 * k), (0.12, 66 * k), (0.4, 164 * k), (0.65, 170 * k), (0.85, 108 * k), (1, 88 * k)], part, 38, 13, lambda t, f, i, q: ICE if abs(f) > 1.95 and (i + q) % 3 else W.BLUE if i % 7 == 6 else SONG if (i * 5 + q * 3) % 14 == 0 else SEAL, over)
    c = P[-1]; g = W.unit(P[-1] - P[-4]); f = W.unit(g + Z * 0.55); u = W.unit(over - f * (over @ f)); s = np.cross(u, f); c = c + g * 66 * k; w.part = part + " head"; ball(w, c, (s, u, f), (100 * k, 92 * k, 106 * k), 90, (30, 18, 30), lambda i, d: W.BLUE if i % 10 == 0 else SEAL)
    for q in range(12):                                                    # an open mouth, very round
        a = q / 12 * math.tau; w.part = part + " mouth"; w.plate(hold(c + f * 122 * k + (s * math.cos(a) + u * math.sin(a)) * 50 * k, 474, 1140), W.unit(f + (s * math.cos(a) + u * math.sin(a)) * 0.6), s * math.cos(a) + u * math.sin(a), (28 * k, 17, 26), ICE if q % 3 else W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.72 + u * 0.55 + f * 0.45) * 106 * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1140), o, u, (46 * k, 22, 46 * k), ICE); w.plate(hold(e + o * 21, 474, 1140), o, u, (24, 17, 24), W.BLUE)
        i = int(0.70 * n); w.part = part + " flipper"; d = W.unit(s * m * 0.80 - g * 0.55 - u * 0.25)
        for j in range(3):
            w.rod([hold(P[i] + s * m * 150 * k + g * 26 * (j - 1) + d * (10 + 24 * h), 474, 1112) for h in range(7 - j)], 25, 15, 23, lambda h, *_, j=j: W.BLUE if h == 6 - j else SEAL, normal=u)
        g0 = W.unit(P[0] - P[3])
        for j in range(3):
            w.part = part + " tail"; w.rod([hold(P[0] + W.unit(g0 + s * m * (0.25 + 0.30 * j)) * (22 + 24 * h), 474, 1112) for h in range(6 - j // 2)], 26, 15, 23, lambda h, *_: W.BLUE if h == 4 else SEAL, normal=u)
    return c, f


def song(w, c, f, n0):
    """The noise that it's making, going away and getting wider."""
    s = W.unit(np.cross(f, Y)); u = np.cross(s, f)
    for k in range(n0):
        r = 60 + 34 * k; q0 = c + f * (190 + 62 * k); n = max(9, int(math.tau * r / 42)); w.part = "song"
        for q in range(n):
            a = q / n * math.tau; p = q0 + (s * math.cos(a) + u * math.sin(a)) * r
            if 490 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(s * math.cos(a) + u * math.sin(a) + f * 0.3), f, (math.tau * r / n * 0.80, 30, 34), W.BLUE if k % 3 == 2 else SONG)


def lid(w):
    for i in range(-15, 16):
        for j in range(-14, 15):
            x, z = 72 * i + 36 * (j % 2), 72 * j; d = math.hypot(x + 60, z - 40); p = at(x, 905 - 0.00018 * (x * x + z * z) * 1.3 + 16 * math.sin(0.7 * i) * math.cos(0.6 * j), z); w.part = "ice"
            if 640 < np.linalg.norm(p) < 1112 and d > 150:
                w.plate(p, W.unit(at(0.12 * math.sin(2 * i + j), 1, 0.12 * math.cos(i + 2 * j))), X, (66, 7, 66), W.BLUE if (2 * i + j) % 8 == 0 or d < 200 else ICE)
    for q in range(26):                                                    # daylight, coming down the hole
        a = q * W.GOLDEN; r = 130 * math.sqrt((q + 0.5) / 26); w.part = "light"; w.rod([v for v in [at(-60 + r * math.cos(a) * (1 + 0.05 * i), 880 - 27 * i, 40 + r * math.sin(a) * (1 + 0.05 * i)) for i in range(3 + q % 7)] if 500 < np.linalg.norm(v) < 1090], 11, 11, 25, lambda i, *_: W.BLUE if i % 4 == 0 else ICE)
    for q in range(34):                                                    # and ice that hangs underneath
        a = q * W.GOLDEN; r = 260 + 560 * ((q * 0.7549) % 1); w.part = "icicle"; w.rod([v for v in [at(r * math.cos(a), 850 - 0.00024 * r * r - 24 * i, r * math.sin(a)) for i in range(2 + q % 5)] if 560 < np.linalg.norm(v) < 1108] or [at(0, 860, -300)], 28, 28, 23, lambda i, *_: ICE, taper=lambda t: 1.3 - 0.9 * t)


def floor_(w):
    for i in range(150):
        a = i * W.GOLDEN; r = 40 + 640 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), -930 + 0.02 * r * math.sin(3 * a), r * math.sin(a)); w.part = "floor"
        if np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(at(0.2 * math.sin(3 * i), 1, 0.2 * math.cos(2 * i))), X, (60, 30, 54), W.BLUE if i % 8 == 0 else ICE if i % 4 == 0 else SONG)


def build(w):
    c, f = seal(w, [at(560, -800, -60), at(800, -540, -30), at(880, -180, 0), at(800, 170, 40), at(620, 420, 90)], 1.0, "him", X)
    song(w, c, W.unit(at(-0.75, 0.16, 0.64)), 5)
    c, f = seal(w, [at(-430, 640, -60), at(-700, 520, -30), at(-860, 240, 0), at(-850, -100, 40), at(-700, -380, 90)], 0.86, "her", -X)
    song(w, c, W.unit(at(0.72, -0.30, 0.62)), 5)
    lid(w)
    floor_(w)
    B.first(w, "him eye", "her eye", "him mouth", "her mouth", "him head", "her head", "him flipper", "her flipper", "him", "her", "him tail", "her tail", "song", "ice", "light", "icicle", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "him": {"pos": at(360, 460, 1080).tolist(), "target": at(560, 480, 180).tolist(), "fov": 80},
    "her": {"pos": at(-300, -480, 1080).tolist(), "target": at(-560, -440, 180).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Mass"), ("Squid", "Time"), ("Isopod", "Charge"), ("Minnow", "Space"))]
HIVES = []
