"""It is some flowers and you had better not smell them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shesaidthatitwasalrightforher"
SEED = 3342
NAME = "He Grew Her Next to the Purple One"
DESCRIPTION = "There is a garden, and you can only see it from one window. And there is a marble thing in the middle, all broken, and it has still got water in it. And there is a bush, and it has got purple flowers all over it like jewels, and it is so bright that it lights up the wall. And there is an old man who goes round it with gloves on, and he has got a thing over his mouth. And he never touches any of them. And then he says, you do that one, and his daughter comes out. And she puts her arms round it. And she says, hello, sister. And she has not got any gloves on. And there was a student upstairs. And he threw her a bunch of flowers down, and she caught it, and he thought that they went brown, but it was a long way. And a butterfly flew round her head, and she was so pleased, and it fell on the floor. And she said, oh, not again. And he went down there every day. And they talked. And she would never let him touch her hand, and once she did, and it left a mark, with four fingers and a thumb. And one morning he had got a spider in his room, and he breathed on it. And it stopped. And somebody gave him a little silver bottle, and he said, this will make you both better. And she had it first. And she was made of it, all the way through. So it did."
SUBJECT = "Rappaccini's Daughter by Hawthorne: Beatrice, raised among poisonous plants in a Padua garden, embraces the shrub with purple gem-like flowers beside the broken marble fountain, her father in mask and gloves"
ORIGIN = {
    "maker": "an old man with gloves on",
    "today": "there is a butterfly on the ground",
    "needs": "somebody to have told her",
}
STONE, LEAF, BLOOM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    for h in range(8):                                                        # it has still got water in it
        R = (330, 250, 130, 78, 74, 110, 230, 360)[h]; y = -905 + 50 * h; k = max(8, round(math.tau * R / 70)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.8 if h < 2 else -0.9 if h > 5 else 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * (0.8 if h > 5 else -0.8 if h < 2 else 0), (math.tau * R / k * 0.92, 28, 62 if h not in (0, 7) else 90), W.BLUE if h in (2, 5) else STONE, "a marble thing in the middle all broken", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)]) if not (h == 7 and i in (9, 10, 11, 12, 20))]
    for i in range(22): a = math.tau * i / 22; [fill(w, P(math.cos(a) * (470 + 22 * m), 60 - 84 * m - 7 * m * m, math.sin(a) * (470 + 22 * m)), P(math.cos(a), 0.2, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.26, (14, 12, 62), W.BLUE, "it has still got water in it", 446, 1130) for m in range(5) if (i + m) % 4]
    root = P(600, -860, -60)                                                  # there is a bush
    bg = [[root, P(690, -480, -120), P(660, -60, -160), P(560, 330, -190), P(300, 590, -220), P(-60, 660, -230), P(-380, 560, -240)], [root, P(780, -420, 60), P(880, -20, 40), P(860, 300, -20), P(700, 560, 20)], [root, P(560, -560, -340), P(540, -340, -560), P(400, -230, -720)], [root, P(760, -560, -260), P(880, -300, -330), P(900, -60, -340)], [root, P(500, -600, 220), P(560, -200, 420), P(480, 260, 480), P(200, 560, 460), P(-200, 640, 380)], [P(-380, 560, -240), P(-620, 380, -260), P(-740, 140, -280), P(-770, -80, -300)]]
    for n, pts in enumerate(bg): tube(w, pts, [70, 56, 46, 38, 30, 24, 16][:len(pts)] if n < 5 else [22, 18, 14, 9], LEAF, "she says hello sister", 8, 48, lambda t, k: W.BLUE if k % 5 == 0 else LEAF)
    def bloom(c, n, R, part="it has got purple flowers all over it like jewels"):
        n = W.unit(n); a, b = W.tangent_pair(n)
        for j in range(6):
            t = math.tau * j / 6 + c[0]; d = a * math.cos(t) + b * math.sin(t); s = np.cross(n, d)
            for m, (r, wd) in enumerate(((0.34, 0.34), (0.68, 0.46), (1.0, 0.24))): fill(w, c + d * R * r + n * R * (0.10 + 0.34 * r * r), n - d * 0.7 * r, d + n * 0.6 * r, (R * wd, 15, R * 0.33), W.BLUE if m == 0 else BLOOM, part, 446, 1130)
        fill(w, c + n * R * 0.24, n, a, (R * 0.26, 24, R * 0.26), STONE, part, 446, 1130)
    n = 0
    for bi, pts in enumerate(bg):
        for a, b in zip(pts[1:], pts[2:]):
            for t in (0.15, 0.62):
                n += 1; c = a + (b - a) * t; v = W.unit(P(math.sin(n * 2.4), 0.35 + 0.5 * math.cos(n * 1.7), -0.8 if c[2] < 200 else 0.6)); c2 = c + v * 92
                if 560 < np.linalg.norm(c2) < 1010: bloom(c2, v, 96 + 22 * (n % 3))
                for q in range(4): u = W.unit(P(math.cos(n + q * 1.57), 0.3, math.sin(n + q * 1.57))); c3 = c + u * 84; [fill(w, c3 + u * 40 * m, UP + u * 0.4 * m, u, (44 - 14 * m, 13, 40), W.BLUE if m == 0 and q == 0 else LEAF, "and nobody touches it", 446, 1130) for m in range(2) if 456 < np.linalg.norm(c3) < 1090]
    c = P(400, -860, -470); man(w, c, UP, P(0.75, 0, 0.3), BLOOM, 1.85, ((1.5, 1.7), (1.4, 1.5)), 0.2, part="his daughter puts her arms round it")
    for h in range(4): R = 60 + 24 * h; k = round(math.tau * R / 42); [fill(w, c + P(math.cos(a) * R, 160 - 44 * h, math.sin(a) * R), P(math.cos(a), 0.5, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.5, (38, 14, 45), W.BLUE if h == 3 else BLOOM, "his daughter puts her arms round it", 446, 1130) for a in [math.tau * i / k for i in range(k)] if np.linalg.norm(c + P(math.cos(a) * R, 160 - 44 * h, math.sin(a) * R)) < 1110]
    c = P(-520, -850, -400); f = W.unit(P(0.9, 0, -0.3)); man(w, c, UP, f, STONE, 1.85, ((1.0, 0.3), (0.2, 0.3)), 0.2, part="there is an old man with gloves on"); hd = c + UP * 182 * 1.85; [fill(w, hd + f * 60 + UP * (-26 + 24 * q) + np.cross(UP, f) * 24 * g, f, UP, (24, 18, 23), LEAF, "there is an old man with gloves on", 446, 1130) for q in (0, 1) for g in (-1, 0, 1)]
    bt = P(60, -800, -640); [fill(w, bt + P(g * (26 + 20 * m), 10 + 12 * m, 14 * (1 - 2 * m)), UP + X * g * 0.4, P(g, 0, 0.5 - m), (40, 12, 38), BLOOM if m else W.BLUE, "a butterfly and it fell on the floor", 446, 1130) for g in (-1, 1) for m in (0, 1)]
    wn = P(-800, 250, -140)                                                   # you can only see it from one window
    for x in range(-3, 4):
        for y in range(-7, 5):
            p = wn + P(-0.0, 0, 0) + P(0.35, 0, -0.94) * 0 + P(0.85, 0, 0.5) * x * 62 + UP * y * 66
            if abs(x) < 2 and -1 <= y <= 2: continue
            fill(w, p, P(0.5, 0, -0.85), UP, (58, 26, 62), W.BLUE if (abs(x) == 2 and -2 <= y <= 3) or (abs(x) < 2 and y in (-2, 3)) else STONE, "you can only see it from one window", 446, 1130) if 470 < np.linalg.norm(p) < 1090 else None
    man(w, wn + P(0, -120, 0), UP, P(0.6, 0, -0.8), LEAF, 1.0, ((1.4, 0.6), (0.8, 0.5)), part="there was a student upstairs")
    for i in range(130): a = i * W.GOLDEN; r = 840 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -925, math.sin(a) * r * 0.8); fill(w, p, UP, X, (82, 20, 82), W.BLUE if i % 6 == 0 else LEAF if i % 2 else STONE, "there is a garden", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it has got purple flowers all over it like jewels", "his daughter puts her arms round it", "a butterfly and it fell on the floor", "there is an old man with gloves on", "there was a student upstairs", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([240, -440, -1460], [200, -560, 0], 66),
    "bush": eye([1100, 200, -1040], [260, 60, 0], 84),
    "window": eye([-1000, 160, -1140], [-420, 0, 0], 78),
}
PARTS = {"nucleus": "Fountains", "membrane": "Scrollwork", "cytoplasm": ("Flask", "even"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Mass", 4), ("Colinus", "Time", 4), ("Alucita", "Charge", 4), ("MoleCricket", "Space", 4), ("Spirobranchus", "Mass", 4))]
HIVES = []
