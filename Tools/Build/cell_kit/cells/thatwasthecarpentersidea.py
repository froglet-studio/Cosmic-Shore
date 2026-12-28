"""It is a wall and he is doing it with his fingers.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatwasthecarpentersidea"
SEED = 3378
NAME = "He Said That He Was a Wall, and They Said Right"
DESCRIPTION = "It was for a wedding, and it was the duke's wedding, and they had never done a play before. One of them did weaving and one of them did bellows and one of them mended saucepans. And it was about two people who live next door and they are in love, and there is a wall, and there is a hole in it, and they whisper through the hole. And they said, we can not bring in a wall. And they thought about that for a good long while. And the weaver said, somebody has got to be it. So the one who did saucepans had some plaster put on him, and he came on, and he said, I am a wall. And he held two of his fingers up, and he said, and this is the hole. And the one who was the lady had got a bit of a beard coming. And they did a kiss through it, and she said that it was mostly wall. And then there was a lion, and he said, I am not really a lion, please do not be frightened, I do carpentry. And there was the moon, and he had got a lantern, and he had brought his dog. And then everybody was dead by mistake. And the weaver was dead for about five minutes, and he kept on sitting up to tell them. And the duke's friends said some very funny things all the way through, quite loud. And the wall could hear them. But he had not been told that he could go off yet. So he just kept his arm up."
SUBJECT = "Pyramus and Thisbe, the mechanicals' play in A Midsummer Night's Dream by Shakespeare: Tom Snout the tinker as Wall with the chink between his fingers, Bottom, Flute, Snug the lion, Starveling as Moonshine with lantern, dog and thorn bush."
ORIGIN = {
    "maker": "a carpenter, a weaver and a bellows mender",
    "today": "everybody is watching",
    "needs": "to be told that he can go off",
}
HAND, SMOCK, LAMP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def finger(pts, rad, pt, brick=True):                                      # he is doing it with his fingers
        tube(w, pts, rad, HAND, pt, 13, 52, lambda t, k: W.BLUE if round(t * 40) % 4 == 0 else HAND)
        tp = pts[-1]; d = W.unit(pts[-1] - pts[-2]); ball(tp, rad[-1] * 1.0, HAND, pt, 40, 16, None, lambda q: q @ d > 0.0)
        n = W.unit(-Z - d * (-Z @ d)); fill(w, tp + n * rad[-1] * 1.04 + d * 10, n, d, (rad[-1] * 1.15, 14, rad[-1] * 1.5), W.BLUE, pt, 446, 1130)
    finger([P(-190, -560, -60), P(-430, -330, -60), P(-580, 40, -40), P(-690, 420, -30), P(-740, 640, -40)], [118, 122, 112, 104, 92], "this is the hole")
    finger([P(190, -560, -60), P(430, -330, -60), P(580, 40, -40), P(690, 420, -30), P(740, 640, -40)], [118, 122, 112, 104, 92], "this is the hole")
    for h in range(7):                                                        # I am a wall
        y = -540 - 66 * h; a1 = 330 - 14 * h; k = 22
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a) * a1, 0, math.sin(a) * 175); fill(w, P(0, y, -40) + v, P(math.cos(a) * 0.6, 0, math.sin(a)), UP, (84, 28, 62), W.BLUE if (i * 2 + h * 3) % 9 == 0 else HAND, "I am a wall", 446, 1130)
    for q in range(2): x = 60 + 150 * q; tube(w, [P(x, -520, -200), P(x, -560, -300), P(x, -680, -320), P(x, -740, -240)], [66, 70, 68, 56], HAND, "I am a wall", 11, 42, lambda t, k: W.BLUE if 0.3 < t < 0.42 else HAND)
    tube(w, [P(-320, -700, -160), P(-210, -650, -310), P(-60, -640, -370), P(60, -640, -390)], [80, 76, 68, 56], HAND, "I am a wall", 11, 44, lambda t, k: W.BLUE if 0.55 < t < 0.65 else HAND); fill(w, P(60, -610, -452), -Z, X, (62, 13, 70), W.BLUE, "I am a wall", 446, 1130)
    for g in (-1, 1):                                                         # they whisper through the hole
        c = P(g * 860, -330, -200); [fill(w, c + P(math.cos(a) * r, -20 - 26 * (r < 100), math.sin(a) * r), UP, P(math.cos(a), 0, math.sin(a)), (62, 20, 62), W.BLUE if i % 4 == 0 else LAMP, "they are in love", 446, 1130) for r, nn in ((40, 4), (110, 11)) for i, a in enumerate([math.tau * z / nn for z in range(nn)]) if np.linalg.norm(c + P(math.cos(a) * r, -20, math.sin(a) * r)) < 1100]
        man(w, c, W.unit(UP - X * 0.16 * g), P(-g, 0, -0.15), SMOCK if g < 0 else LAMP, 1.75, ((1.1, 0.5), (0.9, 0.2)), 0.1, part="they are in love")
        if g > 0:
            [fill(w, c + UP * (150 - 38 * m) + P(math.cos(a), 0, math.sin(a)) * (54 + 17 * m), P(math.cos(a), 0.3, math.sin(a)), UP, (50 + 8 * m, 13, 37), W.BLUE if m == 3 else LAMP, "she had got a bit of a beard coming", 446, 1130) for m in range(4) for a in [math.tau * z / 9 for z in range(9)]]; h1 = c + P(-50, 318, 0); [fill(w, h1 + P(-52, -30 - 24 * m, 16 * q), -X, UP, (14, 13, 24), SMOCK, "she had got a bit of a beard coming", 446, 1130) for m in range(3) for q in (-1, 0, 1)]
        else: hh = c + P(50, 350, 0); disc(hh, UP, 66, LAMP, "they are in love", 28, 14); tube(w, [hh, hh + P(-40, 90, 0), hh + P(-120, 110, 0)], [12, 26, 10], HAND, "they are in love", 5, 34, lambda t, k: W.BLUE if k == 0 else HAND)
    lc = P(-470, -890, -560); beast(w, lc, UP, W.unit(P(0.75, 0, -0.65)), LAMP, 1.5, legs=70, neck=(52, 50), ears=20, nose=30, trim=W.BLUE, part="I do carpentry"); lh = lc + W.unit(P(0.75, 0, -0.65)) * 186 + UP * 231; lf = W.unit(P(0.75, 0, -0.65)); ls = np.cross(UP, lf); [fill(w, lh - lf * (12 + 22 * r) + (UP * math.cos(a) + ls * math.sin(a)) * (76 + 22 * r), lf - (UP * math.cos(a) + ls * math.sin(a)) * 0.3, UP * math.cos(a) + ls * math.sin(a), (38, 14, 56), W.BLUE if r and i % 2 else SMOCK, "I do carpentry", 446, 1130) for r in range(2) for i, a in enumerate([math.tau * z / 13 for z in range(13)])]      # I am not really a lion
    mc = P(470, -900, -520); man(w, mc, UP, P(-0.3, 0, -1), SMOCK, 1.7, ((0.9, 1.3), (0.6, 0.2)), 0.1, part="there was the moon"); ln = mc + P(100, 330, -110); ball(ln, 52, LAMP, "there was the moon", 27, 13, lambda v: W.BLUE if abs(v[1]) < 0.35 else LAMP); rod(ln + UP * 52, ln + UP * 104, 13, LAMP, "there was the moon", 30)
    beast(w, mc + P(-190, 0, -60), UP, W.unit(P(-0.6, 0, -0.7)), LAMP, 0.62, legs=60, neck=(50, 50), ears=26, trim=W.BLUE, part="he had brought his dog"); tube(w, [mc + P(120, 0, 90), mc + P(130, 130, 100), mc + P(180, 230, 110)], [30, 60, 14], SMOCK, "there was the moon", 7, 44, lambda t, k: W.BLUE if k % 3 == 0 else SMOCK)
    c = P(60, -905, -600); tube(w, [c + P(-150, 24, 0), c + P(-20, 34, 0), c + P(90, 34, 0)], [28, 44, 40], SMOCK, "he kept on sitting up", 9, 40, lambda t, k: W.BLUE if k % 4 == 0 else SMOCK); ball(c + P(150, 60, 0), 38, LAMP, "he kept on sitting up", 22, 12); rod(c + P(20, 70, 0), c + P(50, 260, 0), 22, W.BLUE, "he kept on sitting up", 40); rod(c + P(0, 190, 0), c + P(84, 178, 0), 20, HAND, "he kept on sitting up", 30)
    for x in range(-11, 12): [fill(w, P(x * 86, -935, z * 84), UP, Z, (81, 22, 80), W.BLUE if x % 4 == 0 else SMOCK if x % 2 else LAMP, "it was for a wedding", 446, 1130) for z in range(-8, 9) if np.linalg.norm(P(x * 86, -935, z * 84)) < 1108]
    for x in range(-9, 10): p = P(x * 92, -870, 560 - 0.0002 * (x * 92) ** 2); [fill(w, p + UP * 90 * h, -Z + X * 0.5 * (-1) ** x, UP, (86, 20, 86), W.BLUE if x % 3 == 0 else SMOCK, "it was for a wedding", 446, 1130) for h in range(15) if 470 < np.linalg.norm(p + UP * 90 * h) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he kept on sitting up", "she had got a bit of a beard coming", "I do carpentry", "he had brought his dog", "there was the moon", "they are in love", "limb", "this is the hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "actors": eye([-60, -460, -1560], [0, -720, 0], 62),
    "lovers": eye([-1060, 160, -1080], [-120, -60, 0], 82),
    "above": eye([660, 640, -1120], [0, -100, 0], 84),
}
PARTS = {"nucleus": "Lamp", "membrane": "Festmasks", "cytoplasm": ("Rose", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Time", 4), ("Myrmecobius", "Space", 4), ("Panda", "Charge", 2), ("Lemur", "Mass", 3), ("Lepas", "Time", 4))]
HIVES = []
