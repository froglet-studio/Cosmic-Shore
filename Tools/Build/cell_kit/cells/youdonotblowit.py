"""You do not blow it. You hum.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youdonotblowit"
SEED = 3005
NAME = "It Is Only a Pipe With a Bit of Paper In"
DESCRIPTION = "I got it in a cracker, and it did not work. I blew and I blew. And my grandad took it off me and he played the whole of the news. You do not blow it! You hum. You have to put the noise in yourself. And there is a little round window on the top, and there is a bit of paper in it as thin as the skin on milk, and when you hum then the paper gets very excited. And it buzzes. That is all that it does. It is not playing anything, it is only joining in. So it is still you, only with a hat on. If you put your finger over the window then it is just an ordinary person humming in a pipe. And if you have got a cold then so has it. He says that you can do it with a comb. There were nine of them at my birthday, and my mum went and stood in the garden. Anybody can play it. You can already play every song that you know."
SUBJECT = "a kazoo cut open, its waxed paper membrane in a round turret buzzing with the voice, humming, mirliton"
ORIGIN = {
    "maker": "a cracker, and my grandad",
    "today": "he is doing the whole of the news",
    "needs": "my mum to come back in from the garden",
}
PIPE, HUM, PAPER = W.TEAMS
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
    F = W.unit(P(-1.0, 0.16, -0.18))                                         # along it, to where the noise comes out
    S = W.unit(np.cross(F, UP))
    V = np.cross(S, F)
    n = 26
    for m in range(37):                                                      # it is only a pipe
        x = -930 + 52.0 * m
        u = (m / 36)
        r = 470 + 130 * math.sin(math.pi * min(1, u * 1.12)) ** 0.8 - 200 * max(0, u - 0.55) / 0.45
        flat = 1.0 - 0.50 * max(0, (0.22 - u) / 0.22)
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            o = S * math.cos(g) + V * math.sin(g) * flat
            hole = math.hypot(x, r * math.cos(g)) < 330 and math.sin(g) > 0
            cut = -0.62 < g - 1.5 * math.pi + 0.0 < 0.0 and False
            face = o @ W.unit(P(-0.1, 0.05, -1))
            if hole or (face > 0.42 and abs(x) < 640):                       # with a piece taken out so that you can look
                continue
            fill(w, F * x + o * r, S * math.cos(g) + V * math.sin(g) / flat, F, (math.tau * r / n * 0.91, 7.2, 48), W.BLUE if m in (0, 36) or i % 13 == 6 else PIPE, "pipe", 424, 1172)
    for m in range(5):                                                       # there is a little round window on the top
        r = 356 + (16 if m == 4 else 0)
        c = 40
        for i in range(c):
            g = math.tau * i / c
            o = F * math.cos(g) + S * math.sin(g)
            fill(w, V * (520 + 47 * m) + o * r, o, V, (math.tau * r / c * 0.9, 34 if m == 4 else 18, 43), HUM if m == 4 else PIPE, "window", 424, 1172)
    for k in range(5):                                                       # and there is a bit of paper, and it is very excited
        for m in range(7):
            r = 30 + 47 * m
            c = max(6, round(math.tau * r / 50))
            for i in range(c):
                g = math.tau * (i + 0.5 * (m % 2)) / c
                o = F * math.cos(g) + S * math.sin(g)
                a = (k - 2) * 38 * math.cos(math.pi / 2 * r / 345) * math.cos(0.0)
                if k != 2 and (i + m + k) % 3:
                    continue
                fill(w, V * (640 + a) + o * r, V, o, (math.tau * r / c * 0.88, 9, 43), PAPER if k in (0, 2, 4) else W.BLUE, "paper", 424, 1172)
    mouth = -F * 880                                                         # you have to put the noise in yourself
    for e in (-1, 1):
        pts = [mouth + S * 560 * math.cos(g) + V * e * (30 + 270 * math.sin(g) - (44 if e > 0 and abs(math.cos(g)) < 0.15 else 0)) - F * 20 * math.sin(g) for g in [math.pi * i / 10 for i in range(11)]]
        tube(w, pts, [26 + 74 * math.sin(math.pi * i / 10) ** 0.7 for i in range(11)], HUM, "lips", 12, 46, lambda u, g: W.BLUE if math.sin(g) > 0.93 else HUM)
    for k in range(5):                                                       # that is the hum, going in
        for i in range(-13, 14):
            x = 0
            t = (i + 13) / 26
            c = -F * 880 + F * 1740 * t
            y = 500 * math.sin(t * math.tau * 1.0 + k * 0.42)
            z = 520 * math.cos(t * math.tau * 1.0 + k * 0.42)
            if np.linalg.norm(c + V * y + S * z) > 1160 or math.hypot(y, z) < 380:
                continue
            fill(w, c + (V * y + S * z) * (0.86 - 0.05 * k), V * y + S * z, F * 1740 + (V * z - S * y) * math.tau, (24, 14, 62), HUM, "hum", 424, 1172)
    NOTE = ("...##", "...##", "...#.", "...#.", ".###.", "####.", ".##..")
    for k in range(9):                                                       # it comes out with a hat on
        t = k / 8
        c = F * (1000 - 40 * k) + V * (120 + 90 * k) + S * (180 * math.sin(k * 1.4))
        c = c / np.linalg.norm(c) * (1040 + 40 * (k % 2))
        for a, row in enumerate(NOTE):
            for b, ch in enumerate(row):
                if ch == "#":
                    fill(w, c + X * 22 * (b - 2) + UP * 22 * (3 - a), Z, UP, (20, 20, 20), PAPER, "news", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "paper", "lips", "window", "hum", "pipe", "news")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 330, -1090], [0, 60, 0], 114),
    "window": eye([-220, 1100, -330], [0, 420, 0], 104),
    "lips": eye([860, 420, -760], [260, 40, 0], 104),
    "out": eye([-1090, -160, -300], [0, 40, 0], 108),
}
PARTS = {"nucleus": "Tuba", "membrane": "Score", "cytoplasm": ("Note", "streams"), "sky": "Grooves"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Time", 4), ("Hornet", "Mass", 4), ("Grasshopper", "Charge", 4), ("Zebra", "Space", 2), ("PeacockSpider", "Space", 4))]
HIVES = []
