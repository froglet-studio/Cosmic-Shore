"""It is a big girl and she has picked the sword.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shedidnotwantanyofthebeads"
SEED = 3490
NAME = "They All Had a Go at the Beads and One of Them Had a Sword"
DESCRIPTION = "His mum knew that if he went then he would not come back. So she put him in a dress. And she took him to a king who had got a lot of girls, and she said, this is my daughter, and she is big for her age. And he was very good at it. He could do his hair, and he could do the spinning, and he only had to remember about his walk. And everybody was looking for him, because they could not win without him. And there was a clever man, and he had tried to get out of going as well, so he knew what to look for. And he dressed up, and he came to the door with a tray. And he had got ribbons, and he had got necklaces, and he had got a mirror and some scent. And right at the bottom he had put a sword and a shield. And he said, have a look, there is no hurry. And they all came round, and they were all going ooh. And there was a big one at the back. And she was not going ooh. And then somebody outside blew a trumpet, as if there were robbers. And all of the girls ran away. And there was one who did not. And she had got the shield on her arm, and she had torn her dress off, down to the middle. And the man said, hello, and he shut his tray."
SUBJECT = "Achilles on Skyros, disguised as a girl among the daughters of King Lycomedes, found out by Odysseus the pedlar, who hides a spear and shield among trinkets and sounds a trumpet: Deidamia, Pyrrha, Statius, Rubens."
ORIGIN = {
    "maker": "his mum, and she had only wanted to keep him",
    "today": "somebody has just blown a trumpet",
    "needs": "a better disguise",
}
DRESS, GIRLS, SWORD = W.TEAMS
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
    for h in range(10):                                                       # she put him in a dress
        t = h / 9; y = -400 - 56 * h; R = 320 + 420 * t ** 0.8; k = round(math.tau * R / 80)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; rr = R + 34 * t * math.sin(9 * a); p = P(math.cos(a) * rr, y, math.sin(a) * rr)
            fill(w, p, P(math.cos(a), 0.6, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (80, 13, 76), W.BLUE if h == 8 or (i * 5 + h * 3) % 23 == 0 else SWORD if h == 9 and i % 2 else GIRLS if h == 5 and i % 3 == 0 else DRESS, "she put him in a dress", 446, 1130) if np.linalg.norm(p) < 1080 else None
    rows(P(0, 0, 0), P(530, 540, 500), 80, 13, "he had torn it down to the middle", lambda q, m, i: W.BLUE if (m + i) % 9 == 0 else DRESS, lambda q: q[1] > -0.86 and (q[2] > -0.15 + 0.25 * math.sin(9 * q[1]) or (q[1] < -0.55 + 0.12 * math.sin(14 * q[0]))) and q[1] < 0.72)
    for i in range(30): a = math.radians(-215 + 250 * i / 29); p = P(math.cos(a) * 480, math.sin(a) * 490, -250 - 40 * (i % 2)); fill(w, p, P(math.cos(a) * 0.5, math.sin(a) * 0.5, -1), P(math.cos(a + 0.5), math.sin(a + 0.5), 0), (44, 14, 100), W.BLUE if i % 3 == 0 else DRESS, "he had torn it down to the middle", 446, 1130)
    hd(P(0, 690, -60), 172, P(0, -0.08, -1), GIRLS, SWORD, "she is big for her age", 1.6)                       # and she was big for her age
    tube(w, [P(0, 470, 0), P(0, 560, -20)], [110, 90], GIRLS, "she is big for her age", 13, 40)
    [fill(w, P(math.cos(q) * 178, 770 + 26 * math.sin(4 * q), -60 + math.sin(q) * 178), P(math.cos(q), 0.4, math.sin(q)), UP, (52, 16, 46), W.BLUE if i % 2 else DRESS, "she is big for her age", 446, 1130) for i, q in enumerate([math.tau * z / 20 for z in range(20)])]
    tube(w, [P(390, 390, -60), P(600, 360, -160), P(650, 580, -230)], [92, 84, 60], GIRLS, "there was one who did not run away", 13, 50, lambda t, k: DRESS if t < 0.3 else W.BLUE if (k + int(t * 9)) % 11 == 0 else GIRLS); ball(P(655, 640, -240), 66, GIRLS, "there was one who did not run away", 32, 13)
    tube(w, [P(-390, 390, -60), P(-590, 220, -200), P(-560, 0, -330)], [92, 84, 60], GIRLS, "there was one who did not run away", 13, 50, lambda t, k: DRESS if t < 0.3 else W.BLUE if (k + int(t * 9)) % 11 == 0 else GIRLS)
    for j in range(8): [fill(w, P(640 - 26 * j, 740 + 48 * j, -260) + P(22 * g, 10 * g, 0), P(0.3 * g, 0.1 * g, -1), P(-0.48, 0.88, 0), (44 - 3 * j, 16, 52), W.BLUE if g > 0 and j % 2 else SWORD, "right at the bottom there was a sword", 446, 1130) for g in (-1, 1)]
    rod(P(550, 670, -270), P(750, 745, -270), 36, W.BLUE, "right at the bottom there was a sword", 40, 2); tube(w, [P(655, 700, -250), P(690, 560, -250)], [22, 22], SWORD, "right at the bottom there was a sword", 7, 30)
    disc(P(-600, -60, -430), P(-0.15, 0.1, -1), 250, SWORD, "he had got the shield on her arm", 56, 17, lambda t: W.BLUE if 0.72 < t < 0.88 else DRESS if t < 0.15 else GIRLS if 0.35 < t < 0.5 else SWORD); ball(P(-606, -56, -470), 46, W.BLUE, "he had got the shield on her arm", 26, 12)
    for n in range(7):                                                        # and all of the girls ran away
        a = math.radians((-8, 24, 52, 128, 156, 190, 205)[n]); c = P(math.cos(a) * 880, -560 + 30 * (n % 2), math.sin(a) * 880) * (0.96 if n % 2 else 0.9); man(w, c, UP, W.unit(P(math.cos(a), 0, math.sin(a) - 0.6)), GIRLS if n % 2 else SWORD, 1.75, ((1.0, 2.3), (1.0, 2.0)), 0.7, part="all of the girls ran away"); [fill(w, c + UP * (150 - 40 * m) + P(math.cos(q) * (34 + 26 * m), 0, math.sin(q) * (34 + 26 * m)), P(math.cos(q), 0.5, math.sin(q)), UP, (44 + 12 * m, 12, 42), W.BLUE if (z + m) % 4 == 0 else DRESS if n % 2 else GIRLS, "all of the girls ran away", 446, 1130) for m in range(3) for z in range(7) for q in [math.tau * z / 7]]
    pd = P(430, -780, -620); man(w, pd, UP, W.unit(P(-0.6, 0.3, -0.4)), SWORD, 2.0, ((0.9, 1.4), (0.9, 1.4)), 0.2, hat=W.BLUE, part="he had come to the door with a tray")
    ty = pd + P(-170, 190, -130) ; [fill(w, ty + P(62 * x, 0, 58 * z), UP, X, (58, 14, 54), W.BLUE if (x + z) % 2 else SWORD, "he had come to the door with a tray", 446, 1130) for x in range(-2, 3) for z in range(-1, 2)]; [ball(ty + P(62 * x, 34, 40 * z), 19, d, "they all had a go at the beads", 13, 11) for x, z, d in ((-2, 0, GIRLS), (-1, 1, DRESS), (-1, -1, SWORD), (0, 0, GIRLS), (1, 1, W.BLUE), (1, -1, DRESS), (2, 0, GIRLS))]
    [ball(P(-150 + 44 * n, -830 + 60 * math.sin(n * 0.55), -560 - 40 * math.cos(n * 0.7)), 20, W.BLUE if n % 3 == 0 else GIRLS if n % 3 == 1 else SWORD, "they all had a go at the beads", 13, 11) for n in range(8)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she is big for her age", "right at the bottom there was a sword", "he had got the shield on her arm", "there was one who did not run away", "all of the girls ran away", "he had come to the door with a tray", "they all had a go at the beads")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "girl": eye([0, 160, -1950], [0, 40, 0], 74),
    "sword": eye([760, 900, -1150], [120, 420, -40], 70),
    "tray": eye([420, -560, -1600], [0, -200, 0], 78),
}
PARTS = {"nucleus": "Hearts", "membrane": "Horseshoes", "cytoplasm": ("Button", "even"), "sky": "Domes"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Space", 4), ("Poodle", "Charge", 4), ("Quetzal", "Time", 4), ("Lampris", "Mass", 4), ("Cassida", "Mass", 3))]
HIVES = []
