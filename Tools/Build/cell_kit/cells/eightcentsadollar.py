"""The sea just off an island in Vanuatu, at the bottom of a ramp that does not go anywhere, now."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "eightcentsadollar"
SEED = 5240
NAME = "They Would Not Pay for It So We Drove It In"
DESCRIPTION = "The war had stopped. There was an enormous camp on the island with everything in it that an army might need, and it was a very long way from anywhere, and taking it home would cost more than it was worth. So the navy said to the people who grew coconuts there that they could have the lot, for eight pence in the pound. It was a very good price. The coconut people talked about it. They thought that if they just waited then the navy would have to go home, and leave it, and then it would be free. That was good thinking, and nearly right. The navy built a ramp. They drove everything down it, one at a time, as fast as they could go, and a man jumped off each one at the last moment, and a bulldozer pushed. Jeeps, lorries, cranes, forklifts, tins of meat, plates, crates and crates of a fizzy drink. It took them days. When it was all in, they drove in the bulldozer. The coconut people stood on the beach and watched. Nobody said anything. It is very clear water, and it starts just below your knees, and it goes down and down. You can still sit in a jeep. A fish lives in the glove box. The core is a round coral that has been growing on a steering wheel."
ORIGIN = {
    "maker": "two lots of people who were both quite sure",
    "today": "if they will not pay for it then nobody has it",
    "needs": "a steep slope of sand under clear sea, with a heap going all the way down it of jeeps and lorries on their sides and their noses and their backs, and tyres, and crates with bottles in them, a stone ramp at the top that stops at the edge, a jeep that has just gone off the end of it and a man who has just jumped, a bulldozer waiting for its turn, people on the shore with their arms folded, a coral as big as a house growing round a steering wheel, small corals on everything, an octopus in a lorry who has got it the way it likes it, a turtle, fish in the glove boxes, and a diver sitting at the wheel of a jeep and pretending to drive",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



TOP = 470.0


def frame_(n, f):
    n = W.unit(n); f = W.unit(f - n * float(f @ n)); return n, f, np.cross(n, f)


def coral(w):
    w.part = "round coral"
    def skin(x, y, d):
        v = math.sin(9 * d[0] + 3.2 * math.sin(4 * d[1] + 2 * d[2])) + math.sin(8 * d[1] + 3 * math.sin(5 * d[2] - 2 * d[0])); return GOLD if v > 0.35 else RUBY
    coat(w, skin, 2150, 486)
    w.part = "steering wheel"
    c = np.array([-30.0, 20.0, 622.0]); n = W.unit(np.array([0.1, 0.42, 0.9])); n, u, s = frame_(n, UP); w.ring(c, n, 258, 40, 36, 38, JADE)
    for g in (-0.52, math.pi / 2 * 1.0 + math.pi, math.pi + 0.52):
        o = s * math.cos(g) + u * math.sin(g)
        for i in range(3):
            w.plate(c + o * (72 + 62 * i), n, o, (28, 18, 60), JADE)
    w.ring(c, n, 30, 24, 24, 10, JADE); w.plate(c + n * 10, n, u, (30, 16, 30), W.BLUE)


def wheel_(w, c, a, r, t):
    w.ring(c, a, r, 0.62 * r, 0.55 * r, 10, t)


def jeep(w, c, n, f, k, t, t2, lorry=False):
    n, f, s = frame_(n, f); L = 2 if lorry else 1; b = lambda x, y, z: c + f * x * k + n * y * k + s * z * k
    w.plate(b(56, 34, 0), n, f, (72 * k, 30 * k, 78 * k), t); w.plate(b(96, 34, 0), f, s, (30 * k, 6 * k, 58 * k), t2)
    for e in (-1, 1):
        w.plate(b(100, 40, 25 * e), f, n, (11 * k, 8 * k, 11 * k), W.BLUE); w.plate(b(56, 50, 48 * e), n, f, (22 * k, 7 * k, 74 * k), t)
        for x in ((60, -52) if not lorry else (60, -60, -116)):
            wheel_(w, b(x, 16, 45 * e), s, 21 * k, t2)
        w.plate(b(-44 * L, 40, 38 * e), s, f, (24 * k, 6 * k, 80 * k * L), t); w.plate(b(16, 74, 33 * e), s, n, (7 * k, 6 * k, 42 * k), t2)
    w.plate(b(-42 * L, 22, 0), n, f, (70 * k, 9 * k, 100 * k * L), t); w.plate(b(16, 94, 0), n, s, (7 * k, 7 * k, 66 * k), t2)
    if lorry:
        for i in range(4):
            w.plate(b(-30 - 38 * i, 112, 0), n, s, (9 * k, 8 * k, 70 * k), t2)
            for e in (-1, 1):
                w.plate(b(-30 - 38 * i, 82, 41 * e), s, n, (9 * k, 7 * k, 56 * k), t2)
    else:
        for e in (-1, 1):
            w.plate(b(-20, 42, 17 * e), n, f, (26 * k, 8 * k, 26 * k), t2); w.plate(b(-36, 58, 17 * e), f, n, (26 * k, 7 * k, 32 * k), t2)


def slope(x, z):
    f = max(0.0, min(1.0, (z + 860) / 1500)); return TOP - 60 - 1010 * f ** 0.62


def ground(w):
    w.part = "slope of sand"; r = np.random.default_rng(8)
    for i in range(-10, 11):
        for j in range(-10, 9):
            x, z = 100.0 * i, 94.0 * j; y = slope(x, z) + 14 * math.sin(0.01 * x + 0.02 * z); p = np.array([x, y, z])
            if not 600 < float(np.linalg.norm(p)) < 1110:
                continue
            dy = (slope(x, z + 8) - slope(x, z - 8)) / 16; n = W.unit(np.array([0, 1, -dy])); w.plate(p, n, W.unit(Z + UP * dy), (95, 16, 92 * math.sqrt(1 + dy * dy)), W.BLUE)
    w.part = "top of the sea"
    for q in range(74):
        g = 2.39996 * q; R = 940 * math.sqrt((q + 0.5) / 74); x, z = R * math.cos(g), R * math.sin(g)
        if z < -640 or z > 700:
            continue
        w.plate(np.array([x, TOP + 60 + 10 * math.sin(q), z]), W.unit(UP + X * 0.14 * math.sin(3 * q) + Z * 0.14 * math.cos(2 * q)), X, (30, 8, 110), JADE if q % 3 == 0 else W.BLUE)


def heap(w):
    r = np.random.default_rng(1945); done = []
    for q in range(260):
        if len(done) >= 30:
            break
        z = -560 + 1330 * r.random(); x = (r.random() - 0.5) * 2 * (260 + 480 * (z + 560) / 1330); k = 0.95 + 0.3 * r.random(); p = np.array([x, slope(x, z) + 34 + 46 * r.random(), z])
        if not 660 < float(np.linalg.norm(p)) < 1030 or (abs(x) < 210 and z > 560) or any(float(np.linalg.norm(p - d)) < 150 for d in done):
            continue
        done.append(p); i = len(done); w.part = "lorry in the heap" if i % 4 == 0 else "jeep in the heap"; n = W.unit(UP * (0.9 if i % 3 else -0.6) + r.normal(size=3) * 0.55); jeep(w, p, n, r.normal(size=3), k, (RUBY, JADE, GOLD)[i % 3], (GOLD, RUBY, JADE)[i % 3], i % 4 == 0)
        if i % 3 == 1:
            w.part = "small coral"; c = p + UP * (128 * k) + on_(q, 0, 46)
            for g in range(5):
                a = math.tau * g / 5; w.plate(c + on_(a, 20, 30), W.unit(on_(a, 0, 1)), W.unit(UP + on_(a, 0, 0.45)), (17, 11, 56), JADE if i % 2 else GOLD)
    w.part = "tyre"
    for q in range(18):
        z = -300 + 1040 * r.random(); x = (r.random() - 0.5) * 1500; p = np.array([x, slope(x, z) + 26, z])
        if 640 < float(np.linalg.norm(p)) < 1060 and not (abs(x) < 150 and z > 600):
            w.ring(p, W.unit(UP + r.normal(size=3) * 0.4), 38, 26, 22, 12, RUBY if q % 2 else JADE)
    w.part = "crate with bottles in it"
    for q, (x, z) in enumerate(((-300.0, 720.0), (330.0, 700.0), (560.0, 540.0), (-620.0, 480.0), (90.0, 790.0))):
        c = np.array([x, slope(x, z) + 44, z]); f = on_(0.7 * q, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + f * 52 * e, f, s, (54, 10, 104), GOLD); w.plate(c + s * 52 * e, s, f, (54, 10, 94), GOLD)
        for i in range(3):
            for j in range(3):
                w.plate(c + f * (-29 + 29 * i) + s * (-29 + 29 * j) + UP * 14, f, UP, (19, 19, 60), JADE); w.plate(c + f * (-29 + 29 * i) + s * (-29 + 29 * j) + UP * 54, f, UP, (9, 9, 20), RUBY)


def shore(w):
    w.part = "ramp that stops"
    for i in range(6):
        for j in range(-1, 2):
            w.plate(np.array([92.0 * j, TOP + 118 - 14 * i, -900 + 62.0 * i]), W.unit(UP + Z * 0.22), Z, (88, 30, 59), GOLD if (i + j) % 2 else W.BLUE)
    w.part = "bulldozer waiting for its turn"
    c = np.array([0.0, TOP + 150, -850.0]); w.plate(c + UP * 46, UP, Z, (70, 46, 96), GOLD); w.plate(c + UP * 88 - Z * 24, UP, Z, (56, 36, 42), GOLD)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + X * 50 * e + UP * 24 + Z * (-36 + 36 * i), UP, Z, (24, 40, 33), RUBY)
    w.plate(c + UP * 40 + Z * 76, Z, X, (62, 13, 150), RUBY)
    w.part = "jeep that has just gone off the end"
    jeep(w, np.array([30.0, 420.0, -470.0]), np.array([0.1, 0.75, 0.6]), np.array([0.1, -0.6, 0.85]), 1.25, RUBY, JADE)
    w.part = "man who has just jumped"
    man(w, np.array([190.0, 545.0, -560.0]), W.unit(np.array([0.8, 0, 0.3])), JADE, 0.42, GOLD, ((0.1, 2.4), (0.1, 2.4)), RUBY)
    w.part = "people with their arms folded"
    for q, x in enumerate((-430.0, -345.0, -262.0, 300.0, 385.0)):
        z = -760.0 + 20 * (q % 2); man(w, np.array([x, TOP + 66, z]), W.unit(np.array([-0.2 * x / 300, 0, 1])), (RUBY, GOLD, JADE)[q % 3], 0.46, GOLD if q % 3 != 1 else RUBY, ((0.9, 1.0), (0.9, 1.0)), JADE if q % 3 != 2 else RUBY)
    w.part = "palm tree"
    for x, z, l in ((-560.0, -640.0, 0.3), (520.0, -660.0, -0.25)):
        a = np.array([x, TOP + 50, z]); b = a + np.array([90 * l, 130, 0]); c = b + np.array([170 * l, 110, 10]); w.rod([a, b, c], 26, 26, 44, GOLD, normal=Z)
        for i in range(7):
            g = math.tau * i / 7
            for j in range(2):
                w.plate(c + on_(g, 14 - 26 * j, 44 + 62 * j), W.unit(UP + on_(g, 0, 0.3 + 0.5 * j)), W.unit(on_(g, -0.2 - 0.5 * j, 1)), (32 - 8 * j, 8, 62), JADE)


def lodgers(w):
    w.part = "diver pretending to drive"
    c = np.array([-430.0, slope(-430.0, 640.0) + 60, 640.0]); n, f, s = frame_(UP + X * 0.1, np.array([0.75, 0, 0.45])); jeep(w, c, n, f, 1.5, JADE, GOLD); b = lambda x, y, z: c + (f * x + n * y + s * z) * 1.5
    w.plate(b(-20, 72, -17), f, n, (44, 34, 62), RUBY); ball(w, b(-18, 104, -17), 29, UP, GOLD, 17, 10); w.plate(b(2, 106, -17), f, s, (18, 9, 38), JADE); w.ring(b(18, 66, -17), W.unit(f - n * 0.6), 20, 8, 8, 9, W.BLUE); w.plate(b(-38, 70, -17), f, n, (30, 26, 66), GOLD)
    for i in range(6):
        w.ring(b(-10, 132 + 26 * i, -17 + 8 * math.sin(2 * i)), UP, 7 + 2 * i, 6, 6, 6, W.BLUE)
    w.part = "octopus who has got it the way it likes it"
    c = np.array([430.0, slope(430.0, 640.0) + 66, 640.0]); jeep(w, c, UP - X * 0.1, np.array([-0.5, 0, 0.8]), 1.35, RUBY, GOLD, True); h = c + UP * 190; ball(w, h, 58, UP, GOLD, 30, 13)
    for e in (-1, 1):
        w.ring(h + np.array([22.0 * e - 14, 4, 56]), Z, 11, 9, 9, 7, JADE)
    for i in range(8):
        g = math.tau * i / 8; w.rod([h + on_(g, -44, 34), h + on_(g + 0.2, -76, 96), h + on_(g + 0.5, -58 - 40 * (i % 2), 142), h + on_(g + 0.9, -30 - 50 * (i % 2), 150)], 17, 14, 34, GOLD, normal=UP, taper=lambda t: 1 - 0.55 * t)
    w.part = "turtle"
    c = np.array([610.0, 190.0, 420.0]); f = W.unit(np.array([-0.7, 0.2, 0.4])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c + f * 38 * i + s * 40 * j * (1 - 0.15 * abs(i)) + u * (22 - 9 * abs(j) - 7 * abs(i)), W.unit(u + s * 0.3 * j + f * 0.2 * i), f, (33, 9, 33), JADE)
    w.plate(c + f * 84, u, f, (28, 24, 38), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 38 + s * 86 * e, W.unit(u + s * 0.4 * e), W.unit(s * e - f * 0.4), (32, 9, 74), GOLD); w.plate(c - f * 60 + s * 52 * e, u, W.unit(s * e - f), (24, 9, 40), GOLD)
    w.part = "fish"
    for q in range(46):
        a = 0.22 * q; c = on_(2.4 + a, 60 + 150 * math.sin(0.5 * q) + 30 * math.sin(3 * q), 690 + 70 * math.sin(2.3 * q))
        if c[2] > 560 and abs(c[0]) < 330:
            continue
        f = on_(2.4 + a + 1.57, 0.1, 1); s = np.cross(UP, f); w.plate(c, s, f, (22, 10, 40), GOLD if q % 3 else JADE); w.plate(c - f * 28, s, f, (24, 6, 14), GOLD if q % 3 else JADE)


def build(w):
    coral(w)
    lodgers(w)
    shore(w)
    heap(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "round coral", "steering wheel", "slope of sand", "top of the sea", "jeep in the heap", "lorry in the heap", "small coral", "tyre", "crate with bottles in it", "ramp that stops", "bulldozer waiting for its turn", "jeep that has just gone off the end", "man who has just jumped", "people with their arms folded", "palm tree", "diver pretending to drive", "octopus who has got it the way it likes it", "turtle", "fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Palms", "membrane": "Turtles", "cytoplasm": ("Desertisland", "streams"), "sky": "Mostofhim"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Octopus", "element": "Mass", "count": 4},
    {"species": "Flounder", "element": "Time", "count": 4},
    {"species": "SpiderCrab", "element": "Charge", "count": 3},
    {"species": "Starfish", "element": "Space", "count": 3},
]
HIVES = []
