"""It is a road and he has been on all of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhewouldbebackbytheautumn"
SEED = 3588
NAME = "He Went Out When He Was Twenty One and He Was Forty Nine"
DESCRIPTION = "He said goodbye to his mum and dad, and he was twenty one, and he was on a donkey, and he was all by himself. And he cried a bit. And he said that he would be about a year. And he got there, and it was very nice, and he thought, I will not go home the same way. And that was his rule. He never went on the same road twice if he could help it. And he went to a place where there was a lighthouse, and one side of it had come off. And he went to a place where it was so cold that he had got three coats on, and he could not get on the horse, and somebody had to lift him. And he went down a river, and he saw some hippos, and he thought that they were elephants. And there was a king in India, and he made him a judge, and he frightened him so much that he gave everything away and he sat in a cave. And he went to some islands, and he got married, and then he got married again. And there were sweet melons, and he wrote that down. And they had money made of paper, and he wrote that down. And his boat sank, and he had been sitting on the beach at the time. And he was robbed, and all that he had left was his trousers. And then he went home, and it was twenty nine years. And the king said, that never happened, and then he said, tell it to this man and he will write it all down. And he had done seventy five thousand miles, and he had lost all his notes."
SUBJECT = "Ibn Battuta of Tangier, who set out in June 1325 and travelled for 29 years to Persia, the Golden Horde, Delhi, the Maldives, China and Mali; his Rihla dictated to Ibn Juzayy in Fez in 1355; the broken lighthouse of Alexandria."
ORIGIN = {
    "maker": "a mum and dad who said be careful",
    "today": "he is on his way somewhere else",
    "needs": "one more road",
}
ROAD, PLACE, HIM = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def way(u):                                                               # and he never went on the same road twice: it goes round the core and does not meet itself
        a = -math.pi / 2 - 0.55 + math.tau * 2.55 * u; y = -690 + 1330 * u; R = math.sqrt(max(1, 900 ** 2 - (y * 0.86) ** 2)) * (0.98 if True else 1); return P(math.cos(a) * R, y, math.sin(a) * R * 0.74)
    L = 128
    for i in range(L):
        u = (i + 0.5) / L; c = way(u); t = W.unit(way(u + 0.004) - way(u - 0.004)); o = W.unit(P(c[0], 0, c[2])); s_ = W.unit(np.cross(t, UP)); n_ = np.cross(s_, t); ln = np.linalg.norm(way(u + 0.5 / L) - way(u - 0.5 / L))
        for v in (-1.5, -0.5, 0.5, 1.5): p = c + s_ * 62 * v; (fill(w, p, n_, t, (57, 11, ln * 0.93), W.BLUE if abs(v) > 1 and i % 2 or (i * 5 + int(v * 2)) % 23 == 0 else ROAD, "he never went on the same road twice", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    def on(u): c = way(u); t = W.unit(way(u + 0.004) - way(u - 0.004)); return c + UP * 20, W.unit(P(t[0], 0, t[2]))
    c, t = on(0.045); beast(w, c, UP, t, PLACE, 1.5, part="he was on a donkey all by himself", trim=W.BLUE); sit(w, c + UP * 158, t, HIM, 1.6, ((1.2, 1.4), (1.1, 1.0)), "he was on a donkey all by himself"); hd(c + UP * 384, 58, t, HIM, W.BLUE, "he was on a donkey all by himself"); [fill(w, c + UP * (430 + 20 * v), UP, X, (110 - 24 * v, 18, 110 - 24 * v), W.BLUE if v % 2 else HIM, "he was on a donkey all by himself", 446, 1130) for v in range(3)]
    c, t = on(0.135)                                                          # a lighthouse, and one side of it had come off
    for r in range(5):
        R = 96 - 15 * r; k = 10 - r; [fill(w, c + P(math.cos(q) * R, 40 + 70 * r, math.sin(q) * R), P(math.cos(q), 0, math.sin(q)), UP, (math.tau * R / k * 0.9, 20, 64), W.BLUE if r % 2 else PLACE, "one side of it had come off", 446, 1130) for z in range(k) if not (z in (6, 7) and r > 1 - z % 2) for q in [math.tau * z / k]]
    ball(c + UP * 400, 34, HIM, "one side of it had come off", 19, 13)
    c, t = on(0.93); [ball(c + P(74 * (i - 1), 46 + 62 * (i == 1), -20 * (i == 1)), 56, HIM, "there were sweet melons and he wrote that down", 26, 13, lambda q, i=i: W.BLUE if int(math.atan2(q[2], q[0]) * 2.5) % 2 else HIM) for i in range(3)]
    c, t = on(0.72)                                                           # hippos, and he thought that they were elephants
    for g in (0, 1):
        h = c - t * 190 * g + UP * 70; tube(w, [h - t * 80, h, h + t * 70], [64, 76, 60], PLACE, "he saw some hippos and he thought that they were elephants", 11, 46, lambda t, k: W.BLUE if k % 11 == 0 else PLACE); tube(w, [h + t * 84 + UP * 26, h + t * 134 + UP * 20, h + t * 178 + UP * 6], [44, 42, 50], PLACE, "he saw some hippos and he thought that they were elephants", 9, 34, lambda t, k: W.BLUE if t > 0.86 else PLACE); [fill(w, h + t * a_ * 56 + P(-t[2], 0, t[0]) * 40 * b_ - UP * 74, P(-t[2], 0, t[0]), UP, (34, 34, 46), PLACE, "he saw some hippos and he thought that they were elephants", 446, 1130) for a_ in (-1, 1) for b_ in (-1, 1)]
    c, t = on(0.382)                                                          # and he had three coats on
    beast(w, c, UP, t, HIM, 1.4, part="somebody had to lift him on the horse", trim=W.BLUE); b = c - t * 170; ball(b + UP * 130, (84, 110, 84), PLACE, "he had got three coats on", 32, 14, lambda q: W.BLUE if abs(abs(q[1]) - 0.4) < 0.12 else PLACE); hd(b + UP * 272, 48, t, HIM, W.BLUE, "he had got three coats on")
    c, t = on(0.335); [fill(w, c + P(-t[2], 0, t[0]) * 50 * i + UP * (40 + 66 * m), t, UP, (46, 30, 62), W.BLUE if (i + m) % 3 == 0 else PLACE, "there was a king in India and he made him a judge", 446, 1130) for i in (-2, -1, 1, 2) for m in range(4)]; [fill(w, c + P(-t[2], 0, t[0]) * 96 * math.cos(q) + UP * (320 + 96 * math.sin(q)), t, P(-t[2], 0, t[0]) * -math.sin(q) + UP * math.cos(q), (34, 34, 52), HIM, "there was a king in India and he made him a judge", 446, 1130) for z in range(7) for q in [math.pi * z / 6]]
    c, t = on(0.53); [ball(c + t * 95 * (i - 1) + UP * 14, (58, 24, 50), PLACE, "he went to some islands and he got married", 28, 13) for i in range(3)]; [(rod(c + t * 95 * (i - 1) + UP * 30, c + t * (95 * (i - 1) + 24) + UP * 150, 14, HIM, "he went to some islands and he got married", 40), [fill(w, c + t * (95 * (i - 1) + 24) + UP * 156 + P(math.cos(q) * 40, 0, math.sin(q) * 40), P(math.cos(q) * 0.5, 1, math.sin(q) * 0.5), P(math.cos(q), 0, math.sin(q)), (26, 11, 74), W.BLUE if z % 2 else PLACE, "he went to some islands and he got married", 446, 1130) for z in range(6) for q in [math.tau * z / 6]]) for i in range(3)]
    c, t = on(0.83); s_ = P(-t[2], 0, t[0]); [fill(w, c + t * 50 * i + UP * (30 + 0.004 * (50 * i) ** 2), s_, t, (46, 62, 47), W.BLUE if i == 0 else HIM, "his boat sank and he was on the beach at the time", 446, 1130) for i in range(-3, 4)]; [fill(w, c + t * (30 * v - 10) + UP * (110 + 52 * v), s_, UP, (110 - 26 * v, 12, 48), W.BLUE if v % 2 else PLACE, "his boat sank and he was on the beach at the time", 446, 1130) for v in range(3)]
    c, t = on(0.24); [fill(w, c + UP * (26 + 24 * m) + t * 9 * (m % 3), UP, t, (92, 14, 128), W.BLUE if m % 2 else HIM, "he had lost all his notes", 446, 1130) for m in range(6)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was on a donkey all by himself", "one side of it had come off", "he saw some hippos and he thought that they were elephants", "he had got three coats on", "somebody had to lift him on the horse", "there was a king in India and he made him a judge", "he went to some islands and he got married", "there were sweet melons and he wrote that down", "his boat sank and he was on the beach at the time", "he had lost all his notes", "he never went on the same road twice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "road": eye([0, 200, -2050], [0, -20, 0], 80),
    "donkey": eye([-420, -380, -1600], [-160, -300, -60], 66),
    "above": eye([700, 900, -1250], [0, 60, 0], 78),
}
PARTS = {"nucleus": "Hats", "membrane": "Caravan", "cytoplasm": ("Sprig", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Ant", "Mass", 2))]
HIVES = []
