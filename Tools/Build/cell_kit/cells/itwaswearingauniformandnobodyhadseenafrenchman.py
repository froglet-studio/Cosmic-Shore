"""Did he say yes? He did not say anything. He pulled a face.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwaswearingauniformandnobodyhadseenafrenchman"
SEED = 4097
NAME = "They Asked It a Lot of Questions and It Ate the Pen"
DESCRIPTION = "It is a monkey and it is in a little soldier's coat with gold buttons, and everybody is pointing at it. And there was a war with France, and there was a storm, and a ship was all smashed up by the rocks. And in the morning there was only one person on the beach, and he was very small, and he was very hairy, and he was wet. And they had never seen a French person. And they had never seen a monkey. And so they had a meeting on the sand. And they said, what is your name? And he said, ook. And they said, that will be French. And they looked in his pockets and there was a nut. And there is a song and it says that they were not very kind to him. But nobody knows if it is true, and it was a man with a banjo who thought of it. And I think that he got off, and he lives there. And now everybody in the town is called a monkey hanger, and they shout it at the football, and the football has got a monkey. And the monkey stood to be the mayor. And he said, free bananas for all the schools. And he won. And he won three times."
SUBJECT = "Hartlepool monkey legend, Napoleonic shipwreck, H'Angus the mascot elected mayor 2002"
ORIGIN = {
    "maker": "the parrot, it knows French, and nobody has asked it",
    "today": "ook, scribble, ook, scribble, he says ook",
    "needs": "a banana, and somebody who has been to France",
}
MONKEY, TOWN, SEA = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the monkey, he is as big as a house, he has got a coat on with gold buttons, and the core is what he is holding
    PM = "that is the monkey and he has got a soldier's coat on"; FY = -800
    for r in range(11):
        y = -430 + 92 * r; R = 640 - 150 * max(0, (r - 6) / 4.0); R = max(R, math.sqrt(max(0, 530 ** 2 - y * y))); k = round(math.tau * R / 104)
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; e_ = P(math.cos(b), 0, math.sin(b)); q = e_ * R + UP * y
            if e_[2] < -0.40 and abs(q[0]) < 470: continue
            if 508 < np.linalg.norm(q) < 1085: fill(w, q, W.unit(e_ + UP * 0.1), UP, (math.tau * R / k * 0.9, 12, 87), W.BLUE if abs(e_[0]) > 0.6 and e_[2] < -0.2 and r % 2 else TOWN, PM, 446, 1130)
    h = P(0, 800, 20); ball(h, P(250, 190, 200), MONKEY, "that is his face and he pulled it", 68, 14, None, lambda d: not (d[2] < -0.72 and d[1] < 0.35)); ball(h + P(0, -50, -190), P(130, 84, 50), W.BLUE, "that is his face and he pulled it", 40, 13); [ball(h + P(e * 78, 50, -196), P(34, 38, 18), W.BLUE, "that is his face and he pulled it", 15, 11) for e in (-1, 1)]; [ball(h + P(e * 74, 48, -222), P(15, 16, 9), TOWN, "that is his face and he pulled it", 8, 9) for e in (-1, 1)]; [fill(w, h + P((g - 1.5) * 44, -64 - 10 * abs(g - 1.5), -250), -Z, X, (12, 14, 40), TOWN, "that is his face and he pulled it", 446, 1130) for g in range(4)]
    for e in (-1, 1): [fill(w, h + P(e * 300, 20, 0) + P(math.cos(b) * 62, math.sin(b) * 74, 0), W.unit(P(0, 0, -1)), P(-math.sin(b), math.cos(b), 0), (44, 18, 62), MONKEY if n % 2 else W.BLUE, "and those are his ears and they are listening", 446, 1130) for n in range(7) for b in [math.tau * n / 7] if np.linalg.norm(h + P(e * 300, 20, 0)) < 1040]
    for e in (-1, 1): tube(w, [P(e * 640, 330, -30), P(e * 800, 60, -200), P(e * 690, -240, -420), P(e * 420, -400, -560), P(e * 200, -440, -620)], [112, 94, 82, 70, 58], TOWN, "and those are his arms and they are too long for the sleeves", 9, 84, lambda t, k: W.BLUE if t > 0.66 and t < 0.74 else MONKEY if t > 0.74 else TOWN, th=13)
    pts = [P(300, -470, 500), P(560, -560, 560), P(800, -430, 440), P(880, -200, 300), P(860, 60, 260), P(740, 230, 280), P(640, 160, 330)]; tube(w, pts, [56, 52, 48, 44, 40, 36, 32], MONKEY, "and that is his tail and nobody asked about it", 7, 78, lambda t, k: W.BLUE if k % 7 == 6 and int(t * 20) % 3 == 0 else MONKEY, th=12)
    # those are the people, they are having a meeting on the sand, that one is writing it all down
    PP = "those are the people and they are having a meeting"
    for (i, (x, z)) in enumerate(((-620, -480), (-450, -640), (-250, -760), (-30, -800), (200, -780), (410, -670), (590, -520))):
        c = P(x, FY + 14, z); f = W.unit(P(-x * 0.7, 0, 700) + P(0, 0, 1)); f = W.unit(P(-x / 900, 0, 0.6)); man(w, c, UP, f, TOWN if i % 2 else SEA, 1.5, ((0.9, 1.7), (0.4, 0.5)) if i % 3 else ((0.9, 1.1), (0.8, 1.0)), 0.0, part=PP); hd(c + UP * 294, 41, W.unit(-f), W.BLUE, SEA if i % 2 else MONKEY, PP, i % 3 == 1); [fill(w, c + UP * (348 + 26 * g), UP, X, (96 - 40 * g, 14 + 18 * g, 96 - 40 * g), SEA if i % 2 else TOWN, PP, 446, 1130) for g in range(2)]
    # that is the ship, it is all smashed up, and those are bits of it
    PS = "that is the ship and there is only half of it"
    for i in range(12): t = i / 11; [fill(w, P(-820 + 60 * m, FY + 60 + 74 * m + 30 * math.sin(3 * t), -260 + 640 * t), W.unit(P(-1, 0.5, 0)), W.unit(P(0, 0.12 * math.cos(3 * t), 1)), (70, 16, 53), W.BLUE if (i + m) % 6 == 0 else SEA if m % 2 else MONKEY, PS, 446, 1130) for m in range(4) if (i * 5 + m * 3) % 7 and np.linalg.norm(P(-820 + 60 * m, FY + 60 + 74 * m, -260 + 640 * t)) < 1090]
    tube(w, [P(-700, FY + 60, 200), P(-640, -480, 160), P(-700, -250, 90)], [26, 22, 18], MONKEY, PS, 5, 70, lambda t, k: W.BLUE if k == 0 else MONKEY, th=10)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 13 == 0 else SEA if z > 120 + 80 * math.sin(x / 170) else MONKEY if (i + j_) % 2 else SEA, "that is the beach and there is a nut on it somewhere", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is his face and he pulled it", "that is the monkey and he has got a soldier's coat on", "those are the people and they are having a meeting")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "monkey": eye([-60, 260, -1950], [0, 120, 0], 92),
    "face": eye([-100, 850, -1500], [0, 780, 0], 42),
    "people": eye([0, -300, -1980], [-20, -600, -700], 52),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Buoys", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
