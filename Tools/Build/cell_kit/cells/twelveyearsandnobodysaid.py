"""She is a lady and she is in the army and they do not know.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twelveyearsandnobodysaid"
SEED = 3246
NAME = "They Had Been in the Same Tent"
DESCRIPTION = "There was a list and everybody's dad was on it, and hers was on it, and he was old and he was not very well. And she had not got a big brother. So she went to the shops. She got a horse at one shop and a saddle at another one, and she got a bridle, and a whip. And she did her hair like a man and she put on his armour and she went instead. And she was gone for twelve years. And she was really good at it. And they got back, and the emperor was giving everybody prizes, and he said, what would you like. And she said, a camel, a fast one, so that I can go home. And her little brother was sharpening the knife for the pig. And she went upstairs and she put on her old dress, and she did her hair in the window, and she came out. And all of her friends from the army were there. And they said, we were with you for twelve years. And she said, when two rabbits are running can you tell which is which."
SUBJECT = "The Ballad of Mulan: Hua Mulan in her father's armour taking his place in the army for twelve years, her horse, the camel home, doing her hair at the window, and the two hares running side by side; Chinese ballad"
ORIGIN = {
    "maker": "a list with her dad on it",
    "today": "she has got one sleeve in and one sleeve out",
    "needs": "a camel, a fast one",
}
DRESS, ARMOUR, HORSE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(300):                                                     # she is a lady and she is in the army
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 300; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.22 and math.hypot(q[0] / 0.82, (q[1] + 0.05) / 0.86) < 1: continue
        lf = q[0] < 0
        fill(w, q * P(510, 545, 510), q, UP - q * q[1], (74, 22, 76), W.BLUE if i % 9 == 0 else ARMOUR if lf else HORSE if q[1] > -0.1 else DRESS, "she put on his armour and she went instead", 446, 1130)
    for m in range(6):                                                       # his half, with the helmet
        r = 540 * math.cos(m / 6.2 * math.pi / 2) + 20; n = 15
        for i in range(n):
            a = math.pi / 2 + math.pi * (i + 0.5) / n; v = P(math.cos(a), 0, math.sin(a)); p = v * r + UP * (230 + 84 * m + 12 * m); fill(w, p, v + UP * 0.25 * m, UP - v * 0.25 * m, (math.pi * r / n * 0.94, 26, 88), W.BLUE if i % 5 == 2 else ARMOUR, "she put on his armour and she went instead", 446, 1130) if np.linalg.norm(p) > 540 else None
    for i in range(12): a = math.pi / 2 + math.pi * (i + 0.5) / 12; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * 590 + UP * 215, v * 0.7 + UP, P(-v[2], 0, v[0]), (76, 26, 140), HORSE if i % 3 == 0 else ARMOUR, "she put on his armour and she went instead", 446, 1130)
    for m in range(7):                                                       # and a red tassel on it
        for g in range(5): fill(w, P(-40 - 32 * m + 14 * (g - 2), 850 + 130 * math.sin(m * 0.42) - 6 * m + 10 * (g % 2), -20 + 22 * (g - 2)), UP + Z * 0.3 * (g - 2), P(-1, 0.6 - 0.3 * m, 0), (26, 16, 54), W.BLUE if m == 6 else DRESS, "she put on his armour and she went instead", 446, 1130)
    for m in range(9):                                                       # his bits that hang down round your neck
        for i in range(5): a = math.pi * (0.98 + 0.09 * i); p = P(math.cos(a) * (560 + 6 * m), 130 - 58 * m, math.sin(a) * (560 + 6 * m)); fill(w, p, P(math.cos(a), 0.2, math.sin(a)), UP, (76, 20, 60), W.BLUE if (i + m) % 4 == 0 else HORSE if m % 3 == 0 else ARMOUR, "she put on his armour and she went instead", 446, 1130)
    for k in range(3):                                                       # her half, with her hair done
        c = P(300 + 130 * k, 700 - 130 * k + 40 * (k == 1), 20)
        for m in range(3):
            r = 70 + 34 * m
            for i in range(14 + 3 * m): a = math.tau * i / (14 + 3 * m); fill(w, c + P(math.cos(a) * r, math.sin(a) * r, -30 * (2 - m) + 0 * k), -Z + P(math.cos(a), math.sin(a), 0) * 0.5 * m, P(-math.sin(a), math.cos(a), 0), (34, 26, math.tau * r / (14 + 3 * m) * 0.95), W.BLUE if m == 1 and i % 4 == 0 else HORSE, "she did her hair in the window", 446, 1130) if np.linalg.norm(c + P(math.cos(a) * r, math.sin(a) * r, 0)) > 520 else None
    for (x, y, z) in ((210, 640, -210), (400, 480, -290), (500, 260, -300)):      # with flowers in it
        for r in range(2):
            for g in range(6): b = math.tau * (g + 0.5 * r) / 6; v = P(math.cos(b), math.sin(b), 0); fill(w, P(x, y, z - 30 + 16 * r) + v * (20 + 28 * r), -Z + v * 0.5, v, (28 + 8 * r, 13, 38), W.BLUE if r == 0 else DRESS, "she did her hair in the window", 446, 1130)
    for g in range(3):                                                       # and pins
        rod(P(560 + 40 * g, 560 - 90 * g, -60), P(760 + 60 * g, 720 - 130 * g, -120), 15, W.BLUE, "she did her hair in the window", 50); ball(P(775 + 60 * g, 732 - 132 * g, -124), 27, DRESS, "she did her hair in the window", 15, 13)
        for j in range(3): fill(w, P(770 + 60 * g, 680 - 132 * g - 44 * j, -124), -Z, UP, (13, 13, 36), ARMOUR, "she did her hair in the window", 446, 1130)
    for m in range(9):                                                       # and down below
        r = 300 + 58 * m; y = -520 - 46 * m; n = round(math.tau * r / 72)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r * 1.1, y, v[2] * r * 0.85); lf = v[0] < 0.02 
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.8, UP - v * 0.8, (math.tau * r / n * 0.98, 26 if lf else 16, 62), W.BLUE if (i + m * (2 if lf else 1)) % 6 == 0 else (ARMOUR if m % 3 else HORSE) if lf else DRESS, "she put on her old dress" if not lf else "she put on his armour and she went instead", 446, 1130)
    tube(w, [P(-440, -520, -80), P(-720, -420, -200), P(-800, -130, -330)], [120, 100, 72], ARMOUR, "she was really good at it", 13, 50, lambda t, g: HORSE if t > 1.6 else W.BLUE if g % 4 == 0 else ARMOUR)      # and she was really good at it
    rod(P(-830, -700, -400), P(-800, 640, -330), 26, HORSE, "she was really good at it", 60, 4)
    for m in range(4): fill(w, P(-799 + 0 * m, 660 + 52 * m, -330), -Z, UP, (74 - 20 * m + 24 * (m == 0) * 0, 20, 52), W.BLUE, "she was really good at it", 446, 1130) if np.linalg.norm(P(-799, 700 + 52 * m, -330)) < 1112 else None
    tube(w, [P(440, -520, -80), P(720, -380, -200), P(800, -60, -330)], [110, 140, 190], DRESS, "she put on her old dress", 15, 50, lambda t, g: W.BLUE if t > 1.85 or g % 5 == 0 else DRESS)
    for m in range(8):
        for g in range(6): fill(w, P(800 + 34 * (g - 2.5), -90 - 58 * m, -340 - 26 * math.sin(m * 0.7) + 14 * (g % 2)), -Z, UP, (32, 14, 57), W.BLUE if m == 7 else DRESS if (m + g) % 5 else ARMOUR, "she put on her old dress", 446, 1130)
    for n, (x, z, dm) in enumerate(((-230, -640, HORSE), (190, -670, HORSE))):      # when two rabbits are running can you tell which is which
        c = P(x, -790 + 24 * n, z); f = X; s = -Z
        ball(c, (110, 56, 50), dm, "when two rabbits are running can you tell which is which", 32, 14, lambda q: W.BLUE if q[1] < -0.6 else dm); ball(c + P(128, 44, 0), (44, 36, 32), dm, "when two rabbits are running can you tell which is which", 22, 13)
        for g in (-1, 1):
            for k in range(3): fill(w, c + P(96 - 36 * k, 84 + 15 * k, 14 * g), UP + Z * 0.2 * g, P(-1, 0.4, 0), (22, 14, 38), dm if k < 2 else DRESS, "when two rabbits are running can you tell which is which", 446, 1130)
            T.limb(w, [c + P(80, -40, 22 * g), c + P(150, -76, 24 * g), c + P(196, -60, 24 * g)], 15, dm, 28); T.limb(w, [c + P(-70, -30, 26 * g), c + P(-140, -70, 28 * g), c + P(-210, -50, 28 * g)], 18, dm, 30)
        ball(c + P(-122, 26, 0), 22, W.BLUE, "when two rabbits are running can you tell which is which", 11, 13)
    hs = P(-560, -700, 380); beast(w, hs, UP, W.unit(P(-0.9, 0, -0.4)), HORSE, 1.5, legs=70, neck=(44, 62), ears=14, nose=38, tail=((-18, -10), (-26, -70)), horns=None, trim=ARMOUR, part="she got a horse at one shop and a saddle at another one", head_turn=0.0)
    cm = P(580, -700, 380); beast(w, cm, UP, W.unit(P(0.9, 0, -0.4)), DRESS, 1.35, legs=80, neck=(48, 66), ears=10, nose=28, tail=((-12, -14), (-14, -44)), horns=None, trim=W.BLUE, part="a camel, a fast one", head_turn=0.0); ball(cm + UP * 190, (42, 44, 36), DRESS, "a camel, a fast one", 24, 13)
    for n in range(7):                                                       # all of her friends from the army
        a = 0.35 + (math.pi - 0.7) * n / 6; c = P(math.cos(a) * 760, -640, math.sin(a) * 760); c = c * min(1, 990 / np.linalg.norm(c)); f = W.unit(P(-c[0], 0, -c[2])); man(w, c, UP, f, ARMOUR, 1.1, ((0.4, 0.3), (0.5, 1.2)), 0.0, hat=W.BLUE if n % 2 else DRESS, part="all of her friends from the army")
        s = np.cross(UP, f); rod(c + s * 80, c + s * 80 + UP * 380, 15, HORSE, "all of her friends from the army", 50)
        for k in range(3): fill(w, c + s * (116 + 34 * k) + UP * (330 + 6 * math.sin(k)), f, s, (74 - 14 * k, 13, 33), DRESS if n % 2 else HORSE, "all of her friends from the army", 446, 1130) if np.linalg.norm(c + s * 180 + UP * 340) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she did her hair in the window", "when two rabbits are running can you tell which is which", "she was really good at it", "limb", "she got a horse at one shop and a saddle at another one", "a camel, a fast one", "all of her friends from the army", "she put on her old dress", "she put on his armour and she went instead")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hares": eye([120, -560, -1290], [-20, -560, -300], 82),
    "dress": eye([1080, 300, -560], [200, 0, -50], 94),
    "armour": eye([-1080, 300, -560], [-200, 0, -50], 94),
}
PARTS = {"nucleus": "Shields", "membrane": "Hares", "cytoplasm": ("Halfabeatbehind", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Heloderma", "Charge", 4), ("Giraffe", "Mass", 1), ("Basilisk", "Space", 4), ("Solifuge", "Space", 4))]
HIVES = []
