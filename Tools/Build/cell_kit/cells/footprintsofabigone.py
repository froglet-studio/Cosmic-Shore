"""It is a dog and it is on fire but it is not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "footprintsofabigone"
SEED = 3161
NAME = "Somebody Had Painted It"
DESCRIPTION = "There was a man and he was running, and he was running on his tiptoes, and there was nothing behind him. That is what they thought. And the doctor said, I did see something, but I did not like to say. There were some footprints. And they said, were they a man's or a lady's? And he went all whispery. And it was a dog's. And it was as big as a calf and it was all lit up, and it had been after that family for two hundred years. And there was a bog there, and there was a pony that went in it, and it made a noise. And somebody pinched one boot. It was only one, and it was a new one, so they brought it back and they took an old one. And that was the clue! Because if it was a ghost then it would not need to smell a boot. And they waited in the fog. And the fog was coming down the hill and it got to the path before he did. And then it came out, and it had fire in its mouth and fire round its eyes. And even the detective was scared. And he shot it, and it made a howl, and he said, ghosts do not do that. And they put their hand on it and their hand was glowing. It was paint. It was just a big dog. And somebody had kept it in the bog on its own and not given it any dinner, and painted it. And I do not think that it was a bad dog. I think that it was a very hungry one."
SUBJECT = "The Hound of the Baskervilles, Sherlock Holmes, Grimpen Mire, phosphorus, moor, stolen boot, Dartmoor fog"
ORIGIN = {
    "maker": "somebody who wanted a house, and a tin of paint",
    "today": "it has just come out of the fog",
    "needs": "its dinner",
}
HOUND, FIRE, MOOR = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    A = P(545, 505, 560)                                                     # it was a very hungry one
    for i, q in enumerate(W.fibonacci(520)):
        if q[1] < 0.42 and not (q[2] > 0.30 and q[1] > -0.62):
            continue
        fill(w, q * A, q / A, UP - q * q[1] + X * 0.01, (58, 8, 62), W.BLUE if i % 17 == 0 else HOUND, "it was as big as a calf", 446, 1130)
    for i in range(27):                                                      # and it had fire in its mouth
        a = math.pi * (0.04 + 0.92 * i / 26)
        o = P(math.cos(a), 0, -math.sin(a))
        r = 470 + 120 * math.sin(a) ** 4
        for m in range(3):
            fill(w, o * r + UP * (232 + 44 * m), o + UP * 0.2 * m, P(-o[2], 0, o[0]), (52, 26, 40), HOUND, "it was as big as a calf", 446, 1130)
            fill(w, o * (r - 8) - UP * (250 + 44 * m), o - UP * 0.35 * m, P(-o[2], 0, o[0]), (52, 26, 40), W.BLUE if m == 0 else HOUND, "it was as big as a calf", 446, 1130)
        if i % 2:
            big = 1.9 if i in (7, 19) else 1.0
            for m in range(3):
                fill(w, o * (r + 4) + UP * (204 - 26 * big * m), o, UP, (34 - 10 * m, 24 - 6 * m, 25 * big), W.BLUE, "teeth", 446, 1130)
                fill(w, o * (r + 4) - UP * (222 - 24 * big * m), o, UP, (32 - 10 * m, 24 - 6 * m, 23 * big), W.BLUE, "teeth", 446, 1130)
    for m in range(5):
        for i in range(-3, 4):
            q = P(66 * i * (1 + 0.1 * m), -330 - 46 * m, -430 + 60 * m - 14 * abs(i))
            fill(w, q, P(0.18 * i, -0.8, -0.8), X, (60, 18, 56), HOUND if m else W.BLUE, "it was as big as a calf", 446, 1130)
    for i in range(12):                                                      # the nose
        g = math.tau * i / 12
        fill(w, P(92 * math.cos(g), 372 + 40 * math.sin(g), -604), P(0.5 * math.cos(g), 0.5 * math.sin(g), -1), P(-math.sin(g), math.cos(g), 0), (48, 24, 44), MOOR, "a nose", 446, 1130)
    fill(w, P(0, 378, -612), -Z, X, (56, 24, 90), MOOR, "a nose", 446, 1130)
    for e in (-1, 1):                                                        # and fire round its eyes
        ey = P(238 * e, 418, -470); n = W.unit(P(0.22 * e, 0.16, -0.96)); a1 = W.unit(np.cross(UP, n)); b1 = np.cross(n, a1)
        for i in range(7):
            g = math.tau * i / 7
            fill(w, ey + n * 24 + (a1 * math.cos(g) + b1 * math.sin(g)) * 30, n, -a1 * math.sin(g) + b1 * math.cos(g), (29, 26, 27), W.BLUE, "fire round its eyes", 446, 1130)
        for i in range(16):
            g = math.tau * i / 16
            v = a1 * math.cos(g) + b1 * math.sin(g)
            for m in range(3 if i % 2 else 2):
                fill(w, ey + n * (16 + 5 * m) + v * (68 + 36 * m) + UP * 10 * m, n, v + UP * 0.35, (27 - 7 * m, 40, 34), W.BLUE if m == 2 else FIRE, "fire round its eyes", 446, 1130)
        for m in range(8):                                                   # ears
            hw = 1 - m / 8.6
            for i in range(-2, 3):
                q = P(e * (440 + 32 * m), 470 + 52 * m, -110 + 14 * m) + W.unit(P(1, -0.45 * e, 0)) * 58 * i * hw
                fill(w, q, P(0.1 * e, 0.15, -1), P(0.5 * e, 1, 0), (56 * hw + 4, 34, 50), FIRE if abs(i) < 2 and m < 5 else (W.BLUE if m == 7 else HOUND), "it was as big as a calf", 446, 1130)
        for m in range(6):                                                   # and it frowned
            fill(w, P(e * (70 + 62 * m), 440 + 27 * m, -462 + 12 * m), P(0.1 * e, 0.3, -1), P(e, 0.44, 0), (62, 30, 60), HOUND, "it was as big as a calf", 446, 1130)
        tube(w, [P(500 * e, -260, 60), P(560 * e, -480, -120), P(500 * e, -700, -330), P(480 * e, -820, -470)], [150, 104, 74, 70], HOUND, "it was as big as a calf", 13, 50, lambda t, g: W.BLUE if t > 2.7 else HOUND)
        for k in range(-1, 2):
            for m in range(2):
                fill(w, P((480 + 62 * k) * e, -838 - 14 * m, -560 - 44 * m), UP - Z * 0.4, Z, (46 - 14 * m, 34, 46), W.BLUE if m else HOUND, "it was as big as a calf", 446, 1130)
        for i in range(17):                                                  # it was all lit up
            t = i / 16
            q = P(e * (596 - 40 * t), 300 - 640 * t, 40 - 60 * t)
            for m in range(3):
                fill(w, q + P(e * (24 + 40 * m), 40 * m, -10 * (i % 3)), P(0, 0.2, -1), P(e, 1.0 + 0.4 * math.sin(i * 2), 0), (36 - 8 * m, 54, 50), W.BLUE if m == 2 else FIRE, "it was all lit up", 446, 1130)
    c = P(60, -850, -640)                                                    # he was running on his tiptoes
    man(w, c, W.unit(P(0.15, 1, -0.25)), W.unit(P(0.45, 0, -0.9)), FIRE, 1.25, ((1.2, 0.9), (0.9, 1.3)), 0.95, hat=W.BLUE, part="he was running")
    c = P(-800, -560, -330); f = W.unit(P(0.75, 0, -0.35)); s = np.cross(UP, f)                    # and even the detective was scared
    for i in range(-2, 3):
        for k in range(-2, 3):
            for j in range(4):
                if j == 0 or abs(i) == 2 or abs(k) == 2:
                    fill(w, c + P(54 * i, -34 - 56 * j, 54 * k), UP if j == 0 else P(i, 0.2, k), X if j == 0 else UP, (50, 34, 52), W.BLUE if (i + k + j) % 5 == 0 else MOOR, "a rock to wait behind", 446, 1130)
    man(w, c, UP, f, MOOR, 1.75, ((1.3, 0.35), (1.3, 0.35)), 0.2, part="the detective was scared")
    hc = c + UP * 1.75 * 200
    for i in range(12):
        g = math.tau * i / 12
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hc + v * 40 + UP * 20, UP + v * 0.6, v, (26, 13, 44), W.BLUE if i % 3 == 0 else MOOR, "the detective was scared", 446, 1130)
    for e in (-1, 1):
        for m in range(3):
            fill(w, hc + f * e * (62 + 24 * m) + UP * (6 - 5 * m), UP, f, (54 - 14 * m, 13, 23), MOOR, "the detective was scared", 446, 1130)
    bt = P(760, -770, -330); d = W.unit(P(-0.5, 0, -0.85)); b = np.cross(UP, d)                  # somebody pinched one boot
    tube(w, [bt + UP * 0, bt + UP * 130, bt + UP * 270], [82, 74, 92], MOOR, "one boot", 13, 45, lambda t, g: W.BLUE if t > 1.65 or t < 0.2 else MOOR)
    tube(w, [bt + UP * 10, bt + d * 110 - UP * 14, bt + d * 220 - UP * 26], [78, 66, 50], MOOR, "one boot", 11, 42, lambda t, g: W.BLUE if t > 1.7 else MOOR)
    for i in range(5):
        fill(w, bt + d * (40 - 4 * i) * 2 + UP * (80 + 42 * i), d + UP * 0.4, b, (15, 13, 92), FIRE if i % 2 else W.BLUE, "one boot", 446, 1130)
    for k in range(6):                                                       # there were some footprints
        q = P(-330 + 118 * k, -862, -560 - 60 * (k % 2) + 6 * k * k)
        for i in range(5):
            g = math.tau * i / 5
            fill(w, q + P(math.cos(g), 0, math.sin(g)) * 22, UP, P(-math.sin(g), 0, math.cos(g)), (28, 14, 26), W.BLUE, "it was a dog's", 446, 1130)
        for i in range(4):
            fill(w, q + P(-48 + 32 * i, 0, -58 + 9 * abs(i - 1.5) * 2), UP, Z, (22, 14, 32), W.BLUE, "it was a dog's", 446, 1130)
    for k in range(110):                                                     # and the fog was coming down the hill
        a = k * W.GOLDEN; t = (k * 0.7549) % 1
        q = P(math.cos(a) * (620 + 330 * t), -560 + 380 * ((k * 0.5698) % 1) - 200 * t, abs(math.sin(a)) * (520 + 300 * t) + 130)
        if np.linalg.norm(q) < 1080:
            fill(w, q, UP + 0.2 * P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (74, 28, 170), MOOR if k % 3 == 0 else W.BLUE, "the fog was coming down", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            q[1] = -905 + 18 * math.sin(q[0] / 120 + q[2] / 90)
            if np.linalg.norm(q) < 1110 and (i * 3 + k * k) % 5:
                fill(w, q, UP, X, (59, 15, 59), W.BLUE if (i + 4 * k) % 12 == 0 else MOOR, "there was a bog", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fire round its eyes", "teeth", "a nose", "he was running", "the detective was scared", "limb", "one boot", "it was a dog's", "it was all lit up", "it was as big as a calf", "a rock to wait behind", "the fog was coming down", "there was a bog")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "eyes": eye([120, 560, -1160], [0, 400, -360], 84),
    "man": eye([260, -560, -1260], [-60, -600, -480], 90),
    "side": eye([-1060, 160, -520], [0, 0, 0], 100),
}
PARTS = {"nucleus": "Gargoyle", "membrane": "Firestation", "cytoplasm": ("Ghost", "even"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Lemur", "Mass", 3), ("VelvetWorm", "Time", 4), ("Spoonwing", "Space", 4), ("Hobby", "Time", 3))]
HIVES = []
