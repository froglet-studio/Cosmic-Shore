"""The inside of a plank, in the side of a ship, a very long way from land."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, hull, line

KEY = "nothingwrongwiththisboat"
SEED = 5090
NAME = "There Is Nothing Wrong with This Boat"
DESCRIPTION = "From the outside you would not know. There is one hole, and it is the size of a pin. The captain has been round and knocked on it, and it went tock, and he said, sound as a bell. He should have listened to what came back. In here it is mostly not there. There are ninety tunnels, and they go on for miles, and they are as round as a pencil and as smooth as a cup, because each of them has been painted white all the way along by the person who dug it. They never bump into one another. You can hear the next one coming through the wood, scrape, scrape, and you both go a bit to the left. It is thought to be very rude to break through. Nobody has ever been to the end. What would you want with an end. They eat as they go, and what they eat is the boat. The core is one of them. He has a hat made of two shells with teeth on it. He is not a bad person. He likes a nice bit of oak. He has started to notice a sort of a light in front of him, and it is quite wet, and he thinks that it is probably nothing."
ORIGIN = {
    "maker": "somebody with a hard hat who was fond of oak",
    "today": "if you can hear scraping then go a bit to the left",
    "needs": "the inside of a great curved wooden hull with thick brown boards and rows of pegs, bored through everywhere by round white tunnels that wind over and under each other and never touch, each with a little face at the end of it wearing a hat of two shells, heaps of sawdust, thin jets of sea water coming in at the seams, a cork, the feet of a captain on the deck above, a barrel, a row of ribs, fish looking in through a crack, and in the middle the round front of a worm in a helmet with two rows of teeth, looking pleased",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def worm(w):
    """He is not a bad person."""
    w.part = "worm"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.28 * e, y + 0.02) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.54 * e, y + 0.26) < 0.12 for e in (-1, 1)):
                return RUBY
        return RUBY if int((d @ FACE + 1) * 9) % 3 == 0 and d @ FACE < 0.3 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "helmet"                                                # two shells, with teeth on
    for e in (-1, 1):
        for q in range(9):
            th = 0.16 + 0.135 * q
            n = 10
            for k in range(n):
                g = math.pi * (0.03 + 0.94 * (k + 0.5) / n)
                ax = W.unit(X * 0.30 * e + UP * 0.80 + Z * 0.34)
                u = W.unit(np.cross(ax, Z)) * -1; v = np.cross(ax, u)
                gg = g - math.pi / 2 if e > 0 else g + math.pi / 2
                d = W.unit(ax * math.cos(th) + (u * math.cos(gg) + v * math.sin(gg)) * math.sin(th))
                if d @ FACE > 0.80 or d[1] < -0.1:
                    continue
                w.plate(d * (532 + 10 * (q % 2)), d, np.cross(d, W.unit(ax + 0.01 * X)), (54, 34, math.pi * 540 * math.sin(th) / n * 0.92), GOLD if q % 2 else W.BLUE)
        for j in range(7):
            p, m = spot(FACE, e * (0.10 + 0.105 * j), 0.60 - 0.030 * j * j * 0.55, 556)
            w.rod([p + UP * 30, p - UP * 34 + FACE * 26], 40, 30, 38, GOLD, normal=FACE, taper=lambda t: 1.2 - 0.85 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.28 * e, -0.02, [(76, 22, JADE), (50, 24, W.BLUE), (24, 24, RUBY)], 512)
    w.part = "smile"
    w.rod([spot(FACE, 0.80 * (t - 0.5), -0.36 - 0.17 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 14)], 34, 30, 34, RUBY, normal=FACE)
    for e in (-1, 1):
        p, m = spot(FACE, 0.05 * e, -0.50, 522)
        w.plate(p, m, UP, (38, 24, 52), W.BLUE)


def tunnel(w, P, R, t, face=True):
    """As round as a pencil, and as smooth as a cup."""
    P = [np.array(p, float) for p in P]
    Q = []
    for i in range(len(P) - 1):                                      # a smooth way through the points
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for s in np.linspace(0, 1, 9)[:-1]:
            Q.append(0.5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (3 * p1 - p0 - 3 * p2 + p3) * s ** 3))
    Q.append(P[-1])
    w.part = "tunnel"
    n = max(7, int(math.tau * R / 44))
    acc = 0.0
    last = None
    for i in range(1, len(Q)):
        acc += np.linalg.norm(Q[i] - Q[i - 1])
        if last is not None and acc < 62:
            continue
        acc = 0.0; last = i
        if not 575 < np.linalg.norm(Q[i]) < 1070:
            continue
        w.ring(Q[i], W.unit(Q[i] - Q[i - 1]), R, 52, 12, n, t if (i // 3) % 5 == 0 else W.BLUE)
    if face:
        c, f = Q[-1], W.unit(Q[-1] - Q[-2])
        w.part = "neighbour"
        ball(w, c + f * 20, R * 0.8, UP, RUBY, 24, 12)
        s = W.unit(np.cross(UP, f))
        for e in (-1, 1):
            for q in range(3):
                w.rod([c + f * (30 + 16 * q) + UP * R * (0.9 - 0.1 * q) + s * 6 * e, c + f * (30 + 16 * q) + UP * R * 0.55 + s * R * (0.86 - 0.08 * q) * e], 14, 12, 34, GOLD, normal=f)
            w.plate(c + f * R * 0.95 + s * 17 * e + UP * 4, f, UP, (13, 14, 16), JADE)


def hull(w):
    T = [([(-900, -330, 330), (-620, -120, 560), (-560, 330, 520), (-820, 460, 60), (-640, 560, -420)], 62, JADE),
         ([(900, 420, 200), (700, 60, 420), (780, -330, 100), (560, -560, -300), (120, -700, -520)], 66, JADE),
         ([(-320, 860, 330), (160, 740, 420), (520, 640, 120), (640, 420, -440), (330, 160, -800)], 58, RUBY),
         ([(560, -760, 330), (60, -760, 420), (-460, -640, 200), (-760, -420, -260), (-840, 0, -330)], 64, JADE),
         ([(-120, -900, -420), (-330, -420, -760), (40, 60, -900), (420, 480, -760), (180, 860, -330)], 56, RUBY),
         ([(960, 0, -330), (760, 160, -560), (760, 640, -230), (300, 940, 60)], 50, JADE),
         ([(-950, 160, 240), (-880, -180, -60), (-560, -560, -500), (-160, -330, -900)], 48, RUBY)]
    for P, R, t in T:
        tunnel(w, P, R, t)
    w.part = "plank"
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    n, rows = 26, 12
    for q in range(rows):
        s = (q + 0.5) / rows
        th = -1.12 + 2.0 * s
        y, r = 1075 * math.sin(th), 1075 * math.cos(th)
        m = max(8, int((A1 - A0) * r / 230))
        for k in range(m):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / m
            c = on_(a, y, r)
            o = W.unit(c)
            v = on_(a + math.pi / 2, 0, 1)
            u = np.cross(o, v) if np.cross(o, v)[1] > 0 else -np.cross(o, v)
            L = (A1 - A0) * r / m
            for j in range(3):
                h = math.sin(12.9 * k + 78.2 * q + 37.7 * j) * 43758.5; h -= math.floor(h)
                w.plate(c + u * (j - 1) * 52 - o * 9 * h, o, v, (46, 18, L * 0.95), (RUBY if h > 0.93 else JADE) if h > 0.86 else W.BLUE)
            for e in (-1, 1):
                w.plate(c + v * L * 0.44 * e - o * 26, o, u, (24, 22, 24), RUBY)
    w.part = "rib"
    for a in (2.75, 3.72, 4.71, 5.70, 6.68):
        P = [np.array([1010 * math.cos(th) * math.cos(a), 1010 * math.sin(th), 1010 * math.cos(th) * math.sin(a)]) for th in np.linspace(-1.05, 0.90, 15)]
        w.rod(P, 74, 56, 92, GOLD, normal=on_(a + math.pi / 2, 0, 1))


def sea(w):
    w.part = "jet"                                                   # he thinks that it is probably nothing
    for i, (a, y) in enumerate(((2.55, 120), (3.25, 420), (4.25, -240), (5.35, 330), (6.25, -90), (6.85, 260))):
        c = on_(a, y, min(990, math.sqrt(1060 ** 2 - y * y))); f = -on_(a, 0, 1)
        P = [c + f * 300 * t + UP * (70 * t - 330 * t * t) + on_(a + math.pi / 2, 0, 1) * 40 * t for t in np.linspace(0, 1, 9)]
        w.rod(P, 26, 22, 40, JADE, normal=on_(a + math.pi / 2, 0, 1), taper=lambda t: 0.5 + 1.1 * t)
        for k in range(6):
            g = 2.4 * k
            w.plate(P[-1] + np.array([math.cos(g), 0.3 * math.sin(2 * g), math.sin(g)]) * (30 + 9 * k), W.unit(np.array([math.cos(g), 1, math.sin(g)])), f, (17, 13, 20), JADE if k % 2 else W.BLUE)
    w.part = "boots"                                                 # sound as a bell
    for q in range(9):
        w.plate(np.array([-200.0 + 66 * q - 60, 700.0, 560.0]), UP, Z, (58, 18, 150), GOLD)
    for e in (-1, 1):
        c = np.array([-20.0 + 74 * e, 712.0, 540.0])
        w.rod([c + UP * 24 - Z * 30, c + UP * 24 + Z * 84], 60, 42, 40, RUBY, normal=UP)
        w.rod([c + UP * 40 - Z * 24, c + UP * 130 - Z * 24, c + UP * 220 - Z * 20], 64, 60, 44, RUBY, normal=Z)
    w.part = "sawdust"
    for k in range(120):
        g = 2.39996 * k; r = 150 + 44 * math.sqrt(k)
        y = -math.sqrt(max(0, 960 ** 2 - r * r)) + 30 * math.sin(5 * k)
        w.plate(np.array([r * math.cos(g), y, r * math.sin(g)]), W.unit(np.array([math.sin(k), 2, math.cos(3 * k)])), W.unit(np.array([math.cos(k), 0.1, -math.sin(k)])), (26, 12, 32), GOLD if k % 3 else W.BLUE)


def build(w):
    worm(w)
    hull(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "worm", "helmet", "eye", "smile", "tunnel", "neighbour", "plank", "rib", "jet", "boots", "sawdust")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Longship", "membrane": "Shipyard", "cytoplasm": ("Joinery", "streams"), "sky": "River"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Centipede", "element": "Space", "count": 2},
]
HIVES = []
