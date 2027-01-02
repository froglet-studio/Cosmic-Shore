"""It is a macaroni and he is filling it in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadstoppeddoingtheonesforsinging"
SEED = 3597
NAME = "He Did Thirty Nine Operas and Then He Did the Dinner"
DESCRIPTION = "He was the most famous one in the world, and he wrote so fast that he did one in thirteen days. And he did them in bed. And once he dropped a page on the floor, and it was cold, and he did not want to get out, and so he did another one. And then he was thirty seven, and he stopped. And everybody said, why. And he said, I have got something on the stove. And he had a syringe, and it was silver, and it was for macaroni. And you put the inside in it, and it was goose liver and it was truffles and it was cream and it was a bit of ham. And you had one macaroni at a time. And you put the end in, and you had to push very gently, and you had to think of something slow. And people came on a Saturday, and it was the best people in Paris, and there were eighteen round the table, and the rest of them had to eat before they came and they got to listen. And he did it all himself, and he had got a wig on, and if it was cold he had two wigs on. And he wrote some little ones for the piano, and there was one called four starters, and there was radishes, and there was anchovies, and there was gherkins, and there was butter. And he said that he had only cried three times. And once it was when they did not like his opera. And once it was a violin. And once it was in a boat, and there was a turkey, and it had got truffles in it, and it went over the side."
SUBJECT = "Gioachino Rossini, 1792 to 1868, who retired from opera at 37 after William Tell and turned to cookery in Paris; the silver syringe for stuffing macaroni with foie gras, the Saturday soirees, Quatre hors d'oeuvres, and the turkey lost overboard."
ORIGIN = {
    "maker": "somebody who had stopped working",
    "today": "he is thinking of something slow",
    "needs": "one more macaroni",
}
PASTA, SAUCE, GUEST = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def loop(k):                                                              # a macaroni, and there were a lot of them: they go right round the core
        a0 = 2.399 * k; tl = math.radians((18, 62, -48, 90, -20)[k % 5]); u = P(math.cos(a0), 0, math.sin(a0)); v = P(-math.sin(a0) * math.cos(tl), math.sin(tl), math.cos(a0) * math.cos(tl)); return u, v
    for k in range(5):
        u, v = loop(k); R = (610, 700, 790, 880, 960)[k]; L = (3.7, 3.3, 3.0, 2.6, 2.3)[k]; pts = [(u * math.cos(s_ * L + k) + v * math.sin(s_ * L + k)) * R for s_ in np.linspace(0, 1, 15)]
        tube(w, pts, [76] * 15, PASTA, "you had one macaroni at a time", 11, 66, lambda t, kk, k=k: SAUCE if t > 0.97 or t < 0.03 else W.BLUE if (kk % 11) in (0, 5) else PASTA, 9)
    sg = P(-330, 470, -640); d = W.unit(P(0.72, -0.62, 0.10)); s1 = W.unit(np.cross(d, Z)); s2 = np.cross(s1, d)   # and he had a syringe and it was silver
    for m in range(9): R = 86; [fill(w, sg + d * (-230 + 48 * m) + (s1 * math.cos(q) + s2 * math.sin(q)) * R, s1 * math.cos(q) + s2 * math.sin(q), d, (58, 15, 45), GUEST if m in (0, 8) else W.BLUE if z % 2 else SAUCE, "he had a syringe and it was silver", 446, 1130) for z in range(9) for q in [math.tau * z / 9] if 500 < np.linalg.norm(sg + d * (-230 + 48 * m) + (s1 * math.cos(q) + s2 * math.sin(q)) * R) < 1100]
    tube(w, [sg + d * 200, sg + d * 262, sg + d * 330], [62, 26, 15], W.BLUE, "he had a syringe and it was silver", 8, 34); rod(sg - d * 250, sg - d * 400, 30, W.BLUE, "you had to push very gently", 40) if np.linalg.norm(sg - d * 400) < 1090 else rod(sg - d * 250, sg - d * 330, 30, W.BLUE, "you had to push very gently", 40); disc(sg - d * 345, -d, 74, GUEST, "you had to push very gently", 36, 18)
    for e in (-1, 1): [fill(w, sg - d * 240 + s1 * e * (120 + 30 * math.sin(q)) + d * 34 * math.cos(q), s2, s1 * e * math.cos(q) - d * math.sin(q), (18, 18, 36), GUEST, "you had to push very gently", 446, 1130) for q in (0.2, 0.9, 1.6, 2.3, 3.0)]
    ro = P(-560, -800, -470); man(w, ro, UP, W.unit(P(0.6, 0.4, -0.6)), SAUCE, 2.6, ((1.2, 2.2), (1.3, 1.4)), 0.1, part="he did it all himself"); ball(ro + UP * 210 + P(50, 0, -60), (150, 130, 130), W.BLUE, "he did it all himself", 40, 14, lambda q: SAUCE if q[1] > 0.7 or abs(q[0]) < 0.12 else W.BLUE); hr = ro + UP * 500; hd(hr, 88, P(0.6, 0.2, -0.7), W.BLUE, GUEST, "he did it all himself", 1.2); [ball(hr + P(0, 78 + 58 * v, 10), (96 - 14 * v, 42, 92 - 14 * v), GUEST, "he had two wigs on", 26, 13, lambda q: W.BLUE if q[1] > 0.75 else GUEST) for v in (0, 1)]
    for i in range(-4, 5):                                                    # and there was a table, and there were eighteen
        for j in range(-2, 2): p = P(150 + 88 * i, -740 - 0.0001 * (88 * i) ** 2, -560 + 88 * j); (fill(w, p, P(0, 1, -0.12), X, (84, 38, 84), W.BLUE if (i + j) % 2 else GUEST, "it was the best people in Paris", 446, 1130) if np.linalg.norm(p) < 1104 else None)
    for n in range(5): c = P(-60 + 118 * n, -700, -560 - 34 * (n % 2)); disc(c, P(0, 1, -0.2), 50, W.BLUE, "four starters", 26, 12, lambda t: PASTA if t > 0.8 else W.BLUE); [ball(c + P(26 * math.cos(q), 26, 26 * math.sin(q)), 17, (SAUCE, GUEST, PASTA, SAUCE, GUEST)[n], "four starters", 12, 11) for q in (0, 2.1, 4.2)]
    for n in range(5): c = P(-20 + 150 * n, -800 + 30 * (n > 2), -330 + 20 * n); man(w, c, UP, W.unit(P(0.1 * (2 - n), 0, -1)), (GUEST, W.BLUE, PASTA, GUEST, W.BLUE)[n], 1.7, ((1.2, 1.3), (1.2, 1.2)), 0.0, part="they got to listen") if 520 < np.linalg.norm(c) < 1090 else None; hd(c + UP * 328, 54, P(0.1 * (2 - n), 0, -1), W.BLUE if n % 2 == 0 else GUEST, (SAUCE, GUEST)[n % 2], "they got to listen")
    tk = P(700, 380, -470); ball(tk, (110, 90, 90), SAUCE, "there was a turkey and it went over the side", 34, 14, lambda q: W.BLUE if q[1] > 0.8 else SAUCE); [tube(w, [tk + P(60 * e, -40, -50), tk + P(130 * e, -90, -70), tk + P(170 * e, -80, -80)], [42, 28, 15], SAUCE, "there was a turkey and it went over the side", 7, 34, lambda t, k: W.BLUE if t > 0.8 else SAUCE) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a syringe and it was silver", "you had to push very gently", "he had two wigs on", "he did it all himself", "four starters", "there was a turkey and it went over the side", "it was the best people in Paris")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "macaroni": eye([0, 100, -2050], [0, 0, 0], 82),
    "syringe": eye([-560, 560, -1480], [-120, 140, -60], 70),
    "table": eye([260, -280, -1600], [100, -260, -60], 68),
}
PARTS = {"nucleus": "Crockery", "membrane": "Knotwork", "cytoplasm": ("Spoon", "even"), "sky": "Candlelight"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Penguin", "Mass", 4), ("Elasmotherium", "Charge", 2), ("Wolf", "Space", 2), ("Seal", "Mass", 2), ("Firefish", "Time", 4))]
HIVES = []
