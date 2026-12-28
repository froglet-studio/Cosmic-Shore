"""He is under the balcony telling somebody else what to say.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shethoughtitwastheotherone"
SEED = 3234
NAME = "He Did All the Words and He Was in the Bushes"
DESCRIPTION = "He had got a very big nose. It was so big that it came round the corner before he did. And if you said anything about it he would fight you, and he would make up a poem at the same time, and on the last line he got you. He could do a hundred people at once. And there was a girl and he loved her, and he thought, she would laugh at my nose. And there was another man and she liked him, he was handsome, but when he talked to her he could not think of anything. So he said, I will do the words and you can do the face. And he wrote all of the letters. And one night he was in the bushes under her balcony, and he was whispering what to say, and then he just did it himself, because it was dark. And she said, come up. And it was the other one who climbed up and got the kiss. And he did not tell her for fifteen years."
SUBJECT = "Cyrano de Bergerac by Edmond Rostand: the swordsman and poet with the enormous nose, whispering from the dark under Roxane's balcony while handsome Christian climbs up for the kiss"
ORIGIN = {
    "maker": "a man who could do a poem and a fight at once",
    "today": "he is still in the bushes",
    "needs": "somebody to say it to",
}
NOSE, CLOAK, GARDEN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(350):                                                     # he had got a very big nose
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 350; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.30 and math.hypot(q[0] / 0.84, (q[1] - 0.05) / 0.74) < 1: continue
        hr = q[0] < -0.35 or q[2] > 0.55
        fill(w, q * 515, q, UP - q * q[1], (70, 19, 72), W.BLUE if i % 11 == 0 else CLOAK if hr else NOSE, "he was in the bushes", 446, 1130)
    ax = [P(430, 60, -210), P(640, 60, -270), P(840, 30, -310), P(985, -50, -330)]      # it came round the corner before he did
    tube(w, ax, [196, 172, 150, 92], NOSE, "it was so big that it came round the corner before he did", 17, 46, lambda t, g: W.BLUE if g % 6 == 0 else NOSE)
    for i in range(30):
        g = i * W.GOLDEN; y = 1 - (i + 0.5) / 30; r = math.sqrt(1 - y * y); q = X * y + UP * math.cos(g) * r + Z * math.sin(g) * r; p = P(985, -50, -330) + q * 92
        if np.linalg.norm(p) < 1112: fill(w, p, q, W.tangent_pair(q)[0], (42, 16, 42), W.BLUE if i == 3 else NOSE, "it was so big that it came round the corner before he did", 446, 1130)
    for g in (-1, 1):
        for i in range(8): a = math.tau * i / 8; fill(w, P(760 + math.cos(a) * 44, -140, -300 + 70 * g + math.sin(a) * 30), UP, P(-math.sin(a), 0, math.cos(a)), (15, 15, 30), CLOAK, "it was so big that it came round the corner before he did", 446, 1130)
    for i in range(7): fill(w, P(300 - 34 * i + 130, 262 + 20 * math.sin(i * 0.5), -396 - 5 * i), -Z, X, (24, 24, 32), CLOAK if i % 3 else W.BLUE, "and if you said anything he would fight you", 446, 1130)
    for e in (-1, 1):                                                        # moustache
        for m in range(7): fill(w, P(330 + e * 28 * m, -240 - 14 * m + 5 * m * m, -400 + 6 * m), -Z, X + UP * (0.7 * (m - 3) / 3) * e, (30 - 3 * m, 24, 30), CLOAK, "and if you said anything he would fight you", 446, 1130)
    for m in range(5): fill(w, P(330, -330 - 40 * m, -330 + 10 * m), -Z, UP, (54 - 9 * m, 22, 38), CLOAK if m % 2 else W.BLUE, "and if you said anything he would fight you", 446, 1130)
    tl = W.unit(P(-0.30, 1, 0.16)); hx = W.unit(np.cross(Z, tl)) * -1; hz = np.cross(hx, tl)      # a hat with a feather
    hc = P(-60, 520, 40)
    for m in range(4):
        r = 360 + 72 * m; n = round(math.tau * r / 72)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = hx * math.cos(a) + hz * math.sin(a); up = 0.55 * m * max(0, -math.cos(a)); p = hc + v * r + tl * (30 + 46 * up)
            if 500 < np.linalg.norm(p) < 1112: fill(w, p, tl - v * 0.5 * up, v, (math.tau * r / n * 0.92, 18, 68), W.BLUE if m == 3 else CLOAK if (i + m) % 8 else GARDEN, "he had a hat with a feather in it", 446, 1130)
    for m in range(5):
        r = 270 - 13 * m; n = round(math.tau * r / 66)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = hx * math.cos(a) + hz * math.sin(a); fill(w, hc + v * r + tl * (74 + 58 * m), v, tl, (math.tau * r / n * 0.92, 18, 55), GARDEN if m == 0 else W.BLUE if (i + m) % 7 == 0 else CLOAK, "he had a hat with a feather in it", 446, 1130)
    fs = [hc + hx * 240 + tl * 120, hc + hx * 60 + tl * 400 - Z * 160, hc - hx * 360 + tl * 380 - Z * 200, hc - hx * 660 + tl * 130 - Z * 160]
    for i in range(30):
        t = i / 29 * 3; j = min(2, int(t)); u = t - j; p = fs[j] * (1 - u) + fs[j + 1] * u; d = W.unit(fs[j + 1] - fs[j]); L = 60 + 90 * math.sin(math.pi * min(1, i / 26))
        for g in (-1, 1):
            q = p + UP * g * L * 0.5 - d * 20 * g; n1 = np.linalg.norm(q)
            if 540 < n1 < 1112: fill(w, q, -Z, UP * g - d * 0.5, (30, 13, L), W.BLUE if i % 4 == 0 else GARDEN, "he had a hat with a feather in it", 446, 1130)
    for m in range(7):                                                       # a cloak and a ruff
        r = 330 + 62 * m; y = -480 - 56 * m; n = round(math.tau * r / 80)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r * 1.05, y, v[2] * r * 0.9)
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.8, UP - v * 0.8, (math.tau * r / n * 0.96, 20, 74), W.BLUE if m == 0 or (i + m) % 7 == 0 else CLOAK, "he was in the bushes", 446, 1130)
    for n in range(17):                                                      # and he was in the bushes
        a = -math.pi * (0.02 + 0.96 * n / 16); c = P(math.cos(a) * 800, -690 - 60 * (n % 3), math.sin(a) * 740)
        if n in (12, 13): continue
        ball(c, (108, 92, 96), GARDEN, "he was in the bushes", 42, 14, lambda q: W.BLUE if q[1] > 0.75 else NOSE if (round(9 * q[0]) + round(7 * q[1])) % 6 == 0 else GARDEN, keep=lambda q: q[1] > -0.5)
    b = P(-820, 60, -260)                                                    # and there was a balcony
    for i in range(-3, 4):
        for k in range(3): fill(w, b + P(62 * i, -20, 62 * k - 60), UP, X, (59, 34, 59), W.BLUE if (i + k) % 3 == 0 else GARDEN, "there was a girl and she was on the balcony", 446, 1130) if np.linalg.norm(b + P(62 * i, -20, 62 * k - 60)) < 1112 and np.linalg.norm(b + P(62 * i, -20, 62 * k - 60)) > 560 else None
    for i in range(-5, 6):
        p = b + P(36 * i, 50, -90); 
        if np.linalg.norm(p) < 1112: fill(w, p, -Z, UP, (15, 15, 92), W.BLUE if i % 2 else GARDEN, "there was a girl and she was on the balcony", 446, 1130); fill(w, p + UP * 58, UP, X, (30, 18, 33), GARDEN, "there was a girl and she was on the balcony", 446, 1130)
    man(w, b + P(20, 4, -10), UP, W.unit(P(0.5, 0, -0.8)), W.BLUE, 1.25, ((0.7, 0.8), (0.4, 1.0)), 0.0, hat=NOSE, part="there was a girl and she was on the balcony")
    for g in (-1, 1): rod(P(-760 + 40 * g, -760, -540), P(-740 + 36 * g, 20, -400), 18, GARDEN, "it was the other one who climbed up and got the kiss", 48)
    for i in range(12): fill(w, P(-758 + 1.6 * i, -730 + 62 * i, -535 + 11 * i), -Z, X, (18, 18, 60), W.BLUE if i % 3 == 0 else GARDEN, "it was the other one who climbed up and got the kiss", 446, 1130)
    man(w, P(-752, -330, -520), UP, Z, NOSE, 1.05, ((0.6, 1.4), (0.6, 1.2)), 0.35, hat=CLOAK, part="it was the other one who climbed up and got the kiss")
    for i in range(9):                                                       # he wrote all of the letters
        p = P(180 + 74 * i, -430 + 60 * math.sin(1.3 * i) - 6 * i, -560 + 12 * i); d = W.unit(P(1, 0.4 * math.sin(2 * i), 0.3)); n = W.unit(np.cross(d, UP) + UP * 0.4)
        fill(w, p, n, d, (44, 13, 66), W.BLUE, "he wrote all of the letters", 446, 1130); fill(w, p - n * 16 if n[2] > 0 else p + n * 16, n, d, (15, 13, 15), CLOAK, "he wrote all of the letters", 446, 1130)
    sw = P(520, -640, -620); rod(sw, sw + P(330, 260, -60), 17, W.BLUE, "on the last line he got you", 50); 
    for i in range(10): a = math.tau * i / 10; fill(w, sw + P(math.cos(a) * 34 - 10, math.cos(a) * -40, math.sin(a) * 50), P(0.8, 0.6, 0), P(0, 0.5 * math.cos(a), -math.sin(a)), (22, 14, 30), NOSE, "on the last line he got you", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a girl and she was on the balcony", "it was the other one who climbed up and got the kiss", "he wrote all of the letters", "limb", "on the last line he got you", "and if you said anything he would fight you", "it was so big that it came round the corner before he did", "he had a hat with a feather in it", "he was in the bushes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "balcony": eye([-420, -160, -1290], [-420, -160, -300], 84),
    "nose": eye([1010, 420, -780], [340, 40, -150], 88),
    "back": eye([-460, 300, 1200], [0, 60, 0], 98),
}
PARTS = {"nucleus": "Posy", "membrane": "Script", "cytoplasm": ("Quill", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lemur", "Mass", 3), ("Manis", "Time", 4), ("MoonMoth", "Charge", 4), ("Vipera", "Space", 4), ("Dimetrodon", "Charge", 2))]
HIVES = []
