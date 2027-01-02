"""It is a man on a horse and he has not said anything all day.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasbeendeadsincesunday"
SEED = 3372
NAME = "The Horse Knew and It Went Anyway"
DESCRIPTION = "He was the best one that they had, and everybody was frightened of him. And he was in a town by the sea, and there was a big army all round it, with tents, right down to the beach. And they had only not come in because he was in there. And he got poorly. And he said to his wife, do not cry, they will hear you. And he said, do not let on. And then he was dead, and it was the Sunday. And she did not let on. She got two boards, one for his front and one for his back, and they fitted under his chin. And she did his beard. And they put him up on his horse, and it was a white one and he had picked it himself when he was a boy, and they had said, not that one, that one is stupid. And they tied his feet under it. And they tied his sword in his hand. And his eyes were open. And at midnight they opened the gate. And they all came out behind him, and nobody said a word, and the horse went very steady. And somebody in a tent looked out. And he saw who it was. And he ran, and he shouted, and they all woke up, and they said, but he is dead, somebody told us that he was dead. And there he was. And they ran into the sea. They did not stop to get their shoes. And he did not even turn his head. And they went home, and it was a long way, and he won. And the horse would never let anybody else on it."
SUBJECT = "El Cid, Rodrigo Diaz de Vivar: the dead Cid strapped upright on his horse Babieca with sword Tizona leads the last charge from Valencia, Ximena, the besieging army flees to their ships."
ORIGIN = {
    "maker": "a lady with two boards and some string",
    "today": "it is midnight and the gate is open",
    "needs": "him to say something",
}
HORSE, SEA, CLOAK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    k0 = 2.7; g0 = P(40, -905, -500); f = W.unit(P(-0.92, 0, -0.38)); s = W.unit(np.cross(UP, f)); at = lambda a, b, c: g0 + (f * a + UP * b + s * c) * k0      # the horse went very steady
    tube(w, [at(-78, 118, 0), at(-40, 122, 0), at(20, 118, 0), at(66, 128, 0)], [92, 108, 104, 92], HORSE, "it was a white one", 16, 50, lambda t, k: W.BLUE if k % 4 == 1 else HORSE)
    tube(w, [at(66, 140, 0), at(98, 176, 0), at(116, 214, 0)], [84, 66, 50], HORSE, "it was a white one", 12, 46, lambda t, k: W.BLUE if k % 4 == 1 else HORSE); tube(w, [at(112, 222, 0), at(142, 200, 0), at(166, 170, 0)], [58, 46, 34], HORSE, "it was a white one", 11, 42, lambda t, k: HORSE)
    for g in (-1, 1):
        fill(w, at(112, 246, g * 10), s * g, UP, (26, 20, 52), HORSE, "and not that one", 446, 1130); fill(w, at(134, 212, g * 17), s * g, f, (19, 13, 22), CLOAK, "and not that one", 446, 1130)
        tube(w, [at(56, 104, g * 20), at(72 + 22 * g, 60, g * 22), at(66 + 34 * g, 6 + 12 * (g > 0), g * 22)], [40, 28, 24], HORSE, "it was a white one", 8, 44, lambda t, k: SEA if t > 0.85 else HORSE); tube(w, [at(-70, 104, g * 20), at(-92 - 10 * g, 58, g * 22), at(-74 - 28 * g, 6, g * 22)], [48, 30, 24], HORSE, "it was a white one", 8, 44, lambda t, k: SEA if t > 0.85 else HORSE)
    tube(w, [at(-102, 128, 0), at(-134, 116, 0), at(-146, 74, 0), at(-140, 40, 0)], [28, 34, 28, 14], W.BLUE, "it was a white one", 7, 42, lambda t, k: HORSE if k % 2 else W.BLUE)
    for m in range(7): t = m / 6; [fill(w, at(76 + 34 * t - 16 - 5 * q, 172 + 56 * t - 6 * q, 9 * (q - 1)), s, UP - f * 0.4, (32, 24, 40), W.BLUE if q == 1 else CLOAK, "and not that one", 446, 1130) for q in range(3)]
    for r in range(3): [fill(w, at(-6 + 26 * q, 158 - 26 * r - (0 if r == 0 else 0), g * (12 + 26 * min(r, 1) + 3 * r)), UP * (1.2 - r * 0.6) + s * g * (0.3 + 0.6 * r), f, (74, 16, 74), W.BLUE if (r + q) % 2 else SEA, "they tied his feet under it", 446, 1130) for q in (-1, 0, 1) for g in (-1, 1)]
    tube(w, [at(-6, 164, 0), at(-6, 192, 0), at(-6, 220, 0)], [72, 78, 74], CLOAK, "he has not said anything", 13, 42, lambda t, k: CLOAK); [fill(w, at(-6 + e * 28, 178 + 22 * m, 0), f * e, UP, (110, 18, 64), W.BLUE, "two boards, and they fitted under his chin", 446, 1130) for e in (-1, 1) for m in range(3)]
    hd = at(-4, 250, 0); ball(hd, 62, SEA, "he has not said anything", 26, 13, lambda q: W.BLUE if q @ f > 0.35 else SEA); [fill(w, hd + UP * (34 + 34 * h) + P(math.cos(a), 0, math.sin(a)) * (68 - 19 * h), P(math.cos(a), 0.5 + 0.2 * h, math.sin(a)), UP, (44 - 9 * h, 15, 33), HORSE if h % 2 else CLOAK, "he has not said anything", 446, 1130) for h in range(4) for a in [math.tau * z / 9 for z in range(9)]]; [fill(w, hd + f * (56 + 3 * m) - UP * (30 + 27 * m) + s * 15 * q, f, UP, (14, 13, 25), CLOAK, "she did his beard", 446, 1130) for m in range(3) for q in (-1, 0, 1)]
    h1 = at(34, 214, 26); rod(at(0, 214, 22), h1, 34, CLOAK, "they tied his sword in his hand", 44); d = W.unit(UP + f * 0.16); rod(h1 - d * 40, h1 + d * 30, 24, HORSE, "they tied his sword in his hand", 34); [fill(w, h1 + d * (60 + 56 * m), s, d, (36 - 3 * m * 0.8, 14, 53), W.BLUE, "they tied his sword in his hand", 446, 1130) for m in range(7)]; fill(w, h1 + d * 32, d, f, (110, 22, 26), HORSE, "they tied his sword in his hand", 446, 1130)
    for m in range(8): [fill(w, at(-24 - 13 * m, 212 - 13 * m + 6 * math.sin(m), 13 * q * (1 + 0.14 * m)), f * -0.7 + UP + s * 0.2 * q, f, (40 * (1 + 0.1 * m), 13, 48), W.BLUE if m == 7 else CLOAK, "and nobody said a word", 446, 1130) for q in (-1, 0, 1)]
    for n, (x, z, H, R) in enumerate(((-800, -60, 620, 250), (-560, 420, 760, 260), (780, 60, 700, 260), (480, 520, 700, 230), (-40, 760, 560, 230))):      # with tents, right down to the beach
        b = P(x, -760, z); k = max(8, round(math.tau * R / 74))
        for h in range(5): [fill(w, b + UP * (36 + 74 * h) * (R / 250) + P(math.cos(a), 0, math.sin(a)) * R, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.93, 18, 70 * R / 250), W.BLUE if i % 4 == 0 else SEA if i % 2 else HORSE, "with tents", 446, 1130) for i, a in enumerate([math.tau * q / k for q in range(k)]) if np.linalg.norm(b + UP * (36 + 74 * h) + P(math.cos(a), 0, math.sin(a)) * R) < 1100]
        y0 = 5 * 74 * R / 250; n2 = max(3, round((H - y0) / 62))
        for h in range(n2): t = (h + 0.5) / n2; RR = (R + 34) * (1 - t) ** 1.15 + 10; kk = max(5, round(math.tau * RR / 70)); [fill(w, b + UP * (y0 + (H - y0) * t) + P(math.cos(a), 0, math.sin(a)) * RR, P(math.cos(a), 0.7, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.7, (math.tau * RR / kk * 0.93, 17, 66), W.BLUE if h == 0 and i % 2 else CLOAK if n % 2 else SEA, "with tents", 446, 1130) for i, a in enumerate([math.tau * q / kk for q in range(kk)]) if np.linalg.norm(b + UP * (y0 + (H - y0) * t)) < 1080]
        tp = b + UP * H; rod(tp, tp + UP * 110, 14, W.BLUE, "with tents", 50) if np.linalg.norm(tp + UP * 110) < 1090 else None
    for x in range(-12, 13):                                                  # and they ran into the sea
        for z in range(-10, 11): p = P(x * 82, -935 + (28 * math.sin(x * 0.9 + z * 1.3) if z < -4 else 60 if z > -2 else 20), z * 82); fill(w, p, P(0.2 * math.sin(x * 2 + z), 1, 0.2 * math.cos(z * 2 + x)), X, (78, 20, 78), W.BLUE if (x + z * 2) % 5 == 0 else SEA if (x + z) % 3 or z < -4 else CLOAK, "right down to the beach", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for n in range(8): c = P(-560 + 150 * n, -925, -640 + 50 * math.sin(n * 2)); man(w, c, W.unit(UP + X * 0.2 * (-1) ** n), P((-1) ** n, 0, -0.5), CLOAK if n % 2 else SEA, 0.95, ((1.0, 1.3), (-0.9, 1.4)), 1.2, part="they did not stop to get their shoes") if np.linalg.norm(c) < 1090 and abs(c[0] - 60) > 330 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two boards, and they fitted under his chin", "they tied his sword in his hand", "she did his beard", "he has not said anything", "and not that one", "limb", "they did not stop to get their shoes", "and nobody said a word")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-420, -260, -1480], [0, -440, 0], 62),
    "tents": eye([1120, 200, -980], [0, -160, 0], 86),
    "above": eye([-640, 760, -1020], [0, -200, 0], 84),
}
PARTS = {"nucleus": "Moon", "membrane": "Longships", "cytoplasm": ("Crown", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Guitarfish", "Space", 4), ("Cucumaria", "Charge", 4), ("BlanketOctopus", "Time", 4), ("Mola", "Mass", 2), ("Uca", "Time", 4))]
HIVES = []
