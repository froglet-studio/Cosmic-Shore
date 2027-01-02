"""She is asleep and she is washing her hands.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheisasleepandsheiswashing"
SEED = 3255
NAME = "The Doctor Wrote Down Everything She Said"
DESCRIPTION = "It is the middle of the night and she has come down the stairs in her nightie. And she has got a candle. She always has one by her, she told them to. And her eyes are open but she is asleep. And there is a doctor and a lady who looks after her, and they are hiding round the corner, and he has got a notebook. And she puts the candle down and she rubs her hands. She does it for a quarter of an hour. There is nothing on them. But she can see it, and she can smell it, and she says, all the perfumes in the world would not do it. And she says, who would have thought that the old man had so much in him. And the doctor stops writing. Because the king had come to stay, and he was ever so old, and in the morning he was dead, and everybody had said it was the men on the door. And there was a dagger as well, just hanging in the air. And there are three ladies out on the heath with a pot. And the wood is coming up the hill."
SUBJECT = "Lady Macbeth sleepwalking: Shakespeare's Macbeth, her two giant hands rubbing to wash out the damned spot by the light of her taper, the doctor and gentlewoman watching, the three witches with a cauldron, the floating dagger and Birnam Wood walking"
ORIGIN = {
    "maker": "a lady who said that it would be easy",
    "today": "it is a bit better on the left one",
    "needs": "all the perfumes in the world",
}
GOWN, NIGHT, FLAME = W.TEAMS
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
    def hand(c, fd, n, side, k, dom, part, tip, bend=0.75, sp=0.16, wrist=None, spot=None):      # a hand: fingers go along fd, the palm looks along n
        fd = W.unit(np.array(fd, float)); n = np.array(n, float); n = W.unit(n - fd * (n @ fd)); s = np.cross(fd, n) * side
        for q in W.fibonacci(int(120 * k)):
            p = c + (s * q[0] * 118 + fd * q[1] * 140 + n * q[2] * 44) * k; m = W.unit(s * q[0] / 118 + fd * q[1] / 140 + n * q[2] / 44)
            fill(w, p, m, W.unit(np.cross(m, s) + 0.01), (47, 17, 47), spot if spot is not None and q[2] > 0.1 and math.hypot(q[0] - 0.1, q[1]) < 0.42 else W.BLUE if abs(q[1] - 0.35) < 0.05 and q[2] > 0 else dom, part, 446, 1130)
        for i in range(4):
            u = i - 1.5; L = (205, 240, 225, 170)[i] * k; b0 = c + (fd * 128 + s * u * 58) * k; d0 = W.unit(fd + s * u * sp); pts = [b0]; d = d0
            for m in range(3): d = W.unit(d + n * bend * (0.35 + 0.5 * m) ); pts.append(pts[-1] + d * L / 3 * (1.1 - 0.1 * m))
            tube(w, pts, [33 * k, 30 * k, 27 * k, 22 * k], dom, part, 9, 40, lambda t, g: tip if t > 0.88 and g in (4, 5, 6) else W.BLUE if g == 0 and int(t * 12) % 4 == 3 else dom)
        b0 = c + (s * -96 - fd * 40) * k; tube(w, [b0, b0 + (s * -88 + fd * 70 + n * 30) * k, b0 + (s * -96 + fd * 160 + n * 84) * k], [38 * k, 32 * k, 25 * k], dom, part, 9, 40, lambda t, g: tip if t > 0.85 and g in (4, 5, 6) else dom)
        if wrist is not None: tube(w, [c - fd * 118 * k, c - fd * 240 * k + n * 6, *wrist[0]], [62 * k, 58 * k, *wrist[1]], wrist[2], part, 12, 50, lambda t, g: W.BLUE if t < 0.12 or g % 6 == 0 else wrist[2])
    for e in (-1, 1):                                                        # she rubs her hands
        hand(P(e * 500, -80, 230), P(-e * 0.18, 1, 0.06), P(-e * 0.95, 0, -0.62), e, 1.35, FLAME, "she rubs her hands and she does it for a quarter of an hour", W.BLUE, 0.62, 0.24, ([P(e * 640, -560, 150), P(e * 560, -860, 60)], [120, 190], GOWN), NIGHT if e > 0 else None)
    for m in range(9):                                                       # she has got a candle
        r = 150 + 5 * (m % 2); y = -505 - 52 * m; n = 16
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); dr = m < 2 + 5 * abs(math.sin(i * 2.4)); fill(w, v * (r + 14 * dr) + UP * y, v, UP, (math.tau * r / n * 0.95, 26 if dr else 17, 50), W.BLUE if dr else NIGHT, "she has always got a candle by her", 446, 1130)
    for m in range(4):
        r = 190 + 56 * m; n = round(math.tau * r / 58)
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (-975 + 13 * m * (m > 1)), UP - v * 0.3 * (m > 1), v, (math.tau * r / n * 0.94, 20, 54), W.BLUE if i % 6 == 0 else GOWN if m % 2 else NIGHT, "she has always got a candle by her", 446, 1130)
    for i in range(20):                                                      # and the flame of it
        a = math.tau * i / 20; v = P(math.cos(a), 0, math.sin(a))
        for m in range(8): t = m / 7; rr = 470 * math.sqrt(max(0, 1 - (0.42 + 0.62 * t) ** 2 * 0.9)); p = v * rr * (1 if i % 2 else 0.94) + UP * (330 + 460 * t); fill(w, p, v + UP * 0.6, UP * 1.2 - v, (30 + 26 * (1 - t), 14, 60), W.BLUE if (i + m) % 6 == 0 else FLAME, "it is only the candle", 446, 1130) if i % 2 == 0 or m < 5 else None
    for i in range(30):                                                      # she has come down the stairs
        a = 0.15 + 0.155 * i; R = 850; y = -760 + 46 * i; c = P(math.cos(a) * R, y, math.sin(a) * R)
        if np.linalg.norm(c) > 1040: R = math.sqrt(max(0, 1030 ** 2 - y * y)); c = P(math.cos(a) * R, y, math.sin(a) * R)
        if R < 380: break
        v = W.unit(P(c[0], 0, c[2])); t0 = np.cross(UP, v)
        for k in range(-2, 3): fill(w, c + v * 50 * k, UP, v, (120, 26, 47), W.BLUE if k == -2 else GOWN if i % 2 else NIGHT, "she has come down the stairs", 446, 1130)
        for k in range(3): fill(w, c - v * 116 + UP * (40 + 46 * k), v, UP, (14, 14, 42), W.BLUE if k == 2 else NIGHT, "she has come down the stairs", 446, 1130)
    for (a, dm, ht) in ((-0.95, NIGHT, W.BLUE), (-0.72, GOWN, FLAME)):       # and they are hiding round the corner
        c = P(math.cos(a) * 800, -640, math.sin(a) * 800); man(w, c, UP, W.unit(P(-math.cos(a), 0, -math.sin(a) - 0.4)), dm, 1.35, ((0.8, 0.9), (0.6, 1.1)), 0.05, hat=ht, part="there is a doctor and a lady and they are hiding")
        for i in range(-2, 3): fill(w, c + P(46 * i, -20, 0), UP, X, (44, 24, 120), NIGHT if i % 2 else W.BLUE, "there is a doctor and a lady and they are hiding", 446, 1130)
    nb = P(math.cos(-0.95) * 800 - 60, -470, math.sin(-0.95) * 800 - 50); [fill(w, nb + X * g * 26, P(g * 0.4, 0.8, -0.6), UP, (48, 13, 64), W.BLUE, "he has got a notebook and he is writing it down", 446, 1130) for g in (-1, 1)]
    dg = P(-60, 700, -430); d = W.unit(P(0.9, -0.42, -0.25))                 # and there was a dagger just hanging in the air
    for m in range(9): fill(w, dg + d * (44 * m - 60), W.unit(np.cross(d, P(0, 0.4, 1))), d, (52 * (1 - (m / 9.5) ** 2), 15, 42), W.BLUE if m % 3 == 2 else NIGHT, "there was a dagger as well", 446, 1130)
    for g in range(-2, 3): fill(w, dg - d * 90 + W.unit(np.cross(d, Z)) * 42 * g, Z, d, (38, 26, 26), FLAME, "there was a dagger as well", 446, 1130)
    for m in range(3): fill(w, dg - d * (124 + 40 * m), Z, d, (30, 28, 37), W.BLUE if m == 1 else FLAME, "there was a dagger as well", 446, 1130)
    pt = P(-520, -820, -330)                                                 # there are three ladies with a pot
    for m in range(4):
        r = (52, 78, 82, 66)[m]
        for i in range(12): a = math.tau * i / 12; v = P(math.cos(a), 0, math.sin(a)); fill(w, pt + v * r + UP * 36 * m, v, UP, (math.tau * r / 12 * 0.95, 16, 34), W.BLUE if m == 3 else NIGHT, "there are three ladies out on the heath with a pot", 446, 1130)
    for i in range(6): a = math.tau * i / 6; fill(w, pt + P(math.cos(a) * 40, -30, math.sin(a) * 40), P(math.cos(a), 0, math.sin(a)), UP, (24, 13, 56), FLAME, "there are three ladies out on the heath with a pot", 446, 1130)
    for n in range(3): a = 2.4 + 1.7 * n; c = pt + P(math.cos(a) * 165, -36, math.sin(a) * 165); man(w, c, UP, W.unit(pt - c + UP * 36), (GOWN, NIGHT, GOWN)[n], 1.15, ((0.9, 1.3), (0.9, 1.3)), 0.05, hat=NIGHT, part="there are three ladies out on the heath with a pot")
    for n in range(15):                                                      # and the wood is coming up the hill
        a = math.pi * (0.12 + 0.86 * n / 14); c = P(math.cos(a) * 760, -850, math.sin(a) * 700); c = c * min(1, 1040 / np.linalg.norm(c)); rod(c, c + UP * 150, 26, NIGHT, "the wood is coming up the hill", 48)
        for q in W.fibonacci(16): fill(w, c + UP * 200 + q * P(84, 92, 84), q, W.tangent_pair(q)[0], (54, 22, 54), W.BLUE if q[1] > 0.8 else GOWN, "the wood is coming up the hill", 446, 1130)
        for g in (-1, 1): fill(w, c + P(24 * g, -20, -10), Z, UP + X * 0.4 * g, (20, 20, 60), FLAME, "the wood is coming up the hill", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is only the candle", "there was a dagger as well", "he has got a notebook and he is writing it down", "there is a doctor and a lady and they are hiding", "there are three ladies out on the heath with a pot", "she rubs her hands and she does it for a quarter of an hour", "limb", "she has always got a candle by her", "the wood is coming up the hill", "she has come down the stairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "doctor": eye([760, -360, -1130], [260, -400, -200], 82),
    "witches": eye([-820, -420, -1010], [-300, -600, -200], 84),
    "hands": eye([-420, 460, -1130], [0, 40, 0], 92),
}
PARTS = {"nucleus": "Fourposter", "membrane": "Casements", "cytoplasm": ("Firefly", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Geococcyx", "Space", 4), ("Camel", "Mass", 2), ("Phrynosoma", "Time", 4), ("Upupa", "Charge", 4), ("Watusi", "Space", 2))]
HIVES = []
