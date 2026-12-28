"""It is a dog and it is his birthday, nearly.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thecotwasupsidedown"
SEED = 3192
NAME = "He Was So Pleased to See Him"
DESCRIPTION = "He was the best dog that he had. And they were all going hunting and he blew the horn and he did not come. And he went without him. And when he got home then he came running, and he was wagging, and he was all over red. It was all round his mouth. And there was a baby. And the cot was upside down, and the blankets were everywhere, and he could not see the baby anywhere. And he did not stop. He had got a sword, and he did not stop. And then it went quiet, and then there was a noise. It was a little noise, and it was coming from under the cot. And he picked it up. And the baby was fine, he was only hungry. And there was a wolf next to him, a massive one, and it was dead. And that was whose it was. And he never smiled again, it says so on the stone. He made him a big grave with stones round it, and there is a village now and it is called after him. And people go and they put biscuits. And there was some milk on the floor and I shouted at Monty. And it was not Monty."
SUBJECT = "Gelert the faithful hound of Llywelyn, overturned cradle, dead wolf, Beddgelert grave"
ORIGIN = {
    "maker": "an empty room, and a noise in it",
    "today": "he is so pleased to see him",
    "needs": "him to look under the cot first",
}
HOUND, COT, WOLF = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for m in range(15):                                                      # the cot was upside down
        t = m / 14
        y = -330 + 820 * t
        rx = 560 * (1 - 0.18 * t) if t < 0.8 else 560 * 0.82 * math.cos((t - 0.8) / 0.2 * 1.2)
        rz = rx * 0.90
        n = max(8, round(math.tau * rx / 82))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            q = P(math.cos(a) * rx, y, math.sin(a) * rz)
            if t < 0.74 and m not in (0, 9) and (i % 2 if m % 2 == 0 else True) and math.sin(a) < 0.55:
                continue
            if 465 < np.linalg.norm(q) < 1112:
                fill(w, q, P(math.cos(a), 0.1 if t < 0.8 else 1.4, math.sin(a)), UP if t < 0.8 else P(-math.sin(a), 0, math.cos(a)), (76, 9, 56) if t < 0.8 else (54, 16, 74), W.BLUE if m in (0, 9) and i % 2 else COT, "the cot was upside down", 446, 1130)
    for i in range(22):                                                      # it had got bars
        a = math.tau * i / 22
        if math.sin(a) < 0.6:
            for m in range(11):
                rx = 575 * (1 - 0.18 * m / 14)
                q = P(math.cos(a) * rx, -300 + 58 * m, math.sin(a) * rx * 0.9)
                fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (30, 13, 55), W.BLUE if m % 3 == 2 else COT, "it had got bars", 446, 1130)
    for e in (-1, 1):                                                        # and its rockers were in the air
        for i in range(19):
            a = 0.10 + (math.pi - 0.20) * i / 18
            q = P(360 * e, 330 + 520 * math.sin(a) * 0.95, 560 * math.cos(a) * 0.9)
            q = P(360 * e, 1000 - 420 * (1 - math.sin(a)), 470 * math.cos(a))
            if np.linalg.norm(q) < 1112:
                fill(w, q, P(0, math.sin(a), math.cos(a)), P(0, math.cos(a), -math.sin(a)), (62, 11, 78), W.BLUE if i % 2 == 0 else COT, "its rockers were in the air", 446, 1130)
        for z in (-260, 260):
            rod(P(330 * e, 560, z), P(350 * e, 860, z), 36, COT, "its rockers were in the air", 46)
    c = P(560, -830, -330); f = W.unit(P(-0.62, 0.0, -0.78)); s = np.cross(UP, f)  # he was the best dog that he had
    beast(w, c, UP, f, HOUND, 2.5, legs=92, neck=(44, 70), ears=30, nose=56, tail=((-30, 40), (-6, 120)), horns=None, trim=W.BLUE, part="he was so pleased to see him", head_turn=0.5)
    for i in range(26):
        a = i * W.GOLDEN; t = (i + 0.5) / 26
        q = c + UP * (228 + 30 * math.sin(a)) + f * (110 - 230 * t) + s * 84 * (1 if i % 2 else -1) * (0.8 + 0.2 * math.cos(a))
        if np.linalg.norm(q) < 1112:
            fill(w, q, s * (1 if i % 2 else -1) + UP * 0.4, -f + UP * 0.2, (46, 13, 62), W.BLUE if i % 4 == 0 else HOUND, "he was so pleased to see him", 446, 1130)
    wf = P(-430, -830, -430); d = W.unit(P(0.85, 0, -0.42)); n = np.cross(UP, d)      # and there was a wolf next to him
    tube(w, [wf - d * 330, wf - d * 180 + UP * 40, wf + UP * 60, wf + d * 180 + UP * 40, wf + d * 300 + UP * 10], [70, 140, 160, 130, 92], WOLF, "there was a wolf and it was dead", 13, 48, lambda t, g: W.BLUE if g % 6 == 1 else WOLF)
    h = wf + d * 390 - UP * 10
    ball(h, (96, 80, 92), WOLF, "there was a wolf and it was dead", 36, 14)
    for i in range(4):
        fill(w, h + d * (92 + 36 * i) + UP * 16, UP, d, (72 - 11 * i, 40, 34), W.BLUE if i == 3 else WOLF, "there was a wolf and it was dead", 446, 1130)
        fill(w, h + d * (82 + 34 * i) - UP * 44 - n * 16, UP, d, (58 - 9 * i, 22, 32), WOLF, "there was a wolf and it was dead", 446, 1130)
        for e in (-1, 1):
            fill(w, h + d * (92 + 32 * i) - UP * 14 + n * e * (30 - 5 * i), d, UP, (13, 13, 28), W.BLUE, "there was a wolf and it was dead", 446, 1130)
    for e in (-1, 1):
        fill(w, h - d * 20 + UP * 92 + n * 46 * e, d, UP, (42, 18, 66), WOLF, "there was a wolf and it was dead", 446, 1130)
        fill(w, h + d * 52 + n * 76 * e + UP * 30, n * e, d, (13, 24, 40), HOUND, "there was a wolf and it was dead", 446, 1130)
    for x in (-230, -130, 130, 220):
        T.limb(w, [wf + d * x + n * -90 + UP * 40, wf + d * (x + 40) - n * 200 + UP * 10, wf + d * (x + 70) - n * 290 - UP * 20], 34, WOLF, 42)
    for i in range(7):
        fill(w, wf - d * (360 + 40 * i) + UP * (10 - 6 * i) + n * 30 * math.sin(0.7 * i), UP, d, (62 - 5 * abs(i - 2), 46, 38), W.BLUE if i == 6 else WOLF, "there was a wolf and it was dead", 446, 1130)
    b = P(60, -640, -560)                                                    # and the baby was fine, he was only hungry
    ball(b, (96, 62, 66), W.BLUE, "he was only hungry", 32, 14, lambda q: COT if q[0] < 0.25 else W.BLUE)
    ball(b + P(124, 40, -10), 58, HOUND, "he was only hungry", 26, 13)
    for e in (-1, 1):
        fill(w, b + P(136, 48, -66) + X * e * 22, -Z, UP, (13, 16, 17), WOLF, "he was only hungry", 446, 1130)
        T.limb(w, [b + P(60, 40, -40 * e), b + P(80, 110, -70 * e - 20), b + P(110, 160, -80 * e - 20)], 18, HOUND, 26)
    fill(w, b + P(136, 20, -66), -Z, X, (18, 18, 24), WOLF, "he was only hungry", 446, 1130)
    for i in range(-9, 10):                                                  # the blankets were everywhere
        for k in range(-5, 6):
            q = P(58 * i - 60, -738 + 40 * math.sin(i * 0.9 + k * 0.5) + 26 * math.sin(k * 1.2), -480 + 58 * k)
            if np.linalg.norm(q) < 1112 and math.hypot(i / 9.5, k / 5.5) < 1:
                fill(w, q, UP - X * 0.45 * math.cos(i * 0.9 + k * 0.5), X, (55, 13, 54), W.BLUE if (i + k) % 2 else COT, "the blankets were everywhere", 446, 1130)
    c = P(-690, -850, 40); f = W.unit(P(0.7, 0, -0.5))                       # he had got a sword and he did not stop
    man(w, c, UP, f, WOLF, 3.1, ((0.5, 1.45), (0.7, 0.6)), 0.4, part="he did not stop")
    s = np.cross(UP, f)
    for m in range(5):
        for i in range(13):
            a = math.tau * i / 13; v = f * math.cos(a) + s * math.sin(a); r = 96 + 13 * m
            fill(w, c + UP * (350 - 58 * m) + v * r, v, UP, (math.tau * r / 13 * 0.92, 16, 54), W.BLUE if m == 1 or m == 4 else WOLF, "he did not stop", 446, 1130)
    hn = c + UP * 3.1 * 228 + f * 80
    hn = hn * min(1, 960 / np.linalg.norm(hn))
    dr = W.unit(P(0.75, 0.55, -0.35))
    for i in range(8):
        q = hn + dr * (60 + 44 * i)
        if np.linalg.norm(q) < 1112:
            fill(w, q, Z, dr, (36 - 3 * i, 18, 41), W.BLUE, "he did not stop", 446, 1130)
    for e in (-1, 1):
        fill(w, hn + dr * 34 + np.cross(dr, Z) * 40 * e, Z, np.cross(dr, Z), (24, 24, 50), HOUND, "he did not stop", 446, 1130)
    for i in range(15):                                                      # there were stones round it
        a = math.tau * i / 15
        q = P(math.cos(a) * 520, -905, math.sin(a) * 520)
        for m in range(2 + i % 2):
            fill(w, q + UP * 54 * m, P(math.cos(a), 0.2, math.sin(a)), UP, (72 - 14 * m, 58, 52), W.BLUE if (i + m) % 3 == 0 else WOLF, "he made him a big grave", 446, 1130)
    for i in range(-13, 14):
        for k in range(-13, 14):
            q = P(66 * i, -965, 66 * k)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, X, (62, 7.5, 62), W.BLUE if (i + k) % 5 else COT, "he made him a big grave", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was only hungry", "he did not stop", "limb", "he was so pleased to see him", "there was a wolf and it was dead", "it had got bars", "the blankets were everywhere", "its rockers were in the air", "the cot was upside down", "he made him a big grave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "baby": eye([60, -420, -1290], [20, -600, -480], 82),
    "dog": eye([880, -120, -1000], [420, -420, -200], 90),
    "wolf": eye([-660, -420, -1080], [-380, -720, -300], 88),
}
PARTS = {"nucleus": "Bones", "membrane": "Pawprints", "cytoplasm": ("Paw", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Clubmoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Time", 4), ("Echidna", "Mass", 3), ("Ankylosaur", "Charge", 2), ("Olm", "Space", 4), ("Pterosaur", "Space", 2))]
HIVES = []
