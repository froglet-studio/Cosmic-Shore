"""It fell off the shelf, and it did not stop.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "springwentforawalk"
SEED = 2945
NAME = "It Was Meant to Be for a Ship"
DESCRIPTION = "He was making a thing for a ship, so that when it was rough the instruments would not get shaken about. So he had got some springs. And he knocked one, and it fell off the shelf. And it should have just fallen down. But it stepped. It stepped on to some books, and then it stepped on to the table, and then it stepped on to the floor, and then it stood up. And he went home and he told his wife. And she looked in the dictionary for two days to find it a name. And they took four hundred of them to a shop, and they were all gone in an hour and a half, and he had thought that nobody would come."
SUBJECT = "The Slinky, Richard James 1943: a tension spring falling from a shelf and walking down over books, a helical spring stepping end over end down stairs, wave and gravity"
ORIGIN = {
    "maker": "a man who was making a thing for a ship, and his elbow",
    "today": "it has got one end on the books and one end in the air",
    "needs": "one more stair",
}
BOOKS, STAIRS, SPRING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def coil(w, at, turns, r, dom, part, per=20, wide=26.0, tall=13.0):
    """A spring. at(t) gives where its middle is and which way it goes, for t from 0 to 1. It is one line all the way."""
    n = turns * per
    pts = []
    for i in range(n + 1):
        t = i / n
        c, ax, x = at(t)
        y = np.cross(ax, x)
        g = math.tau * turns * t
        o = x * math.cos(g) + y * math.sin(g)
        pts.append((c + o * r, o, ax))
    for (a, o, ax), (b, _, _) in zip(pts, pts[1:]):
        fill(w, (a + b) / 2, o, b - a, (tall, wide, np.linalg.norm(b - a) * 0.88), dom, part, 440.0)


def stairs(w, a, d, n, wide, rise, tread, dom, part):
    """Going down. a is the back edge of the top one, d is the way it goes."""
    s = np.cross(UP, d)
    m = round(wide / 58)
    for k in range(n):
        for j in range(m):
            off = s * (wide * ((j + 0.5) / m - 0.5))
            for q in range(max(1, round(tread / 56))):
                e = tread / max(1, round(tread / 56))
                fill(w, a + d * (tread * k + e * (q + 0.5)) - UP * rise * k + off, UP, d, (wide / m * 0.9, 19, e * 0.88), dom if (j + k) % 5 else W.BLUE, part)
            fill(w, a + d * (tread * (k + 1)) - UP * (rise * k + rise / 2 + 6) + off, d, UP, (wide / m * 0.9, 14, rise - 34), dom, part)


def build(w):
    R = 640.0
    def arch(t):                                                             # up out of the one end, over the top, and down into the other
        g = math.pi * (1.10 - 1.20 * t)
        c = np.array([R * math.cos(g), R * math.sin(g) * 1.02 + 10, -60.0])
        ax = np.array([math.sin(g), -math.cos(g), 0.0])
        return c, W.unit(ax), Z
    coil(w, arch, 46, 178, SPRING, "spring", 18, 40, 15)
    for s, y0 in ((-1, -260.0), (1, -300.0)):                                 # both of its feet, sitting flat
        for m in range(4):
            ring(w, np.array([s * 610.0, y0 - 34 * m, -60.0]), UP, 184, 18, (15, 25), SPRING, "foot")
    y = -420.0
    for k in range(7):                                                       # the books that it stepped on
        turn = 0.22 * math.sin(2.1 * k + 1)
        a, b = np.array([math.cos(turn), 0, math.sin(turn)]), np.array([-math.sin(turn), 0, math.cos(turn)])
        lw, ld, h = 250 - 9 * (k % 3), 210 - 12 * (k % 2), 50 + 14 * (k % 3)
        c = np.array([-610.0 + 8 * math.sin(3 * k), y - h / 2, -60.0])
        for i in range(-4, 5):
            for j in range(-3, 4):
                p = a * (i * lw / 4.5) + b * (j * ld / 3.5)
                for e in (-1, 1):
                    fill(w, c + p + UP * e * (h / 2 - 6), UP, a, (ld / 3.5 * 0.88, 10, lw / 4.5 * 0.88), BOOKS if k % 3 != 1 else STAIRS, "book")
        for i in range(-4, 5):
            for e in (-1, 1):
                fill(w, c + a * (i * lw / 4.5) + b * e * (ld - 14), b * e, UP, (lw / 4.5 * 0.9, 12, h - 26), W.BLUE if e < 0 and k % 2 else BOOKS if k % 3 != 1 else STAIRS, "book")
        y -= h + 5
        if y < -820:
            break
    stairs(w, np.array([420.0, -395, -60]), X, 1, 420, 90, 420, STAIRS, "stairs")
    stairs(w, np.array([-560.0, -480, 420]), W.unit(np.array([1.0, 0, -0.0])), 6, 360, 92, 190, STAIRS, "stairs")
    stairs(w, np.array([-250.0, -560, -420]), W.unit(np.array([0.72, 0, -0.69])), 5, 300, 74, 128, STAIRS, "stairs")
    for k in range(3):                                                       # some more of them. There were four hundred
        a = np.array([-250.0, -560, -420]) + W.unit(np.array([0.72, 0, -0.69])) * (64 + 256.0 * k) - UP * (148.0 * k - 24)
        b = a + W.unit(np.array([0.72, 0, -0.69])) * 128 - UP * 74
        d = b - a
        d = W.unit(np.array([d[0], 0, d[2]]))
        def little(t, a=a, d=d):
            c = a + d * 64 * (1 - math.cos(math.pi * t)) + UP * (96 * math.sin(math.pi * t) - 74 * t + 10)
            return c, W.unit(d * math.sin(math.pi * t) + UP * math.cos(math.pi * t) + 0.001 * X), np.cross(UP, d)
        coil(w, little, 13, 46, SPRING, "little spring", 9, 13, 9)
    for i in range(3):                                                       # the shelf it was on, up at the back, with the thing for the ship
        for j in range(-13, 14):
            fill(w, np.array([62.0 * j, 560.0, 640.0 + 58 * i]), UP, X, (54, 20, 58), BOOKS if j % 6 else W.BLUE, "shelf")
    for j in (-10, 10):
        for m in range(4):
            fill(w, np.array([62.0 * j, 520.0 - 44 * m, 690.0]), X, UP, (150 - 34 * m, 18, 40), BOOKS, "shelf")
    for x, r, h in ((-560, 74, 5), (-330, 52, 7), (380, 62, 6), (600, 84, 4)):
        for m in range(h):
            ring(w, np.array([float(x), 594.0 + 34 * m, 690.0]), UP, r * (1 - 0.06 * m), 12, (13, 30), STAIRS if m % 2 else BOOKS, "instrument")
        fill(w, np.array([float(x), 594.0 + 34 * h, 690.0]), UP, X, (r * 1.2, 14, r * 1.2), STAIRS, "instrument")
    def wave(t):                                                             # and one laid out flat along the back, with a wobble going down it
        x = -860 + 1720 * t
        q = 0.5 * math.exp(-((t - 0.62) / 0.09) ** 2)
        return np.array([x, -20.0 + 260 * q, 800.0 - 0.00028 * x * x]), W.unit(np.array([1.0, 0, -0.00056 * x])), UP
    coil(w, wave, 40, 92, SPRING, "long spring", 12, 20, 12)
    for i in range(-15, 16):
        for j in range(-13, 16):                                             # the floor. That is as far as it got
            p = np.array([62.0 * i, -905.0, 62.0 * j])
            if fits(p, 470, 1130):
                fill(w, p, UP, X, (58, 16, 58), BOOKS if (i // 2 + j // 2) % 2 else STAIRS, "floor")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "little spring", "foot", "spring", "book", "stairs", "instrument", "long spring", "shelf", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1172], [0, 10, 0], 112),
    "books": eye([-900, -240, -640], [-520, -440, 0], 96),
    "inside": eye([560, 700, -700], [-300, 420, -60], 92),
    "behind": eye([420, 260, 1080], [-120, 40, 500], 106),
}
PARTS = {"nucleus": "Paintedwagon", "membrane": "Pendulums", "cytoplasm": ("Ring", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Moth", "Space", 3), ("Butterfly", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
