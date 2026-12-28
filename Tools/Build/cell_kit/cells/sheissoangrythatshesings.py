"""That is the moon and she is standing in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheissoangrythatshesings"
SEED = 3249
NAME = "She Is So Cross That She Goes Up to the Top F"
DESCRIPTION = "There was a prince and a snake was after him, and three ladies killed it, and he had fainted. And when he woke up there was a man there, and he was covered in feathers, and he catches birds, and he said that he had done it. So they put a padlock on his mouth. And then it thundered and she came. She is the queen of the night and she stands on the moon, and she has got all of the stars behind her in rows. And she wants her daughter back. And they gave the prince a flute and they gave the bird man some bells, and if you play the bells everybody has to dance, even if they came to tie you up. And in the second half she is really angry. And she goes right up to the top and she does it four times, and it goes ha ha ha ha ha ha ha ha ha, like a bird that is going to kill you. And the bird man does not want to be good or clever. He just wants a wife. And he gets one, and she has got feathers as well."
SUBJECT = "The Magic Flute by Mozart: the Queen of the Night standing in the crescent moon under a dome of stars, Papageno the birdcatcher with his cage and magic bells, Tamino with the flute and the serpent"
ORIGIN = {
    "maker": "a lady who wants her daughter back",
    "today": "she has just done the top one again",
    "needs": "a bird man, or some bells",
}
STAR, GOWN, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(64):                                                      # she stands on the moon
        a = -math.pi / 2 + (i - 31.5) / 31.5 * 2.35; th = 250 * math.cos((i - 31.5) / 31.5 * math.pi / 2) ** 0.8 + 16; v = P(math.cos(a), math.sin(a), 0); n = max(1, round(th / 62))
        for k in range(n):
            for s in (-1, 1): fill(w, v * (470 + th * (k + 0.5) / n) + Z * s * (28 + 34 * math.sin(math.pi * (k + 0.5) / n)), Z * s + v * 0.7 * ((k + 0.5) / n - 0.5) * 2, P(-v[1], v[0], 0), (th / n * 0.94, 20, 62 + 22 * (k + 0.5) / n), W.BLUE if (i * 5 + k * 3) % 11 == 0 else STAR, "she stands on the moon", 446, 1130)
        fill(w, v * (470 + th + 8), v, P(-v[1], v[0], 0), (66, 18, 62 + 24 * th / 250), W.BLUE if i % 4 == 0 else STAR, "she stands on the moon", 446, 1130)
    for r in range(13):                                                      # she has got all of the stars behind her in rows
        a = math.pi * r / 12
        for m in range(9):
            b = 0.10 + 1.42 * m / 8; q = P(math.cos(a) * math.cos(b), math.sin(a) * 0.98 * math.cos(b) + 0.0, math.sin(b)) * 1010
            if q[1] < -120 or (m == 8 and r % 3): continue
            t1, t2 = W.tangent_pair(W.unit(q)); sz = 1.35 - 0.09 * m
            for g in range(5): c = math.tau * g / 5 + 0.3; v = t1 * math.cos(c) + t2 * math.sin(c); fill(w, q + v * 26 * sz, W.unit(q), v, (24 * sz, 14, 50 * sz), W.BLUE if (r + m) % 4 == 0 else STAR if (r + m) % 2 else NIGHT, "she has got all of the stars behind her in rows", 446, 1130)
            if m < 7: b2 = b + 0.089; q2 = P(math.cos(a) * math.cos(b2), math.sin(a) * 0.98 * math.cos(b2), math.sin(b2)) * 1010; fill(w, q2, W.unit(q2), W.unit(q2 - q), (13, 13, 66), NIGHT, "she has got all of the stars behind her in rows", 446, 1130)
    c = P(0, -520, -560); f = -Z                                             # she is the queen of the night
    for m in range(9):
        r = 48 + 27 * m; n = max(9, round(math.tau * r / 50))
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = c + v * r + UP * (130 - 44 * m + 13 * math.sin(4 * a) * m / 8); fill(w, p, v + UP * 0.5, UP - v * 0.5, (math.tau * r / n * 0.98, 16, 50), W.BLUE if m == 8 else STAR if (i * 3 + m * 4) % 13 == 0 else GOWN, "she is the queen of the night", 446, 1130) if np.linalg.norm(p) > 465 else None
    fill(w, c + UP * 172, f, UP, (90, 54, 76), GOWN, "she is the queen of the night", 446, 1130); h = c + UP * 262 - Z * 20; ball(h, (44, 50, 44), W.BLUE, "she is the queen of the night", 22, 13)
    fill(w, h + P(0, -16, -50), -Z, UP, (24, 14, 34), NIGHT, "she goes right up to the top", 446, 1130)      # and she is singing
    for g in (-1, 1): fill(w, h + P(17 * g, 13, -48), -Z, X, (13, 13, 15), NIGHT, "she goes right up to the top", 446, 1130); T.limb(w, [c + P(48 * g, 196, 0), c + P(140 * g, 232, -36), c + P(214 * g, 320, -40)], 20, GOWN, 34); fill(w, c + P(232 * g, 356, -44), -Z, UP + X * g * 0.4, (28, 15, 50), W.BLUE, "she is the queen of the night", 446, 1130)
    for i in range(15):                                                      # with a crown of them
        a = math.pi * (0.02 + 0.96 * i / 14); v = P(math.cos(a), math.sin(a), 0); L = 3 if i % 2 == 0 else 2
        for k in range(L): fill(w, h + v * (66 + 42 * k), -Z, v, (13, 13, 40), W.BLUE if k == L - 1 else STAR, "she is the queen of the night", 446, 1130)
    for i in range(23):                                                      # ha ha ha ha ha ha ha ha ha
        t = i / 22; p = P(90 + 610 * t, -240 + 760 * t + 60 * math.sin(6 * math.pi * t), -640 + 190 * t); p = p * max(1, 560 / np.linalg.norm(p)); ball(p, 20, NIGHT if i % 3 else W.BLUE, "she goes right up to the top and she does it four times", 11, 13); fill(w, p + P(17, 46, 0), -Z, UP, (13, 13, 66), NIGHT, "she goes right up to the top and she does it four times", 446, 1130)
        if i % 3 < 2 and i < 22: fill(w, p + P(32, 84, 0), -Z, X + UP * 0.8, (13, 13, 40), NIGHT, "she goes right up to the top and she does it four times", 446, 1130)
    pg = P(-520, -820, -470); f = W.unit(P(0.5, 0, -0.7)); s = np.cross(UP, f)      # he was covered in feathers and he catches birds
    man(w, pg, UP, f, NIGHT, 1.75, ((0.7, 1.0), (0.7, 0.9)), 0.15, hat=None, part="he was covered in feathers and he catches birds")
    for m in range(5):
        for i in range(10): a = math.tau * (i + 0.5 * (m % 2)) / 10; v = f * math.cos(a) + s * math.sin(a); fill(w, pg + v * (72 + 5 * m) + UP * (270 - 44 * m), v - UP * 0.4, -UP + v * 0.4, (46, 13, 58), (NIGHT, STAR, W.BLUE, GOWN)[(i + m) % 4], "he was covered in feathers and he catches birds", 446, 1130)
    for i in range(7): fill(w, pg + UP * (346 + 24 * abs(i - 3) * -1 + 80) + s * 16 * (i - 3), f, UP + s * 0.3 * (i - 3), (15, 13, 76), (STAR, NIGHT, GOWN)[i % 3], "he was covered in feathers and he catches birds", 446, 1130)
    cg = pg - f * 130 + UP * 210                                             # with a cage on his back
    for i in range(14): a = math.tau * i / 14; v = P(math.cos(a), 0, math.sin(a)); [fill(w, cg + v * 84 + UP * (52 * m - 60), v, UP, (13, 13, 50), STAR, "he was covered in feathers and he catches birds", 446, 1130) for m in range(3)]
    for m in (-1, 1): fill(w, cg + UP * (88 * m - 6), UP, X, (150, 17, 150), W.BLUE if m > 0 else STAR, "he was covered in feathers and he catches birds", 446, 1130)
    for i in range(5): q = pg + f * 190 + UP * 250 + s * (30 * i - 60); fill(w, q, UP, f, (24, 26, 24), STAR if i % 2 else W.BLUE, "they gave the bird man some bells", 446, 1130)
    sn = [P(780, -330, -330), P(880, -560, -60), P(700, -760, 150), P(480, -800, -170), P(640, -760, -500), P(420, -690, -690)]
    tube(w, sn, [24, 60, 72, 74, 66, 50], NIGHT, "a snake was after him", 11, 48, lambda t, g: W.BLUE if g % 5 == 0 else GOWN if int(t * 6) % 3 == 0 else NIGHT)      # a snake was after him
    hs = P(370, -650, -740); ball(hs, (54, 40, 60), NIGHT, "a snake was after him", 26, 13); [ball(hs + P(24 * g, 28, -46), 13, STAR, "a snake was after him", 9, 13) for g in (-1, 1)]; fill(w, hs + P(-20, -14, -84), UP, P(-0.3, 0, -1), (13, 13, 54), GOWN, "a snake was after him", 446, 1130)
    for n in range(3):                                                       # three ladies killed it
        q = P(640 + 120 * n, -360 + 30 * n, -420 + 130 * n); q = q * min(1, 960 / np.linalg.norm(q)); man(w, q, UP, W.unit(P(-0.6, -0.0, -0.4)), GOWN, 1.05, ((0.7, 1.2), (0.6, 1.0)), 0.1, hat=STAR, part="three ladies killed it"); fill(w, q - UP * 14, UP, X, (110, 20, 110), NIGHT, "three ladies killed it", 446, 1130)
    man(w, P(200, -830, -600), UP, W.unit(P(0.1, 0, -1)), STAR, 1.25, ((0.8, 1.1), (0.8, 1.0)), 0.1, hat=GOWN, part="they gave the prince a flute"); rod(P(150, -590, -700), P(320, -580, -690), 17, W.BLUE, "they gave the prince a flute", 42)
    for i in range(-13, 14):
        for k in range(-13, 14):
            p = P(68 * i, -900 + 24 * math.sin(i * 0.9) * math.cos(k * 0.8), 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 20, 64), W.BLUE if (i + 2 * k) % 7 == 0 else GOWN if (i + k) % 2 else NIGHT, "and then it thundered", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she goes right up to the top", "she is the queen of the night", "they gave the bird man some bells", "he was covered in feathers and he catches birds", "three ladies killed it", "they gave the prince a flute", "a snake was after him", "limb", "she goes right up to the top and she does it four times", "she stands on the moon", "she has got all of the stars behind her in rows", "and then it thundered")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([160, -260, -1300], [20, -340, -400], 76),
    "bird": eye([-900, -420, -1000], [-260, -500, -260], 84),
    "snake": eye([1020, -360, -760], [300, -420, -160], 90),
}
PARTS = {"nucleus": "Moonlander", "membrane": "Score", "cytoplasm": ("Star", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caligo", "Time", 4), ("Opabinia", "Space", 4), ("Agapornis", "Charge", 4), ("Comet", "Time", 4), ("Paradisaea", "Mass", 4))]
HIVES = []
