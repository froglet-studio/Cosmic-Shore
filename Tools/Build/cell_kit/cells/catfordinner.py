"""There were thirteen of them for dinner, and that will not do.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "catfordinner"
SEED = 2946
NAME = "He Has His Own Napkin"
DESCRIPTION = "If there are thirteen of you for dinner then somebody is going to die, and it is the one who gets up first. A man said that was silly, and he got up first. And, well. So after that the hotel did not like to have thirteen. They used to send a waiter to sit down with you, but nobody wanted to talk in front of a waiter. So they had a cat made. He is wooden, and he is black, and he is as big as a dog. And if there are thirteen of you, he comes in, and he has a chair, and they tie a napkin on him, and he has the soup, and the fish, and all of it. They take it away again. He has never said a word."
SUBJECT = "Kaspar the cat at the Savoy Hotel, a carved black cat by Basil Ionides seated as the fourteenth guest when a dinner party numbers thirteen"
ORIGIN = {
    "maker": "a hotel that did not want any trouble, and a man with a chisel",
    "today": "there are thirteen for dinner, so he has been sent for",
    "needs": "somebody to tie his napkin on",
}
CLOTH, CAT, PEOPLE = W.TEAMS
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
    for m in range(9):                                                       # he is all one shape, and he has got grooves in
        la = -0.92 + 0.235 * m
        c, y = math.cos(la), math.sin(la)
        n = max(10, round(math.tau * 470 * c / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([c * math.sin(g), y, -c * math.cos(g)])
            if m % 3 == 2 and abs(math.sin(g / 2)) > 0.30:
                continue
            if abs(math.atan2(o[0], -o[2])) < 0.52 and 1 < m < 8:
                continue
            fill(w, o * (452 + 10 * (m % 2)), o, np.cross(np.cross(UP, o), o), (math.tau * 452 * c / n * 0.88, 18, 96), CAT, "cat", 430)
    head = np.array([0.0, 690.0, -60.0])
    for q in W.fibonacci(230):                                               # a proper one, with cheeks
        s = np.array([196, 158, 168.0])
        n = W.unit(q / s)
        eye_ = abs(abs(q[0]) - 0.42) < 0.17 and abs(q[1] - 0.12) < 0.16 and q[2] < 0
        if not eye_:
            fill(w, head + q * s, n, W.tangent_pair(n)[0], (42, 17, 42), CAT, "head")
    for e in (-1, 1):
        for m in range(5):
            for j in range(-2, 3):
                half = 92 * (1 - m / 5.2)
                if abs(j) * 36 <= half:
                    fill(w, head + np.array([e * (112 + 9 * m) + 36.0 * j, 150.0 + 36 * m - 5 * abs(j), -10.0]), -Z, UP, (34, 24, 33), CAT, "ear")
        for i in range(5):                                                   # his eyes are nearly shut. He has heard it all before
            g = (i - 2) * 0.32
            fill(w, head + np.array([e * 80 + 74 * math.sin(g), 22 + 20 * math.cos(g), -166.0]), -Z, X * math.cos(g) - UP * math.sin(g) * 0.4, (15, 16, 24), PEOPLE, "eye")
        for i in range(3):
            T.limb(w, [head + np.array([e * 88.0, -34 - 16 * i, -166]), head + np.array([e * 190.0, -26 - 30 * i, -190]), head + np.array([e * 300.0, -10 - 46 * i, -176])], 5, W.BLUE, 48)
    fill(w, head + np.array([0.0, -26, -176]), -Z, UP, (30, 18, 22), PEOPLE, "eye")
    ring(w, UP * 520 - Z * 40, UP, 178, 20, (30, 44), PEOPLE, "napkin", tilt=0.3)
    for m in range(7):                                                       # the napkin, and it is tied at the back, and it hangs down
        for j in range(-3, 4):
            half = 176 * (1 - m / 7.4)
            if abs(j) * 50 <= half:
                p = np.array([50.0 * j, 470.0 - 56 * m, 0.0])
                z = -math.sqrt(max(0.0, 512.0 ** 2 - min(p[1], 500) ** 2 - p[0] ** 2)) if abs(p[1]) < 500 else -220.0
                z = min(z, -215.0 - 40 * m)
                n = W.unit(np.array([p[0] * 0.6, max(0.0, p[1]) * 0.8, z]))
                fill(w, np.array([p[0], p[1], z - 16]), n, np.cross(n, X), (47, 13, 53), PEOPLE if (m + j) % 2 else W.BLUE, "napkin")
    for e in (-1, 1):
        for m in range(5):
            fill(w, np.array([e * (60.0 + 34 * m), 535 + 13.0 * m * (1 if m < 4 else 0.6), 170.0]), Z, X, (40 + 15 * m, 14, 32), PEOPLE, "napkin")
    tube(w, [(330, -400, 260), (640, -390, 330), (850, -120, 220), (820, 230, 120), (620, 400, 60), (470, 280, 20)], (62, 58, 52, 46, 40, 26), CAT, "tail", 9, 48.0)
    for i in range(-18, 19):                                                 # the table goes round. There is a place in it for him
        for j in range(-18, 19):
            x, z = 60.0 * i, 60.0 * j
            r = math.hypot(x, z)
            if 560 < r < 930:
                fill(w, np.array([x, -475.0, z]), UP, X, (56, 17, 56), CLOTH if (i + j) % 9 else W.BLUE, "table")
    for r in (548.0, 940.0):
        n = round(math.tau * r / 58)
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.sin(g), 0, -math.cos(g)])
            for m in range(3):
                fill(w, o * (r + (10 + 8 * m) * math.sin(7 * g * 3) * (1 if r > 600 else 0.4)) + UP * (-512 - 56.0 * m), o, UP, (52, 11, 52), CLOTH if m < 2 else W.BLUE, "cloth")
    for k in range(14):                                                      # thirteen, and there is his plate
        g = math.tau * k / 14
        o, t = np.array([math.sin(g), 0, -math.cos(g)]), np.array([math.cos(g), 0, math.sin(g)])
        c = o * 750 - UP * 452
        for r, n in ((26.0, 5), (62.0, 10)):
            ring(w, c + UP * (4 + 0.14 * r), UP, r, n, (40, 9), W.BLUE if r > 50 else PEOPLE, "plate", tilt=5.0)
        for s in (-1, 1):
            fill(w, c + t * s * 96, UP, o, (11, 9, 92), PEOPLE, "fork")
        T.limb(w, [c - o * 98 + t * 50, c - o * 98 + t * 50 + UP * 74], 6, CLOTH, 34)
        ring(w, c - o * 98 + t * 50 + UP * 104, UP, 24, 7, (8, 44), CLOTH, "glass")
        if k == 0:
            continue
        c = o * 1030 - UP * 520                                               # everybody else
        if not fits(c + UP * 120, 480, 1140):
            c = o * 1005 - UP * 520
        T.limb(w, [c, c + UP * 90 - o * 6, c + UP * 170 - o * 14], 44, PEOPLE if k % 3 else CAT, 42)
        for q in W.fibonacci(26):
            fill(w, c + UP * 232 - o * 20 + q * 38, q, W.tangent_pair(q)[0], (24, 12, 24), PEOPLE if q @ o < 0.35 else CAT if k % 2 else CLOTH, "face")
        for s in (-1, 1):
            T.limb(w, [c + UP * 160 + t * s * 52, c + UP * 100 + t * s * 72 - o * 70, c + UP * 92 + t * s * 60 - o * 128], 15, PEOPLE if k % 3 else CAT, 40)
    for k in range(9):                                                       # it is that sort of hotel. It has got fans on the wall
        g = math.pi * (0.10 + 0.80 * k / 8)
        o, t = np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)])
        for i in range(-3, 4):
            a = 0.29 * i
            d = UP * math.cos(a) + t * math.sin(a)
            for m in range(6 - abs(i) // 2):
                p = o * 1000 - UP * 80 + d * (90 + 62.0 * m)
                rr = math.sqrt(max(1.0, 1110.0 ** 2 - p[1] ** 2))
                p = W.unit(np.array([p[0], 0, p[2]])) * min(rr, 1000.0) + UP * p[1]
                fill(w, p, o, d, (20 + 9 * m, 13, 56), CLOTH if (i + m) % 2 else PEOPLE if m == 5 - abs(i) // 2 else CLOTH, "wall")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "head", "ear", "napkin", "cat", "tail", "fork", "plate", "glass", "face", "limb", "table", "cloth", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, 90, 0], 114),
    "face": eye([-260, 560, -940], [10, 640, -60], 84),
    "place": eye([330, -160, -1100], [-60, -440, -760], 90),
    "guests": eye([-820, 60, 760], [260, -380, 300], 104),
}
PARTS = {"nucleus": "Shields", "membrane": "Notsomuchmustard", "cytoplasm": ("Spoon", "even"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Time", 4), ("Parthenope", "Charge", 4), ("Amphiprion", "Mass", 4), ("HorseshoeCrab", "Space", 4), ("SpiderCrab", "Time", 4))]
HIVES = []
