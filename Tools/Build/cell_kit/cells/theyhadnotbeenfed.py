"""The inside of an emperor's coach, in July 1807, with the door open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "theyhadnotbeenfed"
SEED = 5152
NAME = "They Thought That He Had the Carrots"
DESCRIPTION = "He had just won a war, and he wanted a nice day out, so he said that they would all go and hunt rabbits. A man called Berthier was put in charge of the rabbits. He bought three thousand, and they were in cages all along the edge of a field, and there was a lunch. The horn went, and somebody opened the cages, and everybody waited for them to run away. They did not run away. He had got them from a farm. Not one of them had ever seen a field. They had only ever seen a man, and he comes at four o'clock with a bucket. So they looked at all of those people, and they picked the short one in the middle with the big hat, and they came. It was very funny for about a minute. Then they were up his legs. They were in his pockets. The soldiers hit out with sticks, and the coachmen cracked their whips, and the rabbits went round both sides, like an army, and met at the back. He ran for the coach and he got in, and he told them to drive. He had beaten Russia, and he had beaten Prussia. Some of the rabbits had got in first. They would like it to be known that they are very disappointed. The core is his hat. He is under it. If you hold a carrot up then he goes past the window every time."
ORIGIN = {
    "maker": "a man called Berthier, who had bought the wrong sort",
    "today": "if they have only ever seen a man with a bucket then you are a man with a bucket",
    "needs": "the inside of a round gilded coach padded in buttoned velvet, with curtains and tassels at every window, a lamp, a lunch hamper with a cold chicken, a sword, a rolled up map of Russia, and rabbits everywhere, hundreds of them, sitting along the seats, on the window ledges, on top of each other, coming in at the open door over a little folding step, in a boot, in the hamper, one at the top wearing somebody's medal, and in the middle an enormous black hat with two points and a gold edge, with two worried eyes under it",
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



FL = -690.0


def hat(w):
    """He is under it."""
    w.part = "face under the hat"
    def skin_(x, y, d):
        if d @ FACE < -0.05 or y > 0.18:
            return W.BLUE if y > -0.55 else JADE
        return GOLD if y > -0.62 else W.BLUE
    coat(w, skin_, 1400, 488)
    w.part = "worried eye"
    for e in (-1, 1):
        round_eye(w, 0.215 * e, -0.05, ((62, 20, W.BLUE), (40, 18, JADE), (17, 14, RUBY)), 512)
        w.rod([spot(FACE, e * (0.10 + 0.24 * t), 0.115 - 0.055 * t, 530)[0] for t in np.linspace(0, 1, 6)], 17, 22, 24, RUBY, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, 0.02, 530)[0], spot(FACE, 0, -0.14, 552)[0], spot(FACE, 0, -0.24, 556)[0]], 44, 54, 40, GOLD, normal=FACE, taper=lambda t: 0.75 + 0.5 * t)
    w.part = "mouth"
    w.rod([spot(FACE, 0.20 * t, -0.415 - 0.05 * t * t, 518)[0] for t in np.linspace(-1, 1, 9)], 17, 22, 26, RUBY, normal=FACE)
    w.part = "collar"
    for k in range(40):
        g = math.tau * k / 40; d = at(-0.86, g); w.plate(d * 520, W.unit(d + UP * 0.4), UP, (54, 20, 76), RUBY if k % 2 else W.BLUE)
    w.part = "hat with two points"
    def zz(x):
        return 210 + 330 * math.cos(min(1.0, abs(x) / 690) * math.pi / 2)
    def lo(x):
        return 118 + 60 * (abs(x) / 690) ** 2 - 40 * (abs(x) / 690)
    def hi(x):
        return 118 + 560 * max(0.0, 1 - (abs(x) / 700) ** 2.2) ** 0.8 + 60 * (abs(x) / 690) ** 2
    N = 19
    for front in (1, -1):
        for i in range(N):
            x = -648 + 1296 * i / (N - 1); y0, y1 = lo(x), hi(x); m = max(1, int(round((y1 - y0) / 74)))
            for j in range(m):
                y = y0 + (y1 - y0) * (j + 0.5) / m; z = front * (zz(x) * (1 - 0.42 * ((y - 118) / 560) ** 2) + 10); n = W.unit(np.array([0.55 * x / 690, 0.35 * (y - 118) / 560, front * 1.0])); w.plate(np.array([x, y, z]), n, UP, (65, 18, (y1 - y0) / m * 0.93), RUBY)
    w.part = "gold edge"
    P = []
    for t in np.linspace(-1, 1, 41):
        x = 676 * t; y = hi(x) + 16; z = zz(x) * (1 - 0.42 * ((y - 118) / 560) ** 2) + 18; P.append(np.array([x, y, z]))
    w.rod(P, 30, 26, 40, GOLD, normal=lambda p: W.unit(np.array([p[0] / 900, 0.2, 1.0])))
    w.part = "cockade"
    x = 0.0; c = np.array([0.0, 470.0, zz(0) * 0.84 + 32]); n = W.unit(Z + UP * 0.2)
    for R, b, t in ((74, 26, W.BLUE), (46, 26, JADE), (18, 18, GOLD)):
        w.ring(c, n, R, 18, b, max(8, int(math.tau * R / 26)), t)
    w.rod([c - UP * 90 + Z * 12, c - UP * 250 + Z * 60], 34, 14, 44, GOLD, normal=n)


def rabbit(w, c, f, t, k=1.0, up=UP, m=0):
    """They are very disappointed."""
    f = W.unit(f - up * float(np.asarray(f) @ up)); s = np.cross(up, f)
    w.rod([c + up * 14 * k - f * 20 * k, c + up * 52 * k + f * 8 * k], 58 * k, 50 * k, 26 * k, t, normal=f, taper=lambda q: 1.15 - 0.4 * q)
    w.rod([c + up * 74 * k + f * 6 * k, c + up * 74 * k + f * 44 * k], 36 * k, 36 * k, 34 * k, t, normal=up)
    for e in (-1, 1):
        w.rod([c + up * 94 * k + s * 11 * k * e, c + up * 122 * k + s * (13 + 8 * (m % 3 == e + 1)) * k * e, c + up * 150 * k + s * (14 + 26 * (m % 3 == e + 1)) * k * e - up * 22 * k * (m % 3 == e + 1)], 14 * k, 9 * k, 27 * k, t, normal=f)
        w.plate(c + up * 80 * k + s * 20 * k * e + f * 34 * k, s, up, (8 * k, 7 * k, 11 * k), W.BLUE if t != W.BLUE else RUBY)
    w.plate(c + up * 72 * k + f * 66 * k, f, s, (8 * k, 8 * k, 11 * k), GOLD if t != GOLD else RUBY)
    w.plate(c + up * 26 * k - f * 46 * k, f, up, (22 * k, 18 * k, 22 * k), W.BLUE if t != W.BLUE else JADE)


def coach(w):
    n = 20; m = 0; TT = (W.BLUE, JADE, GOLD, W.BLUE, JADE)
    for k in range(n):
        a = math.tau * (k + 0.5) / n - math.pi / 2; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.72:
            continue
        win = k % 4 in (1, 2); door = k in (9 - 4, 9 - 5)
        for j in range(12):
            y = -600 + 104 * j; R = min(1035, math.sqrt(1112 ** 2 - (abs(y) + 52) ** 2) - 12); wd = math.tau * R / n
            if win and 4 <= j <= 7:
                w.part = "window"
                for e in (-1, 1):
                    w.plate(on_(a, y, R + 8) + t * wd * 0.23 * e, o, UP, (wd * 0.42, 9, 97), JADE if (j + k) % 3 else W.BLUE)
                w.part = "curtain"
                e = -1 if k % 4 == 1 else 1
                for q in range(3):
                    w.plate(on_(a, y, R - 24 - 14 * (q % 2)) + t * e * wd * (0.44 - 0.085 * q * (1 - 0.25 * (j - 4))), o, W.unit(UP - t * e * 0.16 * (7 - j) / 3), (wd * 0.10, 22, 100), RUBY)
                if j == 5:
                    w.part = "tassel"; w.ring(on_(a, y, R - 56) + t * e * wd * 0.36, o, 26, 16, 13, 10, GOLD); w.rod([on_(a, y - 20, R - 60) + t * e * wd * 0.36, on_(a, y - 96, R - 60) + t * e * wd * 0.36], 22, 18, 36, GOLD, normal=o)
            else:
                w.part = "buttoned velvet"
                for e in (-1, 1):
                    w.plate(on_(a, y, R) + t * wd * 0.245 * e, W.unit(o + 0.10 * t * e), UP, (wd * 0.465, 20, 98), W.BLUE)
                w.part = "button"
                if (j + k) % 2 == 0:
                    w.ring(on_(a, y, R - 20), o, 12, 13, 10, 7, GOLD)
        w.part = "gold rail"
        for y, R in ((-236, 985), (228, 990), (596, 850)):
            for e in (-1, 1):
                w.plate(on_(a, y, R) + t * math.tau * R / n * 0.25 * e, o, t, (24, 34, math.tau * R / n * 0.47), GOLD)
        w.part = "seat"
        for i in range(2):
            for e in (-1, 1):
                w.plate(on_(a, -470, 900 - 104 * i) + t * (900 - 104 * i) * math.tau / n * 0.25 * e, UP, t, (98, 44, (900 - 104 * i) * math.tau / n * 0.47), RUBY)
        for e in (-1, 1):
            w.plate(on_(a, -556, 760) + t * 760 * math.tau / n * 0.25 * e, o, UP, (760 * math.tau / n * 0.47, 18, 124), W.BLUE)
        w.part = "rabbit"
        for y, R, k1 in ((-446, 850, 1.25), (-216, 960, 1.05), (248, 962, 1.0)):
            for e in (-1, 1):
                m += 1
                if (m * 7) % 9 < (7 if y < -400 else 5):
                    rabbit(w, on_(a, y, R) + t * R * math.tau / n * (0.25 * e + 0.05 * math.sin(m)), W.unit(-o + t * 0.7 * math.sin(2.1 * m)), TT[m % 5], k1, UP, m)
    w.part = "floor"
    for i in range(-7, 8):
        for j in range(-7, 8):
            if i * i + j * j < 56:
                w.plate(np.array([98.0 * i, FL - 12, 98.0 * j]), UP, X, (93, 14, 93), RUBY if (i * i + j * j) in (25, 26, 29, 20) else W.BLUE)
    w.part = "rabbit"
    for q in range(46):
        a = 2.39996 * q + 0.4; R = 420 + 330 * math.sqrt((q + 0.5) / 46); c = on_(a, FL, R)
        if abs(c[0]) < 140 and c[2] > 0 or (c[0] > 380 and 250 < c[2]):
            continue
        m += 1; rabbit(w, c, -on_(a, 0, 1), TT[m % 5], 1.0 + 0.35 * abs(math.sin(m)), UP, m)
    w.part = "lamp"
    for R, h, t in ((90, 980, GOLD), (64, 940, JADE), (64, 900, JADE), (90, 860, GOLD)):
        w.ring(UP * h, UP, R, 34, 16, 15, t)


def things_(w):
    w.part = "hamper"
    c = np.array([-430.0, FL, 560.0])
    for q, (d, a, L) in enumerate(((X, Z, 150), (-X, Z, 150), (Z, X, 230), (-Z, X, 230))):
        pan(w, c + d * (115 if abs(d[0]) else 75) + UP * 66, d, a, L, 124, lambda i, j: GOLD if (i + j) % 2 else W.BLUE, 42, 13)
    pan(w, c + UP * 190 - Z * 110, W.unit(Z + UP * 0.3), X, 230, 150, GOLD, 60, 13)
    w.part = "rabbit"; rabbit(w, c + UP * 70 + X * 20, Z + X * 0.3, JADE, 1.7, UP, 1)
    w.part = "cold chicken"
    q = c + X * 190 + Z * 60; ball(w, q + UP * 38, 44, UP, RUBY, 22, 12)
    for e in (-1, 1):
        w.rod([q + UP * 40 + X * 34 * e + Z * 20, q + UP * 74 + X * 60 * e + Z * 44], 24, 24, 24, RUBY, normal=Z); w.plate(q + UP * 88 + X * 72 * e + Z * 52, UP, X, (13, 13, 20), W.BLUE)
    w.part = "boot"
    c = np.array([250.0, FL, 700.0]); w.rod([c + UP * 10, c + UP * 190], 84, 84, 42, RUBY, normal=Z); w.plate(c + UP * 22 + Z * 66, UP, Z, (76, 44, 110), RUBY); w.ring(c + UP * 198, UP, 48, 24, 13, 13, GOLD); w.part = "rabbit"; rabbit(w, c + UP * 170, Z - X * 0.2, W.BLUE, 1.35, UP, 2)
    w.part = "map of Russia"
    c = np.array([40.0, FL + 24, 770.0]); w.rod([c - X * 120 + Z * 14, c + X * 120 - Z * 14], 44, 44, 40, JADE, normal=UP); w.ring(c, X, 27, 20, 8, 9, RUBY)
    w.part = "rabbit"
    rabbit(w, np.array([0.0, 730.0, 150.0]), Z, W.BLUE, 1.9, UP, 0); w.part = "somebody's medal"; q = np.array([0.0, 790.0, 215.0]); w.ring(q, Z, 24, 13, 13, 10, GOLD); w.plate(q + UP * 34, Z, UP, (22, 9, 34), RUBY)


def build(w):
    hat(w)
    things_(w)
    coach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face under the hat", "worried eye", "nose", "mouth", "collar", "hat with two points", "gold edge", "cockade", "window", "curtain", "tassel", "buttoned velvet", "button", "gold rail", "seat", "rabbit", "floor", "lamp", "hamper", "cold chicken", "boot", "map of Russia", "somebody's medal")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Comesundone", "cytoplasm": ("Kitchengarden", "layers"), "sky": "Presentforyou"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Fox", "element": "Space", "count": 4},
]
HIVES = []
