"""It is a clown and he has got to go on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasgottogoonanyway"
SEED = 3319
NAME = "It Is Meant to Be a Funny One"
DESCRIPTION = "He has got a cart and a drum, and he does a show in every village, and it is always the same show. He is a clown, and his wife has got a boyfriend, and he comes home for his dinner and he does not know. And everybody laughs. And just before the show somebody told him that it was true. She really has. And he heard her say it, over the wall, see you tonight. And the people were already coming in, and they had paid, and it was a holiday. So he sat down and he put the white on his face. And he said to himself, put the jacket on. They want to laugh. And he had to do the big spots on his cheeks, and it kept running. And then he went on. And he said his first line, and it was the one about, I know there is a man here. And everybody clapped, because he was so good at it. And he said, what is he called. And she did the next line. And he said, no. I am not a clown now. And they all said, ooh, is he not good. And some of them stood up. And she tried to make it go back to being the funny one. And he got a knife off the table. It was the one for the chicken. And then he looked at all of the people, and he had nothing left to say. So he said, that is the end of the funny bit."
SUBJECT = "Pagliacci by Leoncavallo: Canio the clown puts on his white face paint and sings Vesti la giubba, the travelling players' cart, the big drum, the stage with Nedda as Colombina"
ORIGIN = {
    "maker": "a painter of theatre faces",
    "today": "he has got the hat on",
    "needs": "somebody to stop the show",
}
JACKET, RUFF, CROWD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    on = lambda x, y, r=480: P(x, y, -math.sqrt(max(0.0, r * r - x * x - y * y)))        # he put the white on his face
    for g in (-1, 1):
        for m in range(-3, 4):
            for q in range(-2, 3):
                if abs(m) / 3 + abs(q) / 2 <= 1.01: p = on(g * 175 + q * 30, 120 + m * 46, 486); fill(w, p, p, UP, (27, 16, 42), W.BLUE if m == 0 and abs(q) < 2 else JACKET, "he had to do the spots", 446, 1130)
        for m in range(5): p = on(g * (110 + 34 * m), 300 + 22 * m - 9 * m * m + 0, 486); fill(w, p, p, P(g, 0.6 - 0.45 * m, 0), (24, 18, 38), CROWD, "they want to laugh", 446, 1130)
        for m in range(6): p = on(g * 175 + g * 4 * m, -40 - 52 * m, 492); fill(w, p, p, UP, (20 + 5 * (m % 3), 18, 40), CROWD, "it kept running", 446, 1130)
        for n in range(3): ball(P(g * (560 - 14 * n * n), 190 - 150 * n, -30), 104, RUFF, "he has got the hat on", 40, 15, lambda q: W.BLUE if abs(q[1]) < 0.2 else RUFF)
    ball(on(0, 10, 540), 74, JACKET, "they want to laugh", 30, 14)
    for m in range(-7, 8): t = m / 7; p = on(t * 250, -230 + 105 * t * t, 486); [fill(w, p + UP * q * 27, p, P(1, 0.8 * t, 0), (24, 18, 35), W.BLUE if q == 0 else JACKET, "they want to laugh", 446, 1130) for q in (-1, 0, 1)]
    for h in range(8):                                                        # the hat
        R = 330 * (1 - h / 8.4); c = P(24 * h + 3 * h * h, 390 + 62 * h, 40); k = max(5, round(math.tau * R / 74))
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); fill(w, c + v * R, v + UP * 0.6, UP - v * 0.55, (math.tau * R / k * 0.92, 18, 66), W.BLUE if h % 4 == 3 else JACKET, "he has got the hat on", 446, 1130)
    for n, y in enumerate((455, 640)): ball(P(40 + 90 * n, y, -330 + 170 * n), 52, CROWD, "he has got the hat on", 28, 14)
    for h, r in enumerate((400, 470, 540, 610, 680, 750)):                    # the ruff goes in and out all the way round
        k = 56
        for i in range(k): a = math.tau * i / k; y = -440 - 20 * h + (16 + 13 * h) * (1 if i % 4 in (0, 1) else -1); fill(w, P(math.cos(a) * r, y, math.sin(a) * r), UP + P(-math.sin(a), 0, math.cos(a)) * (0.5 if i % 2 else -0.5) * (1 if i % 4 < 2 else -1), P(math.cos(a), -0.25, math.sin(a)), (math.tau * r / k * 0.86, 13, 64), W.BLUE if h == 5 else RUFF, "put the jacket on", 446, 1130)
    for h, (y, r) in enumerate(((-620, 470), (-690, 590), (-765, 670), (-840, 690))):
        k = round(math.tau * r / 88)
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * y, v + UP * (1.2 - 0.36 * h), UP - v * (1.2 - 0.36 * h), (math.tau * r / k * 0.93, 20, 84), W.BLUE if (i + 2 * h) % 5 == 0 else CROWD if (i + 2 * h) % 5 == 2 else JACKET, "put the jacket on", 446, 1130)
    for g in (-1, 1):                                                         # the people were already coming in
        for r in range(3):
            for i in range(4):
                a = g * (0.42 + 0.27 * i) - math.pi / 2 + (math.pi if False else 0); R = 830 + 80 * r; y = -330 + 100 * r; c = P(math.cos(a) * R * 1.0, y, math.sin(a) * R * 0.75)
                if np.linalg.norm(c + UP * 160) > 1090: continue
                sit(w, c, P(-c[0], 0, -c[2]), CROWD if (i + r) % 3 else W.BLUE, 0.82, ((1.2, 1.4), (1.1, 1.5)), "and they had paid"); fill(w, c - UP * 14, UP, P(-c[2], 0, c[0]), (80, 22, 150), RUFF, "and they had paid", 446, 1130)
    tb = P(700, 330, -300); disc(tb, UP, 130, JACKET, "it was the one for the chicken", 44, 18, lambda t: W.BLUE if t > 0.9 else JACKET)
    [fill(w, tb + P(g * 80, -70, 0), Z, UP, (20, 20, 104), JACKET, "it was the one for the chicken", 446, 1130) for g in (-1, 1)]
    ball(tb + P(-30, 58, 0), (62, 40, 46), CROWD, "it was the one for the chicken", 26, 13); [fill(w, tb + P(46 + 44 * m, 34 + 34 * m, -20), P(-0.6, 0.6, -0.5), P(1, 0.8, 0), (26 if m else 18, 13, 42), W.BLUE if m else JACKET, "he got a knife off the table", 446, 1130) for m in range(4)]
    man(w, P(-720, 330, -300), UP, P(0.8, 0, -0.6), RUFF, 1.05, ((0.4, 1.4), (1.0, 0.8)), part="she did the next line"); disc(P(-720, 316, -300), UP, 130, JACKET, "she did the next line", 44, 18, lambda t: W.BLUE if t > 0.9 else JACKET)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had to do the spots", "it kept running", "they want to laugh", "he got a knife off the table", "it was the one for the chicken", "limb", "and they had paid")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 40, -1240], [0, 60, 0], 66),
    "crowd": eye([-1000, 260, -1050], [-300, -260, 0], 84),
    "table": eye([1040, 560, -960], [300, 200, 0], 78),
}
PARTS = {"nucleus": "Marquees", "membrane": "Festmasks", "cytoplasm": ("Confetti", "even"), "sky": "Alwaysasurprise"}
FLORA = [
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cacatua", "Time", 4), ("Parasaurolophus", "Space", 2), ("Toucan", "Mass", 4), ("Kangaroo", "Charge", 2), ("Agapornis", "Mass", 4))]
HIVES = []
