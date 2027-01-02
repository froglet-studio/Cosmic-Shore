"""One of them has still got a wing and it is all right.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shecouldnotsayanything"
SEED = 3229
NAME = "She Ran Out of Time for the Last Sleeve"
DESCRIPTION = "She had got six brothers and somebody turned them into swans. And they could be boys for a quarter of an hour, every night, and then it was back to swans. And she said, how do I make it stop. And they said, it is too hard. And it was that you have to make six shirts, and they have to be made of flowers, little white ones that look like stars, and you must not speak, and you must not laugh, and it is for six years. So she went and she sat up a tree and she got on with it. And people said all sorts of things about her, and she could not say, that is not true. And they were going to burn her. And she was stood on the top of the sticks and she had got the shirts over her arm. And it was the last day. And then there was a noise and it was swans. And they came right down round her, and she threw the shirts on them, one, two, three, four, five, six. And they were boys. And the last one was not finished, it had only got one sleeve. And so he had got one arm and he had got one wing. He had it for ever. I would want to be that one."
SUBJECT = "The Six Swans, Brothers Grimm, sister sews six shirts of starflowers in silence, youngest brother keeps one swan's wing"
ORIGIN = {
    "maker": "six years and nobody allowed to talk",
    "today": "he has still got a wing",
    "needs": "one more sleeve",
}
FIRE, SHIRT, SWAN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for m in range(17):                                                      # you have to make six shirts
        y = 470 - 60 * m; rx = 480 + 8 * m + (30 if m > 10 else 0); rz = 440 + 10 * m; n = round(math.tau * rx / 80)
        if m == 0: rx, rz = 380, 340
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a))
            if v[2] < -0.45 and abs(y) < 330 and abs(v[0]) < 0.74: continue
            p = P(v[0] * rx, y, v[2] * rz)
            if 455 < np.linalg.norm(p) < 1112:
                fill(w, p, v + UP * (1.2 if m == 0 else 0), UP - v * (1.2 if m == 0 else 0), (math.tau * rx / n * 0.92, 13, 56), W.BLUE if m == 16 or (i + m) % 3 == 0 else SHIRT, "he had got the last shirt on", 446, 1130)
    for m in range(12):                                                      # it has to be made of flowers, that look like stars
        for e in (-1, 1):
            p = P(e * (372 + 5 * abs(m - 5)), 300 - 54 * m, -372 - 4 * m)
            for g in range(5): b = math.tau * g / 5; fill(w, p + P(math.cos(b), math.sin(b), 0) * 17, -Z, P(math.cos(b), math.sin(b), 0), (13, 13, 28), W.BLUE if m % 2 else FIRE, "little white ones that look like stars", 446, 1130)
    hc = P(0, 700, -60); ball(hc, (128, 146, 130), W.BLUE, "the last one was not finished", 54, 15, lambda q: FIRE if q[1] > 0.45 or q[2] > 0.3 else W.BLUE)
    for e in (-1, 1):
        fill(w, hc + P(e * 48, 14, -128), -Z, X, (24, 22, 26), SWAN, "the last one was not finished", 446, 1130); fill(w, hc + P(e * 48, 54, -124), -Z, X - UP * 0.2 * e, (15, 22, 50), FIRE, "the last one was not finished", 446, 1130)
    for i in range(5): fill(w, hc + P(-44 + 22 * i, -56 - 12 * (2 - abs(i - 2)), -122), -Z, X, (15, 22, 22), FIRE, "the last one was not finished", 446, 1130)
    tube(w, [P(-430, 330, -20), P(-700, 200, -130), P(-830, -60, -290)], [140, 126, 116], SHIRT, "it had only got one sleeve", 13, 54, lambda t, g: W.BLUE if g % 3 == 0 or t > 1.85 else SHIRT)      # and he had got one arm
    tube(w, [P(-830, -80, -300), P(-800, -260, -440), P(-640, -330, -580)], [58, 52, 48], W.BLUE, "he had got one arm", 8, 42, lambda t, g: W.BLUE)
    for k in range(4): fill(w, P(-590, -344 + 27 * (k - 1.5), -620), -Z, X, (24, 34, 78), W.BLUE, "he had got one arm", 446, 1130)
    for r in range(5):                                                       # and he had got one wing
        nf = 13
        for i in range(nf):
            t = i / (nf - 1); root = P(420 + 330 * t, 300 + 330 * math.sin(1.9 * t), -60 + 26 * r - 60 * t)
            d = W.unit(P(0.10 + 0.95 * t, -1.0 + 1.25 * t, 0.10))
            for k in range(2 + r):
                p = root + d * (30 + 64 * k)
                if 500 < np.linalg.norm(p) < 1112: fill(w, p, -Z + X * 0.2, d, (60 - 4 * r, 18, 62), W.BLUE if k == 1 + r or (i + r) % 6 == 0 else SWAN, "he had got one wing", 446, 1130)
    for i in range(14):                                                      # where it joins, still being feathers
        a = math.tau * i / 14; fill(w, P(445 + 30 * math.cos(a), 270 + 130 * math.sin(a), -40 + 130 * math.cos(a)), P(1, 0.2, 0), P(0, math.sin(a), math.cos(a)), (50, 16, 70), SWAN if i % 2 else W.BLUE, "he had got one wing", 446, 1130)
    def swan(c, f, k, up2):                                                  # and it was swans, and they came right down round her
        s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        ball(c, (66 * k, 56 * k, 96 * k), SWAN, "there was a noise and it was swans", 30, 13, lambda q: W.BLUE if q[1] < -0.4 else SWAN)
        T.limb(w, [c + f * 80 * k + u * 14 * k, c + f * 130 * k + u * 50 * k, c + f * 200 * k + u * 54 * k, c + f * 250 * k + u * 30 * k], 22 * k, SWAN, 32)
        ball(c + f * 270 * k + u * 26 * k, 28 * k, SWAN, "there was a noise and it was swans", 10, 13); fill(w, c + f * 316 * k + u * 18 * k, u, f, (18, 15, 40 * k), FIRE, "there was a noise and it was swans", 446, 1130)
        for g in (-1, 1):
            for i in range(6):
                for j in range(2):
                    p = c + s * g * (74 + 42 * i) * k + u * (12 + up2 * 26 * i) * k - f * (12 * i + 66 * j - 20) * k
                    if 480 < np.linalg.norm(p) < 1112: fill(w, p, u - s * g * 0.4 * up2, f - s * g * 0.25, (39 * k, 13, 63 * k), W.BLUE if j else SWAN, "there was a noise and it was swans", 446, 1130)
    swan(P(-560, 640, -330), W.unit(P(0.5, -0.6, -0.5)), 0.95, 1.0); swan(P(-820, 330, 260), W.unit(P(0.4, -0.5, -0.7)), 0.9, 0.8); swan(P(520, -420, -640), W.unit(P(-0.8, -0.45, 0.2)), 0.9, 1.0)
    swan(P(-300, 560, 640), W.unit(P(0.5, -0.4, -0.7)), 0.95, 1.0); swan(P(640, 300, 640), W.unit(P(-0.5, -0.5, -0.6)), 0.95, 0.8)
    pl = P(-60, -760, -600)                                                  # she was stood on the top of the sticks
    for m in range(5):
        for i in range(-4 + m // 2, 5 - m // 2):
            d = X if m % 2 else Z; o = Z if m % 2 else X; p = pl + o * 48 * i + UP * (34 * m - 100)
            for j in (-1, 0, 1):
                pp = p + d * 104 * j * (1 - 0.1 * m)
                if np.linalg.norm(pp) < 1112: fill(w, pp, UP, d, (32, 30, 98 * (1 - 0.1 * m)), W.BLUE if (i + j) % 4 == 0 else FIRE, "she was stood on the top of the sticks", 446, 1130)
    for i in range(22):
        a = math.tau * i / 22; b = pl + P(math.cos(a) * 250, -120, math.sin(a) * 190)
        for m in range(3): p = b + UP * 58 * m - P(math.cos(a), 0, math.sin(a)) * 16 * m; fill(w, p, P(math.cos(a), 0, math.sin(a)), UP + X * 0.3 * math.sin(m + i), (38 - 9 * m, 24, 56), W.BLUE if m == 2 else FIRE, "they were going to burn her", 446, 1130) if np.linalg.norm(p) < 1112 else None
    g0 = pl + UP * 80; f = W.unit(P(0.3, 0, -1)); s = np.cross(UP, f); man(w, g0, UP, f, FIRE, 1.55, ((0.4, 1.4), (0.5, 1.2)), 0.1, hat=W.BLUE, part="she could not say that is not true")
    for g in (-1, 1):
        for i in range(3): fill(w, g0 + UP * (420 + 30 * i) + s * g * (110 + 40 * i) + f * 60, f, UP + s * g, (62, 13, 54), SHIRT if i % 2 == 0 else W.BLUE, "she threw the shirts on them", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -935, 66 * k)
            if np.linalg.norm(p) < 1112 and (i + k) % 3: fill(w, p, UP, X, (62, 13, 62), W.BLUE if (i * k) % 4 == 0 else SHIRT if i % 2 else SWAN, "it was the last day", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the last one was not finished", "little white ones that look like stars", "he had got one arm", "she could not say that is not true", "she threw the shirts on them", "there was a noise and it was swans", "limb", "it had only got one sleeve", "he had got one wing", "he had got the last shirt on", "they were going to burn her", "she was stood on the top of the sticks", "it was the last day")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([260, -420, -1290], [-20, -560, -300], 84),
    "wing": eye([1040, 420, -640], [300, 160, 0], 94),
    "swans": eye([-960, 640, -560], [-60, 200, 0], 98),
}
PARTS = {"nucleus": "Hearts", "membrane": "Swans", "cytoplasm": ("Star", "even"), "sky": "Reedtip"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Space", 4), ("MoleCricket", "Mass", 4), ("Cicada", "Charge", 5), ("LeafInsect", "Time", 4), ("Lacewing", "Time", 4))]
HIVES = []
