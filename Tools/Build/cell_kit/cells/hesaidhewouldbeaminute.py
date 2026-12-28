"""She is on a beach and the boat has gone.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhewouldbeaminute"
SEED = 3313
NAME = "It Was Her Ball of String as Well"
DESCRIPTION = "There was a maze under her dad's house and there was something in it with a bull's head. And a boy came on a ship to be its dinner, and she liked him. So she gave him a sword and a ball of string, and she held the end. And he came out again, and he was all over blood, and they ran for it. And they stopped at an island for the night because she felt sick. And when she woke up there was only the dent where he had been. And she ran up on a rock, and it was a black sail, and it was already tiny. And she shouted. She said some very bad things. And he had promised his dad that he would change the sail to a white one if he was all right. And he forgot. And his dad was up on the cliff looking. So that was that. And then she heard some drums. And there was a cart, and it had got leopards on the front, and people were falling off the back of it, and they had all got leaves in their hair. And the man in it was the one who thought of wine. And he looked at her and he said, oh. And he took his crown off and he gave it to her. And when they were married he threw it up in the sky so that he would always be able to find it. And it went round and round and all of the jewels caught light. And it is still there."
SUBJECT = "Ariadne abandoned on Naxos by Theseus: the black sail going away, Dionysus arriving with a chariot of leopards, and her crown thrown into the sky as the Corona Borealis"
ORIGIN = {
    "maker": "a man who makes wine",
    "today": "somebody has just thrown it up",
    "needs": "a better boyfriend",
}
BLACK, WATER, CROWN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for h in range(4):                                                        # and he took his crown off and he gave it to her
        R = 500 + 10 * h; k = round(math.tau * R / 82); [fill(w, P(math.cos(a) * R, -330 + 66 * h, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (77, 20, 61), W.BLUE if h in (0, 3) and i % 2 else CROWN, "he took his crown off and he gave it to her", 446, 1130) for i, a in enumerate([math.tau * (j + 0.5 * (h % 2)) / k for j in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -330 + 66 * h, math.sin(a) * R)) > 452]
    for n in range(9):
        a0 = -math.pi / 2 + math.tau * (n + 0.5) / 9
        for m, c0 in enumerate((4, 3, 2, 1, 1)): R = 542 + 9 * m; [fill(w, P(math.cos(a) * R, -64 + 63 * m, math.sin(a) * R), P(math.cos(a), -0.15, math.sin(a)), UP, (78 if c0 > 1 or m == 3 else 46, 30, 60), W.BLUE if m == 0 and j % 2 else CROWN, "he took his crown off and he gave it to her", 446, 1130) for j, a in enumerate([a0 + 0.152 * (q - (c0 - 1) / 2) for q in range(c0)])]
        tp = P(math.cos(a0) * 590, 300, math.sin(a0) * 590); v = W.unit(P(math.cos(a0), 0.2, math.sin(a0)))                # and all of the jewels caught light
        ball(tp, 50, CROWN, "all of the jewels caught light", 26, 14, lambda q: W.BLUE if q[1] > 0.2 else CROWN)
        tp = P(math.cos(a0 + 0.3) * 560, 700 + 60 * math.sin(n * 1.4), math.sin(a0 + 0.3) * 480); [fill(w, tp + (UP * math.cos(b) + X * math.sin(b)) * (54 if j % 2 == 0 else 34), -Z, UP * math.cos(b) + X * math.sin(b), (34 if j % 2 else 22, 16, 80 if j % 2 == 0 else 36), CROWN if j % 2 else W.BLUE, "it went round and round", 446, 1130) for j, b in enumerate([math.tau * z / 10 for z in range(10)])]
        am = math.tau * n / 9 - math.pi / 2; q = P(math.cos(am) * 530, -240, math.sin(am) * 530); ball(q, (30, 42, 30), (WATER, BLACK)[n % 2], "all of the jewels caught light", 24, 13)
    sh = P(-690, -420, -480); d = W.unit(P(-0.86, 0, -0.35)); s = np.cross(UP, d)    # it was a black sail and it was already tiny
    for m in range(-5, 6):
        t = m / 5; [fill(w, sh + d * 46 * m + s * g * 66 * math.sqrt(max(0.05, 1 - t * t)) + UP * (60 * abs(t) ** 3 + 34 * r - 34), s * g - UP * 0.3, d, (32, 20, 44), W.BLUE if r == 1 else BLACK, "it was a black sail", 446, 1130) for g in (-1, 1) for r in (0, 1)]
    for i in range(-4, 5): [fill(w, sh + s * i * 42 + UP * (110 + 46 * r) + d * (50 - 44 * (i / 4.6) ** 2 - 24 * ((r - 3) / 3.0) ** 2), d, UP, (39, 14, 43), W.BLUE if r == 3 and i % 2 else BLACK, "it was a black sail", 446, 1130) for r in range(7)]
    [fill(w, sh + UP * (60 + 50 * r) + d * -10, d, UP, (16, 16, 47), WATER, "it was a black sail", 446, 1130) for r in range(8)]
    for m in range(-3, 4): [fill(w, sh + d * 50 * m + s * g * (110 + 0 * m) - UP * 20, UP, s * g - UP * 0.5, (12, 12, 90), W.BLUE, "it was a black sail", 446, 1130) for g in (-1, 1)]
    isl = P(60, -620, -560)                                                   # she ran up on a rock
    for i in range(110): a = i * W.GOLDEN; r = 330 * math.sqrt((i + 0.5) / 110); p = isl + P(math.cos(a) * r * 1.3, -130 * (r / 330) ** 1.6 - 40, math.sin(a) * r * 0.75); fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.6 * r / 330, P(-math.sin(a), 0, math.cos(a)), (56, 26, 56), W.BLUE if i % 7 == 0 else BLACK, "she ran up on a rock", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
    c = isl + P(-90, -30, 0); man(w, c, UP, W.unit(P(-0.85, 0, -0.3)), CROWN, 1.55, ((2.6, 0.8), (2.2, 1.2)), 0.3, hat=None, part="and she shouted"); [fill(w, c + UP * (190 - 26 * m) + P(math.cos(q), 0, math.sin(q)) * (38 + 10 * m) + P(4 * m, 0, 0), P(math.cos(q), 0.3, math.sin(q)), UP, (30 + 5 * m, 13, 30), W.BLUE if (m + j) % 4 == 0 else CROWN, "and she shouted", 446, 1130) for m in range(7) for j, q in enumerate([math.tau * z / 8 for z in range(8)])]
    ball(isl + P(150, 10, -60), 56, W.BLUE, "it was her ball of string as well", 28, 13, lambda q: CROWN if abs(q[0] + q[1]) < 0.3 else W.BLUE); [fill(w, isl + P(150 + 40 * m, -40 - 9 * m * m * 0.4, -60 + 30 * math.sin(m)), UP, P(1, -0.1 * m, 0.7 * math.cos(m)), (12, 12, 44), W.BLUE, "it was her ball of string as well", 446, 1130) for m in range(1, 9)]
    ct = P(640, -640, -330); cf = W.unit(P(-0.75, 0, -0.66)); cs = np.cross(UP, cf)     # it had got leopards on the front
    for g in (-1, 1): [fill(w, ct + cs * g * 92 + (cf * math.cos(b) + UP * math.sin(b)) * 84, cf * math.cos(b) + UP * math.sin(b), -cf * math.sin(b) + UP * math.cos(b), (26, 22, 37), W.BLUE if j % 4 == 0 else CROWN, "and there was a cart", 446, 1130) for j, b in enumerate([math.tau * z / 13 for z in range(13)])]
    for b in [math.pi * z / 8 - math.pi / 2 for z in range(9)]: [fill(w, ct + (cf * math.cos(b) + cs * math.sin(b)) * 74 + UP * (40 + 46 * r), cf * math.cos(b) + cs * math.sin(b), UP, (28, 16, 43), W.BLUE if r == 2 else BLACK, "and there was a cart", 446, 1130) for r in range(3)]
    man(w, ct + UP * 30, UP, cf, WATER, 1.45, ((1.7, 0.3), (1.2, 1.4)), 0.0, hat=None, part="the one who thought of wine"); [fill(w, ct + UP * 330 + P(math.cos(b) * 50, 6 * math.sin(b * 3), math.sin(b) * 50), P(math.cos(b), 0.5, math.sin(b)), UP, (30, 13, 34), W.BLUE if j % 3 == 0 else CROWN, "the one who thought of wine", 446, 1130) for j, b in enumerate([math.tau * z / 9 for z in range(9)])]
    for g in (-1, 1): beast(w, ct + cf * 270 + cs * 66 * g - UP * 80, UP, cf, CROWN, 0.72, legs=70, neck=(66, 34), trim=W.BLUE, part="it had got leopards on the front")
    for n in range(4): p = ct - cf * (170 + 100 * n) + cs * 50 * (n % 2) - UP * 84; man(w, p, W.unit(UP + cs * (0.5 - 0.3 * n)), cf, (WATER, BLACK)[n % 2], 1.1, ((1.4, 1.6), (0.6, 1.4)), 0.5, hat=W.BLUE, part="people were falling off the back of it") if 460 < np.linalg.norm(p) < 1000 else None
    for i in range(270):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 270); ph = r * 0.024 + 1.3 * math.sin(a * 2); p = P(math.cos(a) * r, -800 + 30 * math.sin(ph), math.sin(a) * r)
        if np.linalg.norm(p) < 1108: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.5 * math.cos(ph), P(-math.sin(a), 0, math.cos(a)), (60, 20, 104), W.BLUE if math.sin(ph) > 0.75 else WATER, "she is on a beach and the boat has gone", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "all of the jewels caught light", "it was a black sail", "and she shouted", "it had got leopards on the front", "the one who thought of wine", "it was her ball of string as well", "and there was a cart", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sail": eye([-900, -180, -1180], [-360, -330, -200], 82),
    "cart": eye([420, -360, -1300], [320, -480, -100], 78),
    "crown": eye([620, 760, -980], [0, 60, 0], 88),
}
PARTS = {"nucleus": "Torchlady", "membrane": "Bigdipper", "cytoplasm": ("Stiffbreeze", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Mass", 4), ("Eunice", "Space", 4), ("Parthenope", "Charge", 4), ("Chelmon", "Time", 4), ("Hammerhead", "Mass", 2))]
HIVES = []
