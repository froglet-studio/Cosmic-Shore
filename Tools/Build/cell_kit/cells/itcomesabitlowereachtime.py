"""It is a very big clock and it has only got the one hand.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcomesabitlowereachtime"
SEED = 3356
NAME = "The Rats Were the Ones Who Did It"
DESCRIPTION = "He woke up and he was on his back, and he could only move one arm. And there was somebody painted on the ceiling, and it was Old Father Time, and he should have had a scythe, and he had got a thing like off a clock instead. And it was going from side to side, only a bit. And he had a look at some rats. And then he looked up again, and it was going further. And it was lower. And it had got an edge on it like a razor, and it was as long as your leg, and it hissed. And he worked out where it was going to go, and it was going to go across just where his heart was. And it would have to come past a lot of times first, and it would only do his shirt. And it took days. And they had given him some meat, and it was too salty, and the rats wanted it. And he had an idea, and it was not a nice one. He rubbed the meat all over the straps. And he kept still. And they all came, there were hundreds, and they were on his neck, and he could feel their cold little mouths. And it had done his shirt. And then the strap went. And he slid off the side, and it went past, and somebody up at the top pulled it back into the ceiling. So they had been watching. And then the walls started to get warm."
SUBJECT = "The Pit and the Pendulum by Edgar Allan Poe: the prisoner of the Inquisition strapped to a frame under a descending razor pendulum blade, rats gnaw through the straps, a round pit in the middle of the floor, painted Father Time, closing walls."
ORIGIN = {
    "maker": "somebody up at the top, watching",
    "today": "it is only a bit lower",
    "needs": "some rats who are hungry",
}
BLADE, FRAME, RAT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    tl = 0.20; dn = P(math.sin(tl), -math.cos(tl), 0); sd = P(math.cos(tl), math.sin(tl), 0)      # it was going from side to side
    for i in range(35):                                                       # and it had got an edge on it like a razor
        t = i / 34 * 2 - 1; a = t * 1.15; v = dn * math.cos(a) + sd * math.sin(a); g = -dn * math.sin(a) + sd * math.cos(a); wd = 330 * (1 - abs(t) ** 2.4) + 14
        for q in range(4): fill(w, v * (806 - wd * (0.10 + 0.27 * q)), Z, v, (50 - 4 * q, (14, 26, 36, 46)[q], wd * 0.25), W.BLUE if q == 0 else BLADE, "an edge on it like a razor", 446, 1130)
    for k0, dd in ((0.74, 1), (-0.36, -1), (-0.86, -1)):                      # it hissed
        for i in range(26): a = k0 + (i / 25 * 2 - 1) * 0.8 - math.pi / 2; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 800 + Z * (90 if k0 > 0 else 120 - 60 * k0), Z, P(-v[1], v[0], 0), (12, 12, 40), RAT if i % 3 else W.BLUE, "it hissed", 446, 1130)
    for i in range(24): a = math.tau * i / 24; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 476, v, P(-v[1], v[0], 0), (54, 40, 110), W.BLUE if i % 6 == 0 else BLADE, "a thing like off a clock", 446, 1130)
    for m in range(9): [fill(w, -dn * (520 + 62 * m) + sd * q * 26, Z, dn, (24, 40, 59), W.BLUE if m % 4 == 3 else BLADE, "a thing like off a clock", 446, 1130) for q in (-1, 1) if np.linalg.norm(dn * (520 + 62 * m)) < 1090]
    for r in range(3): R = 150 + 90 * r; k = round(math.tau * R / 80); [fill(w, P(math.cos(a) * R, 1010 - 26 * r, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (82, 26, math.tau * R / k * 0.93), W.BLUE if (i + r) % 4 == 0 else FRAME, "the ceiling", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    by = -860; ax = P(1, 0, 0)                                                # he was on his back and he could only move one arm
    for x in range(-6, 7): [fill(w, P(x * 78, by, -420 + 70 * z), UP, X, (74, 40, 66), W.BLUE if x % 4 == 0 else FRAME, "he was on his back", 446, 1130) for z in range(-2, 3) if np.linalg.norm(P(x * 78, by, -420 + 70 * z)) < 1115]
    for g in (-1, 1): rod(P(-470, by - 60, -420 + g * 190), P(470, by - 60, -420 + g * 190), 44, FRAME, "he was on his back", 66, 4)
    hd = P(-330, by + 78, -420); ball(hd, 56, W.BLUE, "he could only move one arm", 25, 13); fill(w, hd + P(12, 52, -22), UP, X, (12, 13, 12), RAT, "he could only move one arm", 446, 1130); fill(w, hd + P(12, 52, 22), UP, X, (12, 13, 12), RAT, "he could only move one arm", 446, 1130); ball(hd + P(-24, 6, 0), 62, FRAME, "he could only move one arm", 25, 12, None, lambda q: q[0] < -0.35)
    tube(w, [P(-250, by + 70, -420), P(-120, by + 84, -420), P(30, by + 72, -420), P(110, by + 66, -420)], [58, 82, 74, 62], W.BLUE, "he could only move one arm", 13, 42, lambda t, k: RAT if k % 2 else W.BLUE)
    for g in (-1, 1): tube(w, [P(110, by + 58, -420 + g * 38), P(260, by + 58, -420 + g * 48), P(420, by + 50, -420 + g * 56)], [36, 30, 24], FRAME, "he could only move one arm", 9, 38, lambda t, k: FRAME); rod(P(430, by + 66, -420 + g * 56), P(436, by + 128, -420 + g * 60), 32, W.BLUE, "he could only move one arm", 30)
    rod(P(-210, by + 90, -490), P(-60, by + 60, -590), 28, W.BLUE, "he could only move one arm", 32)
    for x in (-150, -10, 170, 330): [fill(w, P(x, by + 62 + math.sin(b) * (98 if x < 100 else 74), -420 + math.cos(b) * (108 if x < 100 else 116)), P(0, math.sin(b), math.cos(b)), P(0, math.cos(b), -math.sin(b)), (30, 14, 44), BLADE, "all over the straps", 446, 1130) for b in [math.pi * z / 8 for z in range(9)]]
    for n in range(26):                                                       # they all came, there were hundreds
        a = math.radians(-168 + 330 * ((n * 0.618) % 1)); r = 300 + 440 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, by - 20, -420 + math.sin(a) * r * 0.8)
        if n < 5: c = P((-150, -10, 170, 330, 60)[n], by + (176 if n < 2 else 140), -430)
        elif abs(c[2] + 420) < 190 and abs(c[0]) < 500: continue
        if np.linalg.norm(c) > 1085: continue
        f = W.unit(P(-c[0], 0, -420 - c[2]) if n > 4 else P((-1) ** n, 0, -0.4)); sr = np.cross(UP, f)
        ball(c + UP * 24, (34, 27, 34), RAT, "they all came", 19, 11); ball(c + f * 44 + UP * 28, 18, RAT, "they all came", 14, 11); [fill(w, c + f * 38 + UP * 50 + sr * g * 15, f, UP, (15, 11, 15), W.BLUE, "they all came", 446, 1130) for g in (-1, 1)]; [fill(w, c - f * (44 + 27 * m) + sr * 14 * math.sin(m * 1.4) + UP * (12 + 3 * m), UP, f, (11, 11, 26), W.BLUE if m % 2 else RAT, "they all came", 446, 1130) for m in range(4)]
    for r in range(5): R = 460 + 90 * r; k = round(math.tau * R / 92); [fill(w, P(math.cos(a) * R, -944 + 20 * (r == 0), math.sin(a) * R * 0.98), UP, P(-math.sin(a), 0, math.cos(a)), (84, 22, math.tau * R / k * 0.92), W.BLUE if (i + r) % 4 == 0 else FRAME if r % 2 else RAT, "the walls started to get warm", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(R, -944, 0)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could only move one arm", "all over the straps", "they all came", "it hissed", "an edge on it like a razor", "he was on his back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-300, -520, -1480], [0, -720, 0], 60),
    "side": eye([1160, -100, -900], [0, -260, 0], 84),
    "above": eye([-520, 640, -1140], [0, -300, 0], 84),
}
PARTS = {"nucleus": "Clocks", "membrane": "Chandeliers", "cytoplasm": ("Nail", "even"), "sky": "Coal"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waxwing", "Space", 3), ("Mammuthus", "Charge", 2), ("Siskin", "Mass", 4), ("Megaloceros", "Time", 2), ("MuskOx", "Charge", 2))]
HIVES = []
