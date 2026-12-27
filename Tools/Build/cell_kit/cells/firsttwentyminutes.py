"""The mud at the bottom of a harbour in Sweden, with the biggest warship in the world on top of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "firsttwentyminutes"
SEED = 5153
NAME = "It Went Very Well for the First Twenty Minutes"
DESCRIPTION = "The king wanted another row of guns. He wrote a letter about it. He wrote quite a lot of letters. They all knew. The man who built it knew, and the captain knew, and they had tried it with thirty men running from one side to the other, and it had rocked so much that somebody said, stop, stop. But nobody liked to be the one to tell him. So off she went, all painted, with seven hundred carved people on, and lions, and everybody in the town had come down to wave. There was not much wind. Then there was a bit. It was all over before they had put the sandwiches away. She was on the bottom for three hundred and thirty-three years. Then a man came in a rowing boat, and he fished for her every weekend with a lump of iron on a string. He found her, and they sent divers down, and they had to dig six tunnels right underneath, to put the ropes through. It was as black as a hat. They lay on their backs in the mud, with a hose, and there was a whole warship over their noses, with all of the stones in. It took two years. Nobody was even scratched. They found some butter. They found a man's hat, in a box, in very nice order. The core is the lion from the front of her. He has got his mouth open. He was in the middle of a roar at the time, and he would like to finish it."
ORIGIN = {
    "maker": "a king who wrote letters, and a man with a rowing boat",
    "today": "if nobody likes to say then it falls over",
    "needs": "a black wet tunnel dug through mud under the enormous rounded bottom of a sunken wooden ship, planks and planks overhead like a ceiling, thick steel ropes slung under it from side to side, divers in helmets with lamps lying on their backs and washing the mud away with hoses, open gun ports up both sides with a carved lion's face inside every lid, cannons nose down in the mud, a tub of butter, a hat in a box, shoes, a flask, a pewter plate, an eel looking out of a boot, and in the middle a huge golden carved lion's head with a curling mane and a crown and its mouth open",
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



FL = -660.0


def lion(w):
    """He was in the middle of a roar at the time, and he would like to finish it."""
    w.part = "lion's face"
    def skin_(x, y, d):
        g = math.acos(max(-1, min(1, float(d @ FACE))))
        if g > 0.84:
            return RUBY if math.sin(9 * math.atan2(d[1], d[0]) + 7 * g) > -0.2 else W.BLUE
        if (x / 0.30) ** 2 + ((y + 0.42) / 0.20) ** 2 < 1:
            return W.BLUE                                            # inside his mouth
        return GOLD
    coat(w, skin_, 1600, 488)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.265 * e, 0.17, ((52, 20, W.BLUE), (31, 17, JADE)), 514); w.rod([spot(FACE, e * (0.10 + 0.36 * t), 0.335 + 0.05 * math.sin(math.pi * t) - 0.03 * (1 - t), 526)[0] for t in np.linspace(0, 1, 8)], 32, 30, 28, RUBY, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, 0.26, 520)[0], spot(FACE, 0, 0.04, 536)[0], spot(FACE, 0, -0.08, 550)[0]], 62, 44, 44, GOLD, normal=FACE, taper=lambda t: 0.8 + 0.5 * t)
    for i in (-1, 0, 1):
        w.plate(spot(FACE, 0.055 * i, -0.075 + 0.02 * abs(i), 578)[0], FACE, X, (36, 20, 28), RUBY)
    w.part = "whisker"
    for e in (-1, 1):
        ball(w, spot(FACE, 0.125 * e, -0.165, 535)[0], 56, UP, GOLD, 24, 12)
        for q in range(3):
            w.rod([spot(FACE, e * (0.24 + 0.32 * t), -0.13 - 0.055 * q + 0.03 * t, 524 + 34 * math.sin(math.pi * t))[0] for t in np.linspace(0, 1, 5)], 9, 11, 34, W.BLUE, normal=FACE)
    w.part = "mouth"
    for k in range(34):
        g = math.tau * k / 34; p = spot(FACE, 0.31 * math.cos(g), -0.42 + 0.205 * math.sin(g), 516)[0]; q = spot(FACE, 0.31 * math.cos(g + 0.09), -0.42 + 0.205 * math.sin(g + 0.09), 516)[0]; w.plate(p, W.unit(p), q - p, (22, 24, 28), RUBY)
    w.part = "tooth"
    for i in range(-2, 3):
        for s in (-1, 1):
            c, n = spot(FACE, 0.088 * i, -0.42 + s * (0.145 - 0.02 * abs(i)), 522); L = 52 if abs(i) == 2 else 30; w.plate(c - UP * s * L * 0.2, n, UP, (28, 18, L), W.BLUE)
    w.part = "tongue"
    w.rod([spot(FACE, 0.0, -0.45 - 0.10 * t, 520 + 30 * t)[0] for t in (0, 0.5, 1, 1.5)], 96, 20, 30, JADE, normal=FACE)
    w.part = "curl of the mane"
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    for row, (g0, N) in enumerate(((0.90, 19), (1.16, 22), (1.45, 24))):
        for k in range(N):
            b = math.tau * (k + 0.5 * row) / N; o = s * math.cos(b) + u * math.sin(b)
            if row == 0 and abs(b % math.tau - math.pi / 2) < 0.18:
                continue
            pts = [W.unit(n * math.cos(g0 + 0.27 * t) + (o * math.cos(0.30 * math.sin(3 * t + row)) + np.cross(n, o) * math.sin(0.30 * math.sin(3 * t + row))) * math.sin(g0 + 0.27 * t)) * (520 + 52 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 6)]
            w.rod(pts, 62, 30, 32, GOLD if (k + row) % 2 else RUBY, normal=lambda p: W.unit(p), taper=lambda t: 1.1 - 0.7 * t)
    w.part = "crown"
    for k in range(20):
        a = math.tau * k / 20; w.plate(on_(a, 505, 215), on_(a, 0, 1), UP, (62, 18, 50), GOLD)
        if k % 2 == 0:
            w.plate(on_(a, 562, 226), on_(a, 0, 1), UP, (36, 16, 66), GOLD); w.ring(on_(a, 612, 234), on_(a, 0, 1), 15, 15, 14, 8, JADE)


def ship_(w):
    """There was a whole warship over their noses."""
    w.part = "plank"
    for i in range(-10, 11):
        t = 0.128 * i
        for j in range(9):
            z = 470 - 160 * j; R = min(1000 - 120 * max(0, (j - 5) / 3) ** 2, math.sqrt(1105 ** 2 - (abs(z) + 78) ** 2)); y = R * math.cos(t); x = R * math.sin(t)
            if y < 250 and False:
                continue
            w.plate(np.array([x, y, float(z)]), np.array([math.sin(t), math.cos(t), 0]), Z, (R * 0.128 * 0.94, 20, 152), W.BLUE if (i * 3 + j * 5) % 7 else (GOLD, JADE)[j % 2])
    w.part = "keel"
    w.rod([np.array([0.0, min(940, math.sqrt(1090 ** 2 - z * z) - 20), float(z)]) for z in np.linspace(480, -800, 15)], 84, 60, 88, GOLD, normal=UP)
    w.part = "steel rope"
    for q in range(6):
        z = 420 - 200 * q; R = min(940, math.sqrt(1080 ** 2 - z * z) - 30)
        for off in (-13, 13):
            w.rod([np.array([R * math.sin(t), R * math.cos(t), z + off]) for t in np.linspace(-1.95, 1.95, 48)], 17, 17, 74, RUBY if q % 2 == 0 else JADE, normal=lambda p: W.unit(p * np.array([1, 1, 0])))
    w.part = "gun port"
    for e in (-1, 1):
        for q in range(5):
            z = 300 - 215 * q; R = min(985, math.sqrt(1080 ** 2 - (abs(z) + 60) ** 2)); t = 1.47; c = np.array([e * R * math.sin(t), R * math.cos(t) - 10, float(z)]); n = np.array([-e, 0.1, 0.0]); n = W.unit(n)
            w.part = "gun port"
            for s_ in (-1, 1):
                w.plate(c + UP * 74 * s_, n, Z, (22, 40, 150), GOLD); w.plate(c + Z * 74 * s_, n, UP, (22, 40, 130), GOLD)
            w.plate(c - n * 16, n, UP, (118, 10, 118), W.BLUE)
            w.part = "lion inside the lid"
            l = c + UP * 128 + n * 60; ln = W.unit(n * 0.9 - UP * 0.5); w.plate(l - ln * 14, ln, Z, (118, 13, 140), RUBY); lu = W.unit(np.cross(Z, ln)) * (1 if np.cross(Z, ln)[1] > 0 else -1)
            for k in range(11):
                g = math.tau * k / 11; w.plate(l + ln * 4 + (Z * math.cos(g) + lu * math.sin(g)) * 43, ln, Z * math.cos(g) + lu * math.sin(g), (20, 14, 26), GOLD)
            w.plate(l + ln * 8, ln, lu, (46, 20, 52), GOLD)
            for s_ in (-1, 1):
                w.plate(l + ln * 21 + Z * 12 * s_ + lu * 9, ln, lu, (9, 7, 11), JADE)
            w.plate(l + ln * 21 - lu * 14, ln, Z, (9, 8, 22), RUBY)


def mud(w):
    w.part = "mud"
    r = np.random.default_rng(8)
    for a_ in range(58):
        for b_ in range(9):
            a = math.tau * (a_ + 0.5 * (b_ % 2)) / 58; o = on_(a, 0, 1)
            if math.sin(a) > 0.76 and b_ > 2:
                continue
            if b_ < 4:
                R = 850 - 170 * (3 - b_) - 40 * (b_ < 3); y = FL - 30 + 26 * math.sin(2.1 * a_ + b_) + 40 * max(0, b_ - 2); c = on_(a, y, R)
                if a_ % 2 and b_ < 2:
                    continue
                nn = W.unit(UP + 0.25 * r.normal(0, 1, 3))
            else:
                y = FL + 60 + 88 * (b_ - 4); R = min(1010, math.sqrt(1100 ** 2 - (abs(y) + 50) ** 2)) - 40 * abs(math.sin(1.7 * a_ + b_)); c = on_(a, y, R); nn = W.unit(o + 0.22 * r.normal(0, 1, 3))
            w.plate(c, nn, np.cross(nn, o + 0.01 * X) if b_ < 4 else UP, (R * math.tau / 58 * 0.98, 24, 92 if b_ >= 4 else 120), W.BLUE if r.random() > 0.10 else JADE)
    w.part = "cannon"
    for x, z, dx, dz, t in ((-690, -260, 0.6, 0.6, RUBY), (650, -420, -0.7, 0.5, RUBY), (700, 120, -0.4, 0.9, RUBY)):
        c = np.array([float(x), FL + 20, float(z)]); d = W.unit(X * dx + Z * dz + UP * 0.45)
        for j in range(8):
            w.ring(c + d * 38 * j, d, 50 - 2.6 * j if j not in (0, 7) else 54, 36, 16, 12, t if j % 3 else GOLD)


def divers(w):
    def diver(c, head, up, k, h1):
        """Lying on his back, with a whole ship over his nose."""
        head = W.unit(head); up = W.unit(up - head * (up @ head)); s = np.cross(up, head)
        w.part = "diver"
        for e in (-1, 1):
            w.rod([c + s * 26 * k * e, c - head * 120 * k + s * 34 * k * e], 44 * k, 44 * k, 40 * k, RUBY, normal=up); w.plate(c - head * 146 * k + s * 36 * k * e + up * 12 * k, head, up, (46 * k, 22, 64 * k), GOLD)
        for j in range(4):
            for e in (-1, 1):
                w.plate(c + head * (22 + 38 * j) * k + s * 27 * k * e, up, head, (50 * k, 66 * k, 35 * k), RUBY)
        w.part = "helmet"
        q = c + head * 218 * k; ball(w, q, 60 * k, head, GOLD, 25, 13)
        for d in (up, s, -s):
            w.ring(q + d * 63 * k, d, 27 * k, 13, 11, 10, JADE)
        w.part = "hose"
        g = c + head * 130 * k + up * 110 * k
        for e in (-1, 1):
            w.rod([c + head * 150 * k + s * 62 * k * e, c + head * 120 * k + s * 66 * k * e + up * 60 * k, g], 27 * k, 27 * k, 34 * k, RUBY, normal=head)
        h1 = W.unit(h1); w.rod([g - h1 * 40, g + h1 * 70], 27, 27, 34, GOLD, normal=s); w.rod([g - h1 * 50, g - h1 * 90 - up * 90, c - head * 100 * k + s * 120, c - head * 240 * k + s * 150 - up * 10], 19, 19, 46, JADE, normal=UP)
        w.part = "water out of the hose"
        for i in range(6):
            for z in range(1 + i // 2 * 2):
                b = 2.4 * z + i; w.plate(g + h1 * (100 + 42 * i) + (s * math.cos(b) + np.cross(h1, s) * math.sin(b)) * (9 * i if z else 0), s, h1, (9, 9, 34), JADE)
    diver(np.array([-420.0, FL + 40, 560.0]), X * 0.55 - Z * 0.75, UP, 1.25, UP * 0.9 - X * 0.75)
    diver(np.array([640.0, FL + 60, 40.0]), -Z * 0.8 - X * 0.3, UP, 1.1, UP * 0.8 + X * 0.8)
    diver(np.array([-650.0, FL + 60, -60.0]), Z * 0.8 + X * 0.2, UP, 1.05, UP * 0.7 - X * 0.8)
    w.part = "tub of butter"
    c = np.array([250.0, FL, 690.0])
    for j in range(4):
        w.ring(c + UP * (16 + 34 * j), UP, 68 + 4 * j, 32, 14, 18, RUBY if j in (1, 3) else W.BLUE)
    ball(w, c + UP * 126, 50, UP, GOLD, 26, 13, tall=0.7)
    w.part = "hat in a box"
    c = np.array([30.0, FL, 740.0])
    for q, (d, a, L) in enumerate(((X, Z, 130), (-X, Z, 130), (Z, X, 170), (-Z, X, 170))):
        pan(w, c + d * (85 if abs(d[0]) else 65) + UP * 40, d, a, L, 78, JADE, 58, 13)
    w.ring(c + UP * 92, UP, 58, 13, 26, 16, RUBY); w.ring(c + UP * 116, UP, 36, 40, 13, 11, RUBY); w.plate(c + UP * 140, UP, X, (46, 11, 46), RUBY); w.ring(c + UP * 104, UP, 40, 13, 12, 12, GOLD)
    w.part = "eel in a boot"
    c = np.array([-150.0, FL, 770.0]); w.rod([c, c + UP * 100], 62, 62, 34, GOLD, normal=Z); w.plate(c + UP * 18 + X * 54, UP, X, (58, 36, 86), GOLD); w.rod([c + UP * (90 + 60 * t) + X * 34 * math.sin(4 * t) for t in np.linspace(0, 1.4, 7)], 26, 26, 25, JADE, normal=Z, taper=lambda t: 0.9 + 0.3 * t); w.plate(c + UP * 178 + X * -4 + Z * 17, Z, UP, (9, 9, 9), RUBY)


def build(w):
    lion(w)
    divers(w)
    ship_(w)
    mud(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lion's face", "eye", "nose", "whisker", "mouth", "tooth", "tongue", "curl of the mane", "crown", "plank", "keel", "steel rope", "gun port", "lion inside the lid", "mud", "cannon", "diver", "helmet", "hose", "water out of the hose", "tub of butter", "hat in a box", "eel in a boot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Hourglasses", "cytoplasm": ("Regattaday", "streams"), "sky": "Waders"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "Eel", "element": "Time", "count": 3},
    {"species": "Puffin", "element": "Charge", "count": 4},
    {"species": "Crab", "element": "Space", "count": 4},
]
HIVES = []
