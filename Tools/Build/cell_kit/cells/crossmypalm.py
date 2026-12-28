"""The inside of a crystal ball, on a slow Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "crossmypalm"
SEED = 641
NAME = "Cross My Palm"
DESCRIPTION = "The inside of a crystal ball, in a tent at the end of the pier, on a slow Tuesday. She can see a tall stranger, and a journey over water, and a letter with good news in it. She can always see those. What she has not mentioned is that the stranger is looking straight back at her, and is pointing at the sofa, because that is where your keys are."
ORIGIN = {
    "maker": "polished by a grandmother out of something that was not quite glass",
    "today": "a cell is a place that is there; everything in here is going to be, or says it is",
    "needs": "things that stand in a cell before they have happened, and fade when they turn out not to",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


HER = 1.57                                                      # she sits on this side


def stand(d, toward):
    """Somewhere to stand on the core: along, up and across."""
    f = W.unit(toward - d * float(toward @ d))
    s = np.cross(d, f)
    return (lambda x, y, z=0.0: d * (FLOOR + 6 + y) + f * x + s * z), f, s


def stranger(w):
    d = SEEN[0]
    p, f, s = stand(d, at(0.2, HER))
    w.part = "stranger"
    turned(w, p(0, 0), d, [(0, 122), (190, 66), (330, 88), (352, 40)], lambda t, g: RUBY, course=32, pane=34, thick=13)
    for y in (110, 170, 230, 290):
        w.ring(p(84 if y < 250 else 88, y), f, 9, 10, 10, 7, GOLD, face="axis", fill=0.95)
    h = p(0, 404)
    ball_of(w, h, 52, d, GOLD, 25, 11)
    w.part = "hat"
    for r, n in ((112, 24), (74, 16)):
        w.ring(h + d * 32, d, r, 40, 12, n, RUBY, face="axis", fill=0.95)
    turned(w, h + d * 36, d, [(0, 56), (74, 48)], lambda t, g: JADE if t < 0.3 else RUBY, course=26, pane=28, thick=12)
    w.plate(h + d * 114, d, f, (64, 12, 64), RUBY)
    w.part = "stranger"
    for e in (-1, 1):
        w.ring(h + W.unit(f + s * e * 0.38) * 55, W.unit(f + s * e * 0.38), 10, 11, 10, 7, JADE, fill=0.95)
    sofa = SEEN[1] * 640                                        # pointing, helpfully
    a_ = p(0, 306, 0) + W.unit(sofa - p(0, 306)) * 92
    g = W.unit(sofa - a_)
    limb(w, [a_, a_ + g * 90, a_ + g * 170], 25, RUBY, 32)
    limb(w, [a_ + g * 174, a_ + g * 212], 18, GOLD, 24)
    w.rod([a_ + g * 214, a_ + g * 268], 13, 13, 26, GOLD, normal=d, fill=0.95)


def key(w, c, u, n, k=1.0):
    s = np.cross(u, n)
    w.ring(c + u * 60 * k, n, 36 * k, 18 * k, 15, 13, GOLD, fill=0.95)
    w.rod([c + u * 22 * k, c - u * 104 * k], 18 * k, 16, 30, GOLD, normal=n, fill=0.95)
    for y in (-62, -92):
        w.rod([c + u * y * k, c + u * y * k + s * 38 * k], 17 * k, 14, 36, GOLD, normal=n, fill=0.95)


def sofa(w):
    d = SEEN[1]
    p, f, s = stand(d, np.cross(AXIS, d) + AXIS * 0.2)
    w.part = "sofa"
    for z in np.linspace(-190, 190, 8):
        for y in range(5):
            w.plate(p(-72 - 5 * y, 60 + 46 * y, z), W.unit(f + d * 0.1), s, (44, 20, 51), JADE)
        for x in range(3):
            w.plate(p(-40 + 58 * x, 88, z), d, s, (54, 34, 51), JADE)
        for y in range(2):
            w.plate(p(110, 26 + 36 * y, z), f, s, (34, 16, 51), JADE)
        w.ring(p(-96, 292, z), s, 24, 48, 12, 9, RUBY, fill=0.95)
    for e in (-1, 1):
        for x in range(4):
            w.ring(p(-60 + 52 * x, 150, e * 236), f, 34, 49, 13, 11, RUBY, fill=0.95)
            for y in range(2):
                w.plate(p(-60 + 52 * x, 36 + 48 * y, e * 236), s, d, (49, 44, 45), JADE)
    for z, tone in ((-120, RUBY), (128, RUBY)):
        w.plate(p(0, 150, z), W.unit(f + d * 0.4), W.unit(s + d), (84, 30, 84), tone)
    w.part = "key"
    key(w, p(-46, 214, 14), W.unit(d + s * 0.25), f, 1.15)


def boat(w):
    """A journey over water. She has never said how long."""
    d = SEEN[2]
    p, f, s = stand(d, AXIS * 0.4 + np.cross(AXIS, d))
    w.part = "boat"
    for k in range(9):
        t = (k + 0.5) / 9 * 2 - 1
        wide = 88 * math.sqrt(max(0.05, 1 - t * t * 0.96))
        low = 40 + 46 * t * t
        for j in range(5):
            g = -1.25 + 2.5 * j / 4
            c = p(t * 210, low + 92 - 82 * math.cos(g), wide * math.sin(g))
            w.plate(c, W.unit(s * math.sin(g) * 1.0 - d * math.cos(g)), f, (50, 14, 45), RUBY if j in (0, 4) else GOLD)
    w.part = "mast"
    w.rod([p(10, 60), p(10, 430)], 18, 18, 46, GOLD, normal=f, fill=0.95)
    w.part = "sail"
    for y in range(8):
        for x in range(8):
            X, Y = -34 - 40 * (x + 0.5), 130 + 36 * (y + 0.5)
            if -X - 10 < 300 * (1 - (Y - 130) / 300):
                w.plate(p(10 + X + 14, Y, 26 * math.sin((x + 1) * 0.5)), s, d, (37, 11, 33), JADE)
            if x < 5 and -X - 10 < 190 * (1 - (Y - 130) / 270):
                w.plate(p(10 - X - 14, Y, 20 * math.sin((x + 1) * 0.6)), s, d, (37, 11, 33), RUBY if y % 3 == 1 else JADE)
    w.part = "wake"
    for k in range(4):
        r = 270 + 64 * k
        n = 34 + 6 * k
        for j in range(n):
            g = math.tau * j / n
            c = W.unit(d * 460 + (f * math.cos(g) * 1.25 + s * math.sin(g) * 0.8) * r) * (FLOOR + 16 + 10 * math.sin(5 * g + k))
            m = W.unit(c)
            go = -f * math.sin(g) * 1.25 + s * math.cos(g) * 0.8
            if (j + k) % 6:
                w.plate(c, m, W.unit(go - m * float(go @ m)), (22, 12, math.tau * r / n * 0.92), JADE)


def cat(w):
    """He is not in the future. He has got in again."""
    d = SEEN[3]
    p, f, s = stand(d, AXIS)
    w.part = "cat"
    turned(w, p(0, 0), d, [(0, 92), (90, 86), (190, 48), (214, 34)], lambda t, g: RUBY, course=28, pane=31, thick=12)
    h = p(22, 262)
    ball_of(w, h, 60, d, RUBY, 27, 12)
    for e in (-1, 1):
        w.rod([h + d * 38 + s * e * 34, h + d * 112 + s * e * 52], 44, 16, 37, RUBY, normal=f, taper=lambda t: 1 - 0.75 * t, fill=0.95)
        n = W.unit(f + s * e * 0.42 + d * 0.12)
        w.ring(h + n * 62, n, 20, 12, 13, 11, GOLD, fill=0.95)
        limb(w, [p(70, 110, e * 34), p(92, 14, e * 34)], 17, RUBY, 30)
        for y in (-0.12, 0.05):
            w.rod([h + W.unit(f + s * e * 0.5 - d * 0.25) * 62, h + W.unit(f * 0.5 + s * e * 1.0 + d * y) * 132], 8, 8, 36, JADE, normal=d, fill=0.94)
    limb(w, [p(-70, 26), p(-120, 20, 60), p(-70, 22, 138), p(30, 24, 152)], 18, RUBY, 28)
    w.ring(p(8, 204), d, 45, 17, 12, 14, JADE, fill=0.95)
    ball_of(w, p(58, 188), 15, d, GOLD, 13, 9)


def letter(w, c, i):
    """Good news, on its way."""
    n = W.unit(-c + AXIS * 200 * math.sin(i))
    u = W.unit(AXIS - n * float(AXIS @ n))
    u = u * math.cos(0.3 * (i - 1)) + np.cross(u, n) * math.sin(0.3 * (i - 1))
    s = np.cross(u, n)
    w.part = "letter"
    for x in range(-3, 4):
        for y in range(-2, 3):
            flap = abs(abs(x) * 40 - (y + 2.2) * 36) < 24
            w.plate(c + s * x * 40 + u * y * 40, n, u, (37, 14, 37), RUBY if flap else JADE)
    ball_of(w, c + n * 20, 21, u, GOLD, 16, 10)
    for e in (-1, 1):                                           # it has wings, for the avoidance of doubt
        for k in range(5):
            a_ = 0.25 + 0.30 * k
            b_ = c + s * e * 146 + u * (30 - 14 * k)
            g = s * e * math.cos(a_) + u * math.sin(a_)
            w.rod([b_, b_ + g * (150 + 18 * k) * 0.6, b_ + g * (150 + 18 * k) - u * 26], 32, 11, 40, GOLD, normal=n, taper=lambda t: 1 - 0.55 * t, fill=0.94)


def mist(w):
    """The part she charges for."""
    w.part = "mist"
    for i in range(7):
        d = at(-0.75 + 1.5 * ((i * 3) % 7) / 6, 0.8 + 2.4 * i)
        if angle(d, at(0.05, HER)) < 0.75:                      # not in front of her face
            continue
        u, v = W.tangent_pair(d)
        pts = []
        for k in range(46):
            t = k / 45
            g = 0.6 + 8.2 * t
            r = 250 * (1 - t) ** 1.1 + 18
            pts.append(W.unit(d * 860 + u * math.cos(g) * r + v * math.sin(g) * r) * (800 + 130 * t))
        w.rod(pts, 17, 12, 38, W.BLUE if i % 2 else JADE, normal=d, taper=lambda t: 0.6 + 1.2 * t * (1.6 - t), fill=0.90)


def on(lat, lon, up=0.0):
    return at(lat, lon) * (1126 + up)


def stroke(w, pts, wide, tone, closed=False):
    w.rod(pts, wide, 18, 42, tone, normal=lambda q: q, fill=0.95, closed=closed)


def her(w):
    """She leans in, for the difficult ones."""
    F = lambda x, y: at(0.20 + y, HER + x / math.cos(min(1.1, abs(0.20 + y)))) * 1130
    w.part = "face"
    for e in (-1, 1):
        for r, tone in ((0.155, GOLD), (0.075, JADE)):
            stroke(w, [F(e * 0.25 + r * 1.15 * math.cos(g), 0.10 + r * 0.72 * math.sin(g)) for g in np.linspace(0, math.tau, 25)[:-1]], 34, tone, True)
        stroke(w, [F(e * (0.08 + 0.36 * t), 0.27 + 0.09 * math.sin(math.pi * t) - 0.03 * t) for t in np.linspace(0, 1, 8)], 44, RUBY)
        for k in range(3):
            g = 0.7 + 0.45 * k
            stroke(w, [F(e * (0.25 + 0.19 * math.cos(g)), 0.10 + 0.13 * math.sin(g)), F(e * (0.25 + 0.27 * math.cos(g)), 0.10 + 0.20 * math.sin(g))], 17, RUBY)
        stroke(w, [F(e * 0.60 + 0.12 * math.cos(g), -0.24 + 0.13 * math.sin(g)) for g in np.linspace(0, math.tau, 22)[:-1]], 30, GOLD, True)     # hoops
        stroke(w, [F(e * t, y) for t, y in ((0.57, 0.36), (0.60, 0.16), (0.58, -0.06))], 30, GOLD)
        stroke(w, [F(e * t, y) for t, y in ((0.57, -0.12), (0.47, -0.36), (0.28, -0.52), (0.0, -0.58))], 30, GOLD)
    stroke(w, [F(x, y) for x, y in ((0.03, 0.12), (0.05, -0.06), (0.09, -0.14), (0.0, -0.18), (-0.07, -0.14))], 26, GOLD)
    stroke(w, [F(0.25 * math.sin(g), -0.30 - 0.085 * math.cos(g)) for g in np.linspace(-1.5, 1.5, 11)], 34, RUBY)
    stroke(w, [F(x, -0.30) for x in np.linspace(-0.25, 0.25, 9)], 24, RUBY)
    w.plate(F(0.09, -0.337), -W.unit(F(0.09, -0.337)), AXIS, (46, 18, 40), GOLD)                                                     # the one she is proud of
    w.part = "scarf"
    for k in range(3):
        stroke(w, [F(0.66 * math.sin(g), 0.36 + (0.10 + 0.075 * k) * math.cos(g) + 0.045 * k) for g in np.linspace(-1.5, 1.5, 17)], 60, JADE if k != 1 else RUBY)
    for k in range(9):
        g = -1.3 + 2.6 * k / 8
        q = F(0.66 * math.sin(g), 0.325 + 0.10 * math.cos(g))
        w.ring(q, W.unit(q), 21, 14, 15, 9, GOLD, face="axis", fill=0.95)


def palm(w, e):
    """Two hands, and every ring she was ever paid with."""
    lon = HER + e * 1.32
    w.part = "hand"
    base = lambda a_, t: W.unit(at(-0.42, lon) * math.cos(t) + (AXIS * math.cos(a_) + np.cross(AXIS, at(0, lon)) * math.sin(a_)) * math.sin(t))
    for r in range(4):                                          # the flat of it
        n = 7 + r
        for j in range(n):
            x = (j - (n - 1) / 2) * 0.064
            q = W.unit(at(-0.62 + 0.085 * r, lon) + np.cross(AXIS, at(0, lon)) * x)
            w.plate(q * 1138, q, AXIS, (68, 16, 88), GOLD)
    for k, (a_, t0, t1) in enumerate(((-0.42, 0.17, 0.74), (-0.13, 0.16, 0.86), (0.15, 0.16, 0.83), (0.45, 0.17, 0.66), (-1.25 * e, 0.22, 0.60))):
        pts = [base(a_ * (1 - 0.12 * t), t0 + (t1 - t0) * t) * 1130 for t in np.linspace(0, 1, 9)]
        limb(w, pts, 36, GOLD, 40)
        w.part = "nail"
        o = W.unit(pts[-1])
        w.rod([pts[-1] - W.unit(pts[-1] - pts[-2]) * 20 - o * 36, pts[-1] + W.unit(pts[-1] - pts[-2]) * 62 - o * 20], 44, 13, 40, RUBY, normal=o, taper=lambda t: 1 - 0.6 * t, fill=0.95)
        w.part = "jewel"
        if k != 3:
            c = pts[3]
            g = W.unit(pts[4] - pts[2])
            w.ring(c, g, 45, 26, 10, 11, JADE, fill=0.95)
            ball_of(w, c - W.unit(c) * 58, 27, g, RUBY if k % 2 else JADE, 19, 11)
        w.part = "hand"


def base(w):
    w.part = "stand"
    for a_, tone, wide in ((1.30, RUBY, 92), (1.17, GOLD, 40), (1.08, RUBY, 74)):
        n = int(round(math.tau * math.cos(a_) * 1120 / 74))
        for j in range(n):
            o = at(-a_, math.tau * (j + 0.5) / n)
            w.plate(o * 1140, o, np.cross(AXIS, o), (wide, 30, math.tau * math.cos(a_) * 1140 / n * 0.94), tone)
    for k in range(6):
        f = math.tau * k / 6 + 0.3
        limb(w, [at(-1.0, f) * 1134, at(-0.88, f) * 1138, at(-0.77, f) * 1134], 30, JADE, 36)
        ball_of(w, at(-0.74, f) * 1132, 34, at(-0.74, f), GOLD, 22, 11)


SEEN = [at(0.62, 0.15), at(-0.22, 5.85), at(-0.05, 3.1), at(0.42, 4.45)]


def cut(d, more=0.0):
    return False


def build(w):
    stranger(w)
    sofa(w)
    boat(w)
    cat(w)
    for i, c in enumerate((at(0.62, 2.55) * 800, at(0.05, 0.25) * 890 + AXIS * 240, at(-0.35, 4.75) * 820)):
        letter(w, c, i)
    her(w)
    for e in (-1, 1):
        palm(w, e)
    base(w)
    mist(w)
    w.part = "glass"                                           # only where the light is on it
    rows = 34
    for k in range(rows):
        la = -1.0 + 2.5 * (k + 0.5) / rows
        n = max(6, int(round(math.tau * math.cos(la) * 1086 / 100)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            shine = math.sin(2 * f + 2.6 * la) + 0.7 * math.sin(3 * f - 4 * la + 1.0)
            d = at(la, f)
            if shine < 0.15 or angle(d, at(0.22, HER)) < 0.74:
                continue
            w.plate(d * 1078, d, np.cross(AXIS, d), (2.5 / rows * 1086 * min(0.94, 0.5 + 0.35 * shine), 11, math.tau * math.cos(la) * 1086 / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, SEEN)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if x[1] > -0.8 and angle(x, at(0.22, HER)) > 0.8][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "face", "key", "nail", "jewel", "stranger", "hat", "cat", "letter")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.93, HER + 3.3) * 900, on(0.10, HER), AXIS, 100),
    "her": eye(at(0.45, HER + 0.10) * 500, on(0.10, HER), AXIS, 112),
    "stranger": eye(at(0.45, 0.85) * 880, SEEN[0] * 680, SEEN[0], 88),
    "sofa": eye(at(0.30, 6.12) * 900, SEEN[1] * 570, SEEN[1], 84),
    "boat": eye(at(0.30, 2.62) * 880, SEEN[2] * 640, SEEN[2], 88),
    "cat": eye(at(0.95, 4.25) * 820, SEEN[3] * 590, SEEN[3], 84),
    "hand": eye(at(0.12, HER + 0.9) * 560 + AXIS * 200, on(-0.2, HER + 1.32), AXIS, 96),
}
PARTS = {"nucleus": "Iris", "membrane": "Doorstomanual", "cytoplasm": ("Slowlane", "even"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Cobra", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
