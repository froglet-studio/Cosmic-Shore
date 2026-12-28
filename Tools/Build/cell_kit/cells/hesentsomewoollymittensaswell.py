"""It is a saucepan with a lid and it is for warming a bed.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesentsomewoollymittensaswell"
SEED = 3510
NAME = "He Sent Them to the Hottest Place There Was and They Sold"
DESCRIPTION = "He was not very clever, and he had a lot of money, and it got on everybody's nerves. So they used to give him bad ideas. And somebody said, I will tell you what they are crying out for, it is warming pans. They said that they were crying out for them in the West Indies. And it is boiling hot there. And a warming pan is for when your bed is cold. You put the hot coals in, and it has got a long handle, and you give it a rub up and down. So he bought forty two thousand. And he put them in nine ships. And everybody was so happy, they had to hold on to each other. And they got there, and there was a man, and he made treacle. And he had a look at one, and he took the lid off. And he said, that is just what I need, that is a lovely big ladle. And they bought all of them. And they cost more than he had paid. So they told him to send some coal to a place where they dig the coal up. And he did. And they had all just gone on strike. So they said, what about cats. And there was an island, and it was full of rats. And he had a great big house, and he put forty statues in the garden, and he was one of them. And he wrote a book, and it had not got any full stops in. And people did complain. So he did a page of just full stops, and he said that they could put them in where they liked."
SUBJECT = "Timothy Dexter of Newburyport, Massachusetts, the eccentric merchant who shipped forty-two thousand warming pans to the West Indies, sold as molasses ladles; coals to Newcastle, cats to the Caribbean, A Pickle for the Knowing Ones."
ORIGIN = {
    "maker": "somebody who thought that it would be funny",
    "today": "he has just taken the lid off one",
    "needs": "a full stop",
}
TREACLE, STATUES, PANS = W.TEAMS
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
    rows(P(0, 0, 60), P(560, 560, 470), 78, 14, "that is a lovely big ladle", lambda q, m, i: W.BLUE if (m * 3 + i) % 13 == 0 else TREACLE if q[1] < -0.1 + 0.1 * math.sin(6 * q[0]) else PANS, lambda q: q[2] > -0.1 and np.linalg.norm(q * np.array([560, 560, 470]) + P(0, 0, 60)) > 460)
    for i in range(44): a = math.tau * i / 44; [fill(w, P(math.cos(a) * (560 + 40 * v), math.sin(a) * (560 + 40 * v), 0 - 26 * v), P(0.4 * math.cos(a) * v, 0.4 * math.sin(a) * v, -1), P(-math.sin(a), math.cos(a), 0), (40, 24, 80), W.BLUE if v == 1 and i % 3 == 0 else PANS, "that is a lovely big ladle", 446, 1130) for v in (0, 1)]
    for r in range(1, 6):                                                     # and he took the lid off
        R = 96 * r; k = round(math.tau * R / 86)
        for i in range(k):
            a = math.tau * i / k; q = P(math.cos(a) * R, 0, math.sin(a) * R); cq, sq = math.cos(0.5), math.sin(0.5); p = P(q[0], 830 + 0.3 * q[2] - 0.00028 * R * R, 40 + q[2] * 0.95 - 60); hole = (i % 3 == 0 and r in (2, 4))
            fill(w, p, P(-0.1 * math.cos(a), 1, -0.3), P(-math.sin(a), 0, math.cos(a)), (88, 15, 78), W.BLUE if r == 5 and i % 2 or hole else STATUES if r == 3 else PANS, "he took the lid off", 446, 1130) if 480 < np.linalg.norm(p) < 1090 else None
    ball(P(0, 800, -40) + UP * 84, 40, W.BLUE, "he took the lid off", 22, 12); hn = W.unit(P(0.75, -0.62, -0.25)); [tube(w, [hn * 610, hn * 820, hn * 1080], [44, 34, 42], PANS, "it has got a long handle", 11, 50, lambda t, k: W.BLUE if int(t * 11) % 4 == 0 else STATUES if 0.35 < t < 0.75 else PANS)]
    for i in range(9): x = -400 + 100 * i; [tube(w, [P(x, -470 - 20 * abs(i - 4) * 0 - 0.0007 * 0 * x, -200 - 14 * (i % 2)), P(x + 8, -600, -260), P(x, -600 - 60 - 34 * (i * 5 % 4), -280)], [34, 24, 34], TREACLE, "he made treacle", 8, 44, lambda t, k: W.BLUE if k == 5 else TREACLE)] if np.linalg.norm(P(x, -470, -200)) > 480 else None
    for r in range(11): R = 90 * r + 30; k = max(5, round(math.tau * R / 90)); [fill(w, P(math.cos(a) * R, -830 + 16 * math.sin(R * 0.022), math.sin(a) * R), P(-0.25 * math.cos(R * 0.022) * math.cos(a), 1, -0.25 * math.cos(R * 0.022) * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (84, 14, 82), W.BLUE if math.sin(R * 0.022) > 0.9 and i % 2 else TREACLE, "he made treacle", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -830, math.sin(a) * R)) < 1080]
    def pan(c, d, k, part):                                                   # and he bought forty two thousand
        d = W.unit(np.array(d, float)); n_ = W.unit(np.cross(d, P(0.3, 0, 1))); c = np.array(c, float); disc(c, P(0, 0.35, -1), 74 * k, PANS, part, 32 * k, 14, lambda t: W.BLUE if 0.4 < t < 0.6 else PANS); rod(c + d * 80 * k, c + d * 300 * k, 16 * k, STATUES, part, 44, 5)
    for n in range(9): a = math.radians(-24 + 228 * n / 8); u = P(math.cos(a), math.sin(a), 0); pan(u * 770 + Z * (60 * (n % 2) - 80), P(-u[1], u[0], 0) * (1 if n % 2 else -1) * 0.8 + u * 0.5, 0.95, "he bought forty two thousand") if abs(math.degrees(a) - 90) > 24 else None
    for n in range(4):                                                        # and he put forty statues in the garden, and he was one of them
        g = 1 if n % 2 else -1; x = g * (800 - 40 * (n // 2)); z = -230 + 480 * (n // 2); b = P(x, -760, z); [fill(w, b + UP * (30 + 66 * h) + P(math.cos(q) * (58 - 3 * h), 0, math.sin(q) * (58 - 3 * h)), P(math.cos(q), 0, math.sin(q)), UP, (48, 15, 62), W.BLUE if h in (0, 5) or (i + h) % 7 == 0 else STATUES, "he put forty statues in the garden", 446, 1130) for h in range(6) for i, q in enumerate([math.tau * v / 7 for v in range(7)])]; t_ = b + UP * 412; [fill(w, t_ + P(44 * v, 0, 44 * u), UP, X, (42, 20, 42), W.BLUE, "he put forty statues in the garden", 446, 1130) for v in (-1, 0, 1) for u in (-1, 0, 1)]; man(w, t_ + UP * 14, UP, W.unit(P(-0.5 * g, 0, -1)), STATUES, 1.75, ((1.0, 2.3), (0.8, 0.8)) if n % 3 else ((0.9, 1.0), (0.9, 1.5)), 0.1, hat=PANS if n == 1 else W.BLUE, part="he was one of them") if np.linalg.norm(t_ + UP * 380) < 1140 else None
    for n in range(3): c = P(-430 + 330 * n, -790, -600 - 40 * (n == 1)); f = W.unit(P(0.3 * (1 - n), 0.1, -0.9)); man(w, c, UP, f, STATUES if n % 2 else PANS, 1.95, ((1.0, 1.4), (1.1, 1.1)), 0.2, hat=W.BLUE, part="that is just what I need"); pan(c + P(110, 120, -90), P(-0.35, 0.93, 0.2), 0.8, "that is just what I need") if n != 1 else None
    for n in range(11): p = P(-250 + 50 * n, -500 - 300 + 230 + 30 * math.sin(n * 1.3) - 230, -690 + 8 * abs(n - 5)); ball(p, 16, W.BLUE if n % 2 else STATUES, "he did a page of just full stops", 12, 11)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it has got a long handle", "that is just what I need", "he was one of them", "he bought forty two thousand", "he took the lid off", "he did a page of just full stops")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pan": eye([0, 160, -1950], [0, 40, 0], 74),
    "lid": eye([-480, 940, -1250], [0, 420, 0], 74),
    "treacle": eye([360, -480, -1560], [0, -320, 0], 76),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Cartwheels", "cytoplasm": ("Skillet", "even"), "sky": "Oasis"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sidewinder", "Time", 3), ("Myrmecocystus", "Mass", 4), ("AntLion", "Space", 4), ("Bactrianus", "Charge", 2), ("Goose", "Time", 5))]
HIVES = []
