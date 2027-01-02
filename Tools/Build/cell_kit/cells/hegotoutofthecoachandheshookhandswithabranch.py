"""How do you do? And how are the children? All those acorns?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hegotoutofthecoachandheshookhandswithabranch"
SEED = 4024
NAME = "He Talked to It for Ages and It Was a Very Old Oak"
DESCRIPTION = "It is a tree and it is in a park, and there is a king, and he is shaking hands with it. And he was a kind king and he liked farms, and he had fifteen children, and he was not very well. And his wee went blue. And he talked, and he could not stop, all day, till he had no voice. And one day he was in his coach in the big park, and he said, stop, there he is. And he got out. And he took off his hat and he went up to an oak, and he took hold of a branch at the end, and he gave it a shake. And he thought that it was the King of Prussia. And they had a chat about the war. And the man who said so had been sent away for being rude, so it might not have happened. And the page stood there with his hat off as well, because what else can you do. And the tree was very polite."
SUBJECT = "George III shakes hands with an oak tree in Windsor Great Park, King of Prussia"
ORIGIN = {
    "maker": "a tree, it is trying to be polite",
    "today": "the children, he said, all fifteen, are well",
    "needs": "a glove, and somebody to say when it is tea",
}
TREE, KING, COACH = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the tree, it is a very old oak, and it has got a face if you want it to, and the core is in its leaves
    PT_ = "it was a very old oak and it did not like to say"; FY = -800
    tube(w, [P(-60, FY + 20, 200), P(-50, -640, 190), P(-30, -500, 170)], [190, 150, 140], TREE, PT_, 17, 78, lambda t, k: W.BLUE if k == 2 else TREE, th=15); [tube(w, [P(-60, FY + 90, 200), P(-60 + math.cos(b) * 240, FY + 40, 200 + math.sin(b) * 240), P(-60 + math.cos(b) * 380, FY + 16, 200 + math.sin(b) * 380)], [64, 46, 28], TREE, PT_, 7, 70, th=13) for b in [math.tau * n / 7 for n in range(7)]]
    for (e, pts) in ((1, [P(60, -480, 60), P(330, -430, -260), P(500, -400, -500), P(430, -430, -700)]), (-1, [P(-140, -480, 60), P(-430, -400, -200), P(-660, -240, -330)]), (1, [P(100, -440, 260), P(520, -200, 280), P(700, 60, 220)]), (-1, [P(-180, -440, 260), P(-580, -160, 260), P(-720, 120, 200)]), (1, [P(0, -440, 330), P(40, -100, 640), P(60, 300, 660)])): tube(w, pts, [90, 70, 50, 26][:len(pts)], TREE, PT_, 10, 76, lambda t, k: W.BLUE if k % 5 == 2 else TREE, th=13)
    PL = "and those are its leaves and there are acorns as well"
    for i in range(420):
        d = W.fibonacci(420)[i]; a_ = 0.12 * math.sin(5 * math.atan2(d[2], d[0])) * (1 - abs(d[1])) ; R = 690 + 150 * a_ / 0.12 * 0.8 + 60 * math.sin(4 * d[1])
        if d[1] < -0.12 or (d[2] < -0.42 and abs(d[0]) < 0.62 and d[1] < 0.62): continue
        q = P(d[0] * R * 1.08, d[1] * R * 1.05 + 30, d[2] * R); t1, t2 = W.tangent_pair(d); fill(w, q, W.unit(d + t1 * 0.3 * math.sin(i)), W.unit(t1 * math.cos(i) + t2 * math.sin(i)), (74, 10, 104), W.BLUE if i % 9 == 0 else TREE if i % 5 < 3 else (COACH, KING)[i % 2], PL, 446, 1130) if 500 < np.linalg.norm(q) < 1080 else None
    # that is the king, he has got his hat off, and he is shaking the end of the branch, he thinks it is a king
    PK = "how do you do he said and he gave it a good shake"; c = P(180, FY + 14, -760); f = W.unit(P(0.85, 0, 0.3)); man(w, c, UP, f, KING, 1.95, ((1.3, 1.2), (0.3, 0.3)), 0.15, part=PK); h = c + UP * 382; hd(h, 53, f, W.BLUE, W.BLUE, PK, False); s = P(-f[2], 0, f[0]); [fill(w, h - f * (46 + 6 * g) - UP * (10 + 38 * g), -f, UP, (40 - 8 * g, 22, 34), W.BLUE if g % 2 else KING, PK, 446, 1130) for g in range(3)]; [fill(w, c + UP * (118 + 44 * m) - f * 62 + s * (g - 0.5) * 60, -f, UP, (54, 12, 41), W.BLUE if (g + m) % 3 == 0 else KING, PK, 446, 1130) for g in range(2) for m in range(4)]; H = c + UP * 150 - s * 110; [fill(w, H + (f * math.cos(b) + s * math.sin(b)) * 50, UP, f * math.cos(b) + s * math.sin(b), (56, 14, 40), KING if n % 2 else W.BLUE, PK, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    # and that is the page, he has got his hat off too, because what else can you do, and that is the coach
    PG = "the page took his hat off as well because what else can you do"; c = P(-260, FY + 14, -770); f = W.unit(P(0.9, 0, 0.1)); man(w, c, UP, f, COACH, 1.6, ((0.4, 0.5), (0.1, 0.2)), 0.0, part=PG); hd(c + UP * 314, 44, f, W.BLUE, KING, PG, False)
    B = P(-640, -520, -430); u = W.unit(P(0.6, 0, -0.8)); v = P(-u[2], 0, u[0]); [fill(w, B + u * a + v * b_ + UP * y, W.unit(P(*(np.array(u) * (a > 100) - np.array(u) * (a < -100) + np.array(v) * (b_ > 80) - np.array(v) * (b_ < -80)))), UP, (76, 14, 76), W.BLUE if y == 80 and (i % 2) else KING if y < 0 and i % 5 == 0 else COACH, "that is his coach and the horses are having a rest", 446, 1130) for y in (-80, 0, 80) for i, (a, b_) in enumerate([(x_, z_) for z_ in (-100, 100) for x_ in (-80, 0, 80)] + [(x_, z_) for x_ in (-130, 130) for z_ in (-42, 42)]) if 510 < np.linalg.norm(B + u * a + v * b_ + UP * y) < 1085]
    [fill(w, B + u * e * 130 + v * g * 128 - UP * 150 + (u * math.cos(b) + UP * math.sin(b)) * 74, u * math.cos(b) + UP * math.sin(b), -u * math.sin(b) + UP * math.cos(b), (22, 15, 44), W.BLUE if n % 4 == 0 else KING, "that is his coach and the horses are having a rest", 446, 1130) for e in (-1, 1) for g in (-1, 1) for n in range(9) for b in [math.tau * n / 9] if 510 < np.linalg.norm(B + u * e * 130 + v * g * 128 - UP * 150) < 1000]
    floors.lay(w, "floes", FY - 10, "that is the park and it was a nice morning for it", KING, COACH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "how do you do he said and he gave it a good shake", "the page took his hat off as well because what else can you do", "it was a very old oak and it did not like to say")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tree": eye([60, 120, -1950], [0, 0, 0], 84),
    "king": eye([-150, -350, -1950], [220, -560, -680], 42),
    "coach": eye([-1250, 0, -1500], [-400, -500, -300], 50),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Knotwork", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("LeafInsect", "Mass", 4), ("Betta", "Charge", 4), ("Sturgeon", "Time", 4), ("Caddis", "Charge", 4))]
HIVES = []
