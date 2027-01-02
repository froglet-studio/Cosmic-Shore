"""Where have you gone? You were just there. Stop it.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heturnedtheringroundandnobodycouldseehim"
SEED = 4061
NAME = "Nobody Was Looking and He Did Not Give It Back"
DESCRIPTION = "It is a hole in the ground and there is a horse in it, it is made of bronze and it is hollow, and it has got little doors. And there was a shepherd and there was an earthquake and the ground opened, and he climbed down to see. And there was a giant in the horse, asleep, and he had not got anything on but a ring. And so he took it. And then he was sitting with all the other shepherds, and he was playing with it, and he turned it round, and they said, where has he gone? And he was still there. And he turned it back, and they said, oh, there you are. And he did it again to see. And he went to the palace, and you can guess, and he was king by Tuesday. And there was a man who told that story and he asked everybody, if you had got it, would you be good? If nobody was ever going to know? And everybody said yes, of course. And he looked at them."
SUBJECT = "Ring of Gyges, Plato's Republic, shepherd in Lydia, bronze horse, invisibility"
ORIGIN = {
    "maker": "a sheep, she can still smell him",
    "today": "where is he? he was just, oh, where is he now",
    "needs": "somebody who would say yes and mean it",
}
RING, HORSE, EARTH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the ring, it is round the core, it is as big as a church, and it has got a stone in it that you turn
    PR = "it is the ring and you turn it round and you are gone"; FY = -800; ax = W.unit(P(0.24, 0.18, -1)); s1 = W.unit(np.cross(ax, UP)); s2 = W.unit(np.cross(s1, ax)); k = 44
    for n in range(k):
        b = math.tau * n / k; e_ = s1 * math.cos(b) + s2 * math.sin(b); tg = -s1 * math.sin(b) + s2 * math.cos(b)
        for g in range(6): u_ = (g - 2.5) / 2.5; R = 600 - 44 * u_ * u_; q = e_ * R + ax * u_ * 150; fill(w, q, W.unit(e_ + ax * u_ * 0.6), tg, (56, 13, math.tau * R / k * 0.9), W.BLUE if (n + g) % 11 == 0 else EARTH if g in (0, 5) and n % 2 else RING, PR, 446, 1130) if 505 < np.linalg.norm(q) < 1085 and abs(((b - math.pi / 2 + math.pi) % math.tau) - math.pi) > 0.26 else None
    o = s2 * 700; [fill(w, o + (s1 * math.cos(b) + ax * math.sin(b)) * (150 - 44 * m) + s2 * (30 + 62 * m), W.unit(s1 * math.cos(b) + ax * math.sin(b) + s2 * (0.25 + 0.5 * m)), -s1 * math.sin(b) + ax * math.cos(b), (66, 16, math.tau * (150 - 44 * m) / 8 * 0.88), W.BLUE if (n + m) % 4 == 0 else HORSE, "and that is the stone and it goes on the inside", 446, 1130) for m in range(3) for n in range(8) for b in [math.tau * (n + 0.5 * m) / 8]]
    # that is the shepherd, half of him has gone, you can only see his legs and his stick, and those are the other ones
    PS = "that is him and he is only half there now"; c = P(-350, FY + 14, -680); f = W.unit(P(0.2, 0, -1)); s = P(-f[2], 0, f[0])
    for e in (-1, 1): tube(w, [c + s * e * 46 + UP * 10, c + s * e * 42 + UP * 90, c + s * e * 34 + UP * 190], [30, 34, 40], RING, PS, 6, 60, lambda t, k: W.BLUE if k == 0 else RING, th=12)
    for i in range(26): a = i * W.GOLDEN; t = (i * 0.7549) % 1; q = c + UP * (220 + 260 * t) + (f * math.sin(a) + s * math.cos(a)) * (74 - 26 * t); fill(w, q, W.unit(f * math.sin(a) + s * math.cos(a) + UP * 0.3), UP, (24 - 12 * t, 9, 28 - 12 * t), W.BLUE if i % 3 == 0 else RING, "and those are the bits of him that are going", 446, 1130)
    [fill(w, c + s * 130 + UP * (40 + 74 * g), -Z, UP, (18, 18, 69), W.BLUE if g % 3 == 2 else EARTH, "that is his stick and it is standing up all by itself", 446, 1130) for g in range(6)]
    for (i, (x, z)) in enumerate(((60, -780), (330, -700), (-640, -430), (600, -440))): c = P(x, FY + 14, z); f = W.unit(P(-0.4 - x / 900, 0, -0.55 if i < 2 else -0.8)); C = (EARTH, HORSE)[i % 2]; sit(w, c, f, C, 1.7, ((0.9, 1.2), (0.3, 0.5)), "they said where has he gone and he was still there"); hd(c + UP * 208, 44, f, W.BLUE, (HORSE, EARTH)[i % 2], "they said where has he gone and he was still there", False)
    # and that is the horse, it is bronze, it is down the hole, it has got little doors in its side, and one of them is open
    PH = "it is a bronze horse and it has got little doors in"; hc = P(420, -480, 560); hf = W.unit(P(0.95, 0.1, -0.35)); beast(w, P(330, FY + 300, 500), UP, hf, HORSE, 2.0, legs=1.0, neck=(1.0, 1.4), ears=1.0, nose=1.3, horns=None, part=PH) if False else None
    ob = P(-560, -330, 430); hx = W.unit(P(-0.9, 0, -0.45)); hs = P(-hx[2], 0, hx[0])
    for m in range(7): R = 150 - 10 * abs(m - 3); [fill(w, q, UP * math.sin(b) + hs * math.cos(b), hx, (math.tau * R / 11 * 0.88, 14, 79), W.BLUE if (n + m) % 8 == 0 else EARTH if m in (2, 3) and n in (1, 2) else HORSE, PH, 446, 1130) for n in range(11) for b in [math.tau * n / 11] for q in [ob + hx * (m - 3) * 84 + (UP * math.sin(b) + hs * math.cos(b)) * R] if 505 < np.linalg.norm(q) < 1085]
    for (e, u_) in ((-1, -210), (1, -210), (-1, 210), (1, 210)): tube(w, [ob + hx * u_ + hs * e * 80 - UP * 130, ob + hx * u_ + hs * e * 86 - UP * 290, ob + hx * (u_ + 20) + hs * e * 86 - UP * 440], [46, 36, 34], HORSE, PH, 6, 74, lambda t, k: W.BLUE if k == 0 else HORSE, th=12)
    tube(w, [ob + hx * 270 + UP * 60, ob + hx * 350 + UP * 210, ob + hx * 390 + UP * 370], [110, 88, 72], HORSE, PH, 8, 76, lambda t, k: W.BLUE if k == 0 else HORSE, th=13); tube(w, [ob + hx * 390 + UP * 400, ob + hx * 500 + UP * 350, ob + hx * 590 + UP * 270], [78, 62, 48], HORSE, PH, 7, 70, lambda t, k: W.BLUE if t > 0.8 else HORSE, th=13); [fill(w, ob + hx * 370 + UP * 490 + hs * e * 36, hx, W.unit(UP + hs * e * 0.3), (30, 14, 66), RING, PH, 446, 1130) for e in (-1, 1)]

    floors.lay(w, "rays", FY - 6, "there was an earthquake and the ground has got a crack in it", RING, EARTH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is the ring and you turn it round and you are gone", "that is him and he is only half there now", "it is a bronze horse and it has got little doors in")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ring": eye([-60, 90, -1950], [0, 40, 0], 86),
    "half": eye([-500, -300, -1950], [-320, -560, -660], 40),
    "horse": eye([-1550, 100, -900], [-560, -280, 400], 54),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Knotwork", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Mass", 2), ("Stegosaur", "Charge", 2), ("Weta", "Space", 4), ("Kudu", "Time", 2), ("Llama", "Charge", 2))]
HIVES = []
