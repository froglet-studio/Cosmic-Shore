"""He is holding somebody and it used to be funny.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heknewhimquitewell"
SEED = 3223
NAME = "He Used to Give Him Piggybacks"
DESCRIPTION = "There was a man digging a hole and he was singing. And he kept throwing things out of it, and they were heads. They were only the bone bits. And the prince was going past and he picked one up. And he said, whose is this one. And the man said, oh, that one was the king's jester, he once poured a whole bottle of wine on my head. And the prince knew him. He used to ride on his back, when he was little, a thousand times. And he looked at him and he said, where are your jokes now. And he sort of wanted him to do one. And it still had teeth, so it was smiling. And before that there was a ghost on the top of the castle, and it was his dad, and he walked up and down when it was twelve o'clock, and he had got his armour on. And he only wanted somebody to do something about it. And the prince thought about it for the whole of the rest of it. It is four hours. And I was allowed to stay up. And everybody ends up lying down, and then they get up and they bow."
SUBJECT = "Hamlet with the skull of Yorick the jester in the graveyard, gravedigger, ghost of his father on the battlements of Elsinore"
ORIGIN = {
    "maker": "somebody who used to tell the jokes",
    "today": "he is still smiling",
    "needs": "one more joke",
}
CAP, GRAVE, BONE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(560):                                                     # and it still had teeth, so it was smiling
        g = i * W.GOLDEN; y = 1 - 1.62 * (i + 0.5) / 560; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        p = q * P(520, 610, 570) + UP * 60
        if q[2] < 0.1:
            if min(math.hypot((p[0] - 205) / 150, (p[1] - 90) / 140), math.hypot((p[0] + 205) / 150, (p[1] - 90) / 140)) < 1: continue
            if abs(p[0]) < 70 * (1 - (p[1] + 40) / -200 * -1) and -240 < p[1] < -60: continue
            if p[1] < -250: continue
        if np.linalg.norm(p) > 455: fill(w, p, q, W.tangent_pair(q)[0], (66, 18, 66), W.BLUE if i % 9 == 0 else BONE, "he picked one up", 446, 1130)
    for e in (-1, 1):
        for i in range(22):
            a = math.tau * i / 22; x, y = e * 205 + math.cos(a) * 158, 90 + math.sin(a) * 148; z = -560 * math.sqrt(max(0.05, 1 - (x / 540) ** 2 - ((y - 60) / 640) ** 2)) - 14
            fill(w, P(x, y, z), P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (34, 34, 46), W.BLUE if i % 3 == 0 else BONE, "where are your jokes now", 446, 1130)
        for i in range(7):
            t = i / 6; fill(w, P(e * (330 + 120 * t), -90 - 26 * math.sin(3 * t), -500 + 240 * t), P(e * 0.6, 0.1, -1), P(e, 0, 0.8), (62, 40, 50), W.BLUE if i == 3 else BONE, "he picked one up", 446, 1130)
        for m in range(6): fill(w, P(e * (440 - 14 * m), -170 - 62 * m, -120 - 30 * m), P(e, 0, -0.3), UP, (150, 30, 60), W.BLUE if m == 3 else BONE, "he picked one up", 446, 1130)
    for i in range(3): fill(w, P(0, -80 - 56 * i, -590 + 10 * i) + X * 46 * (0 if i == 0 else 1), -Z, UP, (18, 26, 54), GRAVE, "where are your jokes now", 446, 1130); fill(w, P(-46 if i else 0, -80 - 56 * i, -590 + 10 * i) + (Z * 0 if i else Z * -40), -Z, UP, (18, 26, 54), GRAVE, "where are your jokes now", 446, 1130)
    for row, y in enumerate((-300, -398)):
        for i in range(-8, 9):
            a = -math.pi / 2 + i * 0.118; p = P(math.cos(a) * 470, y + 5 * abs(i) * (1 if row == 0 else 1), math.sin(a) * 520 - 20 * (row == 0))
            fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (46, 34, 84), W.BLUE if (i + row) % 2 else BONE, "it still had teeth", 446, 1130)
    for i in range(-8, 9):
        a = -math.pi / 2 + i * 0.135
        for m in range(2): fill(w, P(math.cos(a) * (480 - 26 * m), -475 - 58 * m, math.sin(a) * (520 - 26 * m)), P(math.cos(a), -0.4 * m, math.sin(a)), UP, (60, 28, 56), W.BLUE if i % 5 == 0 else BONE, "it still had teeth", 446, 1130)
    for n, pts in enumerate(([P(-250, 610, -60), P(-560, 830, -110), P(-820, 640, -190), P(-860, 380, -260)], [P(250, 610, -60), P(560, 830, -110), P(820, 640, -190), P(860, 380, -260)], [P(0, 690, 0), P(40, 930, -60), P(160, 1000, -240), P(200, 820, -430)])):      # he was the king's jester
        tube(w, pts, [180, 128, 84, 40], CAP if n < 2 else GRAVE, "that one was the king's jester", 12, 52, lambda t, g: (W.BLUE if g % 6 == 0 else (CAP if n < 2 else GRAVE)) if (g // 3) % 2 == 0 else (GRAVE if n < 2 else CAP))
        ball(pts[-1] - UP * 74, 58, BONE, "that one was the king's jester", 28, 14, lambda q: W.BLUE if abs(q[1]) < 0.18 else BONE)
    for i in range(24):
        a = math.tau * i / 24; v = P(math.cos(a), 0, math.sin(a)); fill(w, P(v[0] * 500, 420 + 24 * (i % 2), v[2] * 545), v, UP, (118, 24, 88), W.BLUE if i % 2 else CAP, "that one was the king's jester", 446, 1130)
    for k in range(5):                                                       # he is holding somebody
        a = -math.pi / 2 + (k - 2) * 0.42; d = P(math.cos(a), 0, math.sin(a)); pts = [d * 160 - UP * 700, d * 430 - UP * 720, d * 590 - UP * 640, d * 600 - UP * (520 - 30 * abs(k - 2))]
        tube(w, pts, [50, 46, 42, 32], W.BLUE, "he is holding somebody", 8, 44, lambda t, g: CAP if t > 2.6 or g == 3 else W.BLUE)
    tube(w, [P(60, -730, 60), P(330, -880, 260), P(600, -760, 420)], [120, 112, 130], CAP, "he is holding somebody", 12, 52, lambda t, g: W.BLUE if t < 0.35 or g % 6 == 0 else CAP)
    gx = P(-540, -730, -540)                                                 # there was a man digging a hole and he was singing
    for m in range(3):
        for i in range(20):
            a = math.tau * (i + 0.5 * (m % 2)) / 20; p = gx + P(math.cos(a) * (150 + 44 * m), -40 * m + 14 * math.sin(3 * i), math.sin(a) * (120 + 40 * m))
            if np.linalg.norm(p) < 1112: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.5, P(-math.sin(a), 0, math.cos(a)), (46, 28, 48), W.BLUE if i % 6 == m else GRAVE, "there was a man digging a hole", 446, 1130)
    man(w, gx - UP * 90 , UP, W.unit(P(0.8, 0, -0.3)), GRAVE, 1.4, ((0.7, 1.0), (0.8, 0.8)), 0.05, hat=W.BLUE, part="he was singing")
    sh = gx + P(120, 140, -40); rod(sh, sh + P(130, 190, 0), 17, BONE, "he was singing", 42); fill(w, sh - P(30, 46, 0), P(0.5, 0.2, -1), P(0.5, 0.8, 0), (72, 15, 92), W.BLUE, "he was singing", 446, 1130)
    for (x, z) in ((-800, -300), (-330, -790)):
        c = P(x, -800, z); c = c * min(1, 1040 / np.linalg.norm(c)); ball(c, (44, 50, 46), W.BLUE, "they were heads", 20, 13); [fill(w, c + P(16 * g, 6, -48), -Z, UP, (16, 14, 20), GRAVE, "they were heads", 446, 1130) for g in (-1, 1)]
    tw = P(640, -120, 620)                                                   # there was a ghost on the top of the castle
    for m in range(13):
        for i in range(14):
            a = math.tau * (i + 0.5 * (m % 2)) / 14; p = tw + P(math.cos(a) * 150, -600 + 62 * m, math.sin(a) * 150)
            if np.linalg.norm(p) < 1112 and not (m == 12 and i % 2): fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (64, 34, 59), W.BLUE if (i + m) % 7 == 0 else GRAVE, "on the top of the castle", 446, 1130)
    man(w, tw + UP * 170, UP, W.unit(P(-0.5, 0, -0.8)), W.BLUE, 1.35, ((0.5, 1.2), (0.2, 0.1)), 0.2, hat=CAP, part="there was a ghost and it was his dad")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a ghost and it was his dad", "he was singing", "they were heads", "limb", "where are your jokes now", "it still had teeth", "he picked one up", "that one was the king's jester", "he is holding somebody", "there was a man digging a hole", "on the top of the castle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "teeth": eye([200, -330, -1290], [0, -260, -200], 82),
    "digger": eye([-1000, -420, -800], [-300, -480, -200], 90),
    "ghost": eye([1020, 520, -420], [200, 120, 100], 98),
}
PARTS = {"nucleus": "Candles", "membrane": "Skulls", "cytoplasm": ("Leaf", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Charge", 4), ("Anglerfish", "Charge", 2), ("Duskbat", "Space", 4), ("Actias", "Mass", 4), ("Chauliodus", "Time", 4))]
HIVES = []
