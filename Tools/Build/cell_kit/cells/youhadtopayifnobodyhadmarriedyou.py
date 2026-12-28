"""Quick, will you marry me? Say yes, he is counting!
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhadtopayifnobodyhadmarriedyou"
SEED = 4154
NAME = "It Was a Shilling a Year and He Asked Everybody"
DESCRIPTION = "It is a church door and there is a long line of ladies in white, and there is one man and he is running, and behind him there is another man with a big book. And there was a king and he had got a war, and he had not got any money. And somebody clever said, who has not got a wife? And so if you were not married, and you were twenty-five, you had to pay a shilling every year. And if you were a duke it was twelve pounds. And you had to pay if you had a baby too, and if you got married, and if you were buried. And so it was dear to do it and it was dear not to. And there was a man and he had got a big nose, and he asked the baker's girl, and he asked the lady with the geese, and he asked the lady who pulled teeth. And they said, no, no, and ouch. And in another country, a long time after, they had one too, and there was a lady who worked for the government, and she wrote, dear sir, you can stop paying if I say no to you. And she said no to hundreds of men, and it was a job, and they were ever so grateful. And the man with the nose, he paid his shilling. And he put on the paper, it is cheaper than hats."
SUBJECT = "Marriage Duty Act 1695, bachelor tax, Argentine bachelor tax professional lady rejector"
ORIGIN = {
    "maker": "the bell, it only rings if she says yes",
    "today": "no, no, ouch, no, scribble, ding, no",
    "needs": "somebody who says yes",
}
BRIDE, CHURCH, TAXMAN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the church door, the core is in it, it is as tall as a mountain, and there is a point at the top
    FY = -800; PD = "that is the church door and it is open all day"
    for (off, zz, C) in ((0, 40, "C"), (92, -10, "B"), (184, -60, "C")):
        for e in (-1, 1):
            for g in range(9): y = FY + 60 + 92 * g; q = P(e * (540 + off), y, zz); fill(w, q, W.unit(P(e, 0, -0.6)), UP, (88, 40, 88), W.BLUE if C == "B" or g % 5 == 4 else CHURCH, PD, 446, 1130) if np.linalg.norm(q) < 1090 else None
            for n in range(9): b = math.radians(4 + 61 * n / 8); R = 1080 + off; q = P(e * (R * math.cos(b) - 540), 10 + R * math.sin(b) * 0.86, zz); fill(w, q, P(e * math.cos(b), math.sin(b), 0), P(-e * math.sin(b), math.cos(b), 0), (44, 84, 118), W.BLUE if C == "B" or n % 4 == 3 else CHURCH, PD, 446, 1130) if 508 < np.linalg.norm(q) < 1094 else None
    for k_ in range(4):
        for i in range(13 + 2 * k_): fill(w, P((i - 6 - k_) * 88, FY + 6 - 26 * k_ + 26, -470 - 70 * k_), UP, X, (66, 24, 83), W.BLUE if (i + k_) % 5 == 0 else CHURCH if k_ % 2 else TAXMAN, "those are the steps", 446, 1130) if np.linalg.norm(P((i - 6 - k_) * 88, FY - 26 * k_, -470 - 70 * k_)) < 1080 else None
    # those are the ladies, they are in a long long line, it goes round and up, and they are all saying no
    PB = "those are the ladies and they are all saying no"
    for i in range(38):
        t = i / 37; a = math.radians(300 + 440 * t); R = 860 - 60 * t; c = P(math.cos(a) * R, FY + 1420 * t ** 1.15, math.sin(a) * R)
        if (math.sin(a) < -0.3 and -400 < c[1] < 420) or np.linalg.norm(c + UP * 200) > 1085: continue
        f = W.unit(P(math.sin(a) + 0.4 * -math.cos(a), 0, -math.cos(a) - 0.4 * math.sin(a))); [fill(w, c - UP * 14 + P(-math.sin(a), 0, math.cos(a)) * dx, UP, P(math.cos(a), 0, math.sin(a)), (76, 18, 170), CHURCH if i % 2 else TAXMAN, "and that is the path", 446, 1130) for dx in (-42, 42)]
        [fill(w, c + UP * (y + 10) + P(math.cos(b), 0, math.sin(b)) * R_, W.unit(P(math.cos(b), 0.5, math.sin(b))), UP, (R_ * 0.8, 12, 74), W.BLUE if n % 3 == 0 else BRIDE, PB, 446, 1130) for (y, R_) in ((38, 78), (108, 50)) for n in range(7) for b in [math.tau * n / 7]]; fill(w, c + UP * 184, f, UP, (52, 36, 56), BRIDE, PB, 446, 1130); h = c + UP * 246; ball(h, P(28, 32, 28), W.BLUE, PB, 16, 11); [fill(w, h - f * (30 + 20 * g) - UP * (10 + 48 * g), W.unit(f * -1 + UP * 0.5), UP, (62 + 14 * g, 11, 54), BRIDE, "and that is the veil", 446, 1130) for g in range(3)]; fill(w, c + f * 78 + UP * 170, f, UP, (26, 24, 34), TAXMAN, PB, 446, 1130)
    # that is the man with the big nose, he is running, that is the taxman, he has got the book, and that is the shilling
    PM = "that is the man with the big nose and he has asked everybody"; c = P(-250, FY + 6, -790); f = P(1, 0, 0); up = W.unit(P(0.3, 1, 0)); man(w, c, up, f, TAXMAN, 1.6, ((0.9, 1.6), (-0.8, 0.8)), 0.8, part=PM); h = c + up * 314; hd(h, 45, f, W.BLUE, TAXMAN, PM, False); [fill(w, h + f * (56 + 24 * g) - UP * 5 * g, UP, f, (26 - 6 * g, 24 - 6 * g, 23), BRIDE, PM, 446, 1130) for g in range(3)]
    PX = "and that is the taxman and he is counting"; c = P(-590, FY + 6, -620); f = W.unit(P(1, 0, -0.4)); man(w, c, UP, f, CHURCH, 1.9, ((0.9, 1.3), (0.8, 1.3)), 0.4, part=PX); hd(c + UP * 372, 52, f, W.BLUE, TAXMAN, PX, True); [fill(w, c + UP * (430 + 30 * g), UP, f, (130 if g == 0 else 74, 26, 130 if g == 0 else 74), CHURCH, PX, 446, 1130) for g in range(3)]; s_ = np.cross(UP, f); [fill(w, c + f * 180 + UP * 262 + s_ * e * 52, W.unit(UP - f * 0.6 + s_ * -0.3 * e), f, (96, 14, 124), W.BLUE, PX, 446, 1130) for e in (-1, 1)]
    c = P(170, FY + 90, -850); [fill(w, c + P(math.cos(b) * R, math.sin(b) * R, 0), -Z, P(math.cos(b), math.sin(b), 0), (R * 0.6, 20, 40), W.BLUE if n % 3 == 0 else TAXMAN, "that is the shilling", 446, 1130) for (R, m) in ((28, 5), (74, 10)) for n in range(m) for b in [math.tau * n / m]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man with the big nose and he has asked everybody", "and that is the taxman and he is counting", "that is the shilling", "that is the church door and it is open all day")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([-60, 160, -1950], [0, 60, 0], 92),
    "running": eye([-300, -300, -1950], [-300, -640, -720], 46),
    "above": eye([900, 1300, -1200], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Bells", "membrane": "Tracery", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Time", 4), ("Earwig", "Space", 4), ("WeaverBird", "Mass", 4), ("Silverfish", "Time", 4), ("Dryocopus", "Charge", 4))]
HIVES = []
