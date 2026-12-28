"""It is a man at a desk and he would rather not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasverypoliteaboutit"
SEED = 3427
NAME = "They Have Moved to Another Building and He Has Not"
DESCRIPTION = "It was an office, and it had got two windows, and one of them looked at a white wall and one of them looked at a black one. And there was a new man, and he was very quiet and very clean. And they put him in the corner, behind a green screen, so that you could shout for him and not have to look. And he copied things out. He did it all day, and he did it by the candle. And on the third day somebody said, come and check this with me. And he said, I would prefer not to. And they thought that they had not heard it. And they said it again. And so did he. And after that he preferred not to go to the post office. And he preferred not to say where he was from. And there were ginger biscuits in his drawer, and that was all there was. And then he preferred not to do the copying. And he stood and he looked at the wall. And they said, you will have to go, and he was still there on the Monday. He lived there. So they moved. They took it all out from round him, the desks and the shelves, and they folded up the screen, and there he was."
SUBJECT = "Bartleby, the Scrivener by Herman Melville, 1853: a Wall Street lawyer's copyist who would prefer not to, the green folding screen, the window on a brick wall, ginger nuts, Turkey and Nippers."
ORIGIN = {
    "maker": "somebody who had asked him to do it, and he had preferred not to",
    "today": "they have moved to another building",
    "needs": "nothing, thank you",
}
BRICK, SCREEN, DESK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for x in range(-10, 11):                                                  # one of them looked at a white wall and one of them looked at a black one
        for y in range(-8, 13):
            p = P(x * 80 + 40 * (y % 2), y * 66, 560); 
            if np.linalg.norm(p) < 1095: fill(w, p, -Z, X, (62, 24, 76), W.BLUE if (x * 7 + y * 5) % 23 == 0 else DESK if (x * 3 + y * 7) % 17 == 0 else BRICK, "he stood and he looked at the wall", 446, 1130)
    for g in (-1, 1):                                                         # it had got two windows
        [fill(w, P(g * 470, -430 + 74 * y, -240 + 84 * z), P(-g, 0, 0), UP, (81, 34, 71), W.BLUE if z == 0 else BRICK if (y + z) % 5 == 0 else DESK, "it had got two windows", 446, 1130) for y in range(13) for z in range(9)]; [fill(w, P(-440 + 74 * x, g * 480, -240 + 84 * z), P(0, -g, 0), X, (81, 34, 71), W.BLUE if z == 0 else BRICK if (x + z) % 5 == 0 else DESK, "it had got two windows", 446, 1130) for x in range(13) for z in range(9)]
        [fill(w, P(g * 545, -500 + 76 * y, -270), P(0.2 * g, 0, -1), UP, (92, 30, 73), W.BLUE if y % 4 == 0 else DESK, "it had got two windows", 446, 1130) for y in range(15)]; [fill(w, P(-490 + 76 * x, g * 548 + 10, -276), P(0, 0.2 * g, -1), X, (92, 30, 73), W.BLUE if x % 4 == 0 else DESK, "it had got two windows", 446, 1130) for x in range(14)]
    for g in (-1, 1):                                                         # behind a green screen
        q0 = P(g * 610, 0, -120); 
        for f_ in range(4):
            d = W.unit(P(g * 0.62, 0, -0.78 if f_ % 2 == 0 else 0.78)); n_ = np.cross(UP, d)
            for u in range(3): [fill(w, q0 + d * (36 + 72 * u) + UP * (-830 + 78 * y), n_, UP, (68, 20, 75), W.BLUE if y in (0, 17) or (u == 1 and y % 6 == 3) else DESK if y in (1, 16) else SCREEN, "behind a green screen", 446, 1130) for y in range(18 - 2 * f_) if 450 < np.linalg.norm(q0 + d * (36 + 72 * u) + UP * (-830 + 78 * y)) < 1095]
            q0 = q0 + d * 222
    ba = P(40, -935, -420); man(w, ba, UP, Z, DESK, 2.3, ((0.1, 0.1), (0.2, 0.3)), 0.0, hat=None, part="there he was"); [fill(w, ba + UP * (300 - 62 * h) + P(math.cos(q), 0, math.sin(q)) * (62 + 6 * h), P(math.cos(q), 0, math.sin(q)), UP, (36, 13, 58), W.BLUE if h == 0 else DESK, "there he was", 446, 1130) for h in range(4) for q in [math.tau * z / 12 for z in range(12)]]; [fill(w, ba + P(0, 330, 0) + P(math.cos(q) * 50, 0, math.sin(q) * 50), P(math.cos(q), 0, math.sin(q)), UP, (26, 12, 26), W.BLUE, "there he was", 446, 1130) for q in [math.tau * z / 10 for z in range(10)]]
    dk = P(-430, -640, -560); [fill(w, dk + P(62 * x, 0.35 * 62 * z, 62 * z), P(0, 1, -0.35), X, (59, 24, 59), W.BLUE if (x + z) % 4 == 0 else SCREEN if abs(x) == 2 else DESK, "he copied things out", 446, 1130) for x in range(-2, 3) for z in range(-1, 2)]; [rod(dk + P(120 * a, -40, 60 * b), dk + P(130 * a, -300, 70 * b), 26, DESK, "he copied things out", 46, 3) for a in (-1, 1) for b in (-1, 1)]; [fill(w, dk + P(-40 + 10 * math.sin(m * 3), 30 + 13 * m, 10), UP, P(math.cos(m), 0, math.sin(m)), (92, 9, 66), W.BLUE if m % 3 else SCREEN, "he copied things out", 446, 1130) for m in range(9)]; rod(dk + P(110, 30, 30), dk + P(110, 130, 30), 24, W.BLUE, "he did it by the candle", 34); [fill(w, dk + P(110, 156 + 34 * m, 30), -Z, UP, (28 - 12 * m, 18, 34), BRICK, "he did it by the candle", 446, 1130) for m in range(2)]
    [ball(P(-250 + 62 * m, -925, -650 + 18 * (m % 2)), (28, 11, 28), BRICK, "there were ginger biscuits in his drawer", 17, 10, lambda q: W.BLUE if q[1] > 0.8 else BRICK) for m in range(5)]
    for n in range(3):                                                        # so they moved
        p = P(300 + 190 * n, -930, -640 + 130 * n); man(w, p, UP, W.unit(P(1, 0, 0.35)), (BRICK, SCREEN, BRICK)[n], 1.45, ((1.6, 1.9), (1.5, 1.7)), 1.0, hat=(DESK if n % 2 else W.BLUE), part="so they moved")
    [fill(w, P(300 + 70 * m, -500 + 76 * y, -640 + 48 * m), P(0.5, 0, -0.9), P(0.9, 0, 0.6), (73, 40, 80), W.BLUE if y == 1 else BRICK if (m + y) % 3 else SCREEN, "the desks and the shelves", 446, 1130) for m in range(6) for y in range(3) if np.linalg.norm(P(300 + 70 * m, -500 + 76 * y, -640 + 48 * m)) < 1090]
    for n, x in enumerate((-300, 0, 300)): c = P(x, 640, -200); ball(c, (74, 80, 72), (SCREEN, BRICK, SCREEN)[n], "they thought that they had not heard it", 29, 13, lambda q, n=n: DESK if q[1] > 0.45 else (SCREEN, BRICK, SCREEN)[n]); [ball(c + P(g * 28, 6, -70), 15, W.BLUE, "they thought that they had not heard it", 11, 10) for g in (-1, 1)]; tube(w, [c + P(70, -60, -30), c + P(110, 0, -60), c + P(84, 40, -70)], [22, 20, 17], (SCREEN, BRICK, SCREEN)[n], "they thought that they had not heard it", 7, 30); ball(c + P(0, -14, -80), 14, BRICK, "they thought that they had not heard it", 10, 9)
    for x in range(-12, 13): [fill(w, P(x * 88, -960, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else DESK if (x + z) % 2 else SCREEN, "he was still there on the Monday", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -960, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there he was", "he did it by the candle", "they thought that they had not heard it", "there were ginger biscuits in his drawer", "he copied things out", "so they moved", "the desks and the shelves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, -520, -1660], [0, -420, 0], 66),
    "screen": eye([-980, 220, -1180], [-120, -60, 0], 84),
    "above": eye([320, 1080, -720], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Post", "membrane": "Bottles", "cytoplasm": ("Pencil", "even"), "sky": "Office"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Mass", 4), ("Cockroach", "Time", 4), ("Mouse", "Time", 3), ("Musca", "Space", 4), ("Koala", "Space", 2))]
HIVES = []
