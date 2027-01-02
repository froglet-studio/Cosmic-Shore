"""It is a very big turnip and there is a man and he is pulling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "anditwasthemouse"
SEED = 3062
NAME = "He Went to Get His Wife and She Went to Get the Girl"
DESCRIPTION = "It is a turnip, and it is as big as a house. He only put a little seed in. And he said grow, grow, and it did. And now he is pulling it, and it will not come out. So he got his wife, and she is pulling him. And they pull and they pull. And there is a girl and she is pulling her. And there is a dog, and he has got her by the skirt, and there is a cat, and she has got the dog. And they are all leaning back. And it does not move at all. It is not even bothered. And the cat went and got a mouse. And everybody looked at the mouse. And I would have laughed. And the mouse got hold of the tail, and they pulled, and it came out! And they all fell over on top of each other. And everybody thinks that the mouse did it. And my dad says no. He says, it was all of them, it needed all of that, and it was only a mouse short. If it had been a mouse and nobody else, it would be a mouse pulling a turnip. But I think that she did. Because she was the only one who was scared of all the rest of them, and she came. And they had it for tea. And they had it the next day. And the mouse sat at the table. And in the picture in my book there is a little one next to it that somebody has planted, and nobody has seen it yet."
SUBJECT = "The Enormous Turnip, old man, wife, girl, dog, cat and mouse pulling in a line, Russian folk tale"
ORIGIN = {
    "maker": "a very little seed, and a man who said grow",
    "today": "somebody has gone to get a mouse",
    "needs": "one mouse",
}
GREEN, THEM, SOIL = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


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
    P = lambda a, b, c: np.array([a, b, c], float)
    prof = [(-900, 26), (-780, 60), (-640, 130), (-500, 260), (-330, 410), (-120, 510), (90, 520), (280, 455), (420, 320), (500, 170)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    ys = [-880 + 54 * j for j in range(26)]
    for j, y in enumerate(ys):                                               # it is a turnip, and it is as big as a house
        r = rad(y)
        sl = (rad(y + 12) - rad(y - 12)) / 24
        n = max(5, round(math.tau * r / 56))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            q = o * r + UP * y
            if o[2] < -0.2 and np.hypot(q[0], q[1]) < 345:
                continue
            fill(w, q, o - UP * sl, UP + o * sl, (math.tau * r / n * 0.93, 18, 51 * min(1.6, math.hypot(1, sl))), W.BLUE if y < -120 and (i + j) % 3 else (THEM if y > -120 else W.BLUE), "a turnip", 424, 1172)
    for k in range(11):                                                      # and he said grow, grow, and it did
        g = math.tau * k / 11
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        for i in range(12):
            u = i / 11
            q = o * (70 + 480 * u ** 1.25) + UP * (500 + 470 * math.sin(u * 2.2) * 0.95 - 70 * u)
            d = W.unit(o * (0.35 + 1.1 * u) + UP * math.cos(u * 2.2) * 1.5)
            hw = 14 + 74 * math.sin(math.pi * max(0, u - 0.18) / 0.86) ** 0.8 if u > 0.18 else 14
            for e in (-1, 1):
                fill(w, q + t * e * hw * 0.55, np.cross(d, t) + t * e * 0.35, d, (hw * 1.0, 13, 50), GREEN, "leaves", 424, 1172)
            fill(w, q + np.cross(d, t) * -10, np.cross(d, t), d, (16, 24, 50), W.BLUE, "leaves", 424, 1172)
    for m in range(13):                                                      # and it will not come out
        rr = 520 + 48 * m
        n = round(math.tau * rr / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            y = -350 + 60 * math.exp(-((rr - 580) / 90) ** 2) + 12 * math.sin(5 * g + m)
            fill(w, P(rr * math.cos(g), y, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.93, 18, 45), GREEN if (i * 7 + m * 3) % 17 == 0 else SOIL, "the ground", 424, 1172)
    way = lambda a: P(-860 * math.cos(a), -330, -860 * math.sin(a))          # and they pull and they pull
    rope = lambda a: P(-780 * math.cos(a), -190, -780 * math.sin(a))
    ang = [0.42, 0.78, 1.14]
    names = ("he is pulling it", "she is pulling him", "she is pulling her")
    for k, a in enumerate(ang):
        c = way(a)
        t = W.unit(P(math.sin(a), 0, -math.cos(a)))                          # along the line, away from the leaf
        lean = W.unit(UP + t * 0.55)
        man(w, c, lean, -t, THEM if k != 1 else SOIL, (2.0, 1.85, 1.5)[k], ((0.35, 0.0), (0.35, 0.0)), 0.9, hat=W.BLUE if k == 0 else None, part=names[k])
        if k:
            for m in range(4):
                r = 88 - 15 * m
                n = 10
                for i in range(n):
                    g = math.tau * i / n
                    x, yv = W.tangent_pair(lean)
                    v = x * math.cos(g) + yv * math.sin(g)
                    fill(w, c + lean * (46 + 34 * m) + v * r, v + lean * 0.4, lean - v * 0.4, (math.tau * r / n * 0.92, 11, 35), W.BLUE if m == 0 else (SOIL if k == 1 else THEM), "a skirt", 424, 1172)
    for i in range(12):                                                      # it is the longest leaf that he has got hold of
        u = (i + 0.5) / 12
        a0, b0 = P(-200, 560, -200), way(0.42) + UP * 210
        q = a0 * (1 - u) + b0 * u + UP * 160 * math.sin(math.pi * u) + P(-1, 0, -0.4) * 130 * math.sin(math.pi * u)
        fill(w, q, P(0.6, 0.6, -0.4), b0 - a0 + P(-1, 0, -0.4) * 400 * math.cos(math.pi * u), (62 * math.sin(math.pi * (0.15 + 0.8 * u)) + 10, 14, 62), GREEN, "a leaf", 424, 1172)
    a = 1.48
    t = W.unit(P(math.sin(a), 0, -math.cos(a)))
    beast(w, way(a), W.unit(UP + t * 0.3), -t, SOIL, 1.35, legs=52, neck=(10, 34), ears=34, nose=34, tail=((-20, 24), (-40, 44)), part="a dog")
    a = 1.86
    t = W.unit(P(math.sin(a), 0, -math.cos(a)))
    beast(w, way(a), W.unit(UP + t * 0.3), -t, GREEN, 1.05, legs=46, neck=(8, 32), ears=28, nose=14, tail=((-22, 36), (-10, 72), (-30, 98)), part="a cat")
    a = 2.14                                                                 # and it was the mouse
    c = way(a) + UP * 50
    t = W.unit(P(math.sin(a), 0, -math.cos(a)))
    s = np.cross(UP, t)
    for q in W.fibonacci(34):
        fill(w, c + t * q[0] * 62 + UP * q[1] * 42 + s * q[2] * 40, q, W.tangent_pair(q)[0], (26, 11, 26), THEM, "a mouse", 424, 1172)
    for e in (-1, 1):
        fill(w, c - t * 40 + UP * 52 + s * 26 * e, -t, UP, (36, 11, 38), W.BLUE, "a mouse", 424, 1172)
    for i in range(6):
        fill(w, c + t * (74 + 23 * i) + UP * (6 + 12 * math.sin(i * 0.9)), UP, t, (9, 9, 22), W.BLUE, "a mouse", 424, 1172)
    b = P(520, -300, -640)                                                   # there is a little one next to it, and nobody has seen it yet
    for q in W.fibonacci(26):
        fill(w, b + q * P(52, 46, 52), q, W.tangent_pair(q)[0], (29, 11, 29), THEM if q[1] > 0 else W.BLUE, "a little one", 424, 1172)
    for k in range(5):
        g = math.tau * k / 5
        for i in range(3):
            fill(w, b + UP * (56 + 30 * i) + P(math.cos(g), 0, math.sin(g)) * (8 + 16 * i * i * 0.6), P(math.cos(g), 0.3, math.sin(g)), UP + P(math.cos(g), 0, math.sin(g)) * 0.5 * i, (24, 9, 28), GREEN, "a little one", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a mouse", "a cat", "a dog", "he is pulling it", "she is pulling him", "she is pulling her", "limb", "a skirt", "a leaf", "a little one", "leaves", "a turnip", "the ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "line": eye([-460, 40, -1080], [-200, -200, -400], 104),
    "mouse": eye([760, -60, -860], [300, -260, -640], 92),
    "side": eye([-1100, 260, 100], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Mousetrap", "membrane": "Threeturnsandstop", "cytoplasm": ("Mouse", "even"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Gallus", "Time", 4), ("StagBeetle", "Charge", 4), ("MoleCricket", "Mass", 4), ("SwordBill", "Mass", 4))]
HIVES = []
