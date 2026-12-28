"""The back of a very big tapestry, which is the side that nobody sees, and it is quite busy."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "roombehindhere"
SEED = 5031
NAME = "Is There Room for One More Behind Here"
DESCRIPTION = "From the front it is a hunt. There is a lion, and a castle, and a ship, and nine ladies took eleven years over it. This is the back. It is all knots. The lion is the wrong way round and he has got a long green thread coming out of his ear that goes all the way to the ship. Somebody ran out of red. Lord Pettifer came in here at six, because he wished to hear what the King would say about him. There was somebody here already. He was a spy. He moved up. Then there was a boy who had broken a vase, and a man who was not supposed to be in this castle at all, and a cook, who has only come in for a sit down. They are all standing flat against the wall with their feet turned out. You can see the shoes from the front, in a row. The King has been looking at them for some time. He has not said anything about Lord Pettifer. He would like to see how many it holds. The core is Lord Pettifer. He says ssh. He would like you to breathe in."
ORIGIN = {
    "maker": "nine ladies with eleven years and not enough red",
    "today": "if you have to sneeze then it is too late",
    "needs": "a huge hanging of woven squares all the way round with a lion and a castle and a ship and trees in it back to front, hundreds of knots, long loose threads that sag from one patch of a colour to the next one, ends hanging down like hair, a great pole along the top with rings on it, five people flat against the wall with their feet turned out, a cook sitting on a bucket, stone flags, and in the middle a lord with a ruff and a floppy hat and one finger on his lips, looking sideways",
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


PICTURES = {
    "lion": ("...GG.......", "..GRRG.....G", ".GRGGRG...G.", ".GGWGGGGGGG.", ".GRGGRGGGGG.", "..GRRGGGGGG.", "...GGGGGGGG.", "...GG....GG.", "...GG....GG.", "..GGG...GGG."),
    "castle": ("...R........", "...RR....R..", "...G.....RR.", ".G.G.G...G..", ".GGGGG.G.G.G", ".GGWGG.GGGGG", ".GGGGGGGGWGG", ".GWGGGWGGGGG", ".GGGRRGGGGGG", ".GGGRRGGGGGG"),
    "ship": (".....R......", ".....RRR....", ".....G......", "..WWWGWWWW..", "..WWWGWWWWW.", "..WWWGWWWW..", ".....G......", "R.GGGGGGGG.R", "RRRRRRRRRRR.", ".RRRRRRRRR.."),
    "tree": ("....JJJ.....", "..JJJJJJJ...", ".JJRJJJRJJ..", ".JJJJJJJJJ..", ".JRJJRJJRJ..", "..JJJJJJJ...", ".....G......", ".....G......", "....GG......", "...GGGG....."),
}
TEAM = {"G": GOLD, "R": RUBY, "J": JADE, "W": W.BLUE, ".": None}


def door(a):
    return math.sin(a) > 0.80


def lord(w):
    """He would like you to breathe in."""
    w.part = "face"
    def skin_(x, y, d):
        if d[1] > 0.60:
            return None
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.34 * e, y - 0.20) < 0.17:
                    return None
        else:
            return RUBY if d[1] > -0.5 else W.BLUE                   # his hair, at the back
        if y < -0.52 and abs(x) < 0.30:
            return RUBY                                              # and a small beard
        return W.BLUE
    coat(w, skin_, 1250, 490)
    w.part = "hat"
    for q, (R, y) in enumerate(((560, 300), (610, 336), (600, 372), (530, 408), (430, 444), (310, 474), (180, 496))):
        n = int(math.tau * R / 78)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            sag = 40 * math.sin(3 * a + 1) + 44 * math.cos(a)
            w.plate(on_(a, y + sag * (R / 600), R * 0.94), W.unit(on_(a, 0.6 + 0.35 * q, 1)), UP - 0.2 * on_(a, 0, 1), (math.tau * R / n * 0.84, 15, 62), JADE if q else GOLD)
    P = [on_(math.pi / 2 - 0.9 - 1.5 * t, 420 + 250 * math.sin(2.4 * t), 560 + 130 * t) for t in np.linspace(0, 1, 11)]
    w.rod(P, 62, 15, 46, GOLD, normal=UP, taper=lambda t: 0.5 + 1.1 * math.sin(math.pi * min(1, t * 0.9 + 0.1)))
    w.part = "eye"
    for e in (-1, 1):                                                # sideways
        round_eye(w, 0.34 * e, 0.20, [(84, 18, GOLD)], 508)
        p, n = spot(FACE, 0.34 * e + 0.07, 0.19, 512)
        for R, t in ((40, W.BLUE), (20, RUBY)):
            w.ring(p + n * 8, n, R, 20, 18, max(6, int(math.tau * R / 20)), t)
        P = [spot(FACE, (0.16 + 0.38 * t) * e, 0.42 + 0.09 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 28, 24, 36, RUBY, normal=FACE)
    w.part = "nose"
    p, n = spot(FACE, 0, 0.05, 545)
    w.rod([p + UP * 90 - n * 16, p + UP * 20 + n * 10, p - UP * 34 + n * 26], 44, 34, 40, W.BLUE, normal=n, taper=lambda t: 0.7 + 0.5 * t)
    w.part = "moustache"
    for e in (-1, 1):
        P = [spot(FACE, (0.05 + 0.34 * t) * e, -0.18 - 0.05 * math.sin(math.pi * t) + 0.16 * t * t, 524)[0] for t in np.linspace(0, 1, 7)]
        w.rod(P, 26, 22, 34, RUBY, normal=FACE, taper=lambda t: 1.3 - 0.9 * t)
    w.part = "hand"                                                  # ssh
    b, n = spot(FACE, 0.02, -0.34, 600)
    w.rod([b - UP * 210, b - UP * 100, b, b + UP * 74], 46, 40, 50, GOLD, normal=n, taper=lambda t: 1.1 - 0.2 * t)
    for q in range(3):
        c = b - UP * (120 + 6 * q) - X * (52 + 46 * q)
        w.rod([c + n * 26 + UP * 40, c + n * 44, c - UP * 46 + n * 20], 40, 34, 36, GOLD, normal=n)
    w.rod([b - UP * 210 + X * 10, b - UP * 170 + X * 70 + n * 20, b - UP * 100 + X * 60 + n * 40], 40, 34, 40, GOLD, normal=n)
    w.part = "ruff"
    n = 46
    for k in range(n):
        a = math.tau * k / n
        for q in range(2):
            c = on_(a, -416 + (24 if (k + q) % 2 else -24) - 14 * q, 420 + 84 * q)
            w.plate(c, W.unit(UP + on_(a + math.pi / 2, 0, 0.9 if k % 2 else -0.9)), on_(a, 0, 1), (math.tau * 460 / n * 0.92, 14, 76), W.BLUE if q == 0 else JADE)


def tapestry(w):
    """This is the back."""
    w.part = "weave"
    r, n, rows = 1040, 104, 24
    order = {38: "lion", 66: "ship", 94: "castle"}              # each stitch of the drawing is two by two
    place = {}
    for q in range(rows):
        y = -520 + 1120 * (q + 0.5) / rows
        R = min(r, math.sqrt(max(1.0, 1125.0 ** 2 - y * y)))
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if door(a):
                continue
            K = k if k >= 38 else k + n
            k0 = max([g for g in order if g <= K], default=None)
            i, j, t = 99, (21 - q) // 2, None
            if k0 is not None:
                i, b = (K - k0) // 2, PICTURES[order[k0]]
            if 0 <= j < 10 and i < 12 and 2 <= q <= 21:
                t = TEAM[b[j][11 - i]]                               # the wrong way round
                hit = b[j][11 - i] != "."
            else:
                hit = False
            if q in (0, 1, 22, 23) and (k + q) % 2:
                t, hit = (RUBY, JADE)[(k // 2) % 2], True
            if hit and t is not None and t != W.BLUE:
                place.setdefault(t, []).append((k, q))
            fold = 18 * math.sin(a * 13)
            c = on_(a, y, R - fold)
            m = W.unit(-on_(a, 0, 1) + 0.16 * math.sin(7.7 * k + 3 * q) * UP)
            w.plate(c, m, UP + 0.10 * math.sin(3.1 * k + 5 * q) * on_(a + math.pi / 2, 0, 1), (math.tau * R / n * 0.86, 13, 1120 / rows * 0.84), t if hit else W.BLUE)
    F = lambda k, q, g: on_(math.tau * (k + 0.5) / n, -520 + 1120 * (min(max(q, 2.5), 20.5) + 0.5) / rows, r - 66 - g)
    w.part = "thread"                                                # one from his ear to the ship
    i = 0
    for t, L in place.items():
        for j in range(0, len(L) - 1, 17):
            k0, q0 = L[j]
            far = [p for p in L if 5 <= p[0] - k0 <= 11]
            if not far:
                continue
            k1, q1 = far[(j * 7) % len(far)]
            if door(math.tau * (k1 + 0.5) / n):
                continue
            i += 1
            P = [F(k0 + (k1 - k0) * u, q0 + (q1 - q0) * u - (2.0 + 1.8 * (i % 3)) * math.sin(math.pi * u), 70 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 9)]
            w.rod(P, 15, 13, 54, t, normal=UP)
    w.part = "knot"
    for t, L in place.items():
        for j in range(4, len(L), 14):
            k, q = L[j]
            c = F(k, q, 4)
            u = W.unit(-c)
            w.ring(c, W.unit(u + 0.6 * UP), 19, 21, 13, 6, t)
            w.ring(c + u * 14, W.unit(u - 0.7 * UP), 13, 17, 12, 5, t)
            w.rod([c + u * 16, c + u * 34 - UP * 34, c + u * 28 - UP * (84 + 30 * (j % 3))], 13, 11, 36, t, normal=u)
    w.part = "pole"
    P = [on_(a, 640, 900) for a in np.linspace(math.pi - 0.62, math.tau + 0.62, 46)]
    w.rod(P, 34, 34, 74, GOLD, normal=UP)
    for i in range(21):
        a = math.pi - 0.55 + (math.pi + 1.10) * i / 20
        w.ring(on_(a, 628, 900), on_(a + math.pi / 2, 0, 1), 52, 30, 12, 10, RUBY if i % 2 else JADE)


def guests(w):
    w.part = "spy"
    for i, (a, t, l, k) in enumerate(((0.42, RUBY, JADE, 2.3), (0.02, JADE, RUBY, 1.5), (-0.42, GOLD, W.BLUE, 2.4), (2.72, RUBY, GOLD, 2.3), (-2.72, JADE, GOLD, 2.2))):
        c = on_(a, -600, 850)
        g = -on_(a, 0, 1)
        person(w, c, UP, g, t, legs=l, k=k, arms=((0.1, -0.9), (0.1, -0.9)))
        s = np.cross(UP, g)
        for e in (-1, 1):                                            # you can see the shoes
            f = W.unit(g + s * 0.8 * e)
            w.plate(c + s * 26 * e + f * 34 - UP * 12, UP, f, (34, 20, 74), GOLD if t != GOLD else RUBY)
        if i in (0, 3):
            for q, R in enumerate((62, 30, 24)):
                w.ring(c + UP * (88 * k + 16 * q), UP, R, 26, 15, max(7, int(math.tau * R / 28)), l)
    w.part = "bucket"
    c = on_(-1.35, -600, 850)
    for q in range(3):
        w.ring(c + UP * (20 + 34 * q), UP, 50 + 7 * q, 27, 14, 13, JADE if q % 2 else GOLD)
    person(w, c + UP * 96, UP, on_(-1.35, 0, -1), W.BLUE, legs=RUBY, k=1.9, arms=((0.8, -0.2), (0.8, -0.2)))
    w.part = "flag"
    for q in range(5):
        r = 470 + 104 * q
        m = int(math.tau * r / 118)
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            w.plate(on_(a, -632 - 3 * q, r), UP, on_(a, 0, 1), (104, 18, 92), JADE if (3 * k + 5 * q) % 13 == 0 else W.BLUE)


def build(w):
    lord(w)
    tapestry(w)
    guests(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hat", "eye", "nose", "moustache", "hand", "ruff", "weave", "thread", "knot", "pole", "spy", "bucket", "flag")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Tapestry", "cytoplasm": ("Feather", "layers"), "sky": "Listening"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
