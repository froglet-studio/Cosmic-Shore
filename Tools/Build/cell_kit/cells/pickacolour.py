"""It says that you are going to marry a frog.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "pickacolour"
SEED = 2967
NAME = "Pick a Colour"
DESCRIPTION = "You have got to pick a colour. And she does the letters, R, E, D, and it opens one way and then it opens the other way, like a beak, like four beaks. And then you have to pick a number. And she does that. And then you have to pick another one, and that is the one, that is your one, and she lifts up the flap and it says what is going to happen. It is only a bit of paper. She folded it in Geography. All the corners go into the middle, and then you turn it over and all the corners go into the middle again. She wrote them herself. There are eight. I have had that one about the frog three times. And I said, have you got any good ones? And she said, they are all true."
SUBJECT = "A paper fortune teller, cootie catcher or salt cellar, folded origami with four beaks, colours, numbers and flaps, playground game"
ORIGIN = {
    "maker": "a girl who should have been doing Geography",
    "today": "somebody has picked blue, and it is going to be the frog again",
    "needs": "both of her hands, and somebody who believes it",
}
MINT, PLUM, SKIN = W.TEAMS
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

BOTTOM = np.array([0.0, -640.0, 0.0])
TIP = [np.array([690.0 * a, 430.0, 690.0 * b]) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
DIP = [np.array([610.0 * a, -40.0, 610.0 * b]) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]   # between one beak and the next one


def sheet(w, a, b, c, dom, part, size=50.0, thick=16.0, near=440.0, gap=None):
    """A flat bit of folded paper, with three corners."""
    n = W.unit(np.cross(b - a, c - a))
    y = W.unit((b + c) / 2 - a)
    x = np.cross(n, y)
    P = [(0.0, 0.0), ((b - a) @ x, (b - a) @ y), ((c - a) @ x, (c - a) @ y)]
    top = max(p[1] for p in P)
    rows = max(1, round(top / size))
    for r in range(rows):
        v = top * (r + 0.5) / rows
        cut = []
        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
            if (ay - v) * (by - v) < 0:
                cut.append(ax + (bx - ax) * (v - ay) / (by - ay))
        if len(cut) < 2:
            continue
        lo, hi = min(cut) + 7, max(cut) - 7
        if hi - lo < 12:
            continue
        m = max(1, round((hi - lo) / 62))
        for i in range(m):
            u = lo + (hi - lo) * (i + 0.5) / m
            d = dom((u - lo) / (hi - lo), v / top) if callable(dom) else dom
            fill(w, a + x * u + y * v, n, x, (top / rows * 0.88, thick, (hi - lo) / m * 0.92), d, part, near, 1170)


def build(w):
    look = (MINT, PLUM, MINT, PLUM)
    for k in range(4):                                                       # four beaks. Each of them is a square, folded down the middle
        t = TIP[k]
        for v in (DIP[k], DIP[(k + 3) % 4]):
            sheet(w, BOTTOM, t, v, look[k], "outside", 50.0)
            m = (t + v) / 2                                                  # and there is another layer, on the inside
            sheet(w, t * 0.965, t * 0.30 + v * 0.62 + UP * 30, t * 0.42 + UP * 330, W.BLUE if v is DIP[k] else look[(k + 1) % 4], "inside", 40.0, 14.0)
        for i in range(15):                                                  # the fold
            u = (i + 0.5) / 15
            p = BOTTOM + (t - BOTTOM) * u
            o = W.unit(p + UP * 200)
            fill(w, p + o * 16, o, t - BOTTOM, (19, 15, 88), W.BLUE, "fold", 440, 1172)
        c = (BOTTOM + t * 1.55 + DIP[(k + 3) % 4] * 1.2) / 3.75              # how many it is
        n = W.unit(np.cross(t - BOTTOM, DIP[(k + 3) % 4] - BOTTOM))
        n = n if n @ c > 0 else -n
        x = W.unit(np.cross(UP, n))
        y = np.cross(n, x)
        for i in range((3, 5, 2, 8)[k]):
            g = i * W.GOLDEN
            q = c * 1.10 + n * 24 + (x * math.cos(g) + y * math.sin(g)) * 44 * math.sqrt(i)
            for a in range(6):
                h = math.tau * a / 6
                fill(w, q + (x * math.cos(h) + y * math.sin(h)) * 16, n, x * math.cos(h) + y * math.sin(h), (17, 13, 17), SKIN, "spots", 440, 1172)
    P = lambda a, b, c: np.array([a, b, c], float)                           # her fingers. There is one in every pocket
    for k in range(4):
        t = TIP[k]
        s = 1 if t[0] > 0 else -1
        tube(w, [P(980 * s, -560, t[2] * 0.10), P(860 * s, -430, t[2] * 0.36), P(t[0] * 1.12, -150, t[2] * 0.80), P(t[0] * 1.07, 90, t[2] * 1.0)], (62, 68, 60, 42), SKIN, "finger", 11, 38.0, lambda u, g: W.BLUE if u > 2.6 and math.sin(g) > 0.5 else SKIN)
    for s in (-1, 1):                                                        # and the rest of her hands
        tube(w, [P(700 * s, -900, 40), P(800 * s, -760, 20), P(900 * s, -590, 0)], (84, 100, 112), SKIN, "hand", 16, 42.0, lambda u, g: SKIN if u > 0.45 else PLUM)
        for m in range(3):
            tube(w, [P(900 * s, -640, 80 * (m - 1)), P(780 * s, -700, 90 * (m - 1)), P(640 * s, -690, 84 * (m - 1))], (44, 46, 40), SKIN, "hand", 8, 36.0)
    f = P(0, 545, -330)                                                      # it is the frog
    for q in W.fibonacci(120):
        p = f + np.array([q[0] * 150, q[1] * 96, q[2] * 120])
        n = np.array([q[0] / 150, q[1] / 96, q[2] / 120])
        fill(w, p, n, np.cross(n, UP) + 0.01 * X, (36, 15, 36), MINT if q[1] > -0.35 else W.BLUE, "frog", 440, 1172)
    for e in (-1, 1):
        c = f + P(82 * e, 104, -52)
        for q in W.fibonacci(26):
            fill(w, c + q * 42, q, W.tangent_pair(q)[0], (23, 12, 23), PLUM if q @ W.unit(P(0.2 * e, 0.2, -1)) > 0.72 else W.BLUE if q[2] < -0.2 else MINT, "frog's eye", 440, 1172)
        T.limb(w, [f + P(130 * e, -30, 40), f + P(230 * e, 40, 60), f + P(200 * e, -86, -20), f + P(262 * e, -92, -70)], 24, MINT, 30)
        T.limb(w, [f + P(84 * e, -50, -90), f + P(104 * e, -90, -150), f + P(140 * e, -96, -196)], 16, MINT, 26)
        for m in range(3):                                                   # it has got a veil on, and flowers
            pass
    for i in range(11):
        u = (i - 5) / 5
        fill(w, f + P(112 * u, -14 + 26 * u * u, -124 + 44 * u * u), P(0.7 * u, 0, -1), X + UP * 0.45 * u, (13, 13, 20), PLUM, "smile", 440, 1172)
    for m in range(7):                                                       # and a crown
        g = math.tau * m / 7
        for i in range(2):
            fill(w, f + P(44 * math.cos(g), 122 + 26 * i, 20 + 44 * math.sin(g)), P(math.cos(g), 0, math.sin(g)), UP, (32 - 14 * i, 11, 24), SKIN, "crown", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "smile", "frog's eye", "crown", "frog", "limb", "spots", "finger", "fold", "outside", "inside", "hand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 200, -1160], [0, -30, 0], 114),
    "frog": eye([170, 640, -930], [0, 500, -300], 84),
    "over": eye([-640, 860, -480], [60, 0, 0], 104),
    "under": eye([820, -480, -760], [-80, -160, 0], 104),
}
PARTS = {"nucleus": "Trampoline", "membrane": "Script", "cytoplasm": ("Waterside", "even"), "sky": "Reedtip"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Butterfly", "Time", 4), ("Swift", "Space", 3), ("Bee", "Mass", 3))]
HIVES = []
