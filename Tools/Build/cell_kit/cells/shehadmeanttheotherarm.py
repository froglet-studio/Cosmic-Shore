"""It is somebody and they have all put their shields on her.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadmeanttheotherarm"
SEED = 3491
NAME = "She Had Asked for What They Had on Their Arms"
DESCRIPTION = "She had the key, because her dad was in charge of the fort. And she used to go down for the water. And there was an army at the bottom of the hill, and they had come about some girls. And they all had gold on their left arms. They had big thick bracelets, and they had rings as well. And she could not stop looking. And she met the man in charge, and she said that she could let them in. And he said, what do you want for it. And she said, I want what you have all got on your left arms. And he looked at her, and he said, all right. And they shook hands. And she left the door open, and it was the middle of the night. And they came in, and they did not make a sound, and she was standing there with her apron held out. And he said, I did promise. And he took his bracelet off, and he threw it at her. And then he took his shield off. And he had that on his left arm too. And he threw that. And they all came past, one at a time, and they were all very polite. And they all gave her what they had said they would. And nobody could see her after a bit. And there is a cliff there, and it has still got her name."
SUBJECT = "Tarpeia, the Vestal who opened the Capitol to Titus Tatius and the Sabines for what they wore on their left arms, and was crushed under their shields: the Tarpeian Rock, Livy, Propertius, a Roman coin."
ORIGIN = {
    "maker": "an army, and they were all very polite",
    "today": "there is another one coming",
    "needs": "to have said which thing she meant",
}
SHIELDS, GOLD, ROCK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    def shield(c, n, R, d, part, d2):                                         # and he had that on his left arm too
        disc(c, n, R, d, part, max(40, R / 4.4), 15, lambda t: W.BLUE if t > 0.93 else d2 if 0.45 < t < 0.7 else d); ball(np.array(c) + W.unit(np.array(n, float)) * 22, R * 0.2, W.BLUE, part, max(16, R * 0.12), 11)
    for n, q in enumerate(W.fibonacci(46)):                                   # and nobody could see her after a bit
        if q[1] > 0.72 or (q[2] < -0.55 and abs(q[0]) < 0.52 and q[1] > -0.62): continue
        R = 128 + 46 * ((n * 0.7549) % 1); r = 545 + 70 * ((n * 0.5698) % 1); c = q * np.array([r * 1.05, r * 0.98, r]); t_ = W.tangent_pair(q)[n % 2]
        shield(c, q + t_ * 0.35 * math.sin(n * 2.3), R, SHIELDS, "nobody could see her after a bit", GOLD if n % 3 == 0 else SHIELDS)
    hd(P(-40, 560, -330), 104, P(0.1, -0.05, -1), GOLD, ROCK, "she could not stop looking", 1.3)              # and there she was
    for g, a in ((-1, (P(-250, 440, -470), P(-420, 560, -560), P(-470, 720, -560))), (1, (P(180, 440, -470), P(350, 520, -580), P(430, 690, -590)))):
        tube(w, list(a), [50, 44, 34], GOLD, "she could not stop looking", 9, 42, lambda t, k: W.BLUE if 0.72 < t < 0.8 else GOLD); [fill(w, a[2] + P(26 * v, 56 - 6 * abs(v), -6), P(0, 0, -1), P(0.4 * v, 1, 0), (17, 14, 60), GOLD, "she could not stop looking", 446, 1130) for v in (-1, 0, 1)]
    for n in range(9):                                                        # and they had big thick bracelets, and they had rings as well
        c = P(-420 + 106 * n, -520 - 70 * math.sin(n * 1.9), -560 + 50 * math.cos(n * 1.3)); m = P(math.sin(n * 2.1), 0.7 * math.cos(n * 1.7), -1); a_, b_ = W.tangent_pair(W.unit(m)); R = 52 + 16 * (n % 3)
        [fill(w, c + (a_ * math.cos(q) + b_ * math.sin(q)) * R, W.unit(a_ * math.cos(q) + b_ * math.sin(q)), b_ * math.cos(q) - a_ * math.sin(q), (44, 17, R * 0.5), W.BLUE if i % 4 == 0 else GOLD, "what have you all got on your left arms", 446, 1130) for i, q in enumerate([math.tau * z / 11 for z in range(11)])]
    for n in range(8):                                                        # and they all came past, one at a time
        a = math.radians(-24 + 228 * n / 7); c = P(math.cos(a) * 880, 60 + 250 * abs(math.sin(a)) * (1 if math.sin(a) > 0 else 0), math.sin(a) * 700 * (1 if math.sin(a) > 0 else 0.7)); man(w, c, UP, W.unit(P(-math.cos(a), 0.1, -math.sin(a))), ROCK if n % 2 else SHIELDS, 1.9, ((1.1, 2.6), (1.0, 2.2)), 0.4, hat=W.BLUE, part="they were all very polite"); shield(c + UP * 395 + P(-math.cos(a), 0, -math.sin(a)) * 70, P(-math.cos(a), 0.7, -math.sin(a) - 0.6), 104, GOLD if n % 2 else SHIELDS, "there is another one coming", ROCK)
    for n, (x, y, z, tx, ty) in enumerate(((-250, 900, -250, 0.4, 0.5), (130, 960, -200, -0.5, 0.3), (330, 820, -330, 0.3, -0.5), (-520, 780, -120, 0.5, 0.2))): shield(P(x, y, z), P(tx, ty, -1), 116, GOLD if n % 2 else SHIELDS, "there is another one coming", ROCK)
    for r in range(6):                                                        # and there is a cliff there, and it has still got her name
        y = -560 - 84 * r; R = 860 - 90 * r; k = round(math.tau * R / 92)
        for i in range(k): a = math.tau * (i + 0.5 * (r % 2)) / k; rr = R + 60 * math.sin(5 * a + r) + 30 * math.sin(11 * a); p = P(math.cos(a) * rr, y, math.sin(a) * rr); fill(w, p, P(math.cos(a), -0.2 + 0.3 * math.sin(i), math.sin(a)), UP, (86, 9, 80), W.BLUE if (i * 5 + r * 3) % 17 == 0 else ROCK, "it has still got her name", 446, 1130) if np.linalg.norm(p) < 1080 else None
    for i in range(34): a = math.tau * i / 34; [fill(w, P(math.cos(a) * R_, -512, math.sin(a) * R_), UP, P(math.cos(a), 0, math.sin(a)), (R_ * 0.17, 9, 84), W.BLUE if (i + v) % 4 == 0 else ROCK, "it has still got her name", 446, 1130) for v, R_ in enumerate((700, 790)) if math.sin(a) > -0.75]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she could not stop looking", "there is another one coming", "they were all very polite", "what have you all got on your left arms")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "heap": eye([0, 200, -1900], [0, 60, 0], 72),
    "her": eye([-360, 760, -1300], [-20, 420, -100], 68),
    "bracelets": eye([380, -560, -1560], [0, -260, 0], 76),
}
PARTS = {"nucleus": "Druse", "membrane": "Fishbones", "cytoplasm": ("Shield", "even"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ammon", "Time", 3), ("Echidna", "Mass", 3), ("Fox", "Time", 2), ("Weta", "Space", 4), ("Triceratops", "Mass", 2))]
HIVES = []
