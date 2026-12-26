"""The way in to the underworld, with a river, a boat, a queue, and somebody guarding it who loves everybody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "goodboys"
SEED = 1019
NAME = "Good Boys"
DESCRIPTION = "The way in to the underworld. There is a river round it, and one boat, and a queue, and a sign. The core is the dog. He has three heads and he was put here at the beginning of the world to be terrible, and he has been trying. The left one is asleep. The right one has heard somebody say walk. The one in the middle has brought you a bone, and it had better not be asked where from. Nobody has ever got past him. Nobody has tried. They stop, every one of them, and are late."
ORIGIN = {
    "maker": "the dark, which needed somebody at the gate and did not ask for references",
    "today": "a cell's core is a place; this one wags",
    "needs": "a river with no end that is only crossed once, and a core with three opinions",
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

FACE = W.unit(Z + UP * 0.08)
RIVER = -560.0
GATE = -Z


def river(w):
    """Goes round, and comes back to where it was, and nobody has remarked on it."""
    w.part = "river"
    for a in range(5):
        r = 600.0 + 76 * a
        n = int(round(math.tau * r / 82))
        for k in range(n):
            lo = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(lo) + Z * math.sin(lo)
            y = 17 * math.sin(9 * lo + 0.9 * a)
            w.plate(o * r + UP * (RIVER + y), W.unit(UP - np.cross(UP, o) * 0.16 * math.cos(9 * lo + 0.9 * a)), o, (math.tau * r / n * 0.93, 13, 70), JADE)
    w.part = "bank"
    for r, y, tilt in ((535, 26, 0.5), (478, 60, 0.2)):
        n = int(round(math.tau * r / 70))
        for k in range(n):
            lo = math.tau * (k + 0.5) / n
            o = X * math.cos(lo) + Z * math.sin(lo)
            w.plate(o * r + UP * (RIVER + y + 6 * math.sin(k * 2.1)), W.unit(UP + o * tilt), o, (math.tau * r / n * 0.92, 18, 58), RUBY)


def head(w, c, look, up, mood):
    """One of three. They share a stomach, and disagree about it."""
    p, f, u, s = loose(c, up, look)
    b = Big(w, c, 1.5)
    team = (JADE, RUBY, JADE)[mood]
    w.part = "head"
    ball(b, p(0, 0), 82, u, team, 31, 14)
    w.part = "muzzle"
    ball(b, p(76, -36), 50, u, GOLD, 25, 13, tall=0.85)
    ball(b, p(122, -14), 20, u, RUBY if team == JADE else JADE, 15, 11)
    w.part = "ear"
    for e in (-1, 1):
        lift = 1.0 if mood == 1 else 0.0                        # heard it
        pts = [p(-4, 66, e * 54), p(-4, 80 + 40 * lift, e * (92 - 20 * lift)), p(4, 20 + 150 * lift, e * (112 - 40 * lift)), p(12, -40 + 190 * lift, e * (108 - 24 * lift))]
        for a, q in zip(pts, pts[1:]):
            m = (a + q) / 2
            go = W.unit(q - a)
            b.plate(m, W.unit(np.cross(go, f)), go, (58, 15, float(np.linalg.norm(q - a)) * 0.95), GOLD if team == JADE else JADE)
    w.part = "look"
    for e in (-1, 1):
        if mood == 2:                                           # asleep
            for k in (-1, 0, 1):
                b.plate(p(78, 26 - 5 * (k == 0), e * 33 + 15 * k), W.unit(f + s * e * 0.4), s, (9, 15, 15), RUBY)
        else:
            ball(b, p(66, 42, e * 35), 22, u, W.BLUE, 14, 10)
            b.plate(p(92, 46, e * 36), W.unit(f + s * e * 0.2), u, (17, 11, 19), RUBY if team == JADE else GOLD)
            b.plate(p(68, 80, e * 36), W.unit(f + u * 0.4), W.unit(s + u * 0.3 * e * (1 if mood else -1)), (10, 14, 32), GOLD)
    w.part = "mouth"
    if mood == 0:                                               # brought you something
        b.rod([p(112, -70, -120), p(112, -70, 120)], 27, 27, 34, W.BLUE, normal=f, fill=0.95)
        for e in (-1, 1):
            for h in (-1, 1):
                ball(b, p(112 + 9 * h, -70 + 19 * h, e * 134), 26, u, W.BLUE, 17, 11)
    elif mood == 1:
        for k in range(5):
            b.plate(p(108 + 3 * k, -62 - 19 * k, 0), W.unit(f - u * 0.2), u, (42 - 3 * k, 11, 18), JADE)
    else:
        for k in range(3):                                      # Z
            q = p(80, 130 + 74 * k, 40 + 40 * k)
            g = 24 + 9 * k
            b.rod([q + u * g - s * g, q + u * g + s * g, q - u * g - s * g, q - u * g + s * g], 13, 13, 24, GOLD, normal=f, fill=0.95)
    return p(-64, -40)


def dog(w):
    """The best one there is."""
    side = np.cross(UP, FACE)
    for mood, (x, y, z, lean) in enumerate(((0, 560, 420, 0.0), (430, 470, 300, 0.45), (-440, 410, 330, -0.40))):
        c = side * x + UP * y + FACE * z
        neck = head(w, c, W.unit(FACE + side * lean + UP * (-0.05 if mood != 2 else -0.30)), W.unit(UP + side * (0.20 * lean if mood != 2 else -0.65)), mood)
        w.part = "neck"
        foot = W.unit(c - FACE * 260) * 450
        limb(w, [foot, foot * 0.35 + neck * 0.65 - FACE * 10], 92, (JADE, RUBY, JADE)[mood], 44)
        w.part = "collar"
        m = foot * 0.45 + neck * 0.55
        w.ring(m, W.unit(neck - foot), 118, 30, 20, 20, GOLD, fill=0.95)
        w.ring(m + FACE * 132 - UP * 50, FACE, 25, 24, 13, 8, RUBY if mood != 1 else JADE, fill=0.94)
    w.part = "paw"
    for e in (-1, 1):
        a, _ = spot(FACE, e * 0.50, -0.42, 480)
        b = side * e * 230 + FACE * 560 - UP * 330
        limb(w, [a, (a + b) / 2 + FACE * 70, b], 62, JADE, 42)
        ball(w, b + FACE * 40 - UP * 30, 80, UP, GOLD, 34, 15)
        for k in (-1, 0, 1):
            ball(w, b + FACE * 112 - UP * 44 + side * 44 * k, 27, UP, GOLD, 19, 12)
    w.part = "tail"                                             # a blur, for the most part
    for j, swing in enumerate((-0.75, 0.0, 0.75)):
        o = W.unit(-FACE + UP * 0.35)
        s2 = np.cross(UP, o)
        limb(w, [o * 470, o * 590 + UP * 60 + s2 * 70 * swing, o * 700 + UP * 190 + s2 * 260 * swing], 40, RUBY if j == 1 else JADE, 36, lambda t: 1.15 - 0.6 * t)


def boat(w):
    """Exact money only, under the tongue."""
    lo = 0.45
    o = X * math.cos(lo) + Z * math.sin(lo)
    c = o * 760 + UP * (RIVER + 78)
    p, f, u, s = loose(c, UP, np.cross(UP, o))
    w.part = "boat"
    for k in range(-7, 8):
        t = k / 7.4
        half = 104 * (1 - abs(t) ** 2.4)
        y = 96 * abs(t) ** 2.6
        for e in (-1, 1):
            for j in range(2):
                w.plate(p(k * 40, y - 30 + 44 * j, e * (half * (0.72 + 0.28 * j) + 9)), W.unit(s * e - u * 0.4 * (1 - j)), f, (42, 15, 38), GOLD if j else RUBY)
        w.plate(p(k * 40, y - 58), u, f, (max(24, 1.35 * half), 14, 37), RUBY)
    w.part = "lamp"
    w.rod([p(300, 100), p(330, 230), p(380, 250)], 15, 15, 38, JADE, normal=s, fill=0.94)
    turned(w, p(384, 156), u, [(0, 22), (8, 34), (56, 34), (72, 12)], lambda t, q: GOLD, course=22, pane=22, thick=11)
    w.part = "ferryman"                                         # forty thousand years, and still no hat that suits
    turned(w, p(-190, 0), u, [(0, 74), (130, 54), (236, 38), (290, 52), (352, 40), (384, 8)], lambda t, q: RUBY, course=32, pane=32, thick=13,
           skip=lambda q: float((q - p(-190, 306)) @ f) > 26 and abs(float((q - p(-190, 314)) @ u)) < 34)
    for e in (-1, 1):
        w.plate(p(-168, 318, e * 14), f, u, (13, 12, 13), GOLD)
        limb(w, [p(-184, 236, e * 44), p(-130, 180, e * 70), p(-96, 214 - 60 * e, 58)], 17, RUBY, 28)
    w.part = "pole"
    w.rod([p(-60, 520, 40), p(-122, -70, 74)], 17, 17, 62, JADE, normal=f, fill=0.95)
    for k in range(3):                                          # passengers
        q = p(-40 + 88 * k, -20)
        ghost(w, q, f if k else -f, 1.25)


def ghost(w, c, look, size):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "queue"
    turned(b, p(0, 0), u, [(0, 40), (70, 34), (112, 30), (146, 20), (158, 5)], lambda t, q: JADE, course=26, pane=25, thick=10)
    for e in (-1, 1):
        b.plate(p(36, 116, e * 12), f, u, (11, 11, 16), RUBY)
    b.plate(p(38, 90), f, u, (13, 11, 17), RUBY)


def queue(w):
    """Have been told that it is not long now."""
    for k in range(17):
        lo = 1.02 + 0.115 * k
        o = X * math.cos(lo) + Z * math.sin(lo)
        y = RIVER + 96 + 15 * k
        r = math.sqrt(1010.0 ** 2 - y * y) - 10 * (k % 2)
        w.part = "quay"
        for j in (-1, 0, 1):
            w.plate(o * (r + 44 * j) + UP * (y - 14), UP, o, (0.115 * r * 0.94, 17, 41), W.BLUE if j else GOLD)
        look = -np.cross(UP, o) * 1.0 - o * (0.9 if k % 4 == 1 else 0.15)
        ghost(w, o * r + UP * y, look, 1.12 + 0.12 * math.sin(k * 1.9))
        w.part = "rope"
        q = o * (r - 74) + UP * y
        if k % 2 == 0:
            w.rod([q, q + UP * 96], 15, 15, 46, GOLD, normal=o, fill=0.94)
            ball(w, q + UP * 112, 16, UP, GOLD, 14, 10)
        else:
            t = np.cross(UP, o)
            w.rod([q + UP * 84 - t * 74, q + UP * 58, q + UP * 84 + t * 74], 12, 12, 34, RUBY, normal=o, fill=0.94)


def gate(w):
    """Open. It has always been open. That is the worst of it."""
    d = W.unit(GATE + UP * 0.02)
    hold = on_wall(d, 1070, UP)
    w.part = "gate"
    for e in (-1, 1):
        for x in (330, 392):
            w.rod([hold(e * x, y)[0] for y in np.linspace(-400, 250, 12)], 56, 44, 58, RUBY if x > 350 else GOLD, normal=lambda q: W.unit(q), fill=0.95)
        for a in range(5):                                      # a leaf, swung back
            q = hold(e * 300, 0)[0] * 0.98 - d * (30 + 56 * a) - np.cross(UP, d) * -e * 22 * a
            w.rod([q - UP * 370, q + UP * (170 + 22 * a)], 16, 16, 66, JADE, normal=X, fill=0.95)
            ball(w, q + UP * (192 + 22 * a), 17, UP, GOLD, 14, 10)
    for r, team in ((330, GOLD), (392, RUBY)):
        w.rod([hold(-r * math.cos(g), 262 + r * 0.62 * math.sin(g))[0] for g in np.linspace(0.05, math.pi - 0.05, 19)], 56, 44, 58, team, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "sign"
    L = {"M": ("X...X", "XX.XX", "X.X.X", "X...X", "X...X"), "I": ("X",) * 5, "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X"), "D": ("XX.", "X.X", "X.X", "X.X", "XX."),
         "T": ("XXX", ".X.", ".X.", ".X.", ".X."), "H": ("X.X", "X.X", "XXX", "X.X", "X.X"), "E": ("XXX", "X..", "XX.", "X..", "XXX"), "O": ("XXX", "X.X", "X.X", "X.X", "XXX"), "G": ("XXX", "X..", "X.X", "X.X", "XXX")}
    for n, word in enumerate(("MIND", "THE", "DOG")):
        rows = tuple(".".join(L[c][r] for c in word) for r in range(5))
        mosaic(w, on_wall(at(0.40 - 0.24 * n, 0.0), 1070, UP), rows, 44, {"X": GOLD}, thick=22, fill=0.95)
    w.part = "board"
    hold = on_wall(at(0.16, 0.0), 1074, UP)
    for a, b in (((-430, -410), (430, -410)), ((430, -410), (430, 400)), ((430, 400), (-430, 400)), ((-430, 400), (-430, -410))):
        w.rod([hold(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)[0] for t in np.linspace(0, 1, 11)], 30, 26, 62, JADE, normal=lambda q: W.unit(q), fill=0.95)


def roof(w):
    """It does drip."""
    w.part = "drip"
    for k in range(30):
        d = at(0.66 + 0.70 * ((k * 0.618) % 1), 2.39996 * k + 0.4)
        long = 110 + 190 * ((k * 0.377) % 1)
        turned(w, d * 1088, -UP, [(-10, 54), (long * 0.35, 32), (long, 6)], lambda t, q: RUBY, course=46, pane=36, thick=14)


def bones(w):
    """His. He is not hiding them, he is saving them."""
    for k in range(9):
        lo = math.tau * k / 9 + 0.9
        o = X * math.cos(lo) + Z * math.sin(lo)
        r = 1000 * math.cos(0.86)
        c = o * r - UP * 1000 * math.sin(0.86)
        g = W.unit(np.cross(UP, o) * math.cos(k * 1.7) + W.unit(o * 0.6 + UP * 0.8) * math.sin(k * 1.7))
        n = W.unit(-c)
        w.part = "bone"
        w.rod([c - g * 92, c + g * 92], 30, 30, 48, W.BLUE if k % 3 else GOLD, normal=n, fill=0.95)
        for e in (-1, 1):
            for h in (-1, 1):
                ball(w, c + g * e * 112 + np.cross(g, n) * h * 25, 25, n, W.BLUE if k % 3 else GOLD, 25, 12)


def fur(d):
    if d @ W.unit(FACE - UP * 0.55) > 0.80:
        return GOLD
    a = math.atan2(d[2], d[0])
    return RUBY if math.sin(3 * a + 4 * d[1]) + math.sin(7 * d[1] - 2 * a) > 0.95 else JADE


def build(w):
    dog(w)
    boat(w)
    queue(w)
    gate(w)
    bones(w)
    river(w)
    roof(w)
    g = W.unit(GATE + UP * 0.02)
    wall(w, hole=lambda d: d @ g > 0.6 and abs(d[0]) < 0.29 and -0.36 < d[1] < 0.24 + 0.19 * math.sqrt(max(0.0, 1 - (d[0] / 0.29) ** 2)))
    w.part = "floor"
    floor(w, UP, FLOOR, fur)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4 and abs(d[1]) < 0.85:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, 0.12)[k % 2], math.tau * (k + 0.5) / 18)
        if d[0] < 0.75 and (abs(d[0]) > 0.45 or d[2] < -0.75):
            w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "look", "mouth", "muzzle", "head", "ear", "collar", "neck", "paw", "tail", "lamp", "ferryman", "pole", "boat", "queue", "sign", "board", "gate", "rope", "bone", "quay", "bank", "river", "drip")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 960 + UP * 250 - X * 260, UP * 190, UP, 104),
    "faces": eye(FACE * 900 + UP * 420, UP * 440, UP, 92),
    "boat": eye(X * 330 + Z * 830 - UP * 230, X * 684 + Z * 331 - UP * 400, UP, 88),
    "queue": eye(-X * 330 + Z * 560 - UP * 230, -X * 640 + Z * 700 - UP * 330, UP, 116),
    "gate": eye(-Z * 540 + X * 130 - UP * 60, -Z * 1070 - UP * 20, UP, 112),
    "sign": eye(X * 520 - UP * 60 - Z * 200, X * 1070 + UP * 170, UP, 104),
    "bones": eye(-UP * 500 + X * 60, -UP * 900 - Z * 420, -Z, 116),
}
PARTS = {"nucleus": "Rootball", "membrane": "Fangs", "cytoplasm": ("Bone", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Time"), ("Firefly", "Charge"), ("Swift", "Space"), ("Isopod", "Mass"))]
HIVES = []
