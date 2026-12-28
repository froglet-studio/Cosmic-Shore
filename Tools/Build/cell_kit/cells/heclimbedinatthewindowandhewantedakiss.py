"""Upstairs? He has gone in at the upstairs? With the ladder?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heclimbedinatthewindowandhewantedakiss"
SEED = 4038
NAME = "He Had Flowers on a Stick and He Had an Orange for You"
DESCRIPTION = "It is a man and he is up a ladder and he has got a pole with a huge bunch of flowers on it, and an orange on the top. And it is the second Tuesday after Easter, in Hungerford, and it is only there. And there is a man with a horn and he blows it at eight in the morning, and all the men have to go. And there are two more and they are called the tutti men, and they go to every house that is on the list, there are nearly a hundred. And they ask for a penny or a kiss. And if you have shut the door they get a ladder. And if they get a kiss then you get an orange. And there is a man and he has got feathers in his top hat, and he has got a sack with all the oranges in, he is the orange man. And they have a drink at every house. And by the end the flowers are pointing down. And then somebody is new and they have to hold him up and hammer a nail in his shoe."
SUBJECT = "Hocktide in Hungerford, tutti men, tutti poles with nosegay and orange, Orange Man, shoeing the colts"
ORIGIN = {
    "maker": "a lady, she is at the upstairs window",
    "today": "not today, she said, oh, all right then",
    "needs": "more oranges, and a ladder with a nail in",
}
TUTTI, HOUSE, ORANGE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the house, and that is the upstairs window, and the core is the lady, she is in the window, and the curtains are open
    PH = "that is the house and she had locked the front door"; FY = -800
    for i in range(17):
        for m in range(18):
            x, y = (i - 8) * 90, FY + 50 + 88 * m; q = P(x, y, 260)
            if (abs(x) < 450 and abs(y) < 470) or np.linalg.norm(q) > 1085 or np.linalg.norm(q) < 500: continue
            door = abs(x + 540) < 100 and y < -420; win = abs(x - 585) < 100 and -620 < y < -380; fill(w, q, -Z, X, (85, 10, 83), W.BLUE if win or (i + 2 * m) % 13 == 0 else TUTTI if door else HOUSE, PH, 446, 1130)
    for s_ in (-1, 1): [fill(w, P(s_ * 480, (m - 5) * 90, 190), W.unit(P(0.3 * s_, 0, -1)), UP, (70, 60, 85), W.BLUE if m % 3 == 0 else HOUSE, PH, 446, 1130) for m in range(11)]; [fill(w, P((g - 5) * 90, s_ * 490, 190), W.unit(P(0, 0.3 * s_, -1)), X, (70, 60, 85), W.BLUE if g % 3 == 0 else HOUSE, PH, 446, 1130) for g in range(11)]
    for s_ in (-1, 1): [fill(w, q, W.unit(P(0.5 * s_ * (1 if g % 2 else -1), 0, -1)), UP, (50, 13, 84), W.BLUE if m == 3 else ORANGE, "those are her curtains and she is looking out", 446, 1130) for g in range(4) for m in range(10) for q in [P(s_ * (430 - 42 * g - 40 * abs(m - 3) / 7 * -1 * (g > 0) * 0), (4.5 - m) * 88, 110 - 24 * g)] if np.linalg.norm(q) > 498]
    # that is him, he has got a ladder, and he is up it, and he has got his best hat on, and he has got the pole
    PL = "he climbed up and he asked her for a kiss"; a_, b_ = P(250, FY + 20, -760), P(330, -330, -400); u = W.unit(b_ - a_); L = np.linalg.norm(b_ - a_)
    for e in (-1, 1): [fill(w, a_ + u * (44 + 86 * m) + X * e * 70, X * e, u, (28, 26, 81), HOUSE if m % 3 else W.BLUE, PL, 446, 1130) for m in range(int(L // 86))]
    [fill(w, a_ + u * (62 * m + 40), u, X, (22, 20, 116), W.BLUE if m % 3 == 0 else HOUSE, PL, 446, 1130) for m in range(int(L // 62))]
    c = a_ + u * 260 - Z * 50; f = W.unit(P(-0.45, 0, 0.9)); man(w, c, UP, f, TUTTI, 1.75, ((0.3, 2.1), (0.7, 1.5)), 0.2, part=PL); h = c + UP * 343; hd(h, 47, W.unit(f + UP * 0.4), W.BLUE, HOUSE, PL, False); [fill(w, h + UP * (44 + 36 * g), UP if g == 0 else f, X, (112, 13, 112) if g == 0 else (72, 70, 35), W.BLUE if g == 1 else TUTTI, PL, 446, 1130) for g in range(4)]
    PT_ = "he had got flowers on a stick and an orange on the top"
    for (p0, p1) in ((P(470, FY + 380, -700), P(620, 330, -560)), (P(-560, FY + 60, -620), P(-640, 260, -540))):
        d = W.unit(p1 - p0); n_ = int(np.linalg.norm(p1 - p0) // 80); [fill(w, p0 + d * (40 + 80 * g), W.unit(np.cross(d, Z)), d, (24, 24, 75), W.BLUE if g % 2 else TUTTI, PT_, 446, 1130) for g in range(n_)]; ball(p1 + d * 60, P(138, 138, 138), ORANGE, PT_, 110, 15, lambda d_: (TUTTI, W.BLUE, ORANGE, HOUSE)[int(abs(d_[0] * 7 + d_[1] * 11 + d_[2] * 5)) % 4]); ball(p1 + d * 250, P(58, 58, 58), ORANGE, PT_, 34, 14); [tube(w, [p1 - d * 40 + X * e * 30, p1 - d * 140 + X * e * 70, p1 - d * 230 + X * e * 50], [18, 16, 14], ORANGE, PT_, 5, 44, lambda t, k: W.BLUE if k % 2 else ORANGE, th=11) for e in (-1, 1)]
    # that is the other one, he is at the front door, and that is the orange man, he has got a sack, and feathers in his hat
    PO = "that is the orange man and he has got feathers in his hat"; c = P(-330, FY + 12, -700); f = W.unit(P(0.4, 0, 0.8)); man(w, c, UP, f, ORANGE, 1.9, ((0.7, 1.6), (0.1, 0.3)), 0.15, part=PO); h = c + UP * 372; hd(h, 51, W.unit(P(0.2, 0.2, -1)), W.BLUE, HOUSE, PO, False); [fill(w, h + UP * (48 + 38 * g), UP if g == 0 else f, X, (120, 13, 120) if g == 0 else (76, 74, 37), ORANGE if g % 2 == 0 else W.BLUE, PO, 446, 1130) for g in range(4)]; [tube(w, [h + UP * 170, h + UP * 250 + P(math.cos(b) * 50, 0, math.sin(b) * 50), h + UP * 270 + P(math.cos(b) * 130, 0, math.sin(b) * 130)], [13, 18, 10], TUTTI, PO, 5, 44, lambda t, k: W.BLUE if k % 2 else TUTTI, th=11) for b in [math.tau * n / 6 for n in range(6)]]
    ball(P(-560, FY + 90, -330), P(110, 104, 110), HOUSE, PO, 60, 14); [ball(P(-560 + 50 * math.cos(b), FY + 200 + 12 * (n % 2), -330 + 50 * math.sin(b)), P(34, 34, 34), ORANGE, PO, 14, 12) for n in range(5) for b in [math.tau * n / 5]]; [ball(P(-140 + 90 * g, FY + 34, -820 + 26 * (g % 3)), P(32, 32, 32), ORANGE, PO, 14, 12) for g in range(5)]

    for i in range(7):
        a = math.radians(20 + (160 - (20)) * i / max(1, 7 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TUTTI, ORANGE)[i % len((TUTTI, ORANGE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="everybody in the street had come to have a look"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (TUTTI, ORANGE)[(i + 1) % len((TUTTI, ORANGE))], "everybody in the street had come to have a look", i % 3 == 0)

    floors.lay(w, "scales", FY - 6, "that is the High Street and it was eight in the morning", ORANGE, TUTTI)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he climbed up and he asked her for a kiss", "he had got flowers on a stick and an orange on the top", "that is the orange man and he has got feathers in his hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "window": eye([-120, 60, -1950], [0, -30, 0], 84),
    "ladder": eye([-150, -200, -1950], [360, -400, -600], 46),
    "orange": eye([-250, -350, -1950], [-340, -600, -600], 40),
}
PARTS = {"nucleus": "Candles", "membrane": "Bunting", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Time", 4), ("Spirobranchus", "Mass", 4), ("Gallus", "Space", 4), ("Caprella", "Charge", 4), ("Skunk", "Mass", 2))]
HIVES = []
