"""It is a bowl and it has got four gallons in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehaditdownhisjumper"
SEED = 3541
NAME = "He Said That He Could Do That Trick as Well"
DESCRIPTION = "There was a boy, and he did giants, and he was called Jack. And he got lost in Wales, and there was a house, and it was a giant who lived there, and he had got two heads. And he said, you can stay the night, and he was very polite. And Jack heard him in the next room, and he was talking to himself, and it was a poem, and it was about a club. So Jack put a log in the bed. And he got in the corner. And in the middle of the night the giant came in and he hit it, and he hit it all over. And in the morning Jack came down, and he said, good morning. And the giant said, did you sleep all right. And he said, yes, only there was a rat, and it gave me a couple of slaps with its tail. And they had breakfast. And it was pudding, and it was in a bowl, and it was four gallons each. And Jack could not eat all that. So he had got a leather bag, and it was up his jumper, and he put it all in there. And then he said, watch this, I can do a trick. And he got the knife, and he cut the bag, and it all came out on the floor. And there was not a mark on him. And the giant said, that is easy, I can do that. And he got the knife. And he could not, as it turned out."
SUBJECT = "Jack the Giant Killer and the two-headed Welsh giant: the log in the bed, the rat's tail, the hasty pudding hidden in a leather bag and ripped open with a knife; the chapbook of 1711."
ORIGIN = {
    "maker": "a very polite giant, and he had made plenty",
    "today": "it is all over the floor",
    "needs": "a bigger jumper",
}
GIANT, PUDDING, JACK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for r in range(6):                                                        # it was pudding, and it was in a bowl
        ph = math.radians(94 + 13.5 * r); R = 640 * math.sin(ph); y = 60 + 640 * math.cos(ph) * 1.05; k = round(math.tau * R / 88); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)), P(-math.sin(a), 0, math.cos(a)), (134, 30, 84), W.BLUE if (r == 0 and i % 2) or (i * 5 + r * 3) % 19 == 0 else JACK if r in (1, 4) or r == 0 else GIANT if i % 4 == 0 else JACK, "it was in a bowl", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (r % 2)) / k for z in range(k)])]
    for r in range(2): R = 560 - 86 * r; k = round(math.tau * R / 80); [fill(w, P(math.cos(a) * R, 40 + 34 * math.sin(3 * a + r), math.sin(a) * R), P(0.4 * math.sin(3 * a), 1, 0.3), P(-math.sin(a), 0, math.cos(a)), (80, 40, 74), W.BLUE if (i + r) % 7 == 0 else PUDDING, "it was pudding", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for n in range(9): a = math.radians(200 + 17 * n); L_ = 2 + (n * 5) % 4; [fill(w, P(math.cos(a) * (672 - 26 * m), 20 - 78 * m, math.sin(a) * (672 - 26 * m)), P(math.cos(a), 0.2, math.sin(a)), UP, (66 - 8 * m, 30, 74), W.BLUE if m == L_ - 1 else PUDDING, "it all came out on the floor", 446, 1130) for m in range(L_)]
    for e, tilt in ((-1, 0.14), (1, -0.1)):                                   # and he had got two heads
        hc = P(e * 290, 740, 60); hd(hc, 190, P(tilt, -0.35, -1), GIANT, PUDDING if e < 0 else JACK, "he had got two heads"); ball(hc + P(0, -10, -196), (46, 40, 52), GIANT, "he had got two heads", 26, 14); [fill(w, hc + P(math.cos(q) * 176, 118 + 12 * (z % 2), math.sin(q) * 176), P(math.cos(q), 0.6, math.sin(q)), UP, (60, 18, 74), W.BLUE if z % 3 == 0 else JACK if e < 0 else PUDDING, "he had got two heads", 446, 1130) for z in range(17) for q in [math.tau * z / 17]]
        tube(w, [P(e * 230, 580, 160), P(e * 120, 470, 240), P(e * 160, 360, 330)], [90, 130, 170], GIANT, "he had got two heads", 13, 54)
        tube(w, [P(e * 380, 420, 330), P(e * 800, 260, 140), P(e * 830, -40, -190), P(e * 640, -110, -400)], [170, 132, 104, 82], GIANT, "he was very polite", 17, 56, lambda t, k: W.BLUE if 0.82 < t < 0.9 or (k * 5 + int(t * 21)) % 27 == 0 else PUDDING if t < 0.35 and k % 3 == 0 else GIANT); [ball(P(e * (580 - 16 * m), -60 - 58 * m, -480), 42, GIANT, "he was very polite", 26, 13) for m in range(4)]
    sp = P(640, 330, -470); rod(sp + P(60, -330, 40), sp + P(-40, 170, -20), 30, W.BLUE, "they had breakfast", 54); ball(sp + P(-70, 270, -30), (88, 118, 40), W.BLUE, "they had breakfast", 36, 14, lambda q: PUDDING if q[2] < -0.3 and abs(q[1]) < 0.7 else W.BLUE)
    j = P(-280, -840, -640); man(w, j, UP, P(0.15, 0.1, -1), JACK, 2.9, ((1.0, 1.2), (1.3, 0.8)), 0.2, part="he cut the bag"); hd(j + UP * 540, 92, P(0.2, 0.1, -1), JACK, PUDDING, "he cut the bag"); bg = j + P(10, 270, -130); ball(bg, (112, 124, 76), GIANT, "he had got a leather bag", 38, 14, lambda q: W.BLUE if q[1] > 0.8 or abs(q[0]) < 0.12 else GIANT); [fill(w, bg + P(16 * math.sin(m * 1.3) + 30 * v, -60 - 62 * m, -88 - 16 * m), P(0, 0.2, -1), UP, (46, 24, 58), W.BLUE if (m + v) % 5 == 0 else PUDDING, "it all came out on the floor", 446, 1130) for m in range(6) for v in (-1, 0, 1)]; rod(j + P(150, 250, -170), j + P(270, 330, -190), 18, W.BLUE, "he cut the bag", 40)
    for r in range(4): R = 70 + 66 * r; k = round(math.tau * R / 70); [fill(w, P(-240 + math.cos(q) * R * 1.4, -838 + 0 * r, -700 + math.sin(q) * R * 0.6), UP, P(-math.sin(q), 0, math.cos(q)), (62, 26 - 3 * r, 62), W.BLUE if (z + r) % 6 == 0 else PUDDING, "it all came out on the floor", 446, 1130) for z in range(k) for q in [math.tau * z / k] if np.linalg.norm(P(-240 + math.cos(q) * R * 1.4, -838, -700 + math.sin(q) * R * 0.6)) < 1120]
    lg = P(500, -740, -520); tube(w, [lg - X * 180, lg, lg + X * 180], [62, 66, 58], PUDDING, "Jack put a log in the bed", 11, 44, lambda t, k: W.BLUE if t < 0.12 or t > 0.88 or k % 5 == 0 else PUDDING); [fill(w, lg + P(-150 + 74 * i, 84, 60 * z), P(0, 1, 0.3 * z), X, (62, 16, 68), W.BLUE if (i + z) % 3 == 0 else JACK, "Jack put a log in the bed", 446, 1130) for i in range(5) for z in (-1, 0, 1)]; [rod(lg + P(e * 220, -110, -90), lg + P(e * 220, 150, -90), 26, GIANT, "Jack put a log in the bed", 48) for e in (-1, 1)]
    rt = P(790, -720, -380); ball(rt, (70, 46, 46), GIANT, "there was a rat", 28, 12); ball(rt + P(-76, 14, -10), 32, GIANT, "there was a rat", 20, 12); tube(w, [rt + P(66, 0, 0), rt + P(120, 90, 0), rt + P(60, 190, -20), rt + P(110, 260, -20)], [15, 13, 11, 8], W.BLUE, "there was a rat", 6, 34)
    for x in range(-12, 13): [fill(w, P(x * 92, -880, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else GIANT if (x + z) % 2 else JACK, "he got lost in Wales", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -880, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he cut the bag", "he had got a leather bag", "it all came out on the floor", "they had breakfast", "there was a rat", "Jack put a log in the bed", "he had got two heads")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "giant": eye([0, 100, -2050], [0, 20, 0], 78),
    "jack": eye([-420, -220, -1600], [-80, -220, -100], 66),
    "heads": eye([360, 780, -1450], [40, 360, 0], 72),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Cutlery", "cytoplasm": ("Spoon", "even"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lemur", "Mass", 3), ("MoonMoth", "Time", 4), ("Tarsier", "Charge", 4), ("Axolotl", "Mass", 2), ("VampireSquid", "Space", 4))]
HIVES = []
