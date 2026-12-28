"""A fish market under an iron roof, at ten to five in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "onlyscratchedhisnose"
SEED = 5104
NAME = "He Only Scratched His Nose"
DESCRIPTION = "You do not shout here. He shouts. If you want it then you do something small, and he sees. One man pulls his ear. There is a lady who has bought a ton of herring every day since she was twenty by looking at the ceiling. It goes along like a train, do I hear ten, do I hear ten, ten and a half at the back, and nobody has said anything and nobody has moved, and it is gone, and there is a ticket on it. The floor is wet and the lamps are yellow. The porters go by with eleven baskets on their heads. There are fish here in rows, red ones and striped ones, and flat ones with a surprised look, and there is an octopus who has been going, one arm at a time, towards the door since about three. The core is the auctioneer. He has got a voice like a gate. He has stopped. He is pointing at you. Everybody has turned round, and they are smiling, and somebody takes off his hat. You only scratched your nose. You are the owner of a shark. It is four metres long, and it has to be out of here by six."
ORIGIN = {
    "maker": "somebody who sold a fish to a man with a cold",
    "today": "if your nose itches then hold on to the rail",
    "needs": "a round hall with a roof of iron arches and glass, yellow lamps on long wires, stalls in rings going up like steps with crushed ice on them and fish laid out in rows by colour, a huge shark on a trolley with a ticket on its fin, a tuna, a tower of round baskets on a porter's head, barrels of eels, scales with a pointer, buyers in caps with one finger up, gulls on the beams, an octopus creeping away under a table, and in the middle a face in a flat cap with its mouth wide open and an arm pointing straight out at the door",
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


def auctioneer(w):
    """He is pointing at you."""
    w.part = "auctioneer"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.18) < 0.14 for e in (-1, 1)):
                return None
            if (x / 0.30) ** 2 + ((y + 0.36) / 0.22) ** 2 < 1:
                return None
            if any(math.hypot(x - 0.58 * e, y + 0.08) < 0.13 for e in (-1, 1)):
                return RUBY
        return JADE if d @ FACE < 0.15 and -0.3 < d[1] < 0.5 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.18, [(72, 22, JADE), (46, 24, W.BLUE), (20, 24, JADE)], 512)
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.38, 0.41 + 0.05 * math.sin(math.pi * t) + 0.12 * e * (t - 0.5), 522)[0] for t in np.linspace(0, 1, 6)], 42, 32, 36, JADE, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, 0.02, 535)[0], 58, UP, RUBY, 26, 18)
    w.part = "mouth"
    for q in range(26):
        g = math.tau * q / 26
        p, m = spot(FACE, 0.315 * math.cos(g), -0.36 + 0.235 * math.sin(g), 516)
        w.plate(p, m, X * -math.sin(g) * 1.3 + UP * math.cos(g), (32, 30, 36), RUBY)
    for k in range(-3, 4):
        p, m = spot(FACE, 0.062 * k, -0.20 - 0.004 * k * k, 508); w.plate(p, m, UP, (28, 18, 32), W.BLUE)
    w.part = "flat cap"
    for q in range(5):
        th = 0.12 + 0.155 * q
        R = 555 + 20 * math.sin(math.pi * q / 4)
        n = max(5, int(math.tau * R * math.sin(th) / 84))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = np.array([math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a)])
            w.plate(d * R, d, np.cross(d, UP), (82, 24, math.tau * R * math.sin(th) / n * 0.92), GOLD if (k + q) % 3 else JADE)
    for k in range(-5, 6):
        a = math.pi / 2 + 0.12 * k
        w.plate(on_(a, 372 - 1.2 * k * k, 500), W.unit(UP + on_(a, 0, 0.4)), on_(a, 0, 1), (58, 20, 130), GOLD)
    w.part = "pointing hand"
    s = np.array([-420.0, -330.0, 330.0]); h = np.array([-270.0, -300.0, 700.0])
    d = W.unit(h - s)
    for q in range(6):
        w.ring(s + (h - s) * q / 6.4, d, 74 - 4 * q, 56, 20, 13, RUBY if q % 2 else W.BLUE)
    f = W.unit(np.array([0.30, 0.18, 1.0])); u = W.unit(UP - f * (f @ UP)); v = np.cross(u, f)
    w.plate(h + f * 40, v, f, (110, 76, 100), GOLD)
    w.rod([h + f * 90 + u * 34, h + f * 150 + u * 38, h + f * 220 + u * 40], 34, 34, 42, GOLD, normal=u)
    for j in range(3):
        w.rod([h + f * 86 + u * (2 - 32 * j), h + f * 116 + u * (0 - 32 * j) - v * 20, h + f * 90 + u * (0 - 32 * j) - v * 52], 29, 29, 30, GOLD, normal=u)
    w.rod([h + f * 30 + u * 64, h + f * 60 + u * 96 - v * 10, h + f * 90 + u * 120 - v * 10], 30, 30, 32, GOLD, normal=v)


def fish(w, c, f, up, k, t, s):
    """f to the nose, up is the side that you see."""
    sd = np.cross(up, f)
    w.rod([c - f * 48 * k, c - f * 14 * k, c + f * 22 * k, c + f * 54 * k], 44 * k, 24 * k, 36 * k, t, normal=up, taper=lambda x: 0.45 + 0.75 * math.sin(math.pi * (0.12 + 0.66 * x)))
    for e in (-1, 1):
        w.plate(c - f * 72 * k + sd * 13 * k * e, up, W.unit(-f + sd * e * 0.6), (17 * k, 9 * k, 34 * k), s)
    w.plate(c + f * 48 * k + up * 14 * k, up, f, (9 * k, 8, 9 * k), s)


def stalls(w):
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    for q, (y, r) in enumerate(((-560, 660), (-420, 780), (-270, 880))):
        n = int((A1 - A0) * r / 112)
        o_ = 0.42
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            nn = W.unit(UP - on_(a, 0, o_)); al = W.unit(on_(a, o_, 1))
            w.part = "ice"
            w.plate(on_(a, y, r), nn, al, ((A1 - A0) * r / n * 0.95, 26, 126), W.BLUE)
            w.part = "stall"
            w.plate(on_(a, y - 84, r - 54), on_(a, 0, 1), UP, ((A1 - A0) * r / n * 0.95, 14, 96), (JADE, W.BLUE, RUBY, W.BLUE)[(k // 3) % 4])
        w.part = "fish"
        n = int((A1 - A0) * r / 62)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            nn = W.unit(UP - on_(a, 0, o_)); al = W.unit(on_(a, o_, 1)); v = on_(a + math.pi / 2, 0, 1)
            b = (k // 6 + q * 2) % 5
            c = on_(a, y, r) + nn * 28
            if b == 4:                                               # flat ones, with a surprised look
                if k % 2 == 0:
                    w.ring(c + v * 20, nn, 32, 34, 16, 9, W.BLUE); w.plate(c + v * 20, nn, al, (42, 17, 42), GOLD)
                    for e in (-1, 1):
                        w.plate(c + v * (20 + 14 * e) - al * 6 + nn * 14, nn, al, (11, 10, 11), JADE)
                continue
            fish(w, c, -al, nn, 0.92, (RUBY, JADE, GOLD, JADE)[b], (W.BLUE, GOLD, RUBY, W.BLUE)[b])
    w.part = "crate"
    for i in range(20):
        a = A0 + (A1 - A0) * (i + 0.5) / 20
        for q in range(1 + (i * 7) % 3):
            c, o, v = on_(a, -70 + 104 * q, 960 - 14 * q), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            for j in range(3):
                w.plate(c + UP * (j - 1) * 31, o, v, (26, 80, 190), GOLD if (i + q) % 3 == 0 else W.BLUE)


def hall(w):
    w.part = "iron roof"
    N = 12
    for i in range(N):
        a = math.tau * (i + 0.5) / N
        P = [on_(a, 300 + 740 * math.sin(t), 1000 * math.cos(t)) for t in np.linspace(0.03, 1.38, 17)]
        if math.sin(a) > 0.86:
            P = P[4:]
        w.rod(P, 30, 42, 66, JADE, normal=on_(a + math.pi / 2, 0, 1))
        for t in np.linspace(0.12, 1.2, 8):
            if math.sin(a) > 0.86 and t < 0.5:
                continue
            p = on_(a, 250 + 700 * math.sin(t), 940 * math.cos(t)); w.ring(p, on_(a + math.pi / 2, 0, 1), 26, 14, 10, 8, W.BLUE)
    w.part = "glass"
    for q, t in enumerate((0.34, 0.60, 0.86, 1.10)):
        y, r = 312 + 750 * math.sin(t), 1010 * math.cos(t)
        n = N * (3 if q < 2 else 2)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.86 and q < 1:
                continue
            nn = W.unit(on_(a, math.tan(t) * 0.9, 1))
            w.plate(on_(a, y, r), nn, on_(a + math.pi / 2, 0, 1), (150, 9, math.tau * r / n * 0.78), W.BLUE)
    w.part = "lamp"
    for i in range(10):
        a = math.pi / 2 + 0.6 + (math.tau - 1.2) * i / 9
        c = on_(a, 300 - 40 * (i % 2), 680)
        w.rod([c + UP * 330, c + UP * 50], 7, 7, 60, W.BLUE, normal=on_(a, 0, 1))
        for q in range(3):
            w.ring(c + UP * (36 - 26 * q), UP, 20 + 24 * q, 26, 11, 8 + 2 * q, GOLD)
        w.plate(c - UP * 40, UP, Z, (34, 34, 34), GOLD)


def people(w):
    w.part = "shark"                                                 # you are the owner
    c = np.array([400.0, -560.0, 640.0]); f = W.unit(np.array([-0.85, 0.05, 0.25])); s = np.cross(UP, f)
    P = [(-250, 18), (-190, 34), (-130, 54), (-70, 68), (-10, 76), (50, 76), (110, 66), (170, 46), (220, 22)]
    for (x, R) in P:
        n = max(6, int(math.tau * R / 44))
        for k in range(n):
            g = math.tau * k / n; d = UP * math.cos(g) + s * math.sin(g)
            w.plate(c + f * x + d * R, d, f, (math.tau * R / n * 0.92, 15, 56), W.BLUE if d[1] < -0.2 else JADE)
    w.rod([c + UP * 70, c + UP * 120 - f * 20, c + UP * 170 - f * 50], 90, 14, 50, JADE, normal=s, taper=lambda t: 1.1 - 0.7 * t)
    for e in (-1, 1):
        w.rod([c - f * 250 + UP * 16 * e, c - f * 300 + UP * 70 * e, c - f * 330 + UP * 130 * e], 46, 14, 50, JADE, normal=s, taper=lambda t: 1.1 - 0.6 * t)
        w.rod([c + f * 60 + s * 70 * e - UP * 30, c + f * 20 + s * 160 * e - UP * 60], 56, 14, 60, JADE, normal=UP)
    w.plate(c + UP * 130 + s * 14 + f * 10, s, UP, (52, 9, 66), GOLD); w.plate(c + UP * 130 - s * 14 + f * 10, s, UP, (52, 9, 66), GOLD)
    w.part = "porter"
    p = np.array([-640.0, -600.0, 420.0]); fr = W.unit(np.array([0.6, 0, 0.5]))
    person(w, p, UP, fr, RUBY, legs=JADE, k=1.6, arms=((2.6, 0.2), (2.6, 0.2)))
    w.part = "basket"
    for q in range(11):
        w.ring(p + UP * (300 + 50 * q) + X * 9 * math.sin(1.1 * q) * q ** 0.6, UP, 58, 40, 17, 12, GOLD if q % 2 else W.BLUE)
    w.part = "buyer"
    for i, a in enumerate((2.34, 3.0, 3.64, 5.70, 6.30, 6.98)):
        c = on_(a, -720, 640) if i not in (0, 5) else on_(a, -740, 600)
        person(w, c, UP, W.unit(np.array([0, 0, 1.0]) * 0.7 - on_(a, 0, 0.3)), (JADE, GOLD, RUBY)[i % 3], legs=W.BLUE, k=1.3, arms=((2.5, 0.3), (0.3, 0.3)))
    w.part = "octopus"                                               # one arm at a time
    c = np.array([-160.0, -800.0, 520.0])
    ball(w, c + UP * 40, 58, UP, RUBY, 28, 16, tall=1.2)
    for j in range(8):
        g = math.tau * j / 8
        d = np.array([math.cos(g), 0, math.sin(g)]); v = np.cross(UP, d)
        w.rod([c + d * (40 + 34 * s) - UP * (6 * s) + v * 24 * math.sin(1.7 * s + j) for s in np.linspace(0, 5, 11)], 26, 18, 34, RUBY, normal=UP, taper=lambda t: 1.1 - 0.75 * t)


def build(w):
    auctioneer(w)
    people(w)
    hall(w)
    stalls(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "auctioneer", "eye", "nose", "mouth", "flat cap", "pointing hand", "ice", "stall", "fish", "crate", "iron roof", "glass", "lamp", "shark", "porter", "basket", "buyer", "octopus")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Biggerfish", "cytoplasm": ("Wonkywheel", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
