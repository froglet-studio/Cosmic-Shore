"""It is the north wind and it is giving somebody a lift.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthreedropsofcandle"
SEED = 3387
NAME = "He Had Not Blown That Far Since He Was Young"
DESCRIPTION = "There was a white bear, and he had asked if he could marry her, and he was very polite, so she went. And he was a bear all day. And at night somebody came in and got into the other bed, and it was dark, and she did not like to ask. And her mum gave her the end of a candle. So she lit it, and she had a look, and it was a prince. And she dropped three drops of it on his shirt. And he woke up and he said, oh, why did you do that, it was only until Christmas. And now he had got to go and marry somebody with a nose three yards long. And it was in a castle, and it was east of the sun, and it was west of the moon, and he did not know the way. So she went and asked. And she asked three old ladies, and they lent her their horses. And she asked the east wind, and he had never blown that far. And he took her to the west wind, and he took her to the south wind. And they all said, you had better ask our brother. And you could hear him from the road. And he said, I blew a leaf there once, and I had to lie down for three days. And he puffed himself up, and she got on his back, and off they went. And there were woods coming down and there were ships going over. And he got so tired that the waves were on her heels. And he put her down right under the window. And the one with the nose could not get the candle out of the shirt."
SUBJECT = "East of the Sun and West of the Moon, Norwegian fairy tale, Asbjornsen and Moe: the white bear prince, tallow drops on the shirt, the lassie rides the North Wind to the troll castle, long nosed princess."
ORIGIN = {
    "maker": "three brothers, and he is the big one",
    "today": "she has got to hold on",
    "needs": "a lie down",
}
CASTLE, WIND, WOOD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for g in (-1, 1):                                                         # he puffed himself up
        ck = P(g * 600, -60, -60); ball(ck, (190, 205, 210), WIND, "he puffed himself up", 50, 16, lambda q: W.BLUE if abs(np.hypot(q[0] - g * 0.1, q[1]) - 0.42) < 0.10 and q[2] < 0 else WIND)
        ey = P(g * 260, 480, -330); ball(ey, (112, 104, 76), W.BLUE, "you could hear him from the road", 34, 13); disc(ey + P(-g * 14, -10, -78), P(0, -0.1, -1), 58, CASTLE, "you could hear him from the road", 26, 14); [fill(w, ey + P(g * (-120 + 52 * m), 100 + 16 * m - 7 * m * m * 0.5, -30), P(0, 0.4, -1), P(g, 0.25 - 0.12 * m, 0), (52, 26, 50), W.BLUE if m == 5 else WIND, "you could hear him from the road", 446, 1130) for m in range(6)]
    for i in range(34): a = math.tau * i / 34; e = P(math.cos(a), math.sin(a), 0); [fill(w, e * (462 + 34 * m) + Z * (-150 - 46 * (1 - abs(m - 1))), e * (m - 1) - Z * 1.0, P(-e[1], e[0], 0), (42, 34, 84), CASTLE if m == 1 else W.BLUE if i % 3 == 0 else WIND, "off they went", 446, 1130) for m in range(3)]
    tube(w, [P(0, 700, -130), P(0, 600, -330), P(0, 540, -430)], [60, 84, 92], WIND, "you could hear him from the road", 12, 44, lambda t, k: WIND)
    for s in range(22):                                                       # he had never blown that far since he was young
        a = math.radians(38 + 104 * s / 21) if s < 13 else math.radians(200 + 140 * (s - 13) / 8); e = P(math.cos(a), math.sin(a), 0); tw = 1 if e[0] > 0 else -1; b = e * (560 if s < 13 else 540) + Z * (60 - 40 * (s % 3)); t1 = P(-e[1], e[0], 0) * -tw * (1 if s < 13 else -1)
        L = 330 + 90 * (s % 3); pts = [b, b + e * L * 0.45 + t1 * 40, b + e * L * 0.85 + t1 * 150 + Z * 60, b + e * L * 0.80 + t1 * 280 + Z * 90, b + e * L * 0.52 + t1 * 300 + Z * 60]; pts = [q if np.linalg.norm(q) < 1080 else q * 1080 / np.linalg.norm(q) for q in pts]
        tube(w, pts, [54, 60, 50, 34, 16], WIND, "he had never blown that far", 7, 50, lambda t, k, s=s: W.BLUE if k == s % 7 or t > 0.9 else WIND if s % 4 else WOOD)
    gc = P(150, 800, -320); sit(w, gc, P(-0.4, 0, -1), CASTLE, 1.5, ((1.1, 0.2), (1.0, 0.3)), "she got on his back"); [fill(w, gc + UP * 170 + P(56 + 34 * m, 26 - 6 * m, 40 + 14 * m) + UP * 22 * q, Z, P(1, -0.1, 0.4), (20, 12, 40), W.BLUE if q else WOOD, "she got on his back", 446, 1130) for m in range(4) for q in (0, 1)]
    cb = P(-560, -900, -430)                                                  # it was east of the sun and it was west of the moon
    for n, (dx, dz, H, R) in enumerate(((0, 0, 7, 96), (-150, 60, 5, 70), (150, 50, 5, 70), (0, 170, 9, 80))):
        k = max(8, round(math.tau * R / 56)); c = cb + P(dx, 0, dz)
        for h in range(H): [fill(w, c + UP * (28 + 52 * h) + P(math.cos(a), 0, math.sin(a)) * R, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.94, 20, 49), W.BLUE if h == H - 2 and i % 3 == 0 else CASTLE, "a castle", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(c + UP * (28 + 52 * h) + P(math.cos(a), 0, math.sin(a)) * R) < 1105]
        for h in range(4): RR = (R + 16) * (1 - h / 4) + 6; kk = max(5, round(math.tau * RR / 44)); [fill(w, c + UP * (52 * H + 26 + 40 * h) + P(math.cos(a), 0, math.sin(a)) * RR, P(math.cos(a), 0.6, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.6, (math.tau * RR / kk * 0.94, 13, 44), WOOD if h else W.BLUE, "a castle", 446, 1130) for a in [math.tau * z / kk for z in range(kk)] if np.linalg.norm(c + UP * (52 * H + 26 + 40 * h) + P(math.cos(a), 0, math.sin(a)) * RR) < 1105]
    ns = cb + P(60, 290, -100); ball(ns, 48, WOOD, "a nose three yards long", 24, 12); tube(w, [ns + P(20, 0, -40), ns + P(130, 20, -80), ns + P(260, -20, -90), ns + P(380, -90, -70)], [18, 19, 22, 28], CASTLE, "a nose three yards long", 7, 32, lambda t, k: W.BLUE if t > 0.88 else CASTLE)
    for n in range(24):                                                       # there were woods coming down
        a = n * W.GOLDEN; r = 420 + 430 * ((n * 0.7549) % 1); b = P(math.cos(a) * r, -925, math.sin(a) * r); d = W.unit(P(0.9, 0.55 + 0.2 * math.sin(n), 0.3)); 
        if np.linalg.norm(b - cb) < 330 or np.linalg.norm(b) > 1040: continue
        rod(b, b + d * 110, 20, W.BLUE, "there were woods coming down", 44); [fill(w, b + d * (80 + 46 * h) + (W.tangent_pair(d)[0] * math.cos(q) + W.tangent_pair(d)[1] * math.sin(q)) * (62 - 17 * h), W.tangent_pair(d)[0] * math.cos(q) + W.tangent_pair(d)[1] * math.sin(q) + d * 0.5, d, (52 - 13 * h, 13, 50), WOOD, "there were woods coming down", 446, 1130) for h in range(4) for q in [math.tau * z / 6 for z in range(6)] if np.linalg.norm(b + d * (80 + 46 * h)) < 1080]
    for i in range(210): a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -940 + 22 * math.sin(r * 0.02), math.sin(a) * r); fill(w, p, UP + P(0.25 * math.sin(i * 3), 0, 0.25 * math.cos(i * 2)), P(1, 0, 0.3), (84, 18, 76), W.BLUE if i % 4 == 0 else CASTLE if i % 3 == 0 else WOOD, "the waves were on her heels", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she got on his back", "a nose three yards long", "limb", "you could hear him from the road", "he puffed himself up", "off they went", "a castle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "castle": eye([-380, -480, -1580], [-220, -720, 0], 60),
    "girl": eye([560, 860, -1160], [0, 340, 0], 80),
    "side": eye([1160, -60, -920], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Pinwheels", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 2), ("Colugo", "Mass", 4), ("Flyingfish", "Charge", 5), ("Fregata", "Time", 4), ("Sagittarius", "Space", 4))]
HIVES = []
