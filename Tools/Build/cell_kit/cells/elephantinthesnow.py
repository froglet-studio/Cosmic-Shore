"""The top of the Alps, in October, in 218 BC, going to Italy the long way round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "elephantinthesnow"
SEED = 5199
NAME = "Nobody Had Told Him about Snow"
DESCRIPTION = "There were thirty-seven of them. They had come from Africa, and they had walked across Spain, and that was all right, and they went over a very wide river on rafts with earth on, so that they would think it was the ground, and they did not think that for long. Then it went up. It went up for nine days. People up above rolled rocks at them. It got cold, and then something started coming down out of the sky, and it was white, and there was no smell to it at all, and he put up his trunk and got some, and it was gone. He did that quite a lot of times. At the top the general stood on a rock and said, look, there is Italy. The elephants looked. On the way down the path had fallen off. There was a rock in the way as big as a house. So they lit a fire all round it, till it was hot, and then they poured the sour wine on it, all of it, that was the soldiers' wine, and it went bang, and split, and they dug through. It took four days. The elephants had nothing to eat. All thirty-seven of them got down. The soldiers had said that they would not. The core is the last one. Somebody has put a blanket on him. He is having one more go at the snow."
ORIGIN = {
    "maker": "a general who was not going by sea",
    "today": "if there is a rock in the road then heat it up and pour the wine on it",
    "needs": "the top of a mountain pass in the snow with sharp white peaks standing all round it, a narrow path cut round and round the side with elephants going down it holding on to each other's tails, soldiers with round shields and their cloaks pulled up, a huge rock in the road with a fire under it and a crack down it, men with jars, a general on a stone pointing at nothing, tents, a broken cart, footprints as big as tables, big slow flakes of snow, each one different, a mountain goat that is not impressed, and in the middle the face of one big elephant with his ears out, in a striped blanket with tassels, holding up his trunk to a snowflake",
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



FL = -700.0
FACE = Z


def flake(w, c, n, R, team, kind=0):
    s = W.unit(np.cross(n, UP + X * 0.01)); u = np.cross(n, s)
    for i in range(6):
        g = math.pi * i / 3; v = s * math.cos(g) + u * math.sin(g); w.rod([c + v * R * 0.10, c + v * R], R * 0.10, R * 0.10, R * 0.32, team, normal=n)
        for q, t in enumerate((0.45, 0.72)):
            for e in (-1, 1):
                h = g + e * (1.05 if kind % 2 else 0.8); v2 = s * math.cos(h) + u * math.sin(h); L = R * (0.32 - 0.10 * q if kind % 3 else 0.18 + 0.10 * q); w.plate(c + v * R * t + v2 * (L * 0.5 + R * 0.05), n, v2, (R * 0.075, R * 0.09, L * 0.92), team)


def elephant(w):
    """He is having one more go at the snow."""
    def skin_(x, y, d):
        if d @ FACE < -0.05 or y > 0.72:
            return None
        return RUBY
    w.part = "face"
    coat(w, skin_, 2350, 490)
    w.part = "forehead"
    for e in (-1, 1):
        for o in W.fibonacci(150):
            c = np.array([165.0 * e, 330.0, 270.0]) + o * np.array([215, 190, 200]); d = float(np.linalg.norm(c))
            if o @ W.unit(np.array([0.2 * e, 0.6, 0.8])) > 0.05 and d > 505 and c[0] * e > 4:
                w.plate(c, W.unit(o / np.array([215, 190, 200])), UP - o * o[1], (50, 13, 50), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        for j in range(11):
            t = j / 10; y = 400 - 78 * j; x1 = 500 + 420 * math.sin(math.pi * min(1, 0.22 + 0.86 * t)) ** 0.8 * (1 - 0.35 * t); m = max(1, int((x1 - 470) / 78))
            for i in range(m):
                x = 505 + 78 * (i + 0.5); z = 60 - 0.32 * (x - 500) + 26 * math.sin(0.02 * x + 0.02 * y)
                if x * x + y * y + z * z < 1060 ** 2:
                    w.plate(np.array([e * x, y, z]), W.unit(np.array([e * 0.30, 0.05 * math.sin(0.03 * y), 1])), UP, (75, 18, 75), RUBY if i >= m - 1 or j in (0, 1, 10) or i == 0 else JADE)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.52 * e, 0.16, ((62, 24, W.BLUE), (38, 20, GOLD), (20, 18, RUBY)), 512)
        for g in np.linspace(0.4, 2.7, 7):
            p, n = spot(FACE, 0.52 * e + 0.155 * math.cos(g), 0.16 + 0.155 * math.sin(g), 530); w.plate(p, n, X * -math.sin(g) + UP * math.cos(g), (24, 30, 40), RUBY)
    w.part = "tusk"
    for e in (-1, 1):
        w.rod([np.array([e * x, y, z]) for x, y, z in ((225, -250, 430), (262, -330, 520), (290, -372, 620), (296, -366, 720), (280, -320, 800))], 56, 56, 62, GOLD, normal=X, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "trunk"
    path = [(0, 40, 560), (0, -90, 590), (0, -215, 610), (0, -330, 640), (22, -425, 690), (74, -470, 745), (146, -462, 780), (206, -410, 790), (238, -330, 785), (240, -246, 775), (216, -176, 765)]
    pts = [np.array(p, float) for p in path]
    for i in range(len(pts) - 1):
        for h in (0.0, 0.5):
            t = (i + h) / (len(pts) - 1); c = pts[i] * (1 - h) + pts[i + 1] * h; ax = W.unit(pts[i + 1] - pts[i]); r_ = 118 - 74 * t; w.ring(c, ax, r_, 56, 22, max(8, int(math.tau * r_ / 46)), RUBY if (2 * i + int(2 * h)) % 4 else W.BLUE)
    w.part = "snowflake he has got"
    flake(w, np.array([200.0, -76.0, 772.0]), Z, 92, JADE, 1)
    w.part = "blanket"
    for q, d in enumerate(W.fibonacci(900)):
        if d[1] > 0.70 or (d @ FACE < -0.10):
            k = int(math.floor((d[0] + 1) * 7)); R = 520 if d @ FACE < 0.2 else 560
            if d[1] > 0.70 and d @ FACE > 0.42:
                continue
            w.plate(d * 512, d, Z - d * d[2], (62, 14, 62), (JADE, GOLD, JADE, W.BLUE)[k % 4])
    w.part = "tassel"
    for k in range(13):
        x = -0.60 + 0.10 * k; zf = 0.40; y = math.sqrt(max(0.02, 1 - zf * zf - x * x)); d = W.unit(np.array([x, y, zf])); p = d * 640 if abs(x) < 0.55 else d * 545; w.rod([p, p + d * 6 - UP * 26, p + d * 10 - UP * 70 + Z * 16], 17, 17, 34, GOLD, normal=Z)


def small(w, c, f, k, t):
    """an elephant from the side, going along f"""
    s = np.cross(UP, f)
    for o in W.fibonacci(40):
        w.plate(c + UP * 150 * k + (f * o[0] * 1.35 + UP * o[1] + s * o[2] * 0.85) * 72 * k, f * o[0] / 1.35 + UP * o[1] + s * o[2] / 0.85, UP + f * 0.01 - 0 * s, (29 * k, 11 * k, 29 * k), t if o[1] < 0.45 else JADE)
    for a_ in (-1, 1):
        for b in (-1, 1):
            w.rod([c + f * 58 * a_ * k + s * 34 * b * k + UP * 100 * k, c + f * (58 * a_ + 10 * b) * k + s * 34 * b * k + UP * 6 * k], 34 * k, 34 * k, 48 * k, t, normal=f)
    h = c + f * 118 * k + UP * 190 * k; ball(w, h, 44 * k, UP, t, 27 * k, 11 * k)
    for e in (-1, 1):
        w.plate(h + s * 48 * e * k - f * 14 * k, W.unit(s * e + f * 0.3), UP, (62 * k, 9 * k, 76 * k), W.BLUE); w.plate(h + f * 40 * k + s * 22 * e * k, s, f - UP * 0.4, (11 * k, 11 * k, 54 * k), GOLD)
    w.rod([h + f * 40 * k, h + f * 72 * k - UP * 44 * k, h + f * 82 * k - UP * 96 * k, h + f * 104 * k - UP * 116 * k], 25 * k, 25 * k, 32 * k, t, normal=s, taper=lambda q: 1.2 - 0.7 * q)
    w.rod([c - f * 92 * k + UP * 168 * k, c - f * 128 * k + UP * 176 * k], 9 * k, 9 * k, 32 * k, t, normal=UP)


def alps(w):
    r = np.random.default_rng(3)
    w.part = "snowy peak"
    for q in range(15):
        a = 0.74 - q * (math.pi + 1.48) / 14; H = (9, 6, 10, 7, 9)[q % 5] - (2 if 2 < q < 12 else 0)
        for j in range(H):
            y = -560 + 112 * j; R = min(1030, math.sqrt(1125 ** 2 - (abs(y) + 62) ** 2) - 22); wd = 470 * (1 - j / (H + 0.2)); m = max(1, int(round(wd / 104)))
            for i in range(m):
                x = (i - (m - 1) / 2) * wd / m; jag = 22 * math.sin(3.1 * i + 2.3 * j + q); w.plate(on_(a + x / R, y + jag * 0.5, R + jag * 0.4 - 12), W.unit(-on_(a + x / R, 0, 1) + UP * 0.25 + np.cross(UP, on_(a, 0, 1)) * 0.25 * (1 if x > 0 else -1)), UP, (wd / m * 0.96, 16, 108), W.BLUE)
    w.part = "path"
    for q in range(60):
        a = 0.78 - q * (math.pi + 1.56) / 59; y = -250 - 5.6 * q; w.plate(on_(a, y, 800), W.unit(UP - on_(a, 0, 1) * 0.05), on_(a, 0, 1), (68, 17, 150), W.BLUE); w.plate(on_(a, y - 44, 728), on_(a, 0, 1), UP, (62, 13, 66), W.BLUE)
    w.part = "elephant holding on to a tail"
    for k in range(9):
        q = 6 + 5.9 * k; a = 0.78 - q * (math.pi + 1.56) / 59; y = -250 - 5.6 * q + 10; f = np.cross(on_(a, 0, 1), UP) ; f = f if f @ (on_(a - 0.1, 0, 1) - on_(a, 0, 1)) > 0 else -f; small(w, on_(a, y, 806), W.unit(f), 0.78, RUBY)
    w.part = "snow on the ground"
    for R in range(80, 700, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 14 + 8 * math.sin(3 * a + 0.02 * R), R), W.unit(UP + r.normal(size=3) * 0.05), on_(a, 0, 1), (93, 13, 79), W.BLUE)
    w.part = "rock with a fire round it"
    c = np.array([-530.0, FL, 520.0])
    for i, o in enumerate(W.fibonacci(46)):
        if o[1] > -0.35 and not abs(o[0] * 0.8 + o[1] * 0.35 - 0.05) < 0.10:
            w.plate(c + UP * 60 + o * np.array([120, 130, 105]) * (1 + 0.08 * math.sin(5 * i)), o, UP - o * o[1] + X * 0.01, (56, 20, 56), W.BLUE)
    for k in range(12):
        g = math.tau * k / 12; b = c + on_(g, 6, 168)
        for j in range(3):
            w.plate(b + UP * (24 + 34 * j) + X * 8 * math.sin(k + 2 * j), on_(g, 0, 1), W.unit(UP + X * 0.3 * math.sin(k * 2 + j)), ((36, 26, 13)[j], 15, 36), GOLD)
    w.part = "soldier with a jar of sour wine"
    for x, z, t in ((-400, 400, RUBY), (-790, 330, RUBY)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(c - np.array([float(x), FL, float(z)]) + Z * 60), t, 0.85, GOLD, ((0.5, 1.2), (0.5, 1.2)), W.BLUE); b = p(0, 262, 116); w.ring(b, u, 34, 34, 13, 9, JADE); w.ring(b + u * 32, u, 20, 26, 11, 7, JADE)
    w.part = "general"
    c = np.array([690.0, FL, 430.0])
    for i, o in enumerate(W.fibonacci(30)):
        if o[1] > -0.2:
            w.plate(c + o * np.array([100, 74, 90]), o, UP - o * o[1] + X * 0.01, (54, 18, 54), W.BLUE)
    p, f, u, s = man(w, c + UP * 84, W.unit(Z + X * 0.5), GOLD, 0.95, RUBY, ((1.0, 1.4), (0.3, 0.3)), W.BLUE); w.ring(p(0, 374, 0), u, 46, 26, 14, 10, JADE)
    for j in range(5):
        w.plate(p(0, 412 + 8 * math.sin(j), -40 + 22 * j), s, u, (20, 12, 44), RUBY)
    w.part = "big slow snowflake"
    for q in range(26):
        g = 2.39996 * q; y = -380 + 40 * q; R = 690 + 70 * ((q * 0.618) % 1); p = on_(g, y, math.sqrt(max(100, R * R - min(y * y, R * R * 0.7))))
        if p[2] > 560 and abs(p[0]) < 420 and abs(p[1]) < 420:
            continue
        flake(w, p, W.unit(p + Z * 500 + r.normal(size=3) * 160), 46 + 16 * (q % 3), W.BLUE if q % 2 else JADE, q)


def build(w):
    elephant(w)
    alps(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "forehead", "ear", "eye", "tusk", "trunk", "snowflake he has got", "blanket", "tassel", "snowy peak", "path", "elephant holding on to a tail", "snow on the ground", "rock with a fire round it", "soldier with a jar of sour wine", "general", "big slow snowflake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Skiers", "cytoplasm": ("Snowflake", "even"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
]
HIVES = []
