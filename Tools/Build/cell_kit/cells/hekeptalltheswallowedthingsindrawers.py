"""Say aah. Wider. Oh, there it is. It is a little goat.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hekeptalltheswallowedthingsindrawers"
SEED = 4084
NAME = "There Were Two Thousand and He Knew Who Had Had Each"
DESCRIPTION = "It is a big cupboard and it is only drawers, and you pull one out, and it is pins, and you pull another one, and it is buttons. And it is all the things that people had swallowed by mistake. And there was a doctor and he was ever so careful, and he made a long thin pipe, with a tiny light on the end, and he could look right down you. And he had got some little tongs. And he could close a safety pin while it was still inside. And he practised on a peanut, and he could pick it up and not break the skin. And he got out more than two thousand things, and he did not charge you if you were poor. And he kept them all. And there is a tiny goat, and a padlock, and a pair of opera glasses, they are toy ones, and a medal that says carry me for good luck. And one boy wanted his money back, it was a coin, and the doctor said no. And he chewed everything a hundred times, even milk. And he told all the mummies to put a label on the poison, and they made it a law. And it is in a museum now, and you can pull out the drawers yourself."
SUBJECT = "Chevalier Jackson swallowed objects collection, Mutter Museum Philadelphia, endoscope and forceps"
ORIGIN = {
    "maker": "the peanut, he picks it up and he puts it down",
    "today": "say aah, light, tongs, click, got it",
    "needs": "somebody to chew everything a hundred times",
}
PIN, DRAWER, DOCTOR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is a safety pin, it is a big one, it is open, and it goes round the core, and that is how it was when it was inside her
    PP = "that is the safety pin and he shut it while it was in there"; FY = -800
    pts = [P(math.cos(math.radians(a)) * 590, math.sin(math.radians(a)) * 560 + 20, -120) for a in range(-60, 241, 12)]
    tube(w, pts, [54] * len(pts), PIN, PP, 8, 92, lambda t, k: W.BLUE if k == 0 else PIN, th=14)
    tube(w, [P(295, -465, -120), P(180, -600, -260), P(20, -560, -420), P(-60, -470, -440)], [44, 40, 34, 26], PIN, PP, 7, 80, lambda t, k: W.BLUE if k == 0 else PIN, th=13) if False else None
    for g in range(3):
        for k_ in range(9): a = math.tau * k_ / 9; q = P(-600 + math.cos(a) * (150 - 26 * g), 470 + math.sin(a) * (150 - 26 * g), -200 + 60 * g); fill(w, q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (52, 16, math.tau * (150 - 26 * g) / 9 * 0.9), W.BLUE if k_ == g else PIN, "and that is the curly end of it", 446, 1130)
    for (dx, h_, z_) in ((0, 0, 0),): [fill(w, P(610 + 58 * (n - 1.5), 60 + 88 * m, -230), -Z, UP, (54, 60, 82), W.BLUE if (m + n) % 5 == 0 else DOCTOR, "and that is the bit that you push it into", 446, 1130) for m in range(4) for n in range(4) if (n in (0, 3) or m == 3)]
    # those are the drawers, there are hundreds, some of them are open, and you can look in
    PD = "those are the drawers and you can pull them out"
    for i in range(30):
        a = math.radians(-22 + 224 * i / 29); e_ = P(math.cos(a), 0, math.sin(a)); t_ = P(-math.sin(a), 0, math.cos(a))
        for m in range(11):
            y = -690 + 118 * m; o = 100 if (i * 7 + m * 5) % 13 == 0 else 0; q = e_ * (900 - o - 90 * (m == 10)) + UP * y
            if np.linalg.norm(q) > 1095 or np.linalg.norm(q) < 520: continue
            fill(w, q, e_, t_, (104, 12, 112), W.BLUE if (i + 2 * m) % 11 == 0 else DRAWER if (i + m) % 2 else DOCTOR, PD, 446, 1130); fill(w, q - e_ * 26, e_, t_, (20, 22, 40), PIN, PD, 446, 1130)
            if o: [fill(w, q + e_ * 52 + t_ * e * 50, t_, e_, (88, 11, 86), DRAWER, PD, 446, 1130) for e in (-1, 1)]; ball(q + e_ * 50 + UP * 50, P(28, 28, 28), PIN, PD, 11, 11)
    # that is the doctor, he has got the long pipe with the light on, and she is saying aah
    PC = "that is the doctor and she is saying aah"; c = P(-330, FY + 14, -720); f = P(1, 0, 0); f = W.unit(P(1, 0, -0.1)); man(w, c, UP, f, DOCTOR, 1.8, ((0.9, 1.5), (0.7, 1.4)), 0.1, part=PC); hd(c + UP * 353, 49, f, W.BLUE, DRAWER, PC, False); disc(c + UP * 420 + f * 66, W.unit(f - UP * 0.1), 38, W.BLUE, PC, 20, 11)
    c2 = P(270, FY + 60, -720); sit(w, c2, W.unit(P(-1, 0, -0.15)), DRAWER, 1.8, ((0.4, 0.4), (0.4, 0.4)), PC); h = c2 + UP * 220; hd(h, 54, W.unit(P(-1, 0.35, -0.2)), W.BLUE, PIN, PC, True); a_ = c + UP * 300 + f * 160; b_ = h + P(-84, 30, -10); d = W.unit(b_ - a_); [fill(w, a_ + d * (np.linalg.norm(b_ - a_) * (g + 0.5) / 5), -Z, d, (22, 22, np.linalg.norm(b_ - a_) / 5 * 0.9), W.BLUE if g == 4 else PIN, PC, 446, 1130) for g in range(5)]
    [fill(w, P(270, FY + 30 + 30 * g, -720) + P(0, 0, 0), UP, X, (120, 24, 120), PIN if g else W.BLUE, PC, 446, 1130) for g in range(1)]
    q = P(0, FY + 40, -800); ball(q + P(-30, 0, 0), P(38, 30, 30), DOCTOR, "and that is the peanut and he practises on it", 16, 11); ball(q + P(34, 0, 0), P(42, 34, 34), DOCTOR, "and that is the peanut and he practises on it", 18, 11)

    floors.lay(w, "star", FY - 6, "that is the floor and he makes you look for pins on it", PIN, DOCTOR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the safety pin and he shut it while it was in there", "those are the drawers and you can pull them out", "that is the doctor and she is saying aah")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pin": eye([-60, 120, -1950], [0, 20, 0], 88),
    "doctor": eye([-60, -300, -1950], [-30, -570, -720], 42),
    "drawers": eye([900, 350, -1500], [-500, 0, 300], 62),
}
PARTS = {"nucleus": "Dice", "membrane": "Cartwheels", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Space", 4), ("Microraptor", "Charge", 4), ("Draco", "Time", 4), ("Nyctosaurus", "Mass", 4), ("Colugo", "Time", 4))]
HIVES = []
