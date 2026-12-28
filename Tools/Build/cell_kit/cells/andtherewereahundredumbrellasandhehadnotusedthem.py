"""It is a suit and there are eleven more of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "andtherewereahundredumbrellasandhehadnotusedthem"
SEED = 3595
NAME = "He Bought Twelve So That He Would Not Have to Think"
DESCRIPTION = "He was a piano player, and he had come into some money. And he went to a shop and he saw a suit, and it was velvet, and it was a sort of mustard. And he said, I will have that, and I will have it twelve times. And he wore it for seven years, and everybody thought that he only had one. And he walked everywhere. And it was ten kilometres to get to work, and it was ten kilometres back, and it was in the dark, and he stopped under every lamp and he wrote a bit down. And he had got a hammer in his pocket. And he only ate things if they were white, and it was eggs, and it was sugar, and it was coconut, and it was the fat off the ham. That is what he said. And he wrote a tune, and it was one page, and he put on the top, do this eight hundred and forty times. And he did one with a typewriter in it, and he did one that was like a pear. And he started a church and he was the only one who went. And nobody ever went to his house. He said, no, do not come. And it was twenty seven years. And then he was not there any more, and they went and they opened the door. And there was a bed, and there was a chair. And there were two pianos, and one was on top of the other one, and it was full of letters and he had not opened them. And there were a hundred umbrellas. And there were the other suits, and they were in a pile, and nobody had had them on."
SUBJECT = "Erik Satie, 1866 to 1925, the Velvet Gentleman, who bought a dozen identical mustard velvet suits; his room at Arcueil with stacked pianos and about a hundred umbrellas, Vexations to be played 840 times, and his all-white diet."
ORIGIN = {
    "maker": "somebody who had come into some money",
    "today": "he has got the right one on",
    "needs": "somebody to do it eight hundred and forty times",
}
KEYS, BROLLY, SUIT = W.TEAMS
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
    for n in range(12):                                                       # and he will have it twelve times: a rail of suits, and it goes right round the core
        a = math.radians(-46 + 272 * n / 11); o = P(math.cos(a), 0, math.sin(a)); f = W.unit(P(-math.sin(a), 0, math.cos(a)) * 0.55 + o * 0.85); s_ = W.unit(np.cross(UP, f)); front = False; c = o * (840 if not front else 860) + UP * (250 if not front else -330); lo = 0.86 if front else 1.0
        if front and abs(math.cos(a)) < 0.35: c = o * 790 + UP * -480
        for r in range(7):
            hw = (120, 134, 118, 104, 108, 120, 128)[r] * lo; y = -66 * r * lo
            for v in (-0.75, -0.25, 0.25, 0.75): p = c + s_ * hw * v + UP * (y - (24 * abs(v) if r == 0 else 0)) + f * 34 * (1 - v * v); (fill(w, p, f + s_ * v * 0.6, UP, (hw * 0.47, 8, 61 * lo), W.BLUE if (abs(v) < 0.5 and r < 2) else SUIT, "it was velvet and it was a sort of mustard", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
        for e in (-1, 1): tube(w, [c + s_ * 122 * e * lo + UP * -14, c + s_ * 158 * e * lo + UP * -170 * lo, c + s_ * 166 * e * lo + UP * -320 * lo], [36, 34, 32], SUIT, "it was velvet and it was a sort of mustard", 7, 50, lambda t, k: W.BLUE if t > 0.9 else SUIT)
        for e in (-1, 1): [fill(w, c + s_ * 44 * e * lo + UP * (-480 - 62 * m) * lo, f, UP, (76 * lo, 26, 58 * lo), W.BLUE if m == 5 else SUIT, "it was velvet and it was a sort of mustard", 446, 1130) for m in range(6) if np.linalg.norm(c + UP * (-480 - 62 * m) * lo) < 1100 and not front]
        fill(w, c + UP * 30, f, s_, (16, 16, 170), W.BLUE, "it was a dozen of them", 446, 1130); rod(c + UP * 40, c + UP * 110, 15, KEYS, "it was a dozen of them", 32) if np.linalg.norm(c + UP * 110) < 1100 else None
    for n in range(48): a = math.tau * n / 48; p = P(math.cos(a) * 850, 376, math.sin(a) * 850); (fill(w, p, UP, P(-math.sin(a), 0, math.cos(a)), (28, 28, 104), W.BLUE if n % 4 == 0 else KEYS, "it was a dozen of them", 446, 1130) if math.sin(a) > -0.52 else None)
    def brol(c, ax, R, dm, part):                                             # and there were a hundred umbrellas and he had not used them
        ax = W.unit(ax); s1, s2 = W.tangent_pair(ax)
        for m in range(3): [fill(w, c + (s1 * math.cos(q) + s2 * math.sin(q)) * R * (m + 0.6) / 3 - ax * 0.30 * R * ((m + 0.6) / 3) ** 2, ax + (s1 * math.cos(q) + s2 * math.sin(q)) * 0.55 * (m + 0.6) / 3, s1 * math.cos(q) + s2 * math.sin(q), (R * 0.74 * (m + 0.6) / 3, 22, R / 3 * 0.92), W.BLUE if z % 2 else dm, part, 446, 1130) for z in range(8) for q in [math.tau * z / 8]]
        rod(c - ax * 10, c - ax * R * 1.25, 13, KEYS, part, 40); rod(c + ax * 14, c + ax * 50, 12, W.BLUE, part, 30)
    for n in range(15):
        q = W.unit(np.array(W.fibonacci(30)[n if W.fibonacci(30)[n][1] > 0 else 29 - n], float)); c = P(q[0], abs(q[1]) * 0.9 + 0.35, q[2]); c = W.unit(c) * 900; (brol(c, c, 150, BROLLY, "there were a hundred umbrellas") if c[1] > 520 else None)
    for n, (x, y, z, ax) in enumerate(((-560, -640, -560, P(-0.3, 0.6, -0.8)), (-330, -760, -640, P(0.2, 0.5, -0.9)), (560, -680, -540, P(0.4, 0.7, -0.6)), (330, -800, -580, P(-0.2, 0.7, -0.7)))): brol(P(x, y, z), ax, 150, BROLLY, "there were a hundred umbrellas")
    for g in (0, 1):                                                          # and there were two pianos and one was on top of the other one
        c = P(0, -840 + 190 * g, -330 + 30 * g); [fill(w, c + P(74 * i, 58 * m, 90), P(0, 0, -1), UP, (70, 60, 54), W.BLUE if (i + m + g) % 5 == 0 else KEYS, "there were two pianos and one was on top of the other", 446, 1130) for i in range(-3, 4) for m in range(3) if 485 < np.linalg.norm(c + P(74 * i, 58 * m, 90)) < 1104]; [fill(w, c + P(-240 + 30 * i, 62, 10), UP, Z, (27, 20, 96), BROLLY if i % 3 == 0 else W.BLUE, "there were two pianos and one was on top of the other", 446, 1130) for i in range(17) if np.linalg.norm(c + P(-240 + 30 * i, 62, 10)) > 485]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were a hundred umbrellas", "there were two pianos and one was on top of the other", "it was a dozen of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rail": eye([0, 160, -2050], [0, 20, 0], 82),
    "suit": eye([-900, 260, -1350], [-200, 40, 0], 72),
    "pianos": eye([120, -360, -1600], [0, -300, -40], 66),
}
PARTS = {"nucleus": "Hats", "membrane": "Brollies", "cytoplasm": ("Umbrella", "even"), "sky": "Streetlamps"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Hornet", "Mass", 4), ("Flittermouse", "Space", 3), ("Chauliodus", "Charge", 4), ("Deinopis", "Time", 4))]
HIVES = []
