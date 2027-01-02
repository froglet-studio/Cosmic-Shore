"""It is a lady and there is a fire all the way round her.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadneverseenoneofthosebefore"
SEED = 3409
NAME = "She Asked If It Could Be Something Difficult"
DESCRIPTION = "She had eight sisters and they all had horses, and they went about in the sky and they picked people up. And her dad was in charge. And he told her to do a thing, and she did not do it, because she could see that he did not want her to. And he said, I know, but I said it out loud. So he had to do something about it. And he said, you will go to sleep on a rock, and anybody who comes along can have you. And she said, dad, not just anybody. Make it something hard. And he thought. And he took his spear, and he hit the rock with it, and he called for the fire. And it came up out of a crack, and it ran round, and it met itself at the back. And he had put her helmet down over her face, and he had put her big shield on the top of her, and he kissed her on both her eyes. And he went, and he had a look round, and he went. And the horse lay down as well. And it was about twenty years. And there was a boy, and he had never been frightened, and it was not because he was brave, it was because nobody had ever told him about it. And he had a horn and he blew it, and he walked up into the fire, and he said, that is nice and warm. And he thought it was a soldier. And he lifted up the shield. And he cut the straps down the side of the armour, very carefully. And he jumped back about six feet. And he said, that is not a man. And he looked at his hand and it was shaking. And he said, so that is what it is."
SUBJECT = "Brunnhilde asleep on the rock in the ring of magic fire, Die Walkure and Siegfried by Wagner, Volsunga saga: Wotan's farewell, Loge, the valkyrie's shield and helmet, Grane."
ORIGIN = {
    "maker": "her dad, and he did not want to",
    "today": "somebody is walking about in it",
    "needs": "something difficult",
}
FIRE, ROCK, ARMOUR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r, (R, n, L) in enumerate(((650, 17, 6), (850, 23, 6))):  # it met itself at the back
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n; e = P(math.cos(a), 0, math.sin(a)); t0 = P(-math.sin(a), 0, math.cos(a)); front = e[2] < -0.72
            H = L + round(2.2 * math.sin(i * 2.3 + r) + 1.4 * math.sin(i * 0.9)) - (3 if front else 0); H = max(3, H); b = e * R + UP * (-640 - 60 * r)
            for q in range(H):
                t = q / max(1, H); p = b + UP * (84 * q) + t0 * 34 * math.sin(q * 0.9 + i * 1.7) * t
                if np.linalg.norm(p) > 1095 or np.linalg.norm(p) < 460: continue
                wd = 176 * (0.62, 1.0, 0.94, 0.76, 0.56, 0.38, 0.26, 0.18, 0.14, 0.1)[min(9, round(q * 6 / H))]
                [fill(w, p + t0 * g * wd * 0.27, W.unit(e + t0 * g * 0.35), W.unit(UP - t0 * g * 0.16 + t0 * 0.35 * math.cos(q * 0.9 + i * 1.7) * t), (wd * 0.52, 17, 81), W.BLUE if q == 0 or (q == 1 and i % 2) else FIRE, "a fire all the way round her", 446, 1130) for g in (-1, 1)]
    for i in range(40): a = math.radians(-8 + 196 * i / 39); e = P(math.cos(a), math.sin(a), 0); [fill(w, e * (520 + 62 * q + 20 * math.sin(i * 2.1)) + Z * (170 + 40 * q), W.unit(-Z + e * 0.4 * math.sin(i)), W.unit(e + P(-math.sin(a), math.cos(a), 0) * 0.5 * math.sin(i * 1.3 + q)), (66 - 13 * q, 18, 66), W.BLUE if q == 3 else FIRE if (i + q) % 7 else ARMOUR, "it came up out of a crack", 446, 1130) for q in range(2 + i % 3)]
    def top(x, z): return -520 + 26 * math.sin(x * 0.011) * math.cos(z * 0.013)                         # you will go to sleep on a rock
    for x in range(-7, 8): [fill(w, P(x * 84, top(x * 84, z * 84) - 40 * max(0, math.hypot(x, z) - 5), z * 84), UP + P(0.02 * x, 0, 0.02 * z), X, (81, 16, 81), W.BLUE if (x * 2 + z * 3) % 9 == 0 else ROCK, "go to sleep on a rock", 446, 1130) for z in range(-7, 8) if math.hypot(x, z) < 7.3 and np.linalg.norm(P(x * 84, top(x * 84, z * 84), z * 84)) > 470]
    for h in range(4): R = 640 - 50 * h; [fill(w, P(math.cos(a) * R * (1 + 0.05 * math.sin(3 * a + h)), -640 - 92 * h, math.sin(a) * R), P(math.cos(a), 0.25 * math.sin(i * 2.7), math.sin(a)), UP, (math.tau * R / 34 * 0.95, 15, 88), W.BLUE if (i * 3 + h * 4) % 11 == 0 else FIRE if (i * 5 + h) % 13 == 0 else ROCK, "go to sleep on a rock", 446, 1130) for i, a in enumerate([math.tau * z / 34 + 0.09 * (h % 2) for z in range(34)]) if np.linalg.norm(P(math.cos(a) * R, -640 - 92 * h, math.sin(a) * R)) < 1095]
    for r in range(4):                                                        # he had put her big shield on the top of her
        R = 470 + 62 * r; k = round(math.tau * R / 70); [fill(w, P(math.cos(a) * R, 0 + math.sin(a) * R * 0.88 - 20, -170 + 54 * r), W.unit(P(math.cos(a) * 0.6, math.sin(a) * 0.6, -1)), P(math.cos(a), math.sin(a), 0.7), (math.tau * R / k * 0.94, 26, 62), W.BLUE if (r == 3 and i % 2) or (r < 3 and i % (k // 8) == 0) else ARMOUR if r % 2 == 0 else ROCK, "he had put her big shield on the top of her", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, math.sin(a) * R * 0.88, -170 + 54 * r)) > 470]
        [ball(P(math.cos(a) * 560, math.sin(a) * 494 - 20, -190), 30, FIRE, "he had put her big shield on the top of her", 20, 14) for a in [math.tau * z / 12 for z in range(12)]] if r == 1 else None
    hd = P(-600, -400, -330); f = W.unit(P(-0.5, 0.75, -0.6)); ball(hd, (128, 112, 124), ARMOUR, "he had put her helmet down over her face", 38, 16, lambda q: ROCK if abs(q[1] - 0.05) < 0.14 and q[2] < 0 else W.BLUE if abs(q[0]) < 0.12 else ARMOUR)
    for g in (-1, 1): [[fill(w, hd + P(-30 - 26 * m, 70 + 40 * q, g * (118 + 12 * m)) , Z * g, W.unit(P(-0.5, 1, 0.2 * g)), (34, 14, 74 - 8 * m), W.BLUE if q == 2 else ARMOUR, "he had put her helmet down over her face", 446, 1130) for m in range(4)] for q in range(3)]
    for n in range(7): b = hd + P(-60, -40 + 12 * n, 20 * (n - 3)); tube(w, [b, b + P(-110, -60 - 14 * n, 26 * (n - 3)), b + P(-190, -160, 44 * (n - 3)), b + P(-210, -270, 60 * (n - 3))], [18, 20, 16, 9], FIRE, "she is asleep", 6, 40, lambda t, k, n=n: W.BLUE if (k + n) % 4 == 0 else FIRE) if n % 1 == 0 else None
    for g in (-1, 1): tube(w, [P(560, -420, -210 + 90 * g), P(720, -430, -240 + 100 * g), P(840, -400, -250 + 104 * g)], [70, 58, 46], ARMOUR, "she is asleep", 11, 44, lambda t, k: W.BLUE if k % 2 else ARMOUR); ball(P(868, -340, -250 + 104 * g), (40, 74, 42), ARMOUR, "she is asleep", 26, 13)
    sp = P(-760, -620, -480); rod(P(-820, -760, -420), P(-640, 640, -500), 24, ROCK, "he took his spear", 54, 4); [fill(w, P(-628, 700 + 56 * m, -503), -Z, UP, (74 - 26 * m, 15, 54), W.BLUE if m == 2 else ARMOUR, "he took his spear", 446, 1130) for m in range(3)]
    by = P(150, -930, -560); man(w, by, UP, W.unit(P(-0.25, 0, 1)), ROCK, 1.5, ((1.0, 1.9), (0.3, 0.1)), 0.3, hat=None, part="that is nice and warm"); hn = by + P(-60, 270, 50); tube(w, [hn, hn + P(-60, 26, 20), hn + P(-120, 80, 30), hn + P(-140, 150, 30)], [9, 16, 26, 42], ARMOUR, "he had a horn and he blew it", 8, 32, lambda t, k: W.BLUE if t > 0.85 else ARMOUR)
    hs = P(680, -720, 200); ball(hs, (170, 84, 96), ROCK, "and the horse lay down as well", 42, 15); tube(w, [hs + P(-130, 40, -20), hs + P(-210, 120, -40), hs + P(-260, 100, -60)], [62, 46, 40], ROCK, "and the horse lay down as well", 10, 40); tube(w, [hs + P(-250, 110, -60), hs + P(-300, 40, -90), hs + P(-320, -20, -110)], [42, 34, 24], ROCK, "and the horse lay down as well", 9, 34, lambda t, k: W.BLUE if t > 0.8 else ROCK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had put her helmet down over her face", "he had a horn and he blew it", "that is nice and warm", "he took his spear", "he had put her big shield on the top of her", "she is asleep", "and the horse lay down as well", "go to sleep on a rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([120, -420, -1660], [0, -560, 0], 62),
    "above": eye([-560, 960, -980], [0, -100, 0], 84),
    "side": eye([-1180, 0, -640], [0, -60, 0], 90),
}
PARTS = {"nucleus": "Armillary", "membrane": "Flames", "cytoplasm": ("Spark", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kestrel", "Charge", 2), ("Rupicola", "Time", 4), ("Styracosaurus", "Space", 2), ("Protoceratops", "Mass", 2), ("Pterosaur", "Space", 2))]
HIVES = []
