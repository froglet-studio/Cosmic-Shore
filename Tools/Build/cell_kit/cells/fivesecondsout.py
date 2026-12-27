"""A cabin in a ship on the way to Jamaica, in January 1762, with everybody looking at a watch."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, angle, line

KEY = "fivesecondsout"
SEED = 5156
NAME = "It Was Five Seconds Out"
DESCRIPTION = "If you are on a ship then you do not know where you are. You know how far up you are, from the sun. You do not know how far along. They used to guess. Quite often there would be an island there. So the government said that it would give twenty thousand pounds to anybody who could think of something, and it got a lot of letters. One man said that you should cut a dog with a knife and take the dog to sea, and leave the knife at home, and somebody could put the knife in some special powder every day at twelve o'clock, and then the dog would yelp. All of the clever people said that it would have to be the moon. But there was a carpenter called John Harrison, and he said that you just want a clock that is right. They laughed at that. A clock is no good on a ship, it goes up and down. He made one as big as a cupboard, and it was very good, and he did not like it. He made another one. He was at it for thirty years. Then he made one that you could hold in your hand, and his son took it to Jamaica on a cushion. It took eighty-one days. It was five seconds out. The captain had the island in the wrong place, and the watch had it in the right place, and they were out of beer, and he said that he would like to buy one. The core is the watch. The clever people said that it must have been luck, and could he do it again."
ORIGIN = {
    "maker": "a carpenter who did not go to school",
    "today": "if you know what time it is at home then you know where you are",
    "needs": "the captain's cabin at the back of an old wooden ship, with a row of tall windows and waves going up and down outside them, oak ribs, swinging lanterns, a globe, charts on the wall with an island in two places, brass instruments, three big strange clocks with bars and balls and springs that he did not like, hammocks, empty barrels of beer, the captain with a sextant, the son holding out both hands, a dog with a bandage who is on edge at ten to twelve, a parrot, a cat, and in the middle an enormous silver and white watch with black numbers, curling leaves painted all over its face, and two long hands",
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


def watch(w):
    """It was five seconds out."""
    w.part = "watch"
    def skin_(x, y, d):
        r_ = math.hypot(x, y)
        if d @ FACE < 0.15 or r_ > 0.90:
            return W.BLUE
        return W.BLUE
    coat(w, skin_, 1700, 488)
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    def on(rr, g, lift):
        """A place on the face; g is the hour as an angle, going round to the right as it is looked at."""
        o = -s * 0 + s * (-math.sin(g)) * SIGN + u * math.cos(g); return W.unit(n * math.cos(rr) + o * math.sin(rr)) * lift, o
    w.part = "edge of the dial"
    for rr, t, b, m in ((0.44, JADE, 15, 60), (0.84, JADE, 17, 96), (0.97, RUBY, 40, 90)):
        for k in range(m):
            p, o = on(rr, math.tau * k / m, 516); q, _ = on(rr, math.tau * (k + 1) / m, 516); w.plate(p, W.unit(p), q - p, (b, 22, 0.92 * float(np.linalg.norm(q - p))), t)
    w.part = "number"
    NUM = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for h, word in enumerate(NUM):
        g0 = math.tau * h / 12; wd = {"I": 0.080, "V": 0.150, "X": 0.150}; tot = sum(wd[c] for c in word); x = -tot / 2
        for c in word:
            g = g0 + (x + wd[c] / 2) * 1.08; x += wd[c]
            for (a0, r0), (a1, r1) in {"I": (((0, 0.50), (0, 0.79)),), "V": (((-0.062, 0.79), (0, 0.50)), ((0.062, 0.79), (0, 0.50))), "X": (((-0.062, 0.79), (0.062, 0.50)), ((0.062, 0.79), (-0.062, 0.50)))}[c]:
                p0, _ = on(r0, g + a0, 522); p1, _ = on(r1, g + a1, 522); w.plate((p0 + p1) / 2, W.unit(p0 + p1), p1 - p0, (27, 18, float(np.linalg.norm(p1 - p0))), GOLD)
    w.part = "minute"
    for k in range(60):
        p, o = on(0.895, math.tau * k / 60, 516); w.plate(p, W.unit(p), o, (8, 14, 24 if k % 5 else 36), RUBY)
    w.part = "painted leaf"
    for k in range(4):
        g = math.tau * (k + 0.5) / 4
        for e in (-1, 1):
            pts = [on(0.12 + 0.26 * t, g + e * 0.62 * math.sin(2.6 * t), 514)[0] for t in np.linspace(0, 1, 9)]; w.rod(pts, 19, 14, 24, RUBY, normal=lambda p: W.unit(p))
            for t in (0.35, 0.6, 0.85):
                p, o = on(0.12 + 0.26 * t, g + e * 0.62 * math.sin(2.6 * t) + e * 0.13, 514); w.plate(p, W.unit(p), o + np.cross(W.unit(p), o) * e, (21, 11, 34), RUBY)
    w.part = "hand"
    for g, L, b in ((math.tau * 10 / 12, 0.78, 38), (math.tau * 11.83 / 12, 0.42, 52)):
        for q in range(9):
            t = q / 8; p, o = on(L * t, g, 548); nn = W.unit(p); w.plate(p, nn, o - nn * float(o @ nn), (b * (1.0 - 0.5 * t) * (1.9 if q == 6 else 1), 17, 548 * L / 8 * 0.94), JADE)
    ball(w, n * 556, 28, n, GOLD, 17, 13)
    w.part = "ring to hang it by"
    for h, R in ((520, 88), (562, 58), (600, 62)):
        w.ring(UP * h, UP, R, 32, 20, max(9, int(R / 5)), GOLD)
    w.ring(UP * 716, Z, 88, 32, 32, 22, GOLD)
    w.part = "back of the watch"
    for k in range(60):
        g = math.tau * k / 60; o = s * math.cos(g) + u * math.sin(g); w.plate(o * 512, o, np.cross(n, o), (60, 24, 50), GOLD if k % 2 else W.BLUE)
    w.part = "cushion"
    for R, h, t in ((330, -470, RUBY), (400, -520, RUBY), (330, -570, RUBY)):
        w.ring(UP * h, UP, R, 52, 40, int(math.tau * R / 74), t)
    for k in range(4):
        q = on_(math.tau * (k + 0.5) / 4, -520, 470); w.ring(q, UP, 24, 34, 18, 9, GOLD); w.rod([q - UP * 24, q - UP * 110], 30, 24, 40, GOLD, normal=on_(math.tau * (k + 0.5) / 4, 0, 1))


SIGN = 1.0


def cabin(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.74:
            continue
        stern = math.sin(a) < -0.50
        for j in range(11):
            y = -610 + 108 * j; R = min(1035, math.sqrt(1110 ** 2 - (abs(y) + 54) ** 2) - 14); wd = math.tau * R / n
            if stern and 4 <= j <= 7:
                w.part = "wave outside"
                if y < -20 + 110 * math.sin(0.9 * k):
                    w.plate(on_(a, y, R + 14), o, UP, (wd * 0.9, 11, 98), JADE)
                w.part = "window bar"
                w.rod([on_(a, y - 52, R - 12) - t * wd * 0.46, on_(a, y + 52, R - 12) - t * wd * 0.46], 15 if k % 3 else 40, 24, 50, GOLD, normal=o); w.plate(on_(a, y - 52, R - 12), o, t, (13, 20, wd * 0.8), GOLD)
            else:
                w.part = "plank"; w.plate(on_(a, y, R), o, t, (102, 16, wd * 0.96), W.BLUE)
        if k % 5 == 0:
            w.part = "rib"; w.rod([on_(a, y, min(1000, math.sqrt(1095 ** 2 - y * y) - 44)) for y in np.linspace(-650, 700, 17)], 52, 40, 80, RUBY if not stern else GOLD, normal=o)
    w.part = "beam"
    for z in (-560, -330, 330):
        h = 700; X_ = math.sqrt(1080 ** 2 - h * h - z * z) - 30
        for e in (-1, 1):
            w.rod([np.array([e * 90.0, h + 40, z]), np.array([e * X_, h - 10, z])], 50, 60, 92, W.BLUE, normal=UP)
    w.part = "deck"
    for i in range(-10, 11):
        h = math.sqrt(max(0, 800 ** 2 - (78 * i) ** 2)); m = max(1, int(h / 150))
        for j in range(-m, m):
            w.plate(np.array([78.0 * i, FL - 12, 150.0 * (j + 0.5)]), UP, Z, (73, 14, 145), W.BLUE)
    w.part = "lantern"
    for e in (-1, 1):
        c = np.array([520.0 * e, 420.0, 380.0]); sw = X * 0.2; w.rod([c + UP * 90 - sw * 90, c + UP * 230 - sw * 230], 11, 11, 46, W.BLUE, normal=Z); w.ring(c + UP * 78, UP, 36, 17, 22, 9, GOLD); w.ring(c - UP * 58, UP, 46, 17, 22, 10, GOLD)
        for q in range(6):
            w.plate(c + on_(math.tau * q / 6, 8, 44), on_(math.tau * q / 6, 0, 1), UP, (11, 11, 108), GOLD)
        ball(w, c, 24, UP, JADE, 17, 11, tall=1.5)


def things_(w):
    w.part = "chart with the island in two places"
    for a in (0.22, math.pi - 0.22):
        o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); c = on_(a, 150, 960); pan(w, c, -o, t, 300, 210, W.BLUE, 74, 11); f = c - o * 14
        for e in (-1, 1):
            w.plate(f + UP * 112 * e, -o, t, (13, 14, 310), GOLD); w.plate(f + t * 156 * e, -o, UP, (13, 14, 230), GOLD)
        for x, y, tt in ((-70, 20, JADE), (60, -30, RUBY)):
            w.ring(f + t * x + UP * y, -o, 24, 10, 20, 9, tt)
        w.rod([f + t * (-130 + 32 * q) + UP * (-80 + 18 * math.sin(q)) for q in range(8)], 7, 9, 22, RUBY, normal=o)
    w.part = "clock that he did not like"
    for x, z in ((-640, 60), (640, 40), (-560, -420)):
        c = np.array([float(x), FL, float(z)]); f = W.unit(-c * np.array([1, 0, 1]) + Z * 500); s = np.cross(UP, f)
        for sx in (-1, 1):
            for sz in (-1, 1):
                w.rod([c + s * 110 * sx + f * 60 * sz + UP * 8, c + s * 90 * sx + f * 50 * sz + UP * 310], 17, 17, 50, GOLD, normal=f)
        for h in (40, 180, 312):
            for sz in (-1, 1):
                w.plate(c + UP * h + f * 58 * sz, UP, s, (20, 15, 210), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 52 * e + UP * 200 + f * 84 - s * 30, c + s * 52 * e + UP * 200 + f * 84 + s * 30], 12, 12, 26, GOLD, normal=f); w.rod([c + s * 48 * e + UP * 90 + f * 84, c + s * (48 + 24 * 1) * e + UP * 390 + f * 84], 13, 13, 50, JADE, normal=f); ball(w, c + s * 76 * e + UP * 424 + f * 84, 30, UP, RUBY, 19, 12); ball(w, c + s * 44 * e + UP * 72 + f * 84, 24, UP, RUBY, 17, 11)
        for q, (R, tt) in enumerate(((66, JADE), (40, RUBY), (24, GOLD))):
            w.ring(c + UP * 236 + f * (20 - 26 * q), f, R, 18, 13, int(R / 3.2), tt)
    w.part = "globe"
    c = np.array([430.0, FL + 150, 560.0])
    def land(p):
        return None
    ball(w, c, 88, UP, JADE, 30, 12)
    for k in range(5):
        d = at((0.5, -0.2, 0.1, 0.8, -0.5)[k], 0.4 + 0.75 * k); w.plate(c + d * 100, d, np.cross(d, UP), (40, 11, 56), GOLD)
    w.ring(c, X, 116, 20, 13, 26, GOLD); w.ring(c, UP, 118, 13, 24, 26, RUBY)
    for k in range(3):
        g = math.tau * k / 3; w.rod([c + on_(g, 0, 118), c + on_(g, -140, 90)], 17, 17, 46, RUBY, normal=UP)
    w.part = "empty barrel"
    for x, z, up in ((-240, 690, UP), (-150, 780, W.unit(X + Z * 0.3)), (-560, 470, UP)):
        c = np.array([float(x), FL + (0 if up is UP else 58), float(z)])
        for j in range(5):
            w.ring(c + up * (18 + 34 * j - (0 if up is UP else 86)), up, 48 + 13 * math.sin(math.pi * (j + 0.5) / 5), 32, 13, 13, GOLD if j in (1, 3) else RUBY)
    w.part = "captain who would like to buy one"
    p, f, u, s = man(w, np.array([-400.0, FL, 330.0]), W.unit(X * 0.7 + Z * 0.5), RUBY, 1.35, W.BLUE, ((0.9, 0.9), (0.5, -0.3)), W.BLUE)
    for e in (-1, 0, 1):
        w.plate(p(10 + 30 * (e == 0), 366, 40 * e), u, s, (60, 26, 46), JADE)
    w.part = "son"
    man(w, np.array([400.0, FL, 330.0]), W.unit(-X * 0.8 + Z * 0.4), JADE, 1.3, GOLD, ((0.9, 0.1), (0.9, 0.1)), W.BLUE)
    w.part = "dog who is on edge at ten to twelve"
    c = np.array([130.0, FL, 730.0]); f = W.unit(X * -0.6 + Z * 0.6); s = np.cross(UP, f)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + f * 58 * a_ + s * 24 * b_ + UP * 6, c + f * 54 * a_ + s * 22 * b_ + UP * 72], 19, 19, 34, JADE, normal=f)
    w.rod([c - f * 74 + UP * 96, c + f * 74 + UP * 108], 58, 54, 37, JADE, normal=UP); w.rod([c + f * 84 + UP * 124, c + f * 104 + UP * 166], 36, 34, 24, JADE, normal=f); ball(w, c + f * 116 + UP * 186, 32, UP, JADE, 18, 11); w.rod([c + f * 136 + UP * 178, c + f * 182 + UP * 172], 25, 25, 24, JADE, normal=UP); w.plate(c + f * 194 + UP * 176, f, UP, (15, 11, 15), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 104 + s * 32 * e + UP * 214, s, UP + f * 0.2, (22, 10, 46), RUBY)
    w.rod([c - f * 84 + UP * 104, c - f * 110 + UP * 150, c - f * 104 + UP * 190], 13, 13, 28, JADE, normal=s); w.ring(c + f * 8 + UP * 102, f, 41, 34, 11, 11, W.BLUE)


def build(w):
    watch(w)
    things_(w)
    cabin(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "watch", "edge of the dial", "number", "minute", "painted leaf", "hand", "ring to hang it by", "back of the watch", "cushion", "plank", "wave outside", "window bar", "rib", "beam", "deck", "lantern", "chart with the island in two places", "clock that he did not like", "globe", "empty barrel", "captain who would like to buy one", "son", "dog who is on edge at ten to twelve")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lightship", "membrane": "Galleon", "cytoplasm": ("Waiting", "whorl"), "sky": "Clockface"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Flyingfish", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
