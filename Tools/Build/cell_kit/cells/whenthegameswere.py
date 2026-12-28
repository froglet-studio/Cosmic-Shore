"""The bottom of the sea by a small island, where a ship went down two thousand years ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, turned, line

KEY = "whenthegameswere"
SEED = 5146
NAME = "It Knew When the Games Were On"
DESCRIPTION = "They had only gone for sponges. The first man was down for five minutes, and he pulled on the rope, and when they got the helmet off he was as white as a sheet. He said that the whole of the bottom was covered in people, and horses. So the captain put on the suit himself, and he came up with an arm. It was a bronze one. They had been going to Rome, for somebody's garden. There is a marble horse. There is a boxer who has been half eaten by something, and the half that was in the sand has still got all of his muscles. There are four hundred jars, and an octopus has got the lease on most of them. The captain sent it all up on ropes, and it was a very good year for museums, and there was one lump that nobody looked at. It was green, and it was as big as a loaf. It sat in a box for eight months, and then it fell in half, and there was a gear wheel in it. Nobody was meant to have those. Not for another fourteen hundred years. The core is the front of it. You turned a handle on the side. It told you where the sun was, and where the moon was, and if the moon was going to go a funny colour, and when. There was a small dial on the back all to itself. They took years over that one. It tells you which summer the running and the jumping are on."
ORIGIN = {
    "maker": "somebody very clever, whose name was on the lid",
    "today": "if you turn the handle then you can see next year",
    "needs": "the sandy bottom of a clear sea among rocks, with a marble horse up to its knees, a boxer with half of him eaten away, a bronze arm, heaps of tall two-handled jars and an octopus looking out of one, the black ribs of a ship, two divers in copper helmets with air pipes going up to the bottom of a boat, a net of sponges, small fish, and in the middle an enormous green lump of old bronze broken open at the front, with a great round dial in it, rings of marks, toothed wheels, and pointers with a golden sun and a round moon on them",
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


def horse(w, c, f, team, K=1.5):
    """The horses do not know."""
    s = np.cross(UP, f)
    def q(x, y, z=0.0):
        return c + (f * x + UP * y + s * z) * K
    def rod(pts, a, b, l, t, **k):
        w.rod(pts, a * K, b * K, l * K, t, **k)
    def plate(p, n, g, size, t):
        w.plate(p, n, g, tuple(K * z for z in size), t)
    t2 = GOLD if team != GOLD else RUBY; t3 = RUBY if team != RUBY else JADE
    w.part = "horse"
    rod([q(-74, 0), q(-30, -4), q(20, -2), q(70, 8)], 62, 72, 44, team, normal=UP)
    rod([q(74, 26), q(102, 74), q(112, 116)], 46, 36, 38, team, normal=f, taper=lambda t: 1.2 - 0.4 * t)
    rod([q(112, 122), q(150, 104), q(178, 84)], 34, 32, 30, team, normal=UP, taper=lambda t: 1.15 - 0.4 * t)
    for e in (-1, 1):
        plate(q(108, 148, 11 * e), f, UP, (11, 11, 24), team); plate(q(138, 118, 19 * e), s, UP, (13, 7, 13), t3)
        rod([q(62, -24, 20 * e), q(96 + 16 * e, -62, 20 * e), q(74 + 16 * e, -104, 20 * e)], 20, 20, 40, team, normal=s); rod([q(-66, -24, 20 * e), q(-88 - 16 * e, -70, 20 * e), q(-116 - 14 * e, -104, 20 * e)], 20, 20, 40, team, normal=s)
        plate(q(72 + 16 * e, -112, 20 * e), UP, f, (24, 16, 28), t2); plate(q(-118 - 14 * e, -112, 20 * e), UP, f, (24, 16, 28), t2)
    w.part = "mane and tail"
    for i in range(5):
        plate(q(60 + 11 * i, 58 + 20 * i), W.unit(-f + UP * 0.4), UP, (12, 26, 23), t2)
    rod([q(-84, 14), q(-124, 0), q(-136, -52)], 24, 22, 32, t2, normal=s)
    w.part = "saddle"
    plate(q(-10, 41), UP, f, (60, 12, 62), t3)
    for e in (-1, 1):
        plate(q(-10, 8, 38 * e), s, UP, (56, 9, 52), t3)



FL = -700.0


def machine(w):
    """Nobody was meant to have those."""
    w.part = "green lump"
    def skin_(x, y, d):
        g = math.acos(max(-1, min(1, float(d @ FACE))))
        if g < 0.62:
            return None
        return JADE if math.sin(5 * x + 3 * y) + math.sin(7 * y - 2 * x) > -0.35 else W.BLUE
    coat(w, skin_, 1500, 492)
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    def disc(cx, cy, z, R, wide, teeth, team, th=20):
        c = n * z + s * cx + u * cy; w.ring(c, n, R, th, wide, max(8, int(math.tau * R / 34)), team)
        for k in range(teeth):
            g = math.tau * k / teeth; d = s * math.cos(g) + u * math.sin(g); w.plate(c + d * (R + wide * 0.5 + 9), n, d, (math.tau * R / teeth * 0.50, th, 17), team)
        return c
    w.part = "big wheel with teeth"
    c = disc(0, 0, 508, 352, 40, 56, GOLD, 24)
    w.part = "marks round the edge"
    for k in range(48):
        g = math.tau * k / 48; d = s * math.cos(g) + u * math.sin(g); w.plate(n * 506 + d * 304, n, d, (13 if k % 4 else 20, 16, 34), RUBY if k % 4 == 0 else W.BLUE)
    w.part = "ring inside"
    w.ring(n * 508, n, 266, 20, 26, 48, GOLD)
    w.part = "back of the box"
    for x in range(-3, 4):
        for y in range(-3, 4):
            if x * x + y * y < 12:
                w.plate(n * 462 + s * 76 * x + u * 76 * y, n, s, (72, 12, 72), W.BLUE)
    w.part = "little wheel"
    disc(-120, 92, 500, 78, 24, 18, RUBY); disc(28, 158, 500, 58, 20, 14, GOLD); disc(122, -70, 500, 104, 26, 24, RUBY); disc(-90, -122, 500, 66, 20, 16, GOLD)
    for x, y in ((-120, 92), (28, 158), (122, -70), (-90, -122)):
        w.ring(n * 502 + s * x + u * y, n, 20, 24, 15, 7, W.BLUE)
    w.part = "pointer"
    for g, L, t in ((0.9, 330, GOLD), (2.5, 290, JADE)):
        d = s * math.cos(g) + u * math.sin(g); w.rod([n * 546 - d * 60, n * 546 + d * L], 24, 15, 44, t, normal=n, taper=lambda q: 1.2 - 0.5 * q)
        ball(w, n * 566 + d * (L - 74), 44 if t == GOLD else 36, n, t, 21, 11)
    w.ring(n * 552, n, 34, 26, 26, 11, RUBY)
    for k in range(10):
        g = math.tau * k / 10; d = s * math.cos(0.9) + u * math.sin(0.9); w.plate(n * 566 + d * 256 + (s * math.cos(g) + u * math.sin(g)) * 66, n, s * math.cos(g) + u * math.sin(g), (11, 12, 26), GOLD)
    w.part = "handle"
    q = np.array([-500.0, 40.0, 60.0]); w.rod([q, q - X * 90], 34, 34, 44, GOLD, normal=UP); w.rod([q - X * 90, q - X * 90 + UP * 110], 28, 28, 40, GOLD, normal=X); w.rod([q - X * 90 + UP * 110, q - X * 160 + UP * 110], 34, 34, 36, RUBY, normal=UP)
    w.part = "broken edge"
    r = np.random.default_rng(6)
    for k in range(52):
        g = math.tau * k / 52; t = 0.84 + 0.05 * math.sin(5 * g); d = W.unit(n * math.cos(t) + (s * math.cos(g) + u * math.sin(g)) * math.sin(t)); w.plate(d * 534, W.unit(d + 0.15 * r.normal(0, 1, 3)), W.unit(np.cross(d, n)), (40, 24, 50), JADE if k % 5 else W.BLUE)


def jar(w, c, ax, k, t):
    """Two handles, and it goes to a point."""
    ax = W.unit(ax); s, v = W.tangent_pair(ax)
    for h, r in ((0, 13), (28, 30), (58, 44), (88, 50), (118, 50), (146, 38), (170, 19), (194, 16), (216, 24)):
        w.ring(c + ax * h * k, ax, r * k, 27 * k, 10, max(6, int(r * k / 4.6)), t)
    for e in (-1, 1):
        w.rod([c + ax * 214 * k + s * 22 * k * e, c + ax * 196 * k + s * 50 * k * e, c + ax * 150 * k + s * 46 * k * e], 11 * k, 11 * k, 26 * k, t, normal=v)


def seabed(w):
    w.part = "sand"
    for r in range(60, 900, 84):
        n = max(5, int(math.tau * r / 96))
        for k in range(n):
            a = math.tau * (k + 0.5 * ((r // 84) % 2)) / n; h = 16 * math.sin(r / 70 + 2 * math.sin(2 * a)); w.plate(on_(a, FL - 22 + h, r), W.unit(UP + on_(a, 0, 0.16 * math.cos(r / 70 + 2 * math.sin(2 * a)))), on_(a, 0, 1), (90, 14, 80), W.BLUE)
    w.part = "rock"
    skin(w, lambda d: JADE if math.sin(6 * d[0] + 4 * d[1]) * math.sin(5 * d[2]) > 0.55 else W.BLUE, lambda d: 60 + 70 * abs(math.sin(4 * d[0] + 3 * d[2])) * max(0.0, 0.3 - d[1]), 1500, (98, 18, 104), lambda d: d @ Z > 0.74 or d[1] > 0.34 + 0.14 * math.sin(4 * math.atan2(d[2], d[0])) or d[1] < -0.72, 0.16, 3, 1052)
    w.part = "marble horse"
    horse(w, np.array([620.0, FL + 190, -170.0]), W.unit(-X * 0.8 + Z * 0.7), W.BLUE, 1.7)
    w.part = "boxer"
    man(w, np.array([-640.0, FL - 10, 40.0]), W.unit(X * 0.6 + Z * 0.8), W.BLUE, 1.35, W.BLUE, ((0.8, 0.2), (0.6, 0.5)), W.BLUE)
    w.part = "bronze arm"
    c = np.array([-140.0, FL, 770.0]); w.rod([c, c + UP * 90 + X * 14, c + UP * 170 - X * 20], 46, 44, 36, GOLD, normal=Z, taper=lambda t: 1.2 - 0.45 * t)
    for k in range(4):
        w.rod([c + UP * 176 + X * (-46 + 15 * k), c + UP * 220 + X * (-56 + 20 * k)], 12, 13, 24, GOLD, normal=Z)
    w.part = "jar"
    r = np.random.default_rng(12)
    for k in range(30):
        a = -0.55 + 0.145 * k + (0 if k < 15 else 0.6); R = 690 + 130 * r.random()
        if math.sin(a) > 0.60:
            continue
        c = on_(a, FL + 6 + 40 * (k % 3 == 0), R); ax = W.unit(UP * r.uniform(-0.05, 0.9) + on_(a + 1.2 * r.normal(), 0, 1)); jar(w, c, ax, 0.95 + 0.3 * r.random(), (RUBY, GOLD, RUBY, JADE)[k % 4])
    jar(w, np.array([250.0, FL + 30, 700.0]), W.unit(X * 0.8 + UP * 0.25 + Z * 0.2), 1.35, RUBY)
    w.part = "octopus who has got the lease"
    c = np.array([560.0, FL + 118, 740.0]) - X * 50; ball(w, c + UP * 10, 40, UP, JADE, 20, 11)
    for e in (-1, 1):
        w.ring(c + UP * 30 + X * 16 * e + Z * 34, Z, 10, 10, 8, 7, GOLD)
    for k in range(6):
        g = math.pi * (k + 0.5) / 6; w.rod([c + X * math.cos(g) * (24 + 76 * t) + Z * (20 + 24 * math.sin(g)) - UP * (20 + 90 * t - 24 * math.sin(3 * t + k)) for t in np.linspace(0, 1, 6)], 15, 14, 25, JADE, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "rib of the ship"
    for q in range(7):
        z = -330 - 82 * q if q < 6 else -800; H = 1.0 - 0.06 * q
        for e in (-1, 1):
            w.rod([np.array([e * (60 + 420 * math.sin(t)) * H, FL - 10 + 430 * (1 - math.cos(t)) * H, float(z)]) for t in np.linspace(0.05, 1.55, 11)], 34, 34, 62, GOLD, normal=Z)
    w.rod([np.array([0.0, FL + 6, -300.0]), np.array([0.0, FL + 6, -820.0])], 60, 44, 90, GOLD, normal=UP)


def divers(w):
    for c, f, k in ((np.array([-430.0, FL, 520.0]), W.unit(X * 0.6 + Z * 0.5), 1.25), (np.array([560.0, FL + 150, 330.0]), W.unit(-X * 0.4 + Z * 0.7), 1.05)):
        w.part = "diver"
        p, f, u, s = man(w, c, f, RUBY, k, RUBY, ((0.7, -0.3), (0.5, 0.3)), RUBY)
        w.part = "copper helmet"
        ball(w, p(0, 312 * k), 70 * k, UP, GOLD, 26, 13)
        for d in (f, s, -s):
            w.ring(p(0, 316 * k) + d * 74 * k, d, 29 * k, 13, 11, 11, JADE)
        w.ring(p(0, 244 * k), UP, 66 * k, 15, 22, 14, GOLD)
        w.part = "air pipe"
        t0 = p(-20 * k, 388 * k); t1 = np.array([c[0] * 0.55, 830.0, 40.0]); w.rod([t0 + (t1 - t0) * t + X * 26 * math.sin(9 * t) * (1 - t) - f * 30 * t * (1 - t) for t in np.linspace(0, 1, 24)], 13, 13, 58, W.BLUE, normal=Z)
        w.part = "bubble"
        for j in range(8):
            q = p(40 * k, 400 * k) + UP * 62 * j + X * 24 * math.sin(2 * j); w.ring(q, Z, 11 + 2.2 * j, 10, 7, 9, JADE)
    w.part = "bottom of a boat"
    for j, (hx, hz, y) in enumerate(((400, 170, 880), (360, 140, 840), (290, 100, 806))):
        n = 40 - 6 * j
        for k in range(n):
            g = math.tau * k / n; p = np.array([hx * math.cos(g), float(y), hz * math.sin(g)]); w.plate(p, W.unit(np.array([math.cos(g) * 0.5, -0.8, math.sin(g)])), W.unit(np.array([-hx * math.sin(g), 0, hz * math.cos(g)])), (46, 18, math.tau * (hx + hz) / 2 / n * 1.1), (RUBY, W.BLUE, JADE)[j])
    w.rod([np.array([-230.0, 792.0, 0.0]), np.array([230.0, 792.0, 0.0])], 60, 40, 80, GOLD, normal=UP)
    w.part = "small fish"
    for k in range(60):
        a = math.pi * 0.5 + 0.9 + 0.075 * k; q = on_(a, 250 + 90 * math.sin(0.5 * k) + 26 * math.sin(3.1 * k), 800 + 60 * math.sin(2.2 * k)); t = on_(a + math.pi / 2, 0.1 * math.cos(k), 1)
        if math.sin(a) < 0.7 and np.linalg.norm(q) < 1080:
            w.plate(q, on_(a, 0, 1), t, (20, 10, 44), JADE if k % 3 else GOLD); w.plate(q - t * 30, on_(a, 0, 1), W.unit(t + UP * 0.6), (18, 7, 14), JADE if k % 3 else GOLD)
    w.part = "net of sponges"
    c = np.array([-190.0, FL + 60, 640.0])
    for k in range(6):
        ball(w, c + on_(2.4 * k, 20 * (k % 2), 40 if k else 0), 34, UP, GOLD if k % 2 else RUBY, 20, 12)


def build(w):
    machine(w)
    divers(w)
    seabed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "green lump", "big wheel with teeth", "marks round the edge", "ring inside", "back of the box", "little wheel", "pointer", "handle", "broken edge", "sand", "rock", "horse", "mane and tail", "saddle", "boxer", "bronze arm", "jar", "octopus who has got the lease", "rib of the ship", "diver", "copper helmet", "air pipe", "bubble", "bottom of a boat", "small fish", "net of sponges")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Reefwall", "cytoplasm": ("Desertisland", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Seahorse", "element": "Mass", "count": 2},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Octopus", "element": "Charge", "count": 4},
    {"species": "Phyllosoma", "element": "Space", "count": 4},
]
HIVES = []
