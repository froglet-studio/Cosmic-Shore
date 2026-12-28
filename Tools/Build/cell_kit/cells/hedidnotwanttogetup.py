"""It is a stove and it is going to see the king.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnotwanttogetup"
SEED = 3388
NAME = "He Did Not Even Take His Feet Down"
DESCRIPTION = "He was the youngest one and he liked it on top of the stove, because it was warm. And they said, go and get some water. And he said, I do not want to. And they said, then you will not get your red boots. So he went. And he made a hole in the ice, and he put the bucket in, and there was a fish in the bucket. And it was a pike, and it said, please put me back. And he said, but you are soup. And it said, if you put me back, you only have to say, because the pike says so, and then what you want. So he said, because the pike says so, buckets, go home by yourselves. And they got up and they walked. And everybody in the village came out to look. And he did the axe, and he did the sledge, and it had not got a horse. And the king heard about it. And he sent an officer, and he said, get up, you have got to come and see the king. And he said, but it is so warm here. And he thought about it. And he said, because the pike says so, go on, stove. And the wall fell out, and the corners of the house went creak, and the stove went off down the road with the smoke still coming out. And he was still on it. And the king came out on his balcony, and there was a stove. And he had had a complaint about some people getting run over. And he looked up and said, they should have looked where they were going. And the king's daughter was at the window. And he had not even got his boots on."
SUBJECT = "By the Pike's Command, At the Pike's Behest: Emelya the Fool, Russian folk tale, magic pike caught in an ice hole, walking water buckets, rides his stove to the tsar's palace, princess Marya."
ORIGIN = {
    "maker": "two brothers who had got wives",
    "today": "somebody is at the door about the king",
    "needs": "to be a bit warmer",
}
STOVE, SNOW, COAT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(15):                                                       # and the stove went off down the road
        y = -560 + 82 * h; hx = 600 if h < 11 else 600; hz = 470
        if h > 12: continue
        for side in range(4):
            L = hx if side % 2 == 0 else hz; nn = 14 if side % 2 == 0 else 11
            for i in range(nn):
                t = -L + (i + 0.5 + 0.0 * (h % 2)) * 2 * L / nn; p = P(t, y, -hz) if side == 0 else P(hx, y, t) if side == 1 else P(-t, y, hz) if side == 2 else P(-hx, y, -t)
                if side == 0 and (math.hypot(t, max(0, y - 40)) < 440 and y > -440): continue
                fill(w, p, (-Z, X, Z, -X)[side], UP, (2 * L / nn * 0.95, 19, 78), W.BLUE if h in (1, 12) and i % 2 else COAT if h in (0, 11) else W.BLUE if (i * 3 + h * 5) % 17 == 0 else STOVE, "go on, stove", 446, 1130)
    for i in range(24): a = math.pi * i / 23; e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, 40, -500) + e * 478, -Z, e, (68, 40, 78), W.BLUE if i % 4 == 0 else COAT, "it was warm", 446, 1130); fill(w, P(0, 40, -430) + e * 446, -e, Z, (62, 16, 90), COAT if i % 2 else STOVE, "it was warm", 446, 1130)
    [fill(w, P(g * 478, -30 - 80 * m, -500), -Z, UP, (78, 40, 74), W.BLUE if m % 3 == 2 else COAT, "it was warm", 446, 1130) for g in (-1, 1) for m in range(6)]
    [fill(w, P(x * 86, 480, z * 86), UP, X, (81, 18, 81), W.BLUE if (x + z) % 4 == 0 else STOVE, "go on, stove", 446, 1130) for x in range(-6, 7) for z in range(-5, 6)]
    [fill(w, P(x * 86, -600, z * 86), UP, X, (81, 15, 81), STOVE, "go on, stove", 446, 1130) for x in range(-6, 7) for z in range(-5, 6)]
    for h in range(5): [fill(w, P(380, 540 + 66 * h, 180) + v * (100 if h < 4 else 124), v, UP, (94 if h < 4 else 118, 22, 62), W.BLUE if h == 4 or q == h % 4 else COAT, "with the smoke still coming out", 446, 1130) for q, v in enumerate((X, -X, Z, -Z)) if np.linalg.norm(P(380, 540 + 66 * h, 180) + v * 110) < 1090]
    for n in range(7): c = P(440 + 60 * n, 900 - 34 * n, 230 + 60 * n); ball(c, 56 + 8 * n, W.BLUE if n % 2 else SNOW, "with the smoke still coming out", 34, 12) if np.linalg.norm(c) < 1030 else None
    c = P(-150, 520, -250); tube(w, [c + P(-300, 44, 0), c + P(-150, 56, 0), c + P(10, 70, 0), c + P(130, 84, 0)], [48, 66, 82, 60], COAT, "he had not even got his boots on", 13, 44, lambda t, k: W.BLUE if k % 5 == 2 else COAT); hd = c + P(220, 130, -10); ball(hd, 78, SNOW, "he had not even got his boots on", 30, 13, lambda q: COAT if q[1] > 0.35 or q[0] > 0.6 else W.BLUE if q[2] < -0.75 else SNOW); [tube(w, [hd + P(-20, 60, 60 * g), hd + P(60, 90, 40 * g), hd + P(90, 20, 34 * g)], [22, 24, 20], SNOW, "he had not even got his boots on", 7, 34) for g in (-1, 1)]
    for g in (0, 1): ft = c + P(-370, 50 + 40 * g, -34 + 70 * g); ball(ft, (32, 52, 28), SNOW, "he had not even got his boots on", 20, 11); [ball(ft + P(-10, 50, -22 + 11 * q), 9, SNOW, "he had not even got his boots on", 11, 9) for q in range(5)]
    for n, (x, z, r) in enumerate(((-560, -590, 0.2), (-380, -640, -0.2), (340, -660, 0.15))):      # buckets, go home by yourselves
        b = P(x, -800, z); ax = W.unit(P(r, 1, 0)); e1, e2 = W.tangent_pair(ax)
        for h in range(4): R = 58 + 9 * h; [fill(w, b + ax * 40 * h + (e1 * math.cos(q) + e2 * math.sin(q)) * R, e1 * math.cos(q) + e2 * math.sin(q), ax, (math.tau * R / 10 * 0.94, 15, 37), W.BLUE if h == 2 else (STOVE, COAT)[n % 2], "buckets, go home by yourselves", 446, 1130) for q in [math.tau * z0 / 10 for z0 in range(10)]]
        [fill(w, b + ax * (150 + 60 * math.sin(q)) + X * 84 * math.cos(q), Z, P(-math.sin(q), math.cos(q), 0), (13, 13, 40), W.BLUE, "buckets, go home by yourselves", 446, 1130) for q in [math.pi * z0 / 6 for z0 in range(7)]]; disc(b + ax * 118, ax, 74, SNOW, "buckets, go home by yourselves", 28, 11)
        [tube(w, [b + X * g * 30 - UP * 10, b + P(g * 40 + 22 * g, -60, -20 * g), b + P(g * 40 + 6, -108, -34 * g)], [15, 14, 20], (STOVE, COAT)[n % 2], "buckets, go home by yourselves", 6, 30) for g in (-1, 1)]
    ih = P(0, -905, -590); [fill(w, ih + P(math.cos(q), 0, math.sin(q)) * 130 + UP * 12, UP, P(-math.sin(q), 0, math.cos(q)), (46, 28, 56), W.BLUE, "there was a fish in the bucket", 446, 1130) for q in [math.tau * z / 14 for z in range(14)]]; tube(w, [ih - UP * 20, ih + P(10, 100, 0), ih + P(0, 200, -10), ih + P(-50, 270, -30), ih + P(-130, 290, -50)], [36, 46, 46, 40, 14], SNOW, "there was a fish in the bucket", 9, 36, lambda t, k: W.BLUE if k in (2, 3) else SNOW); [fill(w, ih + P(46 + 20 * m, 130 + 26 * m, 0), Z, P(0.6, 0.8, 0), (30, 11, 32), COAT, "there was a fish in the bucket", 446, 1130) for m in range(2)]; [ball(ih + P(-52, 292, -30 + 34 * g), 13, COAT, "there was a fish in the bucket", 13, 10) for g in (-1, 1)]
    kb = P(780, -560, -330)                                                   # the king came out on his balcony
    [fill(w, kb + P(60 * x, 0, 60 * z), UP, X, (56, 26, 56), W.BLUE if (x + z) % 2 else COAT, "the king came out on his balcony", 446, 1130) for x in range(-2, 3) for z in range(-2, 3) if np.linalg.norm(kb + P(60 * x, 0, 60 * z)) < 1100]; [rod(kb + P(60 * x, 0, -130), kb + P(60 * x, 84, -130), 16, COAT, "the king came out on his balcony", 40) for x in range(-2, 3)]; [fill(w, kb - UP * (46 + 62 * h) + P(math.cos(q), 0, math.sin(q)) * 84, P(math.cos(q), 0, math.sin(q)), UP, (62, 18, 58), W.BLUE if h % 3 == 1 else STOVE, "the king came out on his balcony", 446, 1130) for h in range(6) for q in [math.tau * z / 8 for z in range(8)]]
    man(w, kb + P(-20, 14, 0), UP, P(-1, 0, -0.4), STOVE, 1.25, ((0.7, 1.4), (0.6, 1.3)), 0.1, part="the king came out on his balcony"); [fill(w, kb + P(-20, 272, 0) + P(math.cos(q), 0, math.sin(q)) * 34, P(math.cos(q), 0, math.sin(q)), UP, (20, 12, 44 if i % 2 else 26), COAT, "the king came out on his balcony", 446, 1130) for i, q in enumerate([math.tau * z / 8 for z in range(8)])]
    for x in range(-11, 12): [fill(w, P(x * 84, -930 + 24 * math.sin(x * 0.6 + z * 0.5) + (60 if abs(x) in (4, 5) else 0) * 0.4, z * 84), P(0.2 * math.sin(x + z), 1, 0.15 * math.cos(z)), Z, (79, 20, 79), W.BLUE if (x + z * 2) % 5 == 0 else SNOW, "it went off down the road", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 84, -930, z * 84)) < 1090 and math.hypot(x * 84, z * 84 + 590) > 130]
    for i in range(80): a = i * W.GOLDEN; r = 660 + 260 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, -780 + 260 * ((i * 0.5698) % 1) ** 2, abs(math.sin(a)) * r * 0.9 + 120); fill(w, p, P(math.cos(i), 1, math.sin(i)), P(math.sin(i), 0, math.cos(i)), (50, 14, 50), W.BLUE if i % 3 == 0 else SNOW, "it went off down the road", 446, 1130) if np.linalg.norm(p) < 1090 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a fish in the bucket", "buckets, go home by yourselves", "he had not even got his boots on", "limb", "the king came out on his balcony", "it was warm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pike": eye([-40, -480, -1600], [0, -720, 0], 60),
    "top": eye([-620, 900, -1120], [0, 260, 0], 80),
    "king": eye([1160, 100, -1000], [100, -120, 0], 84),
}
PARTS = {"nucleus": "Campfires", "membrane": "Onlyforaminute", "cytoplasm": ("Snowflake", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Siskin", "Charge", 4), ("Corgi", "Space", 4), ("WeaverBird", "Time", 4), ("Fregata", "Mass", 4))]
HIVES = []
