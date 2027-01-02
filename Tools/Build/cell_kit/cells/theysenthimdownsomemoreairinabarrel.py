"""He is at the bottom of the sea, and he has got a candle and a little table.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theysenthimdownsomemoreairinabarrel"
SEED = 3776
NAME = "He Had His Dinner Down There and His Pen Would Not Work"
DESCRIPTION = "There was a ship that had sunk, and it had got a lot of elephants' teeth in it, and somebody wanted them back. And there was a man who usually did stars. And he said that he would have a think. And he made a big bell, out of wood, and it was covered in lead, and it had a window in the top. And you sit in it, on a bench that goes round, and they let you down. And the water comes up a bit, and then it stops. And that is because there is no room for it. And it goes stuffy. So he had two barrels, and they went up, and they went down, and they were full of air, and you put your hand out and you got hold of the pipe. And it went whoosh. And it was cold, and it was very nice. And he stayed down there for an hour and a half, and there were five of them, and they were at the bottom. And the sun came in through the window, and it was so clear that he could read. And when it was cloudy he lit a candle. And his ears hurt, and he said that it was like a quill being pushed in, and then it went pop. And one of the men had chewed some paper and put that in, and it had gone in and the doctor had to get it out. And he made a hat, and it was a little bell, so that you could go for a walk. And you had a pipe on it, and it went back to the big one. And he wrote on bits of lead with an iron pen, and he sent them up. And it said, a bit to the left. And everybody forgets about that. They only remember the comet."
SUBJECT = "Edmond Halley's diving bell of 1691, supplied with air by weighted barrels, tried in the Thames and off the Sussex coast."
ORIGIN = {
    "maker": "a man who usually did stars",
    "today": "they are at the bottom, and he is writing a letter on a bit of lead",
    "needs": "some more air, and could it be a cold one",
}
BELL, SEA, LIGHT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he made a big bell out of wood, and it was covered in lead, and it had a window in the top
    for m in range(12):
        u = (m + 0.5) / 12; y = 640 - 1010 * u; R = 330 + 400 * u ** 0.55 + (50 if m == 11 else 0) - (60 if m == 0 else 0); k = max(8, round(math.tau * R / 104))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); fa = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))); q = o * R + UP * y
            if fa < 0.74 and 1 < m < 11 or np.linalg.norm(q) < 470: continue
            fill(w, q, W.unit(o + UP * 0.45 * (1 - u)), P(-math.sin(a), 0, math.cos(a)), (78, 9, math.tau * R / k * 0.91), W.BLUE if m in (3, 8) and n % 2 else LIGHT if m == 11 and n % 2 else BELL, "he made a big bell out of wood", 446, 1130)
    for r, R in enumerate((70, 160, 250)): [fill(w, P(math.cos(a) * R, 700, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (82, 13, math.tau * R / k * 0.88), LIGHT if r < 2 else BELL, "it had a window in the top", 446, 1130) for k in [(5, 10, 16)[r]] for a in np.linspace(0, math.tau, k, endpoint=False)]
    [rod(P(120 * math.cos(v), 720, 120 * math.sin(v)), P(20 * math.cos(v), 920, 20 * math.sin(v)), 14, W.BLUE, "they let you down", 50) for v in np.linspace(0.4, math.tau + 0.4, 4, endpoint=False)]; rod(P(0, 925, 0), P(0, 1090, 0), 20, W.BLUE, "they let you down", 46)
    # there is a bench that goes round, and there were five of them
    for n in range(26):
        a = math.radians(-46 + 272 * (n + 0.5) / 26); o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * (600 - 62 * j_) - UP * 330, UP, P(-math.sin(a), 0, math.cos(a)), (57, 14, math.radians(272 / 26) * 600 * 0.9), W.BLUE if (n + j_) % 4 == 0 else BELL, "on a bench that goes round", 446, 1130) for j_ in range(2)]
    for n, d_ in enumerate((-36, 6, 90, 174, 216)): a = math.radians(d_); o = P(math.cos(a), 0, math.sin(a)); b = o * 590 - UP * 312; g = W.unit(-o * 0.6 - Z * 0.8); C_ = (LIGHT, SEA)[n % 2]; sit(w, b, g, C_, 1.2, ((0.9, 1.2), (1.1, 1.8 if n == 1 else 1.1)), "there were five of them at the bottom") if d_ != 90 else None; hd(b + UP * 148, 42, g, W.BLUE, BELL, "there were five of them at the bottom", n == 0) if d_ != 90 else None
    c = P(0, -400, -520); disc(c, UP, 118, LIGHT, "he lit a candle and he had a little table", 44, 12, lambda t: W.BLUE if t > 0.85 else LIGHT); rod(c - UP * 14, c - UP * 190, 18, BELL, "he lit a candle and he had a little table", 48); tube(w, [c + UP * 12 + X * 60, c + UP * 74 + X * 60], [14, 13], W.BLUE, "he lit a candle and he had a little table", 6, 30); tube(w, [c + UP * 80 + X * 60, c + UP * 104 + X * 60, c + UP * 136 + X * 60], [6, 13, 3], LIGHT, "he lit a candle and he had a little table", 5, 22); [fill(w, c + P(-50 + 40 * i, 13, -14), UP, Z, (34, 9, 46), W.BLUE, "he wrote on bits of lead with an iron pen", 446, 1130) for i in (0, 1)]
    # he had two barrels, and they went up, and they went down, and they were full of air
    for e, y in ((-1, 330), (1, -170)):
        q = P(880 * e, y, -180); tube(w, [q - UP * 110, q - UP * 40, q + UP * 40, q + UP * 110], [62, 82, 82, 62], LIGHT, "two barrels and they were full of air", 13, 40, lambda t, k: W.BLUE if k in (1, 4) else LIGHT); rod(q + UP * 116, P(880 * e, 610, -180), 9, W.BLUE, "two barrels and they were full of air", 50) if y < 480 else None; tube(w, [q - UP * 100, q - UP * 190 - X * 50 * e, P(760 * e, min(y - 240, -420), -180), P(660 * e, -470, -200)], [15, 14, 14, 12], SEA, "you got hold of the pipe and it went whoosh", 6, 38); [ball(q + P(20 * math.sin(3 * i), 150 + 52 * i, 20 * math.cos(2 * i)), 13 + 3 * i, W.BLUE, "you got hold of the pipe and it went whoosh", 9, 8) for i in range(5) if np.linalg.norm(q + UP * (150 + 52 * i)) < 1080]
    # he made a hat, and it was a little bell, so that you could go for a walk
    b = P(470, -880, -470); g = W.unit(P(0.5, 0, -0.8)); man(w, b, UP, g, SEA, 1.5, ((1.2, 1.2), (0.6, 0.8)), 0.8, part="he made a hat so that you could go for a walk"); h = b + UP * 294; [[fill(w, h + P(math.cos(v), 0, math.sin(v)) * (46 + 15 * m) + UP * (62 - 42 * m), W.unit(P(math.cos(v), 0.4, math.sin(v))), P(-math.sin(v), 0, math.cos(v)), (39, 11, math.tau * (46 + 15 * m) / 9 * 0.88), W.BLUE if m == 1 and abs(P(math.cos(v), 0, math.sin(v)) @ g) > 0.8 else BELL, "he made a hat so that you could go for a walk", 446, 1130) for v in np.linspace(0, math.tau, 9, endpoint=False)] for m in range(3)]; tube(w, [h + UP * 90, h + UP * 170 - X * 60, P(330, -400, -470)], [9, 9, 9], LIGHT, "he made a hat so that you could go for a walk", 5, 38)
    # there was a ship that had sunk, and it had got elephants' teeth in it
    for r in range(6): R = 380 + 118 * r; k = round(math.tau * R / 120); [fill(w, P(math.cos(a) * R, -760 - 0.0 * R + 20 * math.sin(5 * a + 2 * r), math.sin(a) * R), W.unit(UP + 0.25 * P(math.cos(5 * a), 0, math.sin(3 * a))), P(-math.sin(a), 0, math.cos(a)), (106, 10, math.tau * R / k * 0.9), W.BLUE if (n * 3 + r) % 5 == 0 else SEA, "and they were at the bottom", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 770) < 1110]
    for i in range(8): x = -760 + 74 * i; [rod(P(x, -745, -330 + 110 * e), P(x + 10, -590 + 14 * abs(i - 4), -330 + 200 * e), 18, BELL, "there was a ship that had sunk", 50) for e in (-1, 1) if np.linalg.norm(P(x, -745, -330 + 110 * e)) < 1110]
    for i in range(7): c = P(-560 + 60 * i, -730 + 12 * (i % 2), -640 + 26 * (i % 3)); tube(w, [c, c + P(40, 60, -10), c + P(110, 86, -20)], [18, 14, 6], W.BLUE if i % 2 else LIGHT, "it had got a lot of elephants' teeth in it", 6, 32)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he made a big bell out of wood", "there were five of them at the bottom", "he made a hat so that you could go for a walk", "two barrels and they were full of air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "inside": eye([0, 0, -1650], [0, -220, -300], 54),
    "walk": eye([650, -400, -1650], [450, -640, -450], 44),
    "tusks": eye([-500, -300, -1600], [-450, -680, -500], 48),
}
PARTS = {"nucleus": "Lightship", "membrane": "Carpstreamers", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 2), ("Firefish", "Charge", 4), ("Fregata", "Mass", 4), ("Microraptor", "Time", 4), ("Merops", "Mass", 4))]
HIVES = []
