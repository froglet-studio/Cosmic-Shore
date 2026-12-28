"""It is getting bigger, and nobody has told her.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onemorebreath"
SEED = 2955
NAME = "It Was Pink Because That Was All He Had"
DESCRIPTION = "He was supposed to be doing the sums, he was not supposed to be making gum. He only did it at dinner time. And he mixed it up, and he blew, and it did a bubble. And he did it again the next day and it would not. It took him four months to get back to where he had been by accident. And he needed a colour, and there was only one on the shelf, and it was pink, so it has been pink ever since, all over the world, because of that shelf. You go slowly. You have to get your tongue in the middle, and then you breathe. It is thinner and it is thinner. You can see right through it now. There is a cat watching."
SUBJECT = "A bubble gum bubble blown from a mouth about to pop, Walter Diemer, an accountant who invented pink bubble gum in 1928, thin elastic film"
ORIGIN = {
    "maker": "a man who should have been doing the sums, and the only colour on the shelf",
    "today": "it is as big as her head, and she has gone cross eyed",
    "needs": "the cat to stay where it is",
}
WALL, GUM, GIRL = W.TEAMS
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
    for i in range(17):                                                      # the bubble. It is thin, so there is hardly any of it
        la = math.pi * ((i + 0.5) / 17 - 0.5)
        n = max(4, round(math.tau * 466 * math.cos(la) / 62))
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n + 0.5 * math.sin(3 * la)
            d = np.array([math.sin(la), math.cos(la) * math.cos(g), math.cos(la) * math.sin(g)])
            v = math.sin(2.6 * d[1] + 2.1 * d[2] + 1.4 * math.sin(3 * d[0]))
            if v < 0.22 and i < 14 and i > 1:
                continue
            shine = d @ W.unit(np.array([0.25, 0.62, -0.74])) > 0.95
            fill(w, d * 466, d, np.array([-0.0, -math.sin(g), math.cos(g)]), (math.pi * 466 / 17 * 0.86, 11, math.tau * 466 * math.cos(la) / n * 0.88), W.BLUE if shine else GUM, "bubble", 440)
    h = np.array([-790.0, 40.0, 0.0])                                        # her. She is holding her breath, except that she is not
    for i in range(15):
        la = math.pi * ((i + 0.5) / 15 - 0.5)
        n = max(5, round(math.tau * 268 * math.cos(la) / 52))
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            d = np.array([math.cos(la) * math.cos(g), math.sin(la), math.cos(la) * math.sin(g)])
            s = np.array([246, 286, 252.0])
            hairy = d[1] > 0.52 or d[0] < -0.12 and d[1] > -0.62
            p = h + d * s * (1.07 if hairy else 1.0)
            fill(w, p, d / s, np.cross(d, UP), (math.pi * 268 / 15 * 0.88, 17, math.tau * 262 * math.cos(la) / n * 0.88), GUM if hairy else GIRL, "hair" if hairy else "face", 478, 1160)
    for m in range(4):                                                       # it is in her lips
        ring(w, h + np.array([252.0 + 20 * m, -78, 0]), X, (66, 58, 44, 30)[m], (11, 10, 8, 6)[m], (17, 21), GUM if m < 2 else W.BLUE, "lips")
    for e in (-1, 1):
        a = W.unit(np.array([0.80, 0.24, 0.52 * e]))
        s = W.unit(np.cross(UP, a))
        u = np.cross(a, s)
        c = h + a * np.array([246, 286, 252.0]) * 1.03
        for r, m, dom, off in ((54.0, 11, W.BLUE, 0), (24.0, 6, WALL, -18.0 * e)):
            for i in range(m):
                g = math.tau * i / m
                o = s * math.cos(g) + u * math.sin(g)
                fill(w, c + o * r + s * off * (1 if s[2] * e > 0 else -1) + a * (13 if r < 40 else 0), a, o, (math.tau * r / m * 0.86, 15, 22), dom, "eye", 455, 1160)
        for i in range(5):
            fill(w, c + u * (88 - 5 * (i - 2) ** 2) + s * 26 * (i - 2) + a * 8, a, s, (16, 15, 25), GUM, "eyebrow", 455, 1160)
        T.limb(w, [h + np.array([-90.0, 40, 262.0 * e]), h + np.array([-120.0, 60, 372.0 * e]), h + np.array([-90.0, -90, 470.0 * e]), h + np.array([-50.0, -260, 470.0 * e])], 46, GUM, 40, lambda t: 0.7 + 0.9 * t - 0.9 * t * t)
        ring(w, h + np.array([-108.0, 52, 300.0 * e]), Z, 52, 9, (17, 26), WALL, "bobble", 0.0)
    for q in W.fibonacci(18):
        if q[0] > -0.3:
            fill(w, h + np.array([262.0, 10, 0]) + q * np.array([34, 28, 28.0]), q, W.tangent_pair(q)[0], (22, 11, 22), GIRL, "nose", 455, 1160)
    for m in range(6):                                                       # her neck, and her school jumper
        r = (112, 116, 190, 250, 282, 296)[m]
        ring(w, h + np.array([-20.0 + 14 * m, -300 - 48.0 * m, 0]), UP, r, round(math.tau * r / 54), (17, 43), GIRL if m < 2 else WALL if m != 4 else GUM, "jumper", tilt=0.0 if m < 2 or m > 3 else 0.7)
    c = np.array([800.0, -250.0, 40.0])                                       # the window sill, and who is on it
    for i in range(-4, 5):
        for j in range(-6, 7):
            fill(w, c + np.array([50.0 * i, -14, 58.0 * j]), UP, X, (54, 24, 46), WALL if (i + j) % 6 else W.BLUE, "sill")
    for m in range(9):
        for z in (-350.0, 0.0, 350.0):
            fill(w, np.array([950.0 - 0.00025 * (62.0 * m - 180) ** 2, -200 + 62.0 * m, 40 + z]), X, UP, (38, 24, 56), WALL, "frame")
    for z in range(-5, 6):
        for y in (-200.0, 90.0, 380.0):
            fill(w, np.array([950.0 - 0.00025 * (y - 20) ** 2, y, 40 + 64.0 * z]), X, Z, (38, 24, 57), WALL, "frame")
    tube(w, [c + np.array([40.0, 30, 90]), c + np.array([30.0, 110, 60]), c + np.array([-20.0, 200, 20])], (92, 88, 64), GIRL, "cat", 12, 40.0, bands=lambda u, g: GIRL if int(u * 5) % 2 else WALL)
    k = c + np.array([-60.0, 288, -10])
    for q in W.fibonacci(70):
        fill(w, k + q * np.array([68, 62, 74.0]), q, W.tangent_pair(q)[0], (28, 14, 28), GIRL if abs(q[2]) < 0.75 else WALL, "cat")
    for e in (-1, 1):
        for m in range(3):
            fill(w, k + np.array([0.0, 66 + 19 * m, e * (42 + 3 * m)]), X, UP, (40 - 13 * m, 13, 17), GIRL, "cat ear")
        fill(w, k + np.array([-66.0, 12, e * 28.0]), X, UP, (18, 13, 24), W.BLUE, "cat eye")
        T.limb(w, [c + np.array([-30.0, 110, e * 50]), c + np.array([-60.0, 60, e * 52]), c + np.array([-66.0, 14, e * 52])], 19, GIRL, 28)
    T.limb(w, [c + np.array([-50.0, 150, -70]), c + np.array([-150.0, 190, -110]), c + np.array([-236.0, 230, -96])], 19, GIRL, 28)   # it only wants to see
    for m in range(3):
        fill(w, c + np.array([-268.0, 228 + 15.0 * (m - 1), -92]), Z, X, (6, 8, 34), W.BLUE, "claw", 468)
    tube(w, [c + np.array([90.0, 10, 150]), c + np.array([70.0, 10, 260]), c + np.array([-10.0, -60, 300]), c + np.array([-20.0, -190, 280])], (24, 22, 19, 13), GIRL, "tail", 7, 34.0)
    for i in range(-14, 15):                                                 # the floor of the sweet shop
        for j in range(-15, 16):
            x, z = 62.0 * i, 62.0 * j
            fill(w, np.array([x, -735.0, z]), UP, X, (58, 16, 58), WALL if (i + j) % 2 else GUM, "floor", 480, 1130)
    for i in range(44):
        g, r = i * W.GOLDEN, 200 + 640 * ((i * 0.7549) % 1)
        c = np.array([r * math.sin(g), -678.0, -r * math.cos(g)])
        if c[0] < -430 and abs(c[2]) < 330:
            continue
        for q in W.fibonacci(16):
            fill(w, c + q * 42, q, W.tangent_pair(q)[0], (28, 13, 28), (GUM, GIRL, W.BLUE, GIRL)[i % 4], "gum ball", 480, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "eyebrow", "lips", "nose", "cat eye", "claw", "cat ear", "cat", "bubble", "bobble", "limb", "hair", "face", "tail", "jumper", "gum ball", "sill", "frame", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -10, 0], 116),
    "her": eye([-260, 220, -1080], [-640, 40, -60], 92),
    "cat": eye([520, 60, -980], [700, -30, 0], 84),
    "floor": eye([-320, -500, 960], [120, -300, 0], 104),
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Beads", "cytoplasm": ("Bubbles", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Butterfly", "Time", 4), ("Ladybird", "Mass", 3), ("Beetle", "Time", 3), ("Moth", "Space", 3))]
HIVES = []
