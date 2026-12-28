"""There you go. Up you get. Oh no, here comes another plane.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theylookedupandtheyalltippedoverbackwards"
SEED = 4179
NAME = "They Went to Find Out and They Watched for Five Weeks"
DESCRIPTION = "It is the snow and there are hundreds and hundreds of penguins, and they are all on their backs, and there is a man and he is picking them up. And some pilots said that if you fly over some penguins then they look up at you, and they look up, and they look up, and they go over, all of them, like dominoes. And they said that there was a man and it was his job to go round after and stand them up again. And it was in the newspapers, and people wrote in, and they said, I would like that job please. And so some proper scientists went. And they took two helicopters, and they went over the top of a thousand king penguins, for five weeks, and they wrote it down. And do you know how many fell over? Not any. Not one. They went a bit quiet, and some of them walked away, and then they went on with what they were saying. And everybody was ever so sad about it. And so there is not a man. But there is one here. And he has got a special stick with a cushion on it, and he has got a hot drink, and he does a row, and he dusts off the snow, and he says, there you go. And the penguin says thank you. And he can hear one, a long way off. Brrrrr. And they all start to look up."
SUBJECT = "Penguin flipper-upper myth, Falklands pilots, RAF Lynx helicopters, 2000 study of king penguins South Georgia"
ORIGIN = {
    "maker": "the big egg, somebody is keeping it warm",
    "today": "brrrrr, ooh, ooh, ooh, thud, there you go",
    "needs": "a pillow for behind each penguin",
}
PENGUIN, KEEPER, SNOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the big penguin, he is looking up, he is going over, the core is on his tummy, and that is the aeroplane
    FY = -800; PB = "that is the big one and he is just about to go"; lean = 0.30
    ax = W.unit(P(0, 1, lean)); fw = W.unit(P(0, lean, -1))
    for r in range(13):
        y = -540 + 84 * r; R = 540 * max(0.3, 1 - ((y + 60) / 900) ** 2 * 0.7); n = max(16, int(math.tau * R / 100)); c0 = ax * y + P(0, 0, 60)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; v = X * math.cos(a) + fw * math.sin(a); q = c0 + v * R
            if (math.sin(a) > 0.42 and -430 < y < 440) or not 510 < np.linalg.norm(q) < 1085: continue
            fill(w, q, v, ax, (math.tau * R / n * 0.92, 15, 80), W.BLUE if math.sin(a) > 0.1 else PENGUIN, PB, 446, 1130)
    h = ax * 660 + P(0, 0, 60); ball(h, P(150, 146, 146), PENGUIN, PB, 40, 14); [fill(w, h + W.unit(P(0, 0.9, -0.6)) * (180 + 40 * g), W.unit(P(0, 0.9, -0.6)), X, (70 - 24 * g, 56 - 18 * g, 38), KEEPER, PB, 446, 1130) for g in range(3) if np.linalg.norm(h + W.unit(P(0, 0.9, -0.6)) * (180 + 40 * g)) < 1085]
    for e in (-1, 1): [fill(w, P(e * (590 + 44 * g), 200 - 92 * g + 0, 120 + 10 * g), W.unit(P(e, 0.4, 0)), W.unit(P(0.45 * e, -1, 0)), (150 - 18 * g, 18, 88), W.BLUE if g == 4 else PENGUIN, "and those are his flippers and they are going round and round", 446, 1130) for g in range(5)]
    # those are the other ones, they are in a row, they start to look up, and they lean, and they go over
    PO = "those are the other ones and they go over like dominoes"; N = 30
    for i in range(N):
        t = i / (N - 1); a = math.radians(292 + 320 * t); R = 800 if i % 2 == 0 else 800; b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(math.sin(a), 0, -math.cos(a)); tilt = math.radians(min(86, max(0, 150 * t - 24))); u = W.unit(UP * math.cos(tilt) + s_ * math.sin(tilt)); f = W.unit(np.cross(b0, u)) ; k = 0.95; c = b0 * R + UP * (FY + 34)
        for (g, wd) in enumerate((70, 92, 88, 66)): [fill(w, c + u * (30 + 56 * g) * k + b0 * e * wd * 0.46 * k, b0, u, (wd * 0.9 * k, 14, 52 * k), PENGUIN if g != 1 else SNOW, PO, 446, 1130) for e in (-1, 1)]; [fill(w, c + u * (58 + 56 * g) * k - s_ * 0 + np.cross(b0, u) * e * 50 * k, np.cross(b0, u), u, (60 * k, 13, 92 * k), W.BLUE if e > 0 else PENGUIN, PO, 446, 1130) for e in (-1, 1) for g in (0, 1.75)]
        hh = c + u * 268 * k; ball(hh, P(34, 34, 34), PENGUIN, PO, 19, 12); fill(w, hh + W.unit(u + np.cross(b0, u)) * 48, W.unit(u + np.cross(b0, u)), b0, (18, 16, 26), KEEPER, PO, 446, 1130)
    # that is the man, he has got the special stick, and that is the plane, it has gone over twice
    PM = "that is the man and he says there you go"; c = P(-190, FY + 14, -640); f = W.unit(P(-0.7, 0, -0.7)); man(w, c, UP, f, KEEPER, 1.9, ((0.9, 1.0), (0.9, 1.2)), 0.2, part=PM); hd(c + UP * 372, 52, f, W.BLUE, KEEPER, PM, False); [fill(w, c + UP * (420 + 30 * g), UP, f, (118 - 34 * g, 28, 118 - 34 * g), W.BLUE if g == 0 else KEEPER, PM, 446, 1130) for g in range(3)]; q = c + f * 190 + UP * 150; [fill(w, q - UP * 46 * g, X, UP, (15, 15, 42), W.BLUE, "and that is his special stick with a cushion on", 446, 1130) for g in range(3)]; fill(w, q + UP * 38, UP, f, (96, 28, 60), SNOW, "and that is his special stick with a cushion on", 446, 1130)
    PA = "that is the aeroplane and it only wanted to look"; o = P(-520, 700, -420); d = W.unit(P(1, 0.12, 0)); [fill(w, o + d * 70 * (g - 2), UP, d, (62 - 8 * abs(g - 1), 52 - 6 * abs(g - 1), 66), W.BLUE if g == 3 else KEEPER, PA, 446, 1130) for g in range(5)]; [fill(w, o + Z * e * (70 + 78 * g) + d * (20 - 16 * g), UP, Z, (72 - 10 * g, 13, 74), KEEPER if g % 2 == 0 else W.BLUE, PA, 446, 1130) for e in (-1, 1) for g in range(3)]; fill(w, o - d * 150 + UP * 58, Z, UP, (50, 13, 62), KEEPER, PA, 446, 1130)

    floors.lay(w, "herringbone", FY - 6, "floes", KEEPER, SNOW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he says there you go", "and that is his special stick with a cushion on", "that is the aeroplane and it only wanted to look")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "big one": eye([-60, 160, -1950], [0, 40, 0], 92),
    "man": eye([-300, -200, -1950], [-160, -600, -680], 50),
    "dominoes": eye([900, 900, -1500], [0, -500, 0], 78),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Boojum", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Time", 4), ("Geococcyx", "Mass", 4), ("Giraffe", "Space", 1), ("Orycteropus", "Charge", 4), ("Myrmecocystus", "Mass", 4))]
HIVES = []
