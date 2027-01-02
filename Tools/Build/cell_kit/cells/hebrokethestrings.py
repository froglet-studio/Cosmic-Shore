"""It is under the sea and they are all having a dance.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hebrokethestrings"
SEED = 3244
NAME = "When He Played It There Was a Storm"
DESCRIPTION = "He had not got anything except a harp, the sort that goes flat on your knees. And nobody would ask him to a party any more. So he sat by the lake and he played it to the lake. And the water went funny. It was somebody listening. And he got rich after that and he had thirty ships, and then one day they all stopped in the middle of the sea. It was flat and there was wind and they would not go. So he went over the side on a plank with his harp. And he woke up at the bottom, and there was a palace, and there was the king of the sea and he said, play. And he played and the king started dancing. And he was enormous. And he danced for three days, and on the top there was a storm, and there were ships going down everywhere. And an old man touched him on the shoulder and he said, break the strings. So he did. And he said, sorry, I have not got any spare ones."
SUBJECT = "Sadko, the merchant and gusli player of Novgorod: playing his gusli in the palace of the Sea Tsar at the bottom of the sea while the king dances and the ships sink in the storm above; Russian bylina"
ORIGIN = {
    "maker": "somebody who was only playing it to a lake",
    "today": "three days and he has not sat down",
    "needs": "somebody to break the strings",
}
GOLD, KING, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(330):                                                     # there was the king of the sea
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.36 and math.hypot(q[0] / 0.78, q[1] / 0.78) < 1: continue
        fill(w, q * P(510, 500, 500), q, UP - q * q[1], (70, 19, 72), W.BLUE if i % 11 == 0 else GOLD if abs(q[1] + 0.1) < 0.09 else KING, "he was enormous", 446, 1130)
    for m in range(8):                                                       # and he started dancing
        r = 470 + 74 * m - 3 * m * m; y = -330 - 44 * m; n = round(math.tau * r / 80)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n + 0.13 * m; wv = 60 * math.sin(5 * a + 0.5 * m) * m / 7; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * (y + wv)
            if 490 < np.linalg.norm(p) < 1112: fill(w, p, UP * 1.0 + v * (0.7 - 0.07 * m), v - UP * 0.5 + P(-v[2], 0, v[0]) * 0.35, (math.tau * r / n * 0.92, 18, 76), W.BLUE if m == 7 else GOLD if m == 6 else SEA if int(a / math.tau * 20) % 4 == 0 else KING, "the king started dancing", 446, 1130)
    hd = P(-60, 690, -120)                                                   # his head
    ball(hd, (142, 150, 132), W.BLUE, "he was enormous", 48, 16, lambda q: SEA if q[2] > 0.2 or q[1] > 0.6 else W.BLUE)
    for e in (-1, 1):
        ball(hd + P(e * 54, 24, -128), 24, KING, "he was enormous", 13, 13)
        for i in range(4): fill(w, hd + P(e * (20 + 26 * i), 72 - 3 * i * i, -132 + 6 * i), -Z, X, (22, 24, 27), SEA, "he was enormous", 446, 1130)
    for i in range(15):                                                      # and a beard made of weed
        for m in range(8): x = (i - 7) * (17 + 5 * m); fill(w, hd + P(x + 34 * math.sin(m * 0.7 + 0.3 * i) * m / 7, -70 - 40 * m - 1.0 * abs(i - 7), -136 - 24 * m + 1.4 * (i - 7) ** 2), -Z, UP + X * 0.3 * math.cos(m * 0.7), (17 + 3 * m, 18, 40), W.BLUE if (i + m) % 6 == 0 else SEA, "he was enormous", 446, 1130) if m < 5 or abs(i - 7) > 3 else None
    for i in range(15):                                                      # and a crown
        a = math.tau * i / 15; v = P(math.cos(a), 0, math.sin(a))
        for m in range(1 + 2 * (i % 2 == 0)): fill(w, hd + v * 128 + UP * (118 + 50 * m), v, UP, (48 - 13 * m, 20, 48), W.BLUE if m == 2 else GOLD, "he was enormous", 446, 1130) if np.linalg.norm(hd + v * 128 + UP * (118 + 50 * m)) < 1108 else None
    for e, pts in ((-1, [(-440, 330, -90), (-700, 420, -140), (-820, 700, -170)]), (1, [(400, 370, -90), (690, 300, -200), (930, 460, -270)])):      # with his arms up
        tube(w, [P(*p) for p in pts], [124, 104, 72], KING, "the king started dancing", 14, 52, lambda t, g: GOLD if t > 1.8 else W.BLUE if g % 5 == 0 else KING)
        q = P(*pts[-1]); dd = W.unit(q - P(*pts[-2]))
        for k in range(4): fill(w, q + dd * 60 + np.cross(dd, Z) * 26 * (k - 1.5), -Z, dd, (23, 26, 70), W.BLUE, "the king started dancing", 446, 1130) if np.linalg.norm(q + dd * 95) < 1112 else None
    c = P(-400, -730, -570); f = W.unit(P(0.45, 0, -0.7)); h = sit(w, c, f, GOLD, 1.75, ((0.7, 0.5), (0.7, 0.5)), "he had not got anything except a harp"); s = np.cross(UP, f)      # the harp that goes flat on your knees
    hp = c + f * 170 + UP * 96
    for i in range(-3, 4):
        for k in range(3): fill(w, hp + s * 44 * i + f * (44 * k - 40) * (1 - 0.10 * (i + 3)), UP - f * 0.4, s, (43 * (1 - 0.09 * (i + 3)), 26, 42), GOLD if abs(i) == 3 or k == 1 else KING, "it was the sort that goes flat on your knees", 446, 1130)
    for k in range(5): rod(hp + s * -140 + f * (30 * k - 66) + UP * 34, hp + s * (120 - 14 * k) + f * (18 * k - 40) + UP * 40, 13, W.BLUE, "break the strings", 62)
    for n in range(10):                                                      # there were ships going down everywhere
        a = -math.pi / 2 + (n - 4.5) * 0.66; 
        if n not in (1, 2, 7, 8): continue
        c2 = P(math.cos(a) * 760, 560 + 60 * (n % 2), math.sin(a) * 640); f2 = W.unit(P(-math.sin(a), 0.75 * (-1) ** n, math.cos(a))); u2 = W.unit(UP - f2 * f2[1]); s2 = np.cross(u2, f2)
        for i in range(-4, 5):
            for m in range(2):
                for g in (-1, 1): q = c2 + f2 * 38 * i + u2 * (2.4 * i * i + 34 * m) + s2 * g * (44 - 1.8 * i * i + 7 * m); fill(w, q, s2 * g, f2, (32, 15, 36), W.BLUE if m and i % 2 else GOLD, "there were ships going down everywhere", 446, 1130) if 560 < np.linalg.norm(q) < 1112 else None
        for k in range(4): q = c2 + u2 * (90 + 44 * k); fill(w, q, f2, u2, (16, 16, 42), GOLD, "there were ships going down everywhere", 446, 1130) if np.linalg.norm(q) < 1112 else None
        for k in range(3):
            for j in (-1, 0, 1): q = c2 + u2 * (90 + 46 * k) + s2 * 44 * j + f2 * 26; fill(w, q, f2, u2, (42, 13, 43), KING if (j + k) % 2 else W.BLUE, "there were ships going down everywhere", 446, 1130) if np.linalg.norm(q) < 1112 else None
    for i in range(-15, 16):                                                 # and on the top there was a storm
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; r = math.hypot(x, z); h = 800 + 70 * math.sin(0.014 * x + 0.004 * z) * math.cos(0.012 * z); p = P(x, h, z)
            if r > 330 and 640 < np.linalg.norm(p) < 1105 and (i * 3 + k) % 4: fill(w, p, UP - X * 0.8 * math.cos(0.014 * x + 0.004 * z), X + UP * 0.8 * math.cos(0.014 * x + 0.004 * z), (60, 16, 64), W.BLUE if h > 838 else SEA, "on the top there was a storm", 446, 1130)
    for n in range(26):                                                      # and all the fish were dancing
        a = math.tau * n / 26; R = 800 + 60 * math.sin(3 * a); p = P(math.cos(a) * R, -300 + 150 * math.sin(2 * a + 1), math.sin(a) * R); d = W.unit(P(-math.sin(a), 0.4 * math.cos(2 * a + 1), math.cos(a))); o = P(math.cos(a), 0, math.sin(a)); k0 = 1 + 0.4 * (n % 3 == 0)
        if np.linalg.norm(p) > 1040: continue
        for j in range(4): fill(w, p + d * (38 - 34 * j) * k0, o, d, ((30, 54, 44, 22)[j] * k0, 26, 33 * k0), W.BLUE if j == 0 else (GOLD, SEA, KING)[n % 3], "they were all having a dance", 446, 1130)
        for g in (-1, 1): fill(w, p - d * 100 * k0 + UP * 20 * g * k0, o, -d + UP * g, (18, 13, 46 * k0), (GOLD, SEA, KING)[n % 3], "they were all having a dance", 446, 1130)
    for n in range(22):                                                      # and weed
        a = math.tau * n / 22 + 0.1; b = P(math.cos(a) * 700, -900, math.sin(a) * 620)
        if -2.4 < math.atan2(b[2], b[0]) < -1.6: continue
        for m in range(6): q = b + UP * 58 * m + P(math.cos(a), 0, math.sin(a)) * 30 * math.sin(m * 0.9 + n); fill(w, q, P(math.cos(a), 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.45 * math.cos(m * 0.9 + n), (36 - 4 * m, 14, 56), W.BLUE if m == 5 else SEA, "he woke up at the bottom", 446, 1130) if np.linalg.norm(q) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "break the strings", "it was the sort that goes flat on your knees", "he had not got anything except a harp", "there were ships going down everywhere", "they were all having a dance", "limb", "he was enormous", "the king started dancing", "he woke up at the bottom", "on the top there was a storm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "harp": eye([-240, -420, -1290], [-160, -480, -300], 82),
    "ships": eye([1000, 660, -660], [160, 420, 0], 94),
    "back": eye([-520, 60, 1180], [0, 0, 0], 98),
}
PARTS = {"nucleus": "Splash", "membrane": "Sunkencity", "cytoplasm": ("Minnow", "streams"), "sky": "Mermaids"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Mass", 4), ("Hornet", "Time", 4), ("Chimaera", "Space", 4), ("Guitarfish", "Charge", 4), ("Harlequin", "Mass", 4))]
HIVES = []
