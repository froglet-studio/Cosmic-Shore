"""It has been waiting in there for something to happen.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sodasiphon"
SEED = 2951
NAME = "You Only Have to Press It a Bit"
DESCRIPTION = "It is water, but it is cross. Somebody has pushed a lot of air into it, more than it wanted, and then they put the lid on. It looks like water. It sits on the side next to the lemons and it does not do a thing. And there is a tube that goes all the way down to the bottom, so that it is not the air that gets out, it is the water, because the air is on the top, and it is pushing. It is pushing now. And there is a little spring that is the only one saying no. My uncle did it to the vicar. He said that it was an accident, and it was not an accident the first time."
SUBJECT = "A soda siphon in section: pressurised carbon dioxide over water, dip tube to the bottom, valve and spring lever, bubbles nucleating, the jet from the spout"
ORIGIN = {
    "maker": "my uncle, who said that it was an accident",
    "today": "he has pressed it a bit, and it has got as far as the vicar",
    "needs": "a towel",
}
WATER, VICAR, BRASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    half = lambda y: 560.0 if y < 240 else 560 - 400 * min(1.0, (y - 240) / 330.0) ** 1.6
    for s in (-1, 1):                                                        # the net that goes round the bottle, in case it goes bang
        for k in range(20):
            for i in range(27):
                y = -790 + 50.0 * i
                g = math.tau * k / 20 + s * 0.092 * i
                r = half(y)
                o = np.array([math.cos(g), 0, math.sin(g)])
                t = np.array([-math.sin(g), 0, math.cos(g)])
                dr = (half(y + 5) - half(y - 5)) / 10
                fill(w, o * r + UP * y, o - UP * dr, UP + o * dr + t * s * 0.092 * r / 50, (17, 13, 62), WATER if y < 150 else W.BLUE, "net")
    for m in range(4):
        ring(w, UP * (-800.0 - 16 * m), UP, 566 - 90.0 * m, max(12, round(math.tau * (566 - 90 * m) / 60)), (20, 44) if m == 0 else (76, 14), BRASS if m == 0 else WATER, "bottom")
    ring(w, UP * 165, UP, 556, 56, (12, 14), W.BLUE, "top of the water")
    for i in range(-9, 10):                                                  # it is a bit cross, the top of it
        for j in range(-9, 10):
            x, z = 58.0 * i, 58.0 * j
            if x * x + z * z < 530 ** 2:
                fill(w, np.array([x, 160 + 14 * math.sin(i * 1.3 + j), z]), UP + 0.2 * X * math.cos(i * 1.3 + j), X, (53, 11, 53), WATER, "top of the water")
    for m in range(26):                                                      # the tube, all the way down
        y = 560 - 52.0 * m
        ring(w, np.array([-300.0, y, 380.0]) if y < 330 else np.array([-300 * (560 - y) / 230.0, y, 380 * (560 - y) / 230.0]), UP, 30, 8, (11, 47), BRASS if m % 5 else W.BLUE, "tube")
    for i in range(190):                                                     # it wants to get out
        g = i * W.GOLDEN
        t = (i * 0.7549) % 1
        r = 470 + 70 * ((i * 0.5698) % 1) if i % 3 else 200 * ((i * 0.5698) % 1)
        y = -740 + 880 * t
        s = 9 + 21 * t
        p = np.array([r * math.cos(g), y, r * math.sin(g)])
        for q in W.fibonacci(6 if s < 18 else 10):
            fill(w, p + q * s, q, W.tangent_pair(q)[0], (s * 0.95, 8, s * 0.95), W.BLUE if i % 4 == 0 else WATER, "bubble")
    for m in range(6):                                                       # the top
        r = (190, 196, 150, 124, 124, 96)[m]
        ring(w, UP * (560.0 + 46 * m), UP, r, round(math.tau * r / 46), (20, 42), BRASS if m != 1 else W.BLUE, "head")
    for i in range(7):
        g = math.tau * i / 7
        fill(w, np.array([48 * math.cos(g), 826, 48 * math.sin(g)]), UP, np.array([math.cos(g), 0, math.sin(g)]), (44, 18, 92), BRASS, "head")
    for i in range(12):                                                      # the handle. Only a bit, I said
        p = np.array([-40.0 - 33 * i, 868 - 0.9 * i * i, 0])
        fill(w, p, UP - X * 0.05 * i, X + UP * 0.054 * i, (72 - 2 * abs(i - 6), 17, 31), BRASS, "handle")
    for i in range(15):                                                      # the spring that says no
        g = 0.9 * i
        fill(w, np.array([-128 + 34 * math.cos(g), 690 + 10.0 * i, 34 * math.sin(g) - 60]), UP, np.array([-math.sin(g), 0.3, math.cos(g)]), (13, 10, 32), VICAR, "spring")
    tube(w, [(120, 700, -30), (260, 740, -60), (370, 720, -90), (420, 620, -110)], (44, 40, 34, 28), BRASS, "spout", 9, 40.0)
    for k in range(9):                                                       # and there it goes
        e = math.tau * k / 9
        off = np.array([math.cos(e), math.sin(e) * 0.6, math.sin(e)])
        for i in range(17):
            t = i / 16
            p = np.array([430 + 430 * t, 600 - 180 * t - 560 * t * t, -120 - 260 * t]) + off * (16 + 62 * t * t)
            q = np.array([430.0, -180 - 1120 * t, -260]) + off * 110 * t
            fill(w, p, np.cross(q, np.cross(off, q)), q, (20 + 13 * t, 13, 46), WATER if (i + k) % 5 else W.BLUE, "squirt")
    for i in range(46):
        q = W.fibonacci(46)[i]
        p = np.array([850.0, -80, -390]) + q * (90 + 60 * ((i * 0.7549) % 1))
        fill(w, p, q, W.tangent_pair(q)[0], (17, 12, 30), WATER, "splash")
    v = np.array([800.0, -560, -440])
    man(w, v, UP, np.array([-0.9, 0, 0.1]), VICAR, 2.0, ((0.7, 1.1), (0.6, 1.0)), part="vicar")
    ring(w, v + UP * 254, UP, 42, 12, (13, 20), W.BLUE, "collar")
    for m in range(5):                                                       # it goes right down to the floor, what he has got on
        ring(w, v + UP * (134 - 34.0 * m), UP, 58 + 13 * m, 14, (13, 32), VICAR, "vicar")
    for k, (x, z, dx) in enumerate(((-640, -560, 0.3), (-800, -330, 1.2), (-520, -760, 2.2))):    # lemons
        c = np.array([float(x), -700 + 52 * (k == 9), float(z)])
        n = W.unit(np.array([math.sin(dx), 0.5, -math.cos(dx)]))
        ring(w, c, n, 86, 15, (13, 28), BRASS, "lemon")
        a, b = W.tangent_pair(n)
        for i in range(8):
            g = math.tau * i / 8
            o = a * math.cos(g) + b * math.sin(g)
            fill(w, c + o * 50, n, o, (24, 11, 40), W.BLUE if i % 4 == 0 else BRASS, "lemon")
    for i in range(-17, 18):                                                 # the best tablecloth
        for j in range(-17, 18):
            x, z = 60.0 * i, 60.0 * j
            if fits(np.array([x, -872.0, z]), 480, 1135):
                fill(w, np.array([x, -872.0, z]), UP, X, (56, 15, 56), VICAR if (i // 2 + j // 2) % 2 else BRASS if (i // 2) % 2 else W.BLUE, "cloth")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "collar", "vicar", "spring", "spout", "handle", "head", "squirt", "splash", "tube", "lemon", "net", "bubble", "top of the water", "bottom", "cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 20, -1172], [60, -10, 0], 116),
    "vicar": eye([380, -160, -1080], [790, -260, -420], 86),
    "inside": eye([-160, -520, 440], [260, 300, -60], 104),
    "top": eye([-640, 820, -520], [40, 640, 0], 94),
}
PARTS = {"nucleus": "Onlyawasher", "membrane": "Divingboat", "cytoplasm": ("Bubbles", "even"), "sky": "Aquarium"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Butterfly", "Time", 3), ("Beetle", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
