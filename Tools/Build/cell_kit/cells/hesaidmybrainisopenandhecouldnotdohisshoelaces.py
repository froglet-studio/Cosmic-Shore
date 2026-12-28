"""It is a suitcase and it has got everything in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidmybrainisopenandhecouldnotdohisshoelaces"
SEED = 3658
NAME = "He Came to Stay and He Asked You a Sum at the Door"
DESCRIPTION = "He had one suitcase, and it was half empty, and it was everything he had got. And he had not got a house. And he would come to your door, and he would say, my brain is open. And he would stay for three or four days, and you did sums with him, and then he went to somebody else. And he did it for fifty years. And he could not butter a piece of toast. And he got up at four in the morning and he banged the saucepans, and it was so that you would get up too and do some more. And he had a silk thing for his skin, and you had to wash it. And he could not open a carton of juice, and so he stabbed it, and it was all up the wall. And he called children epsilons, and it is a very small thing. And he said that there is a book, and it has got all the best ways of doing every sum in it, and nobody is allowed to look. And if you did a very good one he said, that is out of the book. And if somebody won him a prize he gave it away, and he kept enough for the bus. And he did one with five hundred people. And so if you did one with him you are a one. And if you did one with somebody who did one with him you are a two. And I know somebody who is a six."
SUBJECT = "Paul Erdos, the wandering mathematician who lived out of a suitcase, his collaborators, and the Erdos number as a graph of who has worked with whom."
ORIGIN = {
    "maker": "somebody who wanted to go home",
    "today": "he has just knocked",
    "needs": "him to put it back in his pocket",
}
CASE, SUM, PEOPLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # one suitcase, and it was everything he had got: it is open, the bottom in front and below, the lid standing up behind, and the core is what was in it
    def pane(c, nn, al, n, m, D, part, s=100, th=8, lid=0):
        si = np.cross(nn, al); [(fill(w, c + al * s * (i - (n - 1) / 2) + si * s * (j - (m - 1) / 2), nn, al, (s * 0.95, th, s * 0.95), W.BLUE if (i in (2, n - 3)) else (SUM if i % 4 == 1 else PEOPLE if i % 4 == 3 else D) if lid else D, part, 446, 1130) if 500 < np.linalg.norm(c + al * s * (i - (n - 1) / 2) + si * s * (j - (m - 1) / 2)) < 1096 else None) for i in range(n) for j in range(m)]
    pane(P(0, -600, 0), UP, X, 15, 9, CASE, "it was half empty and it was everything he had got")
    for e in (-1, 1): pane(P(760 * e, -440, 0), -X * e, Z, 9, 3, CASE, "it was half empty and it was everything he had got"); pane(P(0, -510, 455 * e), -Z * e, X, 15, 2, CASE, "it was half empty and it was everything he had got")
    ln = W.unit(P(0, 0.93, 0.36)); ln2 = np.cross(X, ln); pane(P(0, 130, 660), W.unit(np.cross(ln, X)) * 1.0, X, 15, 9, CASE, "it was half empty and it was everything he had got", lid=1)
    hdl = [P(-150, -500, -520), P(-120, -480, -610), P(0, -470, -640), P(120, -480, -610), P(150, -500, -520)]; tube(w, hdl, [28, 34, 38, 34, 28], SUM, "it was half empty and it was everything he had got", 7, 44); [disc(P(420 * e, -500, -480), -Z, 52, SUM, "it was half empty and it was everything he had got", 26, 24) for e in (-1, 1)]
    # if you did one with him you are a one: he is a dot, and there are five hundred of them, and they go out and out
    rng = np.random.default_rng(3658); lay = {}
    for lv, (R, n_) in enumerate(((590, 8), (790, 15), (980, 24))):
        pts = [np.array(d) * (R + 30 * math.sin(3.7 * i)) for i, d in enumerate(np.array(W.fibonacci(n_ * 2))) if d[1] > (-0.28 if lv == 0 else 0.02)]; lay[lv] = pts
        for i, p in enumerate(pts): ball(p, (50, 40, 32)[lv], (PEOPLE, SUM, PEOPLE)[lv], ("if you did one with him you are a one", "if you did one with somebody who did you are a two", "I know somebody who is a six")[lv], 24 if lv < 2 else 20, 13, lambda q: W.BLUE if q[1] > 0.7 else (PEOPLE, SUM, PEOPLE)[lv]) if np.linalg.norm(p) < 1050 else None
    for lv in (1, 2):
        for i, p in enumerate(lay[lv]):
            near_ = sorted(lay[lv - 1], key=lambda q: np.linalg.norm(q - p))[:2 if lv == 1 else 1 + i % 2]
            for q in near_: d = W.unit(q - p); rod(p + d * 56, q - d * 66, 15, SUM if lv == 1 else PEOPLE, "if you did one with somebody who did you are a two", 58, 3)
    near2 = sorted(lay[1], key=lambda q: q[2])[:10]; [rod(near2[i] + W.unit(near2[i + 3] - near2[i]) * 56, near2[i + 3] - W.unit(near2[i + 3] - near2[i]) * 56, 13, SUM, "if you did one with somebody who did you are a two", 58, 3) for i in range(0, 7, 2) if np.linalg.norm((near2[i] + near2[i + 3]) / 2) > 540]
    him = P(-420, -550, -700); man(w, him, UP, W.unit(P(0.75, 0, -0.65)), PEOPLE, 2.0, ((1.3, 2.0), (0.9, 0.4)), 0.45, part="he said my brain is open"); h = him + UP * 390; hd(h, 72, P(0.6, 0.1, -0.8), W.BLUE, SUM, "he said my brain is open"); [fill(w, h + UP * (78 + 26 * m) + P(math.cos(q), 0, math.sin(q)) * (34 + 34 * m), W.unit(P(math.cos(q), 0.5, math.sin(q))), UP, (30, 11, 40), SUM, "he said my brain is open", 446, 1130) for m in range(2) for q in [math.tau * z_ / 6 for z_ in range(6)]]
    ct = P(380, -470, -650); [fill(w, ct + UP * 60 * v + nn * 50, nn, UP, (94, 14, 56), W.BLUE if v == 1 else SUM, "he could not open the juice and so he stabbed it", 446, 1130) for v in range(3) for nn in (X, -X, Z, -Z)]; [fill(w, ct + P(-70 - 46 * m, 150 + 50 * math.sin(m * 0.8), -20 * m), P(0, 0.5, -1), W.unit(P(-1, 0.6 - 0.3 * m, 0)), (34 - 3 * m, 16, 44), PEOPLE, "he could not open the juice and so he stabbed it", 446, 1130) for m in range(6)]; bk = P(60, -500, -560); [fill(w, bk + P(e * (40 + 50 * v), 14 + 14 * v, 48 * u), W.unit(P(-0.3 * e, 1, 0)), X, (48, 13, 50), W.BLUE if v else SUM, "there is a book and nobody is allowed to look", 446, 1130) for e in (-1, 1) for v in range(2) for u in (-1, 0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said my brain is open", "he could not open the juice and so he stabbed it", "there is a book and nobody is allowed to look", "if you did one with him you are a one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "case": eye([0, 160, -2050], [0, 20, 0], 86),
    "him": eye([160, -160, -1750], [-80, -340, -300], 62),
    "over": eye([-950, 820, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Molecule", "membrane": "Neurons", "cytoplasm": ("Suitcase", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 4), ("WeaverBird", "Space", 4), ("Gallus", "Time", 4), ("Squirrel", "Mass", 3), ("Musca", "Charge", 4))]
HIVES = []
