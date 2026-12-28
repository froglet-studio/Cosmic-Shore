"""Just a quick rub. For luck. It is geography.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "youhavetorubhimonthewaytoyourexam"
SEED = 4012
NAME = "He Is a Dog Made of Metal and His Nose Is Bright Gold"
DESCRIPTION = "It is a dog and he is made of bronze, and he is black all over, and his nose is gold. And it is in a station in Moscow, under the ground, and there are lots of statues, and they are all kneeling down because the arches are too low. And there is a soldier with a dog. And somebody had an exam. And he was going past and he gave the nose a rub. And he passed. And he told his friend. And now everybody does it, all day, they do not even stop, they just put out a hand when they go by. And there is a hen as well and you are not supposed to touch the hen, that is bad luck. And his nose has worn right down, it is getting shorter. And if you sit there with a sandwich you can see them, there are ladies with shopping, and there is a man with a tuba. And some of them do the whole of the dog's face, in case."
SUBJECT = "Ploshchad Revolyutsii Moscow Metro station, border guard and dog bronze statue, rubbing the nose for luck, Manizer sculptures"
ORIGIN = {
    "maker": "a lady with a suitcase, she is ever so late",
    "today": "for my exam, thank you, sorry, thank you",
    "needs": "a new nose, every so often, and a biscuit",
}
HALL, DOG, TRAIN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is his nose, it is the shiniest nose in the world, and the core is it, and those are all the hands
    PD = "he is a big dog and his nose is as shiny as a spoon"; FY = -800
    for r in range(9):
        t = r / 8; z = -330 + 118 * r; R = 480 + 150 * math.sin(min(1, t * 1.25) * math.pi / 2); k = round(math.tau * R / 84)
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; y = math.sin(b) * R * 0.92 + 60 * t; q = P(math.cos(b) * R, y, z)
            if 495 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(P(math.cos(b), math.sin(b), -0.4)), W.unit(P(0, 0.25 * math.sin(b), 1)), (math.tau * R / k * 0.9, 14, 104), W.BLUE if (3 * n + r) % 23 == 0 else DOG, PD, 446, 1130)
    for e in (-1, 1):
        ball(P(e * 300, 520, -330), P(88, 88, 54), W.BLUE, PD, 40, 14); ball(P(e * 296, 516, -396), P(42, 46, 24), TRAIN, PD, 20, 12); [fill(w, P(e * (190 + 78 * g), 646 + 22 * math.sin(g), -330), W.unit(P(0, 0.5, -1)), W.unit(P(1, 0.2 * e, 0)), (34, 22, 74), HALL, PD, 446, 1130) for g in range(4)]
        for m in range(6): [fill(w, q, W.unit(P(0.3 * e, 0, -1)), W.unit(P(0.25 * e, 1, 0)), (68, 15, 82), W.BLUE if m == 0 or g == 0 and m % 3 == 0 else HALL if g == 1 and m < 5 else DOG, "and that is his ear and it is listening for the train", 446, 1130) for g in range(max(1, 4 - m * 2 // 3)) for q in [P(e * (430 + 24 * m + 70 * g * 0.9), 480 + 86 * m, -100)] if 500 < np.linalg.norm(q) < 1085]
        for m in range(4): [fill(w, P(e * (170 + 90 * g), -470 - 34 * g - 44 * m * 0, -170 + 90 * m), W.unit(P(0.2 * e, -1, -0.3)), Z, (84, 16, 85), W.BLUE if (g + m) % 4 == 0 else HALL, PD, 446, 1130) for g in range(3)]
    # those are the hands, everybody gives it a rub, and it is for luck, and they do not even stop
    PH = "everybody gives it a rub and they do not even stop"
    for (i, (x, y, z)) in enumerate(((-560, -330, -520), (560, -330, -520), (-640, 40, -500), (640, 40, -500), (-250, -500, -480), (260, -500, -480))):
        a_ = P(x, y, z) * 1.36; b_ = P(x, y, z) * 0.80; b_ = b_ * (530 / np.linalg.norm(b_)); a_ = a_ * min(1, 1060 / np.linalg.norm(a_)); u = W.unit(b_ - a_); C = (HALL, TRAIN)[i % 2]; tube(w, [a_, a_ + (b_ - a_) * 0.5, b_ - u * 90], [58, 50, 40], C, PH, 9, 60, lambda t, k, C=C: W.BLUE if k == 0 else C, th=13); s = W.unit(np.cross(u, UP)); v = np.cross(s, u); ball(b_ - u * 50, P(44, 40, 40), W.BLUE, PH, 18, 12); [fill(w, b_ - u * 8 + s * (g - 1.5) * 24, v, u, (18, 17, 62), W.BLUE, PH, 446, 1130) for g in range(4)]
    # that is the station, it is all marble, and that is the train, and it goes whoosh every two minutes
    PS = "that is the station and it is as posh as a palace"
    for k_ in range(2):
        z = 420 + 220 * k_
        for n in range(17):
            a = math.pi * n / 16; q = P(math.cos(a) * 960, -300 + math.sin(a) * 1180 if False else -260 + math.sin(a) * 1130, z); q = q * min(1, 1070 / np.linalg.norm(q)); fill(w, q, W.unit(-q), Z, (120, 15, 120), W.BLUE if n % 8 == 0 else TRAIN if n % 4 == 2 else HALL, PS, 446, 1130) if np.linalg.norm(q) > 840 else None
    PT_ = "the train goes whoosh and there is another one in two minutes"
    for i in range(13):
        z = (i - 6) * 88
        for e in (-1, 1): [fill(w, q, X * e, Z, (72, 15, 83), W.BLUE if m in (2, 3) and i % 3 != 2 else TRAIN, PT_, 446, 1130) for m in range(5) for q in [P(e * (790 - 14 * max(0, m - 3)), FY + 60 + 76 * m, z)] if np.linalg.norm(q) < 1085]; q = P(e * 760, FY + 440, z); fill(w, q, UP, Z, (100, 15, 83), TRAIN if i % 4 else W.BLUE, PT_, 446, 1130) if np.linalg.norm(q) < 1085 else None
    PP = "she had got an exam and he had got a cold and he had got a cello"
    for (i, (x, z, k)) in enumerate(((-420, -600, 1.6), (420, -600, 1.6), (-120, -740, 1.7), (150, -760, 1.7))): c = P(x, FY + 12, z); f = W.unit(P(-0.6 * np.sign(x), 0, 0.8)); C = (TRAIN, HALL, HALL, TRAIN)[i]; man(w, c, UP, f, C, k, ((0.8, 1.7), (0.1, 0.1)), 0.35, part=PP); hd(c + UP * k * 196, 27 * k, f, W.BLUE, DOG, PP, i % 2 == 0); s = P(-f[2], 0, f[0]); [fill(w, c + UP * 60 - s * 90 + UP * 44 * m, s, f, (42, 40, 100), DOG if m else W.BLUE, PP, 446, 1130) for m in range(2)]
    floors.lay(w, "whirl", FY - 6, "and the floor is so clean you could eat your sandwich off it", HALL, TRAIN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is a big dog and his nose is as shiny as a spoon", "everybody gives it a rub and they do not even stop", "the train goes whoosh and there is another one in two minutes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nose": eye([0, 120, -1950], [0, 60, 0], 84),
    "hands": eye([700, -250, -1750], [100, -300, -400], 56),
    "platform": eye([-600, -250, -1750], [-100, -620, -500], 54),
}
PARTS = {"nucleus": "Druse", "membrane": "Gaslights", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Charge", 4), ("Jacana", "Time", 4), ("Cygnus", "Space", 4), ("FeatherStar", "Mass", 4), ("Haliclystus", "Charge", 4))]
HIVES = []
