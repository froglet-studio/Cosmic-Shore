"""It is a cupboard and it has got nothing in it, and there is a dog.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shecameback"
SEED = 3068
NAME = "And When She Came Back He Was Reading the News"
DESCRIPTION = "It is a lady, and she has gone to the cupboard, and she has opened it. And there is nothing in it at all. There is a hook. And there is a dog, and he is sitting very nicely. So she went out to get him some bread, and when she came back he was dead. And she went out to get him a coffin, and when she came back he was laughing! And every time that she goes out he does something else. He was standing on his head. He was playing the flute. He was riding a goat, and he was feeding the cat, and he was dressed in his clothes. And he always stops just when she gets there and he looks at her. And I think that it is not about the bone. I think that he does it because she keeps coming back. If you had a cupboard with a bone in it, then she would give him the bone, and that would be the end, and he would go to sleep. But it was empty, so there are fourteen more bits. And my dad says that is what he told my mum about the shed. And our dog knows when we are coming. He is at the door before the car. And I said, how? And it is because the house smells less and less of you all day, and when there is only that much left, it is nearly time."
SUBJECT = "Old Mother Hubbard went to the cupboard, bare cupboard, dog reading the news, standing on his head, playing the flute"
ORIGIN = {
    "maker": "a dog, who only does it because she keeps coming back",
    "today": "he is reading the news",
    "needs": "fourteen more bits, and no bone",
}
WOOD, DOG, HER = W.TEAMS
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
    P = lambda a, b, c: np.array([a, b, c], float)
    A, B, D = 560, 640, 420                                                  # it is a cupboard, and she has opened it
    for i in range(20):
        for j in range(24):
            x, y = -A + 28 + 56.8 * i, -B + 28 + 55 * j
            if y > B:
                continue
            fill(w, P(x, y, D + 30), Z, UP, (54, 3.4, 52), W.BLUE if i % 2 else WOOD, "a cupboard", 424, 1172)
    for e in (-1, 1):
        for j in range(24):
            for k in range(14):
                y, z = -B + 28 + 55 * j, D - 28 - 56 * k
                if y < B:
                    fill(w, P(e * A, y, z), X, UP, (53, 3.6, 52), W.BLUE if k % 2 or j in (0, 23) else WOOD, "a cupboard", 424, 1172)
        for i in range(20):
            for k in range(14):
                x, z = -A + 28 + 56.8 * i, D - 28 - 56 * k
                fill(w, P(x, e * B, z), UP, X, (53, 3.6, 54), W.BLUE if k % 2 else WOOD, "a cupboard", 424, 1172)
    for y in (-430, 440):                                                    # and there is nothing in it at all
        for i in range(19):
            for k in range(8):
                x, z = -A + 56 + 56 * i, D - 28 - 56 * k
                fill(w, P(x, y, z), UP, X, (53, 4, 53), W.BLUE if k == 7 else WOOD, "a shelf", 424, 1172)
    for i in range(12):                                                      # there is a hook
        g = math.pi * (0.0 + 1.35 * i / 11)
        fill(w, P(330 - 46 + 46 * math.cos(g), 545 - 60 - 46 * math.sin(g), -60), Z, P(-math.sin(g), -math.cos(g), 0), (15, 15, 21), HER, "a hook", 424, 1172)
    for e in (-1, 1):
        for i in range(8):
            for j in range(21):
                q = P(e * (A + 22 + 40 * i), -B + 55 + 57 * j, -330 - 36 * i)
                panel = 1 < i < 6 and j % 10 not in (0, 9, 10)
                fill(w, q, P(0.9 * e, 0, 1), UP, (50, 4 if panel else 6, 54), W.BLUE if panel and (i + j) % 4 == 0 else WOOD, "the doors", 424, 1172)
        for q in W.fibonacci(20):
            fill(w, P(e * (A + 270), -40, -620) + q * 32, q, W.tangent_pair(q)[0], (24, 11, 24), HER, "the doors", 424, 1172)
    c = P(-300, -610, -640)                                                  # and there is a dog, and he is sitting very nicely
    f = W.unit(P(0.25, 0, -1))
    s = np.cross(UP, f)
    for q in W.fibonacci(170):
        v = s * q[0] * 128 + UP * q[1] * 200 + f * q[2] * 118
        v = v * (1 - 0.18 * q[1])
        fill(w, c + UP * 190 + v, s * q[0] / 128 + UP * q[1] / 200 + f * q[2] / 118, UP, (44, 19, 46), W.BLUE if q[2] > 0.55 else DOG, "a dog", 424, 1172)
    hd = c + UP * 470 + f * 20
    for q in W.fibonacci(130):
        fill(w, hd + s * q[0] * 132 + UP * q[1] * 116 + f * q[2] * 126, s * q[0] + UP * q[1] + f * q[2], UP, (40, 15, 42), DOG, "his face", 424, 1172)
    for q in W.fibonacci(60):
        fill(w, hd + f * 128 - UP * 30 + s * q[0] * 66 + UP * q[1] * 52 + f * q[2] * 72, s * q[0] + UP * q[1] + f * q[2], UP, (31, 13, 31), W.BLUE, "his face", 424, 1172)
    for q in W.fibonacci(12):
        fill(w, hd + f * 208 - UP * 8 + q * 25, q, W.tangent_pair(q)[0], (21, 10, 21), HER, "his face", 424, 1172)
    for e in (-1, 1):
        for i in range(6):
            fill(w, hd + s * e * (128 + 14 * i) + UP * (86 - 44 * i) + f * 14, s * e + UP * 0.3, UP - s * e * 0.3, (78 - 6 * abs(i - 3), 22, 43), HER if i > 4 else DOG, "his face", 424, 1172)
        for m in range(2):                                                   # he has got his glasses on
            r = 40
            for i in range(10):
                g = math.tau * i / 10
                fill(w, hd + f * 136 + s * (e * 54 + r * math.cos(g)) + UP * (38 + r * math.sin(g)), f, s * -math.sin(g) + UP * math.cos(g), (12, 18, 23), HER, "his face", 424, 1172)
        for i in range(3):
            fill(w, c + f * (96 + 30 * i) + s * 74 * e + UP * 22, UP, f, (58, 38 - 6 * i, 28), DOG, "a dog", 424, 1172)
        tube(w, [c + UP * 310 + s * 104 * e + f * 40, c + UP * 230 + s * 190 * e + f * 120, c + UP * 262 + s * 226 * e + f * 214], [36, 32, 27], DOG, "his paws", 8, 34, None)
    for e in (-1, 1):                                                        # and when she came back he was reading the news
        for i in range(5):
            for j in range(7):
                q = c + UP * (120 + 42 * j) + s * e * (22 + 44 * i) + f * (232 - 15 * i)
                line = j % 3 != 1 or i == 0
                fill(w, q, f + s * 0.33 * e, UP, (40, 9, 38), W.BLUE if line else HER, "the news", 424, 1172)
    hc = P(420, -610, -720)                                                  # it is a lady
    hf = W.unit(P(-0.75, 0, -0.55))
    man(w, hc, UP, hf, HER, 2.5, ((1.1, 0.7), (0.9, 1.1)), 0.4, part="old Mother Hubbard")
    for m in range(6):
        r = 160 - 18 * m
        n = round(math.tau * r / 42)
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, hc + UP * (34 + 41 * m) + v * r, v + UP * 0.42, UP - v * 0.42, (math.tau * r / n * 0.92, 18, 41), W.BLUE if m == 0 else HER, "old Mother Hubbard", 424, 1172)
    for i in range(12):
        g = math.tau * i / 12
        s2 = np.cross(UP, hf)
        v = s2 * math.cos(g) + UP * math.sin(g)
        fill(w, hc + UP * 455 - hf * 30 + v * 92, v + hf * 0.5, np.cross(hf, v), (62, 11, 44), W.BLUE, "old Mother Hubbard", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the news", "his paws", "his face", "a dog", "limb", "old Mother Hubbard", "a hook", "a shelf", "the doors", "a cupboard")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 0, -1168], [0, 0, 0], 122),
    "dog": eye([-160, -260, -1130], [-300, -260, -640], 88),
    "her": eye([160, -200, -1140], [380, -260, -720], 92),
    "side": eye([-1080, 260, -420], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Bones", "membrane": "Washing", "cytoplasm": ("Bone", "even"), "sky": "Wizards"}
FLORA = [
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Space", 4), ("Toucan", "Charge", 4), ("Paradisaea", "Mass", 4), ("Peafowl", "Time", 4), ("Casuarius", "Mass", 2))]
HIVES = []
