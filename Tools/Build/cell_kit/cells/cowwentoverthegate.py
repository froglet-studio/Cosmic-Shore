"""The pine woods outside a town in Florida, on a night in 1922, a long way from the road."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "cowwentoverthegate"
SEED = 5321
NAME = "The Cow Had Been Up a Ladder"
DESCRIPTION = "It was against the law to make whisky, or to sell it, or to carry it about, and so a good many people had taken up walking in the woods at night. They were not hard to follow. They went the same way each time and the grass was flat. Then for a while the officers could not find any footprints at all. There were only cows. There was one cow in particular, who went out at about eleven every evening, on her own, in a hurry, straight into the thickest part of the wood, and came back at four walking much more slowly. One of the officers got down and looked at it with a lantern. She had only got two feet. After a bit she had gone over a gate, and then she had stopped and struck a match. What they found was a shoe. It had a strip of metal on the bottom, and on that there were two blocks of wood, cut to look like a cow. It had come out of a detective story, where the man does it with a horse. The core is the still, and it is copper, and there is somebody\'s supper keeping warm on the top of it. The real cow is over by the tree. They have asked her, and she did not see anything."
ORIGIN = {
    "maker": "somebody who was thirsty",
    "today": "if it is a cow then count the feet",
    "needs": "a great round copper still with bands of rivets and a pointed cap and a long pipe bending over from it into a barrel, a coil of pipe with drops coming out of the end, a fire, two people working in shoes with cow\'s hooves on the soles, a line of cow prints going through the wood two at a time and up to a gate and over it and up a ladder, a pair of the shoes hung up by the laces, three officers with lanterns bent down looking, a hound who has sat down, a real cow with a bell, glass jars in rows, sacks, tall pines, a moon with a cloud, an owl, an old car with its back very low, a raccoon with a jar, a possum hanging by his tail, and a signpost that has been turned round",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)


def still(w):
    w.part = "copper still"
    for j in range(17):
        t = -1.30 + 2.35 * (j + 0.5) / 17; R = 480 * math.cos(t); n = max(5, int(math.tau * R / 72))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (62, 12, 66), GOLD if (2 * i + 5 * j) % 17 else W.BLUE)
    w.part = "band of the still"
    for y in (-190, 60, 290):
        R = math.sqrt(505 ** 2 - y * y); w.ring(UP * y, UP, R, 34, 13, 58, RUBY); w.part = "rivet of the still"
        for i in range(32):
            a = math.tau * (i + 0.5) / 32; w.plate(on_(a, y, R + 13), on_(a, 0, 1), UP, (12, 12, 12), GOLD)
        w.part = "band of the still"
    w.part = "pointed cap of the still"
    for q in range(6):
        w.ring(UP * (452 + 40 * q), UP, 210 - 30 * q + (24 if q == 0 else 0), 37, 18, 24 - 3 * q, GOLD if q % 2 else RUBY)
    w.part = "long pipe bending over"; P = [np.array(v, float) for v in ((0, 690, 0), (-60, 770, 20), (-200, 800, 60), (-360, 730, 120), (-490, 560, 190), (-560, 330, 250), (-590, 80, 290), (-600, -170, 310), (-600, -300, 320))]; w.rod(P, 46, 46, 58, GOLD, normal=Z)
    w.part = "barrel for the pipe"; c = np.array([-600.0, FL, 330.0])
    for q in range(5):
        w.ring(c + UP * (26 + 50 * q), UP, 92 + 14 * math.sin(math.pi * (q + 0.5) / 5), 47, 15, 17, RUBY if q % 2 == 0 else W.BLUE)
    w.part = "coil of pipe"
    for q in range(4):
        w.ring(c + UP * (268 + 22 * q), UP, 62, 12, 12, 16, GOLD)
    w.part = "drop from the end"; w.rod([c + np.array([80.0, 60, 70]), c + np.array([116.0, 58, 104]), c + np.array([124.0, 44, 112])], 14, 14, 26, GOLD, normal=UP)
    for q in range(3):
        w.plate(c + np.array([126.0, 30 - 15 * q, 114]), Z, UP, (7, 7, 10), JADE)
    w.part = "fire under the still"
    for i in range(34):
        a = 2.399963 * i; R = 70 + 9.5 * i; h = 54 + 34 * abs(math.sin(1.9 * i)); p = on_(a, FL + 8 + h / 2, R)
        if np.linalg.norm(p + UP * h / 2) > 494:
            w.plate(p, W.unit(on_(a, 0.2, 1)), W.unit(UP + 0.25 * on_(a + 1.57, 0, 1) * math.sin(3 * i)), (26, 11, h), GOLD)
    w.part = "stone under the still"
    for i in range(18):
        a = math.tau * i / 18; w.plate(on_(a, FL + 24, 440), on_(a, 0.2, 1), on_(a + 1.57, 0, 1), (62, 60, 128), W.BLUE if i % 3 else JADE)
    w.part = "supper keeping warm"; w.plate(np.array([64.0, 668.0, 40.0]), UP, X, (66, 8, 66), W.BLUE); w.plate(np.array([64.0, 684.0, 40.0]), UP, X, (34, 20, 42), RUBY)


def hoof(w, p, g, k=1.0):
    s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(p + s * 9.5 * k * e + g * 3 * k, UP, W.unit(g - s * 0.16 * e), (14 * k, 6, 34 * k), GOLD)


def tracks(w):
    w.part = "cow print"; P = [np.array(v, float) for v in ((560, FL, 420), (470, FL, 560), (330, FL, 640), (170, FL, 660), (20, FL, 620), (-110, FL, 640), (-210, FL, 730), (-300, FL, 760))]
    k = 0
    for u, v in zip(P[:-1], P[1:]):
        L = np.linalg.norm(v - u); g = (v - u) / L; s = np.cross(UP, g)
        for q in range(int(L / 42)):
            c0 = u + g * (21 + 42 * q) + s * 13 * (-1) ** k; k += 1
            if abs(c0[0] - 250) > 26:
                hoof(w, c0 + UP * 1, g)
    w.part = "gate"; c = np.array([250.0, FL, 650.0]); g = W.unit(np.array([-0.08, 0, 1.0]))
    for y in (22, 50, 78, 106):
        w.plate(c + UP * y, X, g, (9, 13, 150), W.BLUE)
    for e in (-1, 1):
        w.plate(c + g * 84 * e + UP * 62, X, UP, (18, 18, 124), RUBY)
    w.part = "cow print on the gate"
    for q in range(2):
        w.plate(c + UP * 118 + g * (-12 + 26 * q), UP, -X, (11, 6, 24), GOLD)
    w.part = "ladder"; b = np.array([-330.0, FL, 770.0]); t = np.array([-440.0, FL + 330, 690.0]); d = t - b; s = W.unit(np.cross(d, X))
    for e in (-1, 1):
        w.rod([b + s * 25 * e, t + s * 25 * e], 9, 9, 56, W.BLUE, normal=np.cross(d, s))
    for q in range(9):
        w.plate(b + d * (q + 0.5) / 9, W.unit(d), s, (9, 10, 46), W.BLUE); w.part = "cow print on the ladder"
        if q % 2:
            w.plate(b + d * (q + 0.5) / 9 + UP * 9 + s * 11 * (-1) ** (q // 2), UP, X, (17, 6, 22), GOLD)
        w.part = "ladder"


def shoe(w, p, g, u):
    s = np.cross(u, g); w.plate(p, u, g, (24, 13, 62), JADE); w.plate(p + u * 17 - g * 14, u, g, (24, 22, 30), JADE)
    for q in (-1, 1):
        w.plate(p - u * 14 + g * 17 * q, u, g, (22, 14, 24), GOLD)


def people(w):
    for x, z, f, T in ((-440.0, 520.0, (0.3, 0, 0.9), JADE), (420.0, 440.0, (-0.8, 0, 0.5), RUBY)):
        c = np.array([x, FL + 24, z]); f = W.unit(np.array(f)); w.part = "somebody working at night"; folk(w, c, f, T, 1.05, W.BLUE, ((0.8, 0.2), (0.8, 0.3)), W.BLUE); w.plate(c + UP * 148, UP, f, (54, 9, 54), GOLD); w.part = "hoof on a shoe"; s = np.cross(UP, f)
        for e in (-1, 1):
            for q in (-1, 1):
                w.plate(c + s * 15 * e + f * (6 + 14 * q) - UP * 10, UP, f, (17, 14, 20), GOLD)
    w.part = "pair of the shoes hung up"; b = np.array([80.0, FL, 760.0]); w.plate(b + UP * 82, Z, UP, (13, 13, 164), RUBY); w.plate(b + UP * 158 + X * 34, UP, X, (11, 11, 82), RUBY); w.rod([b + UP * 150 + X * 40, b + UP * 116 + X * 28], 4, 4, 20, W.BLUE, normal=Z); w.rod([b + UP * 150 + X * 62, b + UP * 106 + X * 68], 4, 4, 22, W.BLUE, normal=Z); shoe(w, b + UP * 88 + X * 26, W.unit(Z - UP * 0.5), W.unit(UP + Z * 0.5)); shoe(w, b + UP * 78 + X * 70, W.unit(Z - UP * 0.4), W.unit(UP + Z * 0.4))
    for i, (x, z, d) in enumerate(((560.0, 540.0, -1), (400.0, 720.0, -1), (-60.0, 790.0, 1))):
        c = np.array([x, FL + 2, z]); g = W.unit(np.array([d * 0.9, 0, -0.3])); s = np.cross(UP, g); w.part = "officer bent down"
        for e in (-1, 1):
            w.rod([c + s * 13 * e, c + s * 13 * e + UP * 62 - g * 10], 18, 18, 32, JADE, normal=g)
        w.plate(c + UP * 80 + g * 22, W.unit(UP - g * 0.35), W.unit(g + UP * 0.35), (48, 34, 74), JADE); w.plate(c + UP * 92 + g * 74, g, UP, (28, 28, 30), GOLD); w.plate(c + UP * 112 + g * 74, UP, g, (46, 9, 46), RUBY); w.rod([c + UP * 78 + g * 48 + s * 20, c + UP * 46 + g * 70 + s * 24], 12, 12, 28, JADE, normal=s); w.part = "lantern"; p = c + UP * 26 + g * 74 + s * 26; w.plate(p, Z, UP, (20, 20, 26), GOLD); w.plate(p + UP * 18, UP, X, (26, 7, 26), RUBY); w.plate(p - UP * 17, UP, X, (26, 7, 26), RUBY)
        for q in range(6):
            a = math.tau * q / 6; w.plate(p + on_(a, 0, 30), UP, on_(a, 0, 1), (5, 5, 18), GOLD)
    w.part = "hound who has sat down"; c = np.array([300.0, FL + 2, 800.0]); w.plate(c + UP * 30, W.unit(Z + UP * 0.5), W.unit(UP - Z * 0.5), (34, 34, 56), W.BLUE); w.plate(c + UP * 66 + Z * 12, Z, UP, (28, 36, 28), W.BLUE); w.plate(c + UP * 58 + Z * 36, Z, X, (15, 18, 18), GOLD); w.plate(c + UP * 62 + Z * 48, Z, X, (8, 7, 11), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 58 + Z * 10 + X * 20 * e, X, UP, (18, 7, 38), RUBY); w.plate(c + UP * 14 + Z * 32 + X * 11 * e, Z, UP, (10, 10, 28), W.BLUE)
    w.part = "real cow"; c = np.array([-560.0, FL + 2, 540.0]); g = W.unit(np.array([0.8, 0, 0.6])); s = np.cross(UP, g); w.plate(c + UP * 92, UP, g, (62, 66, 136), W.BLUE); w.plate(c + UP * 126 + g * 92, UP, g, (38, 40, 60), W.BLUE); w.plate(c + UP * 114 + g * 128, g, s, (24, 13, 34), RUBY); w.plate(c + UP * 78 + g * 80, g, UP, (22, 18, 24), GOLD); w.plate(c + UP * 96 + s * 35 + g * 14, s, g, (38, 7, 52), RUBY); w.plate(c + UP * 100 + s * 35 - g * 44, s, g, (30, 7, 34), RUBY)
    for x in (-50, 50):
        for e in (-1, 1):
            w.plate(c + g * x + s * 20 * e + UP * 32, s, UP, (16, 16, 54), W.BLUE); w.plate(c + g * x + s * 20 * e + UP * 3, s, UP, (18, 18, 5), GOLD)
    for e in (-1, 1):
        w.rod([c + UP * 146 + g * 84 + s * 14 * e, c + UP * 164 + g * 88 + s * 34 * e], 8, 8, 24, GOLD, normal=g); w.plate(c + UP * 130 + g * 84 + s * 34 * e, UP, s, (17, 7, 28), RUBY)


def about(w):
    w.part = "glass jar"
    for i in range(12):
        c = np.array([-170.0 + 36 * (i % 6) - 12 * (i // 6), FL + 3, 845.0 - 40 * (i // 6)]); w.ring(c + UP * 16, UP, 12, 28, 5, 7, W.BLUE); w.plate(c + UP * 14, UP, X, (14, 18, 14), JADE); w.plate(c + UP * 35, UP, X, (22, 8, 22), RUBY)
    w.part = "sack"
    for x, z, y in ((-330.0, 640.0, 0), (-390.0, 650.0, 0), (-358.0, 645.0, 46)):
        w.plate(np.array([x, FL + 24 + y, z]), UP, X, (46, 42, 56), GOLD if y else W.BLUE)
    w.part = "raccoon with a jar"; c = np.array([110.0, FL + 2, 860.0]); w.plate(c + UP * 26, Z, UP, (36, 30, 44), W.BLUE); w.plate(c + UP * 62, Z, UP, (26, 26, 34), W.BLUE); w.plate(c + UP * 65 + Z * 15, Z, X, (12, 6, 34), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 80 + X * 12 * e, Z, UP, (10, 8, 13), W.BLUE); w.plate(c + UP * 65 + Z * 20 + X * 9 * e, Z, UP, (6, 5, 6), GOLD); w.plate(c + UP * 34 + Z * 24 + X * 15 * e, Z, W.unit(UP - X * 0.6 * e), (9, 9, 24), W.BLUE)
    w.plate(c + UP * 34 + Z * 34, Z, UP, (18, 16, 24), JADE); w.rod([c + X * 22 + UP * 14 - Z * 8, c + X * 48 + UP * 20 - Z * 8, c + X * 66 + UP * 40 - Z * 8], 16, 15, 14, RUBY, normal=Z)
    w.part = "old car with its back low"; c = np.array([640.0, FL + 22, 250.0]); g = W.unit(np.array([-0.35, 0.16, 0.9])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.plate(c + u * 26, u, g, (80, 40, 190), JADE); w.plate(c + u * 70 - g * 26, u, g, (76, 46, 96), JADE); w.plate(c + u * 98 - g * 26, u, g, (86, 9, 112), RUBY); w.plate(c + u * 34 + g * 98, g, s, (36, 8, 62), GOLD)
    for x in (-66, 66):
        for e in (-1, 1):
            w.ring(c + g * x + s * 46 * e + u * 2, s, 22, 11, 12, 11, W.BLUE)
    w.part = "signpost turned round"; c = np.array([-500.0, FL, 700.0]); w.plate(c + UP * 84, Z, UP, (13, 13, 168), RUBY)
    for y, t in ((148, 0.5), (118, -0.7)):
        g = np.array([math.cos(t), 0, math.sin(t)]); w.plate(c + UP * y + g * 34 + Z * 9, W.unit(np.cross(g, UP)), g, (24, 7, 84), GOLD)
    w.part = "moon"; a = 0.52; c = on_(a, 560, 780); o = W.unit(-c)
    for i in range(46):
        t = math.sqrt((i + 0.5) / 46); b = 2.399963 * i; s = W.unit(np.cross(UP, o)); u = np.cross(o, s); w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 92 * t, o, u, (25, 10, 25), GOLD)
    w.part = "cloud by the moon"
    for q in range(5):
        w.ring(c + o * 40 + np.cross(UP, o) * (-60 + 50 * q) - UP * (74 - 14 * (q % 2)), UP, 34 + 7 * (2 - abs(q - 2)), 22, 24, 10, W.BLUE)


def woods(w):
    r = np.random.default_rng(1922); w.part = "floor of the wood"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (85, 16, 85), W.BLUE if (i + 3 * j) % 7 else JADE)
    for i in range(38):
        a = math.tau * (i + 0.35 * r.random()) / 38
        if math.sin(a) > 0.80:
            continue
        R = 900 + 60 * (i % 2); b = on_(a, FL, R); h = 560 + 130 * r.random(); w.part = "trunk of a pine"; w.rod([b, b + UP * h * 0.5, b + UP * h], 34, 30, 74, RUBY, normal=on_(a, 0, 1)); w.part = "branch of a pine"; s = on_(a + 1.57, 0, 1)
        for q in range(8):
            e = (-1) ** q; m = b + UP * h * (0.50 + 0.062 * q); L = 128 - 11 * q; w.plate(m + s * e * (22 + L / 2) - UP * 0.18 * L, W.unit(UP * 0.9 + s * 0.35 * e - on_(a, 0, 1) * 0.5), W.unit(s * e - UP * 0.35), (52 - 4 * q, 9, L), JADE)
    w.part = "owl"; a = 2.86; c = on_(a, 40, 810); f = -on_(a, 0, 1); s = np.cross(UP, f); w.plate(c, f, UP, (48, 36, 72), GOLD); w.plate(c - UP * 46, UP, s, (17, 17, 120), RUBY)
    for e in (-1, 1):
        w.ring(c + f * 24 + UP * 18 + s * 13 * e, f, 9, 9, 7, 8, W.BLUE); w.plate(c + UP * 42 + s * 17 * e, f, W.unit(UP + s * 0.4 * e), (9, 8, 17), GOLD)
    w.plate(c + f * 26 + UP * 5, f, UP, (8, 9, 13), RUBY); w.part = "possum hanging by his tail"; a = 0.16; c = on_(a, -120, 790); f = -on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 118, UP, s, (17, 17, 170), RUBY); w.rod([c + UP * 104, c + UP * 72 + s * 5, c + UP * 38], 7, 7, 24, W.BLUE, normal=f); w.plate(c + UP * 6, f, UP, (34, 32, 62), W.BLUE); w.plate(c - UP * 42 + f * 5, f, UP, (24, 24, 30), W.BLUE); w.plate(c - UP * 62 + f * 12, f, UP, (9, 9, 11), RUBY)


def build(w):
    still(w)
    people(w)
    tracks(w)
    about(w)
    woods(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "copper still", "band of the still", "rivet of the still", "pointed cap of the still", "long pipe bending over", "barrel for the pipe", "coil of pipe", "drop from the end", "fire under the still", "stone under the still", "supper keeping warm", "cow print", "gate", "cow print on the gate", "ladder", "cow print on the ladder", "somebody working at night", "hoof on a shoe", "pair of the shoes hung up", "officer bent down", "lantern", "hound who has sat down", "real cow", "glass jar", "sack", "raccoon with a jar", "old car with its back low", "signpost turned round", "moon", "cloud by the moon", "floor of the wood", "trunk of a pine", "branch of a pine", "owl", "possum hanging by his tail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Wildwest", "cytoplasm": ("Whelk", "clumps"), "sky": "Sheissittingstill"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DollsEyes", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Watusi", "element": "Mass", "count": 3},
    {"species": "Greyhound", "element": "Time", "count": 2},
    {"species": "Ceratogaulus", "element": "Charge", "count": 3},
    {"species": "Bison", "element": "Space", "count": 4},
]
HIVES = []
