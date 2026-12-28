"""It is a picture and it is doing it for him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "putitintheattic"
SEED = 3197
NAME = "He Had It Turned Round to Face the Wall"
DESCRIPTION = "He was the nicest looking person that anybody had ever seen. And somebody painted him, and it was so good that he was cross with it. Because it was going to stay like that and he was not. And he said, I wish it was the other way round. He said, I would give anything. And then he was horrible to a girl. And he got home, and he looked at it, and there was something about the mouth. It was only a little bit. And he put a cloth over it. And he did lots and lots of things after that, and he was always out, and everybody said, you never get any older, what do you do. And it was twenty years. And he had it up in the attic, in his old schoolroom, and he had got the only key. And he used to go up with a mirror. And he held it up next to it. And it had gone all bald, and it had got one hand that was red. And he thought that if he got rid of it then that would be that. So he got the knife. And they heard a shout. And they went in, and the picture was lovely, it was all new. And there was an old man on the floor and they only knew who it was from his rings. And my school photo is on the stairs. I do check it."
SUBJECT = "The Picture of Dorian Gray, Oscar Wilde, ageing portrait hidden in the attic, knife, mirror"
ORIGIN = {
    "maker": "a wish that he did not mean, only he did",
    "today": "there is something about the mouth",
    "needs": "it turned back round",
}
FRAME, CLOTH, PAINT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    WX, HY = 640, 830                                                        # it was in a big gold frame
    def frame(p, along, n0, i):
        n0 = W.unit(n0)
        for m, (o, z, sz) in enumerate(((0, -300, 62), (58, -330, 46), (104, -290, 40))):
            q = p + n0 * o + Z * z
            if np.linalg.norm(q) < 1112:
                fill(w, q, -Z + n0 * (0.7 * (m - 1)), along, (sz, 40, 66), W.BLUE if m == 1 and i % 3 == 0 else FRAME, "it was in a big gold frame", 446, 1130)
        if i % 4 == 0:
            for g in range(5):
                a = math.pi * (g / 4 - 0.5)
                q = p + n0 * (150 + 30 * math.cos(a)) + along * 46 * math.sin(a) - Z * 320
                if np.linalg.norm(q) < 1112:
                    fill(w, q, -Z, n0 * math.cos(a) + along * math.sin(a), (28, 26, 40), FRAME if g % 2 else W.BLUE, "it was in a big gold frame", 446, 1130)
    for i in range(-11, 12):
        for e in (-1, 1):
            frame(P(e * 560, 66 * i, 0), UP, P(e, 0, 0), i)
    for i in range(-7, 8):
        for e in (-1, 1):
            frame(P(72 * i, e * 740, 0), X, P(0, e, 0), i)
    for i in range(-8, 9):                                                   # somebody painted him
        for m in range(-13, 14):
            x, y = 62 * i, 54 * m
            old = x > 30 * math.sin(m * 0.8)
            r = math.hypot(x / 1.0, (y - 40) / 1.12)
            hair = 392 < r < 560 and y > -80 + 60 * math.sin(i)
            body = y < -330 and abs(x) < 210 + 0.75 * (-330 - y) + 90
            neck = -470 < y <= -330 and abs(x) < 150
            if r < 400:
                continue
            if hair:
                dm = (W.BLUE if (i + m) % 3 else CLOTH) if old else (PAINT if (i * 2 + m) % 5 else W.BLUE)
                if old and (i * 5 + m * 3) % 4 == 0: continue
            elif body:
                dm = (W.BLUE if (i * 3 + m * 5) % 7 == 0 else CLOTH) if not neck else PAINT
            else:
                if (i * 7 + m * 11) % 3 == 0 or (old and (i + m) % 2): continue
                dm = W.BLUE if (i + m) % 2 else FRAME
            q = P(x, y, 40 - 0.0 * r)
            if 470 < np.linalg.norm(q):
                fill(w, q, -Z + 0.25 * P(math.sin(i * 1.3), math.cos(m), 0) * (1 if old else 0), UP + X * (0.4 * math.sin(m + i) if hair else 0), (58, 16, 50), dm, "somebody painted him" if not hair else "he was the nicest looking person", 446, 1130)
    for i in range(34):                                                      # it had gone all bald on that side
        a = math.tau * i / 34
        q = P(math.sin(a) * 418, 40 + math.cos(a) * 452, -120)
        fill(w, q, P(math.sin(a), math.cos(a), -1), P(math.cos(a), -math.sin(a), 0), (56, 30, 76), (PAINT if math.sin(a) < 0 else (CLOTH if i % 2 else W.BLUE)), "it was doing it for him", 446, 1130)
    for e, dm in ((-1, PAINT), (1, FRAME)):                                  # and it had got one hand that was red
        h = P(e * 330, -620, -330)
        tube(w, [P(e * 440, -430, -130), P(e * 470, -560, -260), h], [74, 62, 54], CLOTH, "it had got one hand that was red", 9, 44, lambda t, g: W.BLUE if t > 1.6 else CLOTH)
        for k in range(-1, 3):
            for m in range(4):
                fill(w, h + P(-e * (56 + 32 * m), 30 * k - 14 + (10 * math.sin(m) if e > 0 else 0), -20 - 8 * m * (2 if e > 0 else 1)), -Z, P(-e, 0.15 * k, 0), (25, 22, 30), W.BLUE if m == 3 else dm, "it had got one hand that was red", 446, 1130)
    for i in range(7):                                                       # and it was dripping
        fill(w, P(230 + 14 * (i % 3), -690 - 44 * i, -372), -Z, UP, (15 + 5 * (i == 6), 15, 38), FRAME, "it had got one hand that was red", 446, 1130)
    for i in range(17):                                                      # and he put a cloth over it
        for m in range(20):
            u = i / 16; v = m / 19
            x = -760 + 760 * u * (1 - 0.35 * v); fold = math.sin(13 * u + 2 * v)
            y = 900 - 120 * u - (1450 * v) * (1 - 0.62 * u ** 1.5)
            q = P(x, y, -400 - 46 * fold - 50 * (1 - v))
            if u > 0.62 and v > 0.45 * (1.55 - u): continue
            if 470 < np.linalg.norm(q) < 1112 and math.hypot(x, y) > 455:
                fill(w, q, P(0.5 * math.cos(13 * u + 2 * v), 0, -1), UP - X * 0.2, (44, 15, 66 * (1 - 0.4 * u)), W.BLUE if fold > 0.72 else CLOTH, "he put a cloth over it", 446, 1130)
    c = P(400, -890, -560); f = W.unit(P(-0.25, 0, 1)); s = np.cross(UP, f)    # he used to go up with a mirror
    man(w, c, UP, f, PAINT, 1.95, ((0.8, 0.95), (0.4, 1.35)), 0.15, part="he used to go up with a mirror")
    for m in range(4):
        for i in range(-2, 3):
            fill(w, c - f * (64 + 10 * m) + s * i * (28 + 5 * m) + UP * (300 - 56 * m), -f, UP, (28 + 5 * m, 15, 52), W.BLUE if m == 3 or i == 0 else PAINT, "he used to go up with a mirror", 446, 1130)
    mr = c + P(-250, 400, 40)
    for i in range(16):
        a = math.tau * i / 16
        fill(w, mr + P(math.cos(a) * 82, math.sin(a) * 104, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (24, 26, 34), FRAME, "he held it up next to it", 446, 1130)
    for q in range(26):
        g = q * W.GOLDEN; r = math.sqrt((q + 0.5) / 26)
        fill(w, mr + P(math.cos(g) * 64 * r, math.sin(g) * 86 * r, 8), -Z, UP, (26, 13, 26), W.BLUE, "he held it up next to it", 446, 1130)
    rod(mr + P(20, -120, 0), mr + P(70, -240, 0), 24, FRAME, "he held it up next to it", 40)
    kn = c + P(120, 1.95 * 232, 30)                                          # so he got the knife
    for i in range(6):
        fill(w, kn + P(-6 * i, 38 * i, 26 * i), X, P(-0.15, 0.82, 0.56), (30 - 4 * i, 14, 38), FRAME if i == 0 else W.BLUE, "so he got the knife", 446, 1130)
    for i in range(-11, 12):                                                 # up in the attic, in his old schoolroom
        for k in range(-9, 8):
            q = P(76 * i, -915, 62 * k)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, Z, (70, 18, 58), W.BLUE if (i * 3 + k // 3) % 5 == 0 else FRAME if i % 2 else PAINT, "up in the attic", 446, 1130)
    for e in (-1, 1):
        for i in range(17):
            t = i / 16
            for z in (300, 520):
                q = P(e * (930 - 860 * t), -260 + 1230 * t, z)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, Z, P(-e * 0.57, 0.82, 0), (56, 46, 86), W.BLUE if i % 5 == 0 else PAINT, "up in the attic", 446, 1130)
    for (x, z, n) in ((-520, -430, 3), (-330, -620, 1), (-660, -200, 2)):    # and his old books
        for m in range(n * 2):
            for j in range(-1, 2):
                fill(w, P(x + 12 * math.sin(3 * m) + 44 * j, -884 + 36 * m, z), UP, X, (96, 30, 42), W.BLUE if (m + j) % 4 == 0 else (CLOTH, FRAME, PAINT)[m % 3], "up in the attic", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "so he got the knife", "he held it up next to it", "he used to go up with a mirror", "it had got one hand that was red", "limb", "it was doing it for him", "he was the nicest looking person", "it was in a big gold frame", "he put a cloth over it", "somebody painted him", "up in the attic")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([560, -420, -1240], [300, -560, -400], 84),
    "hand": eye([120, -500, -1300], [120, -560, -300], 78),
    "cloth": eye([-880, 460, -880], [-240, 100, -100], 96),
}
PARTS = {"nucleus": "Gondolier", "membrane": "Casements", "cytoplasm": ("Rose", "streams"), "sky": "Holdstill"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Macaw", "Time", 3), ("Zebra", "Mass", 2), ("Pseudobiceros", "Charge", 4), ("Spoonbill", "Space", 5))]
HIVES = []
