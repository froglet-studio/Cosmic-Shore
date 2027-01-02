"""It is a horse and it is a very long way up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlyafly"
SEED = 3160
NAME = "The Horse Was Allowed In and He Was Not"
DESCRIPTION = "He could not catch it. Nobody could. It only came down to have a drink, and where it put its foot there was a spring. And a lady gave him a gold bridle when he was asleep, and he woke up and it was really there. So he went and he sat by the water. And it put its head in by itself. And they went and did a monster, and it had a lion at the front and a goat in the middle and a snake for a tail, and it could do fire out of the goat. And you could only get it from on top. And he put a lump of lead on his spear, and it melted. And then he was famous, and he got everything, and he thought, I know, I will go up and see them. The gods. Because he had got the horse for it. And they went up and up. And they did not throw anything at him. They did not even shout. They just sent a fly. It was one little fly, and it bit the horse on the bottom. And the horse jumped. And he went all of the way down again into a bush. And the horse just kept on going, and it got there. And they let it in! They gave it a stable. And it does the thunder, it carries it. And you can see it at night, it is a big square. And it is upside down. And my dad says it is because it is having a look for him."
SUBJECT = "Pegasus and Bellerophon, winged horse, Chimera, golden bridle, gadfly, fall from Olympus, constellation"
ORIGIN = {
    "maker": "a spring that it made with its foot",
    "today": "it is nearly there and he has just come off",
    "needs": "somebody to hold on to it",
}
SKY, MAN, HORSE = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    for i, q in enumerate(W.fibonacci(330)):                                 # nobody could catch it
        if q[2] < -0.22 and abs(q[0]) < 0.86:
            continue
        fill(w, q * P(570, 478, 480), q / P(570, 478, 480), X - q * q[0] + UP * 0.01, (62, 8, 72), W.BLUE if i % 14 == 0 else HORSE, "a horse", 446, 1130)
    tube(w, [P(420, 180, -190), P(560, 330, -250), P(650, 480, -310), P(720, 560, -370)], [170, 128, 98, 82], HORSE, "a horse", 13, 48, lambda t, g: W.BLUE if g % 4 == 0 else HORSE)
    hd = P(770, 520, -430); f = W.unit(P(0.42, -0.62, -0.55)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(hd, 86, HORSE, "a horse", 34, 14)
    tube(w, [hd + f * 30, hd + f * 130, hd + f * 230], [74, 54, 48], HORSE, "a horse", 10, 42, lambda t, g: W.BLUE if t > 1.6 else HORSE)
    for e in (-1, 1):
        ball(hd + s * e * 74 + f * 30 + u * 20, 20, MAN, "a horse", 17, 12)
        for i in range(3):
            fill(w, hd + s * e * 46 - f * (60 + 30 * i) + u * 40, s, f, (28 - 7 * i, 16, 28), W.BLUE if i == 2 else HORSE, "a horse", 446, 1130)
        for i in range(5):                                                   # she gave him a gold bridle
            fill(w, hd + f * (130 - 46 * i) + s * e * (66 + 4 * i), s * e, f, (24, 32, 41), MAN, "a gold bridle", 446, 1130)
    for i in range(10):
        g = math.tau * i / 10
        fill(w, hd + f * 132 + (s * math.cos(g) + u * math.sin(g)) * 74, s * math.cos(g) + u * math.sin(g), f, (40, 32, 34), MAN, "a gold bridle", 446, 1130)
    for i in range(15):
        t = i / 14
        q = P(330, 330, -60) * (1 - t) + P(690, 670, -330) * t
        for m in range(3):
            fill(w, q + P(-46 * m - 26, 60 * math.sin(math.pi * t) - 22 * m, 20 * m), P(-0.4, 0.5, 0.7), P(-1, -0.35, 0.3), (28, 13, 46), W.BLUE if (i + m) % 2 else SKY, "a horse", 446, 1130)
    for (a, b, c, d) in (((400, -300, -220), (720, -330, -330), (820, -560, -300), (790, -640, -240)), ((330, -370, 160), (610, -480, 200), (840, -400, 200), (900, -330, 180)), ((-380, -300, -190), (-560, -540, -170), (-820, -500, -140), (-930, -440, -100)), ((-330, -360, 200), (-460, -660, 180), (-690, -740, 160), (-790, -690, 150))):
        tube(w, [P(*a), P(*b), P(*c), P(*d)], [96, 62, 42, 46], HORSE, "a horse", 10, 46, lambda t, g: W.BLUE if t > 2.5 or g % 4 == 0 else HORSE)
    for k in range(4):
        for i in range(12):
            t = i / 11
            q = P(-520, 90, 0) + P(-440 * t, 150 * math.sin(2.2 * t) - 200 * t * t + 34 * k, 60 * k - 100 - 60 * math.sin(3 * t))
            fill(w, q, P(0.2, 1, 0.1 * k), P(-1, 0.6 * math.cos(2.4 * t), -0.3), (33, 13, 45), W.BLUE if (i + k) % 4 == 0 else SKY, "a horse", 446, 1130)
    def wing(root, sx, lean, z1):                                            # and it could fly
        for i in range(13):
            a = math.radians(12 + 10.5 * i)
            d = W.unit(P(sx * math.cos(a) * 1.25, math.sin(a) * 0.80, lean))
            L = 560 - 14 * abs(i - 3) - (20 * max(0, i - 7))
            n = np.cross(d, P(0, 0, 1)); n = W.unit(np.cross(n, d))
            for m in range(round(L / 58)):
                t = 58 * (m + 1.6)
                q = root + d * t + P(0, -0.0003 * t * t, z1 * t / 560)
                fill(w, q, n, d, (24 + 0.085 * t, 30, 53), W.BLUE if m == round(L / 58) - 1 or (m < 2 and i % 2) else (SKY if m > 4 else HORSE), "it could fly", 446, 1130)
    wing(P(-120, 400, -290), -1, -0.30, -30); wing(P(60, 440, 240), 1, 0.25, 40)
    c = P(-330, -520, -560)                                                  # and he went all of the way down
    man(w, c, W.unit(P(-0.45, -0.80, -0.15)), W.unit(P(0.2, -0.2, -1)), MAN, 1.85, ((0.9, 1.4), (0.2, 1.5)), 0.7, hat=W.BLUE, part="he came off")
    for i in range(9):
        fill(w, c + P(60 + 26 * i, 60 + 34 * i, 20 * math.sin(i)), P(1, -0.7, 0), P(0.6, 0.8, 0), (12, 12, 36), W.BLUE, "he came off", 446, 1130)
    b = P(-640, 200, -540)                                                   # it was one little fly
    fb = W.unit(P(0.95, -0.25, 0.15)); sb = W.unit(np.cross(UP, fb)); ub = np.cross(fb, sb)
    ball(b, (72, 50, 50), MAN, "one little fly", 26, 13, lambda q: W.BLUE if int(q[0] * 4 + 8) % 2 else MAN)
    ball(b + fb * 84, 38, MAN, "one little fly", 22, 12)
    for e in (-1, 1):
        ball(b + fb * 98 + sb * e * 30 + ub * 14, 20, W.BLUE, "one little fly", 15, 11)
        for i in range(4):
            fill(w, b - fb * (10 + 30 * i) + sb * e * (52 + 34 * i) + ub * (50 + 10 * i), ub, sb * e - fb * 0.7, (36, 11, 46), W.BLUE, "one little fly", 446, 1130)
        for k in range(3):
            for m in range(2):
                fill(w, b + fb * (40 - 40 * k) + sb * e * (44 + 26 * m) - ub * (46 + 26 * m), sb * e, ub - sb * e * 0.8, (11, 11, 36), MAN, "one little fly", 446, 1130)
    for m in range(4):
        fill(w, b + fb * (128 + 25 * m) - ub * 14, ub, fb, (13 - 2 * m, 12, 23), W.BLUE, "one little fly", 446, 1130)
    for q in W.fibonacci(230):                                               # into a bush
        v = q * P(330, 170, 250) * (1 + 0.14 * math.sin(9 * q[0]) * math.cos(8 * q[2])) + P(-250, -900, -330)
        if q[1] > -0.1 and np.linalg.norm(v) < 1090:
            fill(w, v, q, W.tangent_pair(q)[0], (48, 20, 56), W.BLUE if q[1] > 0.88 else SKY, "a bush", 446, 1130)
    ch = P(410, -860, -330)                                                  # it had a lion at the front
    d = W.unit(P(0.4, 0, -0.9))
    beast(w, ch, UP, d, MAN, 1.7, legs=60, neck=(40, 34), ears=16, nose=26, tail=((-50, 30), (-40, 90)), horns=None, trim=W.BLUE, part="a monster", head_turn=0.0)
    g0 = ch + UP * 190
    T.limb(w, [g0, g0 + UP * 60 + X * 20, g0 + UP * 110 + d * 20], 26, SKY, 36)
    ball(g0 + UP * 140 + d * 40, 38, SKY, "a monster", 24, 12)
    for e in (-1, 1):
        for i in range(3):
            fill(w, g0 + UP * (170 + 26 * i) - d * 16 * i + np.cross(UP, d) * e * (18 + 10 * i), d, UP, (14, 12, 25), W.BLUE, "a monster", 446, 1130)
    for m in range(5):
        for i in range(m + 1):
            fill(w, g0 + UP * (130 - 10 * m) + d * (90 + 34 * m) + np.cross(UP, d) * 26 * (i - m / 2), UP, d, (20, 14, 30), MAN if (i + m) % 2 else W.BLUE, "it could do fire", 446, 1130)
    for (x, y, z) in ((-820, 540, 130), (-300, 800, 330), (420, 800, 280), (900, 260, 330)):     # you can see it at night
        for i in range(8):
            a = math.tau * i / 8
            v = X * math.cos(a) + UP * math.sin(a)
            for m in range(2 if i % 2 else 3):
                fill(w, P(x, y, z) + v * (30 + 34 * m), Z, v, (44 - 8 * m, 54, 31), W.BLUE if m == 0 else MAN, "a big square", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one little fly", "he came off", "limb", "a gold bridle", "a monster", "it could do fire", "a bush", "it could fly", "a horse", "a big square")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-160, -300, -1230], [-360, -520, -480], 88),
    "head": eye([700, 300, -1180], [640, 420, -300], 88),
    "under": eye([-300, -900, -720], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Pegasus", "membrane": "Wildwest", "cytoplasm": ("Nurseryfloor", "even"), "sky": "Theywillallwantone"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 5), ("Microraptor", "Mass", 4), ("Draco", "Space", 4), ("Yi", "Time", 4), ("Rhamphorhynchus", "Time", 4))]
HIVES = []
