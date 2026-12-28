"""It is a mountain and they have gone down the back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadonlygotonepath"
SEED = 3512
NAME = "There Was Only One Path and They Had Put a Guard on It"
DESCRIPTION = "They used to be made to fight each other, and people had a sandwich and watched. And they did not like it. So they got out, and they did it with things from the kitchen. And they went up a mountain, and it was a volcano, only nobody knew that. And some soldiers came, and there were three thousand. And there was only one path. So the soldiers sat down at the bottom of it, and they did not even put a fence up, because they said that they would get hungry. And it was all cliffs round the rest of it. But there was something growing on the top, and it was all over the place, and it was vines. And they were nice thick ones. So they sat down, and they plaited them. And they made ladders. And in the night they let them down over the back, and they went down it one at a time, and they were very quiet. And the last one stayed up there, and he dropped all of the swords down, and then he came as well. And then they walked round to the front. And the soldiers were all in bed. And they were looking the wrong way."
SUBJECT = "Spartacus and the gladiators on Mount Vesuvius, 73 BC: escaped from the school at Capua with kitchen knives, besieged by Glaber, climbing down the cliffs on ladders twisted out of wild vines; Plutarch, Crassus."
ORIGIN = {
    "maker": "nobody, it blew this one all by itself",
    "today": "it is the middle of the night",
    "needs": "somebody to look the other way",
}
ROCK, VINES, MEN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(27):                                                       # and it was all cliffs round the rest of it
        for m in range(17):
            a = math.radians(-24 + 228 * i / 26); y = -770 + 84 * m; r = 700 + 60 * math.sin(i * 1.3 + m * 0.35) + 34 * math.sin(m * 1.9 + i) - 0.10 * (y + 100)
            p = P(math.cos(a) * r, y, math.sin(a) * r * 0.86 + 40)
            if not 470 < np.linalg.norm(p) < 1120: continue
            fill(w, p, P(-math.cos(a), 0.3 * math.sin(m * 1.9 + i), -math.sin(a)), UP + P(0.14 * math.sin(i * 2.1), 0, 0), (116, 14.4, 80), W.BLUE if (i * 5 + m * 3) % 13 == 0 else ROCK, "it was all cliffs round the rest of it", 446, 1130)
    for i in range(30):                                                       # and there was something growing on the top
        a = math.radians(-30 + 240 * i / 29); c = P(math.cos(a) * 690, 610 + 40 * math.sin(i * 1.7), math.sin(a) * 600); 
        if np.linalg.norm(c) < 1040: ball(c, (74, 52, 74), VINES, "there was something growing on the top", 38, 13, lambda q: W.BLUE if q[1] > 0.86 else VINES)
    for n, x in enumerate((-600, -330, 330, 600)):                            # and they plaited them, and they made ladders
        z = -330 if abs(x) > 400 else -520; tp = P(x * 0.86, 560, z * 0.55); bt = P(x, -780, z)
        for e in (-1, 1): tube(w, [tp + X * 46 * e, (tp + bt) / 2 + P(46 * e + 22 * math.sin(n), 0, -40), bt + X * 46 * e], [15, 15, 15], VINES, "they made ladders", 5, 42, lambda t, k: W.BLUE if (int(t * 26) + k) % 9 == 0 else VINES)
        for m in range(13): q = (m + 0.5) / 13; p = (1 - q) ** 2 * tp + 2 * q * (1 - q) * ((tp + bt) / 2 + P(22 * math.sin(n), 0, -40)) + q * q * bt; fill(w, p, P(0, 0, -1), X, (17, 17, 84), W.BLUE if m % 4 == 0 else VINES, "they made ladders", 446, 1130)
        for m, q in enumerate((0.30, 0.68) if n % 2 else (0.16, 0.52)): p = tp + (bt - tp) * q + P(0, -160, -66); man(w, p, W.unit(P(0, 1, 0.1)), P(0, 0.1, 1), MEN if (n + m) % 2 else ROCK if False else MEN, 1.5, ((1.0, 2.3 if m else 1.9), (1.0, 1.9 if m else 2.3)), 0.4, hat=W.BLUE if m else None, part="they went down it one at a time")
        for m in range(5): c = tp + (bt - tp) * (0.1 + 0.2 * m) + P(58 * (1 if m % 2 else -1), 0, -6); fill(w, c, P(0.3, 0, -1), P(0.5 if m % 2 else -0.5, -0.6, 0), (50, 11, 66), VINES, "there was something growing on the top", 446, 1130)
    lt = P(0, 590, -120); man(w, lt, UP, P(0, -0.2, -1), MEN, 1.8, ((1.2, 0.6), (1.2, 0.8)), 0.2, part="the last one stayed up there")
    for n in range(9):                                                        # and he dropped all of the swords down
        c = P(-120 + 60 * (n % 5) + 14 * n, 520 - 150 * n, -520 - 24 * math.sin(n * 2.0)) ; t = W.unit(P(0.7 * math.sin(n * 2.1), 1, 0.2)); 
        if n in (2, 3, 4): c = c + X * (250 if n % 2 else -270)
        rod(c, c + t * 150, 26, W.BLUE, "he dropped all of the swords down", 52); rod(c - W.unit(np.cross(t, Z)) * 46, c + W.unit(np.cross(t, Z)) * 46, 18, MEN, "he dropped all of the swords down", 34); rod(c - t * 66, c - t * 8, 18, ROCK, "he dropped all of the swords down", 30)
    for n in range(5):                                                        # and the soldiers were all in bed
        c = P(-560 + 280 * n, -800 + 12 * abs(n - 2), -640 + 60 * abs(n - 2))
        for e in (-1, 1): [fill(w, c + P(e * (22 + 38 * m), 156 - 62 * m, 50 * v), P(e, 0.62, 0), Z, (72, 13, 48), W.BLUE if m == 0 and v % 2 == 0 else MEN if n % 2 else ROCK, "the soldiers were all in bed", 446, 1130) for m in range(3) for v in range(-2, 3)]
        hd(c + P(0, 34, -160), 40, P(0.2, 0.8, -0.6), ROCK if n % 2 else MEN, VINES, "the soldiers were all in bed"); [rod(c + P(170, -10, -60), c + P(170, 190, -60), 13, W.BLUE, "the soldiers were all in bed", 50)]
    for r in range(4, 12): R = 94 * r; k = round(math.tau * R / 94); [fill(w, P(math.cos(a) * R, -846 + 10 * math.sin(5 * a), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (86, 15, 86), W.BLUE if (r + i) % 7 == 0 else VINES if (r + i // 2) % 3 else MEN, "there was only one path", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -846, math.sin(a) * R)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he dropped all of the swords down", "they went down it one at a time", "the last one stayed up there", "the soldiers were all in bed", "they made ladders", "there was something growing on the top")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cliff": eye([0, 120, -1950], [0, -20, 0], 76),
    "ladder": eye([-900, 260, -1450], [-140, 0, -100], 72),
    "tents": eye([300, -560, -1600], [0, -260, 0], 74),
}
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Ivy", "cytoplasm": ("Leaf", "even"), "sky": "Volcanoes"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Echidna", "Mass", 3), ("Triceratops", "Mass", 2), ("Stegosaur", "Space", 2), ("Tyrannosaurus", "Time", 2), ("Ammon", "Time", 3))]
HIVES = []
