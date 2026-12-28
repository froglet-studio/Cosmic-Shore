"""The boy can see him and his dad can not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatisonlythemist"
SEED = 3280
NAME = "His Dad Said It Was Only Some Leaves"
DESCRIPTION = "It is ever so late, and they are on a horse, and it is going as fast as it can. And he has got his little boy inside his coat to keep him warm. And the boy says, dad, can you not see him, he has got a crown on and a big long tail. And his dad says, that is only a bit of mist. And then the boy says, he says will I come and play with him, and he has got lots of nice games, and his mum has got gold clothes. And his dad says, that is only the wind in the leaves. And then he says, his daughters are over there, look, in the dark bit, and they are dancing. And his dad looks. And he says, those are only the old willow trees. They are a bit grey. And then the boy says, dad, he has got hold of me. And his dad does not say anything then. He just goes faster. The man at the piano has to do the horse, and he does it all with one hand, and it hurts, and it never stops until the very last line."
SUBJECT = "Erlkonig, the Erl King, Goethe's ballad and Schubert's song: a father riding through the night forest with his sick child in his arms, the ghostly crowned elf king in the mist reaching for the boy, his daughters among the grey willows"
ORIGIN = {
    "maker": "a poet, and then a man at a piano",
    "today": "they are nearly at the farm",
    "needs": "one dad who will look round",
}
MIST, HORSE, CROWN = W.TEAMS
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
    for g in (-1, 1):                                                         # he has got a crown on and a big long tail
        for h in range(8):
            for i in range(22):
                t = i / 21; a = math.pi / 2 - g * (0.10 + 2.35 * t + 0.05 * h * t); R = 470 + 66 * h * (0.55 + 0.45 * math.sin(math.pi * min(1, t * 1.15))) + 24 * math.sin(t * 9 + h); p = P(math.cos(a) * R, math.sin(a) * R, 130 + 50 * math.sin(t * 7 + h * 0.6) - 20 * h)
                fill(w, p, -Z + P(math.cos(a), math.sin(a), 0) * 0.5 * math.cos(t * 7 + h * 0.6), P(-math.sin(a), math.cos(a), 0), (58, 18, R * 2.45 / 21 * 0.93), W.BLUE if h == 7 and i % 2 or h == 2 else CROWN if h == 7 else MIST, "a big long tail", 446, 1130) if np.linalg.norm(p) < 1100 else None
    h = P(0, 640, -150)
    ball(h, (118, 150, 116), MIST, "that is only a bit of mist", 40, 15, lambda q: W.BLUE if q[1] < -0.45 else MIST)
    for g in (-1, 1):
        ball(h + P(46 * g, 22, -106), 26, CROWN, "he had got nice games", 14, 13); [fill(w, h + P(g * (22 + 20 * m), 62 + 10 * (1 - m), -112), -Z, P(1, 0.35 * -g, 0), (16, 20, 22), W.BLUE, "that is only a bit of mist", 446, 1130) for m in range(3)]
        [fill(w, h + P(g * 22 * m, -48 - 7 * m, -112), -Z, X, (20, 20, 15), HORSE, "will you come and play with him", 446, 1130) for m in range(3)]
    for i in range(13): a = math.tau * i / 13; v = P(math.cos(a), 0, math.sin(a)); [fill(w, h + v * (112 + 7 * m) + UP * (112 + 40 * m), v, UP + v * 0.2, (46 - (9 * m if i % 2 else 13 * m), 18, 38), W.BLUE if m == 0 and i % 2 else CROWN, "he has got a crown on", 446, 1130) for m in range(4 if i % 2 else 2)]
    for i in range(30): a = math.pi * (0.0 - 1.0 * i / 29); d = P(math.cos(a) * 0.7, math.sin(a), 0); [fill(w, h + P(math.cos(a) * 88, -80 + 34 * math.sin(a), -80) + d * (34 * m) + X * 11 * math.sin(m + i), -Z - UP * 0.3, d, (15, 13, 32), W.BLUE if i % 3 else MIST, "his beard was all mist", 446, 1130) for m in range(3)]
    for g in (-1, 1):                                                         # and he has got hold of me
        ar = [P(g * 380, 500, -120), P(g * 640, 260, -300), P(g * 560, -60, -560), P(g * 330, -300, -680)]; tube(w, ar, [84, 70, 54, 40], MIST, "dad he has got hold of me", 11, 48, lambda t, k: W.BLUE if k % 5 == 0 else MIST)
        for j in range(5):
            d = W.unit(P(-g * (0.95 - 0.16 * j), -0.75 + 0.34 * j, 0.1 + 0.05 * j)); [fill(w, ar[3] + d * (44 + 40 * m) - UP * 5 * m * m, -Z, d, (23 - 4 * m, 20, 39), CROWN if m == 4 else MIST, "dad he has got hold of me", 446, 1130) for m in range(5)]
    c = P(-30, -860, -390)                                                    # and it is going as fast as it can
    beast(w, c, UP, W.unit(P(-1, 0.10, -0.12)), HORSE, 1.9, trim=W.BLUE, part="it is going as fast as it can")
    for i in range(12): [fill(w, c + P(-150 - 10 * i + 44 * m, 330 + 13 * i - 9 * m * m * 0.4, -14 + 16 * math.sin(i)), -Z, X - UP * 0.2 * m, (15, 12, 42), CROWN if i % 3 else W.BLUE, "it is going as fast as it can", 446, 1130) for m in range(4)]; [fill(w, c + P(180 + 46 * m, 190 - 8 * i + 18 * math.sin(m * 0.9 + i), 24 * math.cos(i * 2)), -Z, X, (15, 12, 44), CROWN if i % 3 else W.BLUE, "it is going as fast as it can", 446, 1130) for m in range(5)]
    sit(w, c + UP * 230, W.unit(P(-1, 0, -0.35)), CROWN, 1.75, ((0.9, 0.5), (0.9, 0.5)), part="and his dad says it is the wind in the leaves"); man(w, c + P(-80, 270, -74), UP, W.unit(P(0.5, 0, -0.8)), W.BLUE, 0.95, ((2.2, 0.4), (0.5, 0.6)), 0.0, hat=HORSE, part="he has got his little boy inside his coat")
    for n in range(22):                                                       # those are only the old willow trees
        a = math.tau * (n + 0.5) / 22; R = 800 + 70 * (n % 2); b = P(math.cos(a) * R, -640, math.sin(a) * R)
        if b[2] < -300 and abs(b[0]) < 420: continue
        dm = (HORSE, MIST, HORSE)[n % 3]; bn = 0.3 * math.sin(n * 2.1); [fill(w, b + P(bn * 40 * m, 50 * m - 100, 0), P(math.cos(a), 0, math.sin(a)), UP + X * bn, (52 - 4 * m, 46 - 4 * m, 48), W.BLUE if m % 3 == 2 else dm, "those are only the old willow trees", 446, 1130) for m in range(7)]
        tp = b + P(bn * 280, 240, 0)
        for j in range(8): e = math.tau * j / 8; v = P(math.cos(e), 0, math.sin(e)); [fill(w, tp + v * (34 + 26 * min(m, 2)) + UP * (30 - 46 * max(0, m - 1)), v, UP if m > 1 else v, (17, 13, 42), W.BLUE if m == 4 else dm if j % 2 else CROWN, "those are only the old willow trees", 446, 1130) for m in range(5)] if np.linalg.norm(tp) < 1000 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has got a crown on", "he had got nice games", "will you come and play with him", "that is only a bit of mist", "his beard was all mist", "he has got his little boy inside his coat", "and his dad says it is the wind in the leaves", "dad he has got hold of me", "it is going as fast as it can", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-420, -420, -1160], [-20, -500, -200], 78),
    "king": eye([380, 760, -1020], [0, 480, 0], 82),
    "trees": eye([820, -300, 760], [0, -200, 0], 94),
}
PARTS = {"nucleus": "Haunted", "membrane": "Tendrils", "cytoplasm": ("Leaf", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 5), ("Paradisaea", "Time", 4), ("Hornet", "Mass", 4), ("Grasshopper", "Space", 3), ("Quetzalcoatlus", "Charge", 2))]
HIVES = []
