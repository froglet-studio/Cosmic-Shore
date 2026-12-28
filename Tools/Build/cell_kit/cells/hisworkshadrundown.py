"""It is a man and he is mostly a clock.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisworkshadrundown"
SEED = 3472
NAME = "You Have Got to Do His Thinking First and Then His Legs"
DESCRIPTION = "She found him in a cupboard in a rock, and he was all made of copper, and he was as round as a ball. And he had got a card round his neck, and it said that he did everything but live. And he had three keyholes. And there was one for his thinking, and it was under his arm. And there was one for his talking, and there was one in the middle of his back for walking about. So she got the key, and she wound him up. And he said good mor-ning lit-tle girl. He talked like that, it was all in bits. And he said thank you, and he took his hat off, and it was copper as well. And he was very polite. And he was not alive, he told everybody that, he was quite pleased about it. And they went off together, with a yellow hen. And some people with wheels on their hands came after them, and he hit them with a dinner pail. And then he stopped. He had got his arm up. And his talking was all right, and he said, my ac-tion has run down. And then another time it was his thinking that went first, and he just kept on talking, and it was all rubbish, and nobody liked to say. And she wound him up every morning after that, before she did her own hair."
SUBJECT = "Tik-Tok of Oz, from Ozma of Oz by L. Frank Baum, 1907: Smith and Tinker's patent double-action extra-responsive thought-creating perfect-talking mechanical man, wound up by Dorothy Gale, Billina the yellow hen and the Wheelers."
ORIGIN = {
    "maker": "Smith and Tinker, and then one of them fell in a picture",
    "today": "his legs are all right and his thinking has gone",
    "needs": "two turns under the left arm",
}
COPPER, GIRL, WHEELERS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    B = np.array([590, 570, 570]); C = P(0, -20, 0)                            # he was all made of copper, and he was as round as a ball
    rows(C, B, 78, 9, "he was as round as a ball", lambda q, m, i: W.BLUE if m % 5 == 2 and i % 2 == 0 or (m * 3 + i * 7) % 29 == 0 else COPPER, lambda q: not (q[2] < 0 and math.hypot(q[0] * 590, q[1] * 570 - 20) < 440) and np.linalg.norm(C + q * B) > 460 and q[1] < 0.93)
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 470, math.sin(a) * 462, -470), -Z, P(-math.sin(a), math.cos(a), 0), (56, 36, 58), W.BLUE if i % 2 else WHEELERS, "he was as round as a ball", 446, 1130)
    for i in range(23): a = math.tau * i / 23; ball(P(math.cos(a) * 520, math.sin(a) * 510, -420), 17, GIRL if i % 2 else W.BLUE, "he was as round as a ball", 13, 11)
    hd = P(0, 700, -20); tube(w, [P(0, 545, -20), P(0, 600, -20)], [120, 100], W.BLUE, "he took his hat off", 13, 34); rows(hd, (150, 130, 150), 44, 15, "he took his hat off", lambda q, m, i: W.BLUE if m % 4 == 3 else COPPER); [ball(hd + P(54 * g, 24, -138), 27, GIRL, "he took his hat off", 14, 13, lambda q: W.BLUE if q[2] < -0.8 else GIRL) for g in (-1, 1)]; [tube(w, [hd + P(8 * g, -26, -158), hd + P(64 * g, -46, -156), hd + P(128 * g, -18, -140)], [18, 18, 6], WHEELERS, "he took his hat off", 6, 34) for g in (-1, 1)]
    for r in range(2): R = 160 + 62 * r; k = round(math.tau * R / 62); [fill(w, hd + P(math.cos(a) * R, 100, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (56, 18, 58), W.BLUE if (i + r) % 4 == 0 else COPPER, "he took his hat off", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    rows(hd + UP * 130, (140, 150, 140), 46, 15, "he took his hat off", lambda q, m, i: WHEELERS if q[1] < 0.3 else W.BLUE if q[1] > 0.85 else COPPER, lambda q: q[1] > 0)
    def joint(pts, r, part): tube(w, pts, r, COPPER, part, 11, 54, lambda t, k: W.BLUE if int(t * 12) % 3 == 0 else COPPER); [ball(np.array(p), r_ * 1.34, W.BLUE, part, 36, 15, lambda q: COPPER if abs(q[1]) > 0.5 else W.BLUE) for p, r_ in zip(pts[1:-1], r[1:-1])]
    joint([P(540, 250, 0), P(800, 330, -120), P(790, 620, -220)], [90, 72, 62], "his action has run down"); [tube(w, [P(790, 650, -230), P(790 + 46 * v, 730, -240), P(790 + 30 * v, 790, -290)], [24, 20, 15], COPPER if v else W.BLUE, "his action has run down", 6, 36) for v in (-1, 0, 1)]
    joint([P(-540, 250, 0), P(-820, 80, -120), P(-780, -230, -360)], [90, 72, 62], "he hit them with a dinner pail"); dp = P(-770, -430, -430); [fill(w, dp + P(math.cos(q) * 96, 64 * h, math.sin(q) * 96), P(math.cos(q), 0, math.sin(q)), UP, (56, 15, 60), W.BLUE if h == 2 else GIRL, "he hit them with a dinner pail", 446, 1130) for h in range(3) for q in [math.tau * z / 11 for z in range(11)]]; [fill(w, dp + P(math.cos(q) * 96, 150 + math.sin(q) * 70, 0), Z, P(-math.sin(q), math.cos(q), 0), (13, 16, 46), W.BLUE, "he hit them with a dinner pail", 446, 1130) for q in [math.pi * z / 7 for z in range(8)]]
    for g in (-1, 1): joint([P(230 * g, -520, 0), P(260 * g, -690, -60), P(250 * g, -860, -20)], [104, 80, 84], "for walking about"); ball(P(255 * g, -905, -110), (104, 52, 160), COPPER, "for walking about", 42, 14, lambda q: W.BLUE if q[1] < -0.3 else COPPER)
    ky = P(-600, 330, -330); rod(P(-470, 250, -230), ky, 34, GIRL, "she got the key", 44, 3); kn_ = W.unit(P(-0.6, 0.35, -0.6)); a_, b_ = W.tangent_pair(kn_); [fill(w, ky + kn_ * 40 + a_ * (g * 96 + math.cos(q) * 74) + b_ * math.sin(q) * 74, a_ * math.cos(q) + b_ * math.sin(q), -a_ * math.sin(q) + b_ * math.cos(q), (28, 24, 46), GIRL if i % 3 else W.BLUE, "she got the key", 446, 1130) for g in (-1, 1) for i, q in enumerate([math.tau * z / 10 for z in range(10)])]
    cd = P(0, 330, -480); [fill(w, P(74 * x, 474 + 46 * y, -500 + 20 * y), P(0, 0.2, -1), X, (70, 13, 42), W.BLUE if y == 1 and x else GIRL, "it said that he did everything but live", 446, 1130) for x in (-1, 0, 1) for y in (0, 1, 2)]
    dg = P(560, -880, -480); man(w, dg, UP, W.unit(P(-0.8, 0, -0.5)), GIRL, 1.7, ((0.9, 2.2), (0.9, 1.3)), 0.2, part="she wound him up every morning"); [fill(w, dg + P(math.cos(q) * 74, 110 - 20 * m, math.sin(q) * 74), P(math.cos(q), 0.5, math.sin(q)), UP, (46, 12, 52), W.BLUE if (i + m) % 2 else GIRL, "she wound him up every morning", 446, 1130) for m in range(2) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    hn = P(60, -880, -650); ball(hn, (66, 52, 48), W.BLUE, "with a yellow hen", 27, 12, lambda q: COPPER if q[1] < 0.2 else W.BLUE); ball(hn + P(-66, 62, 0), 28, COPPER, "with a yellow hen", 17, 11); fill(w, hn + P(-102, 58, 0), UP, X, (15, 13, 30), WHEELERS, "with a yellow hen", 446, 1130); [fill(w, hn + P(-70 + 14 * v, 98, 0), Z, UP, (12, 10, 24), WHEELERS, "with a yellow hen", 446, 1130) for v in (-1, 0, 1)]; [fill(w, hn + P(66 + 16 * v, 40 + 22 * v, 0), Z, P(0.6, 0.8, 0), (22, 12, 60), W.BLUE, "with a yellow hen", 446, 1130) for v in (-1, 0, 1)]
    for c, g in ((P(-480, -800, -560), 1), (P(-700, -700, 220), 1), (P(720, -690, 240), -1)):      # and they had wheels on their hands
        ball(c, (110, 52, 52), WHEELERS, "some people with wheels on their hands", 32, 13); ball(c + P(130 * g, 76, 0), 46, WHEELERS, "some people with wheels on their hands", 23, 12, lambda q, g=g: W.BLUE if q[0] * g > 0.8 else WHEELERS); [fill(w, c + P(130 * g + 16 * v, 134, 0), Z, P(0.2 * v, 1, 0), (18, 14, 44), W.BLUE, "some people with wheels on their hands", 446, 1130) for v in (-1, 0, 1)]
        for a, z in ((90, -50), (90, 50), (-90, -50), (-90, 50)): rod(c + P(a * g, -30, z * 0.7), c + P(a * 1.4 * g, -86, z), 18, WHEELERS, "some people with wheels on their hands"); [fill(w, c + P(a * 1.4 * g + math.cos(q) * 34, -104 + math.sin(q) * 34, z), P(math.cos(q), math.sin(q), 0), P(-math.sin(q), math.cos(q), 0), (16, 13, 25), W.BLUE, "some people with wheels on their hands", 446, 1130) for q in [math.tau * k / 8 for k in range(8)]]
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 22, 83), W.BLUE if (x + z * 2) % 5 == 0 else GIRL if (x + z) % 2 else WHEELERS, "she found him in a cupboard in a rock", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he took his hat off", "she got the key", "it said that he did everything but live", "he hit them with a dinner pail", "some people with wheels on their hands", "with a yellow hen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tiktok": eye([60, 160, -1920], [0, 40, 0], 68),
    "key": eye([-860, 420, -1320], [-160, 140, 0], 74),
    "wheelers": eye([-560, -520, -1620], [-60, -400, 0], 70),
}
PARTS = {"nucleus": "Gears", "membrane": "Cartwheels", "cytoplasm": ("Key", "even"), "sky": "Quarterpast"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Bee", "Mass", 2))]
HIVES = []
