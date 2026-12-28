"""Half a mile under the sea off Bermuda, on the end of a rope, in August 1934."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "boltedthemin"
SEED = 5252
NAME = "They Had Been Bolted In from the Outside"
DESCRIPTION = "It was a steel ball with two men in it. It was about as big inside as the space under a table. One of them was tall and one of them had wanted to come so much that he had paid for the ball. You got in head first, over the bolts, and then they put the door on, which weighed as much as three people, and did it up with ten big nuts, and hit them with a hammer. There was no way to do that from the inside. It had three little windows as thick as a loaf. There was a telephone. They fanned the air round with a palm leaf so that it did not go bad. Down they went. It got green and then it got blue, and then it got a sort of blue that he said there was not a word for, and then it was black, and all the lights came on. They were fish. They had lamps along their sides like a ship at night, and lamps on sticks. The tall one looked out and shouted it all up the telephone, and a lady on the ship wrote it down, and a man who had never seen them painted them. There were four fish that nobody has ever seen again. The other one was sick in his hat. The core is the ball. There is somebody at the window."
ORIGIN = {
    "maker": "a ball of steel and somebody\'s own money",
    "today": "if you want to see what is down there then you will have to be let down on a rope",
    "needs": "the black part of the sea with a big steel ball in the middle on a rope that goes up and up, with a black hose tied to the rope, three round windows sticking out like short pipes, a tall man\'s face at one of them and a hand with a palm leaf at the next, a round door with ten big nuts on it, one long beam from a lamp, a fish with a stick on her head and a light on the end of it, an eel that is all mouth, a fish with two rows of lamps all down her side, four flat silver ones like hatchets, a jelly with a skirt, a long chain of glass bells that goes round everything, a squid that is leaving, and at the very top a little ship with a winch and a lady at a telephone",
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




def steel(w):
    w.part = "steel ball"
    ports = [W.unit(np.array(v)) for v in ((-0.36, 0.10, 0.93), (0.42, 0.10, 0.90), (0.985, 0.06, 0.16))]; hatch = W.unit(np.array([-0.96, 0.05, -0.28]))
    def skin(x, y, d):
        if any(d @ p > math.cos(0.30) for p in ports) or d @ hatch > math.cos(0.42):
            return None
        return RUBY if abs(d[1]) < 0.06 or abs(abs(d[1]) - 0.80) < 0.05 else GOLD
    coat(w, skin, 1050, 492, size=(56, 18, 66))
    for k, p in enumerate(ports):
        up = W.unit(UP - p * p[1]); s = np.cross(up, p); w.part = "round window"
        for q, (R, y, t, m) in enumerate(((168, 505, RUBY, 20), (150, 548, GOLD, 20), (150, 594, GOLD, 20), (158, 634, RUBY, 20))):
            w.ring(p * y, p, R, 44, 24, m, t)
        for i in range(10):
            g = math.tau * i / 10; w.plate(p * 664 + (s * math.cos(g) + up * math.sin(g)) * 158, p, s, (22, 18, 22), W.BLUE)
        w.part = "tall man at the window" if k == 0 else "hand with a palm leaf" if k == 1 else "lamp"
        if k == 0:
            ball(w, p * 548, 92, up, W.BLUE, 32, 13)
            for e in (-1, 1):
                w.ring(p * 640 + s * 36 * e + up * 20, p, 24, 12, 9, 10, JADE); w.plate(p * 642 + s * 36 * e + up * 20, p, up, (17, 10, 17), RUBY); w.plate(p * 644 + s * 37 * e + up * 58, p, W.unit(s + up * 0.3 * e), (11, 10, 42), GOLD)
            w.plate(p * 648 - up * 8, p, up, (17, 20, 40), GOLD); w.plate(p * 640 - up * 46, p, s, (26, 14, 38), RUBY)
        elif k == 1:
            w.rod([p * 560 - up * 130 + s * 20, p * 590 - up * 20], 26, 22, 38, W.BLUE, normal=p)
            for i in range(9):
                g = -1.15 + 0.29 * i; o = up * math.cos(g) + s * math.sin(g); w.plate(p * 606 - up * 30 + o * 74, W.unit(p + s * 0.35 * (-1) ** i), o, (24, 8, 104), JADE)
        else:
            for i in range(11):
                R = 40 + 5 * i; w.ring(p * (690 + 38 * i), p, R, 30, 7, 12, W.BLUE if i % 2 else GOLD)
            ball(w, p * 590, 66, up, GOLD, 30, 12)
    w.part = "round door"; p = hatch; up = W.unit(UP - p * p[1]); s = np.cross(up, p)
    for R, y, wd in ((186, 516, 52), (134, 530, 48), (84, 540, 46), (36, 546, 40)):
        m = max(5, int(math.tau * R / 60)); 
        for i in range(m):
            g = math.tau * i / m; o = s * math.cos(g) + up * math.sin(g); w.plate(p * y + o * R, p, -s * math.sin(g) + up * math.cos(g), (wd * 0.95, 24, math.tau * R / m * 0.93), RUBY if R > 180 else GOLD)
    for i in range(10):
        g = math.tau * (i + 0.5) / 10; w.part = "big nut"; w.ring(p * 566 + (s * math.cos(g) + up * math.sin(g)) * 186, p, 20, 42, 14, 6, JADE)
    w.part = "leg"
    for e in (-1, 1):
        for i in range(13):
            z = -390 + 65 * i; x = 230.0 * e; y = -math.sqrt(max(0, 520 ** 2 - x * x)) - 52
            w.plate(np.array([x, y, z]), UP, Z, (58, 30, 62), RUBY)
        for z in (-250, 0, 250):
            w.plate(np.array([x, -464, z]), X, UP, (52, 40, 70), RUBY)
    w.part = "eye that the rope goes through"; w.ring(np.array([0, 566.0, 0]), Z, 66, 44, 26, 13, RUBY)
    w.part = "rope"
    for i in range(15):
        y = 650 + 24 * i
        for q in range(3):
            g = 0.9 * i + math.tau * q / 3; w.plate(np.array([14 * math.cos(g), y, 14 * math.sin(g)]), np.array([math.cos(g), 0, math.sin(g)]), W.unit(np.array([-0.7 * math.sin(g), 1, 0.7 * math.cos(g)])), (13, 11, 26), GOLD)
    w.part = "black hose"
    w.rod([np.array([60 + 26 * math.sin(0.9 * i), 510 + 46 * i, 60 + 14 * math.cos(0.9 * i)]) for i in range(11)], 20, 20, 42, W.BLUE, normal=Z)


def fish(w, c, f, L, H, team, rows, up=UP, part="fish with lamps down her side", jaw=0.35, lamp=GOLD, bend=0.0):
    """a deep fish: hoops of thin plates, a big jaw with needles, lamps in rows"""
    f = W.unit(f); s = W.unit(np.cross(up, f)); up = np.cross(f, s); n = 9; w.part = part
    P = lambda t: c + f * L * (0.5 - t) + s * bend * math.sin(3.0 * t)
    hh = lambda t: H * (math.sin(math.pi * min(1, t * 0.86 + 0.16)) ** 0.75)
    for i in range(n):
        t = 0.22 + 0.72 * i / (n - 1); q = P(t); h = hh(t); d = W.unit(P(t - 0.03) - P(t + 0.03)); ss = np.cross(up, d)
        for e in (-1, 1):
            for g in (-0.95, 0.0, 0.95):
                w.plate(q + up * h * 0.48 * math.sin(g) + ss * e * h * 0.20 * math.cos(g), W.unit(ss * e * math.cos(g) + up * math.sin(g) * 0.6), d, (h * 0.36, 10, L * 0.72 / (n - 1) * 0.92), team)
        for r in range(rows):
            for e in (-1, 1):
                w.plate(q + up * h * (0.16 - 0.30 * r) + ss * e * (h * 0.20 + 16), ss * e, d, (13, 9, 17), lamp)
    head = P(0.12); w.ring(head + up * H * 0.14, s, H * 0.13, H * 0.42, 10, 9, W.BLUE); w.plate(head + up * H * 0.14, s, f, (H * 0.13, H * 0.46, H * 0.13), RUBY if team != RUBY else GOLD)
    for e in (-1, 1):
        w.plate(P(0.14) + s * e * H * 0.17 + up * H * 0.30, W.unit(s * e + up), f, (H * 0.30, 11, L * 0.17), team)
        w.rod([P(0.20) + s * e * H * 0.18 - up * H * 0.12, P(0.02) + s * e * H * 0.12 + up * H * 0.10], H * 0.12, 12, L * 0.075, team, normal=s)
        w.rod([P(0.20) + s * e * H * 0.17 - up * H * 0.30, P(0.02) + s * e * H * 0.13 - up * H * (0.30 + jaw)], H * 0.15, 12, L * 0.075, team, normal=s)
        for i in range(4):
            a = P(0.03 + 0.045 * i) + s * e * H * 0.12; w.plate(a - up * H * (0.27 + jaw * (0.9 - 0.2 * i)) + up * H * 0.12, s, up, (7, 7, H * 0.24), W.BLUE); w.plate(a + up * H * -0.06, s, up, (7, 7, H * 0.18), W.BLUE)
    for e in (-1, 1):
        w.plate(P(1.0) + up * e * H * 0.20, s, W.unit(-f + up * e * 0.9), (H * 0.16, 8, H * 0.5), team)
    for i in range(5):
        w.plate(P(0.45 + 0.09 * i) + up * (hh(0.45 + 0.09 * i) * 0.5 + 16), s, W.unit(up - f * 0.7), (12, 6, 36), lamp if i % 2 else team)
    return P, up, s


def deep(w):
    P, u, s = fish(w, np.array([-745.0, -60, 330.0]), np.array([0.95, 0.02, 0.22]), 420, 270, JADE, 1, part="fish with a stick on her head", jaw=0.55)
    L = [P(0.12) + u * 120, P(0.02) + u * 205, P(-0.18) + u * 190, P(-0.30) + u * 110]; w.rod(L, 9, 9, 34, JADE, normal=s); ball(w, L[-1] - u * 24, 27, UP, GOLD, 18, 9)
    fish(w, np.array([715.0, -170, 420.0]), np.array([-0.85, 0.12, 0.45]), 520, 130, RUBY, 2, bend=50)
    fish(w, np.array([120.0, -760, 380.0]), np.array([1.0, 0.10, 0.2]), 480, 110, RUBY, 2, bend=-40, jaw=0.25)
    fish(w, np.array([-330.0, 760, -260.0]), np.array([-1.0, -0.1, 0.35]), 460, 130, JADE, 2, bend=40, jaw=0.4)
    fish(w, np.array([60.0, 160, -840.0]), np.array([1.0, 0.05, 0.1]), 520, 150, RUBY, 2, bend=40, jaw=0.45)
    w.part = "eel that is all mouth"
    c = np.array([-560.0, -480, 560.0]); f = W.unit(np.array([0.55, 0.35, 0.5])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        w.ring(c - f * 46 * q, f, 118 - 25 * q, 48, 11, 15 - 2 * q, RUBY)
    w.rod([c - f * (170 + 62 * t) + s * 70 * math.sin(0.8 * t) - u * 22 * t for t in np.linspace(0, 8, 13)], 34, 34, 54, RUBY, normal=u, taper=lambda t: 1 - 0.8 * t); w.plate(c + u * 122 - f * 30, u, s, (34, 14, 50), GOLD)
    for e in (-1, 1):
        w.plate(c + u * 134 + s * 34 * e, W.unit(f + s * e * 0.5), u, (20, 12, 20), W.BLUE)
    w.part = "fish like a hatchet"
    for x, y, z in ((520.0, 470, 420.0), (610.0, 400, 360.0), (470.0, 390, 500.0), (650.0, 520, 270.0)):
        c = np.array([x, y, z]); f = W.unit(np.array([-0.9, 0.05, 0.3])); s = np.cross(UP, f)
        for i in range(4):
            h = (46, 84, 70, 26)[i]; w.plate(c + f * (36 - 26 * i) - UP * h * 0.24, s, UP, (24, 12, h), W.BLUE); w.plate(c + f * (36 - 26 * i) - UP * (h * 0.74 + 8), s, f, (9, 13, 18), GOLD)
        w.plate(c + f * 42 + UP * 12, s, UP, (18, 18, 18), JADE); w.plate(c - f * 66, s, UP, (18, 7, 44), W.BLUE)
    w.part = "jelly with a skirt"
    c = np.array([-470.0, 560, 400.0])
    for q in range(5):
        g = 0.22 + 0.33 * q; R = 125 * math.sin(g); m = max(6, int(R / 8)); w.ring(c + UP * 105 * math.cos(g), UP, R, 30, 9, m, RUBY if q % 2 else JADE)
    for i in range(14):
        a = math.tau * i / 14; o = on_(a, 0, 1)
        w.rod([c + o * 112 + UP * 8, c + o * 128 - UP * 70, c + o * (108 + 20 * (i % 2)) - UP * 165, c + o * 92 - UP * 250], 8, 8, 40, JADE if i % 2 else GOLD, normal=o)
    w.part = "squid that is leaving"
    c = np.array([430.0, -560, 560.0]); f = W.unit(np.array([0.5, -0.6, -0.4])); s = W.unit(np.cross(UP, f))
    for q in range(6):
        w.ring(c + f * 42 * q, f, (40, 52, 54, 48, 36, 18)[q], 38, 10, (10, 12, 12, 11, 9, 6)[q], RUBY)
    for e in (-1, 1):
        w.plate(c + f * 190 + s * 62 * e, np.cross(f, s), W.unit(f + s * e), (56, 9, 74), RUBY); w.plate(c - f * 30 + s * 38 * e, s, f, (30, 14, 30), JADE)
    for i in range(8):
        a = math.tau * i / 8; o = s * math.cos(a) + np.cross(f, s) * math.sin(a); w.rod([c - f * 40 + o * 26, c - f * 120 + o * 58, c - f * 210 + o * 40, c - f * 280 + o * 66], 11, 11, 40, RUBY, normal=o, taper=lambda t: 1 - 0.6 * t)
    w.part = "chain of glass bells"
    P = []
    for i in range(76):
        t = i / 75; a = 1.1 - 5.0 * t; P.append(on_(a, -250 + 420 * math.sin(4.2 * t) - 220 * t, 890 + 40 * math.sin(9 * t)))
    w.rod(P[::3], 9, 9, 42, GOLD, normal=UP)
    for i, p in enumerate(P):
        d = W.unit(P[min(75, i + 1)] - P[max(0, i - 1)]); s = W.unit(np.cross(UP, d)); e = 1 if i % 2 else -1
        if i < 24:
            w.plate(p + s * 26 * e, W.unit(s * e), W.unit(d + s * e * 0.6), (32, 26, 40), W.BLUE)
        else:
            w.plate(p + UP * -24, s, UP, (24, 9, 40), JADE if i % 3 else RUBY)
            if i % 2:
                w.plate(p - UP * (80 + 26 * math.sin(i)), s, UP, (6, 6, 62 + 30 * math.sin(i)), W.BLUE)
    r = np.random.default_rng(1934); w.part = "small light"
    for i in range(170):
        q = W.unit(r.normal(size=3)) * r.uniform(640, 1080)
        if not (q[2] > 540 and abs(q[0]) < 320 and abs(q[1]) < 330):
            w.plate(q, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (13, 13, 13), (GOLD, JADE, W.BLUE, W.BLUE)[i % 4])


def top(w):
    w.part = "top of the sea"
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 76.0 * i, 76.0 * j; R = math.hypot(x, z)
            if 60 < R < 400:
                w.plate(np.array([x, 1000 + 9 * math.sin(i + 1.4 * j), z]), W.unit(np.array([0.12 * math.cos(i + 1.4 * j), 1, 0.1])), Z, (68, 10, 68), JADE if (i + j) % 3 == 0 else W.BLUE)
    w.part = "little ship"; c = np.array([0.0, 1024, 150.0])
    for i in range(7):
        for e in (-1, 1):
            w.plate(c + X * (-144 + 48 * i) + Z * 38 * e * math.sin(math.pi * (i + 0.8) / 7.6) + UP * 14, W.unit(Z * e - UP * 0.3), X, (40, 10, 45), RUBY)
        w.plate(c + X * (-144 + 48 * i) + UP * 38, UP, X, (68 * math.sin(math.pi * (i + 0.8) / 7.6), 8, 45), GOLD)
    w.plate(c + X * 84 + UP * 66, UP, X, (50, 44, 70), W.BLUE); w.ring(c + X * 84 + UP * 104, UP, 15, 34, 9, 8, RUBY)
    w.part = "winch"; w.ring(c - X * 50 + UP * 64, X, 20, 40, 10, 9, JADE); w.rod([c - X * 10 + UP * 46, c + X * 5 + UP * 100, np.array([10.0, 1112, 60.0])], 9, 9, 34, GOLD, normal=X)
    w.part = "lady at a telephone"; man(w, c - X * 108 + UP * 42, Z, GOLD, 0.22, W.BLUE, ((0.2, 0.9), (0.6, 0.0)), JADE)


def build(w):
    steel(w)
    deep(w)
    top(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "steel ball", "round window", "tall man at the window", "hand with a palm leaf", "lamp", "round door", "big nut", "leg", "eye that the rope goes through", "rope", "black hose", "fish with lamps down her side", "fish with a stick on her head", "eel that is all mouth", "fish like a hatchet", "jelly with a skirt", "squid that is leaving", "chain of glass bells", "small light", "top of the sea", "little ship", "winch", "lady at a telephone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Downscope", "even"), "sky": "Mermaids"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Eel", "element": "Charge", "count": 3},
    {"species": "Crab", "element": "Space", "count": 4},
]
HIVES = []
