"""It is a bottle and he has a bit of it every morning.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "andhehadalittlebitofcakeafterit"
SEED = 3570
NAME = "He Had Been Practising and He Was Up to a Teaspoon"
DESCRIPTION = "Somebody had poisoned his dad, and it was at dinner. And he was only eleven, and he was the king now, and he thought, I do not like the look of that soup. So he ran away, and he lived in the woods for seven years, and he had a horse. And he had an idea. He thought, if I have got to have it then I will have it when I say so. And he had a tiny bit, and he had a bad tummy. And the next day he had a tiny bit more. And he did all of them. He did the mushroom ones, and he did the snake ones, and he did the one that is off a frog. And there were some ducks, and they ate nothing but poisonous plants all day and they were very well, so he had some duck. And he had got a garden, and you were not to touch anything. And he had got a man who only did the labels. And he had fifty four things in one bottle, and he had it before his breakfast, with some honey. And when he had people round he would have his, and then he would have theirs. And they stopped asking him to swap. And he could speak twenty two languages, and he could say, no thank you, I have already had some, in all of them."
SUBJECT = "Mithridates VI Eupator, king of Pontus, who took small doses of poison daily to become immune; the antidote mithridate with 54 ingredients, the Pontic ducks that fed on poisonous plants, and his 22 languages; Pliny, Appian."
ORIGIN = {
    "maker": "somebody who did the soup",
    "today": "he has had it and he is waiting to see",
    "needs": "a duck",
}
GLASS, KING, DUCK = W.TEAMS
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
    prof = [(-560, 380), (-540, 560), (-440, 640), (-250, 672), (-60, 676), (130, 660), (310, 600), (440, 480), (540, 320), (630, 210), (740, 186), (830, 192)]   # and he had fifty four things in one bottle
    def rad(y):
        for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
            if y0 <= y <= y1: return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return prof[0][1] if y < prof[0][0] else prof[-1][1]
    for r in range(17):
        y = -540 + 84 * r; R = rad(y); k = max(8, round(math.tau * R / 88)); sl = (rad(min(830, y + 40)) - rad(max(-560, y - 40))) / 80
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; da = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if da < 0.98 and 1 < r < 11: continue
            p = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, p, P(math.cos(a), -sl, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (80, 14, 82), W.BLUE if da < 1.14 and 1 < r < 11 or (j * 5 + r * 3) % 13 == 0 else GLASS, "he had fifty four things in one bottle", 446, 1130) if 480 < np.linalg.norm(p) < 1105 else None)
    tube(w, [P(0, 815, 0), P(0, 850, 0), P(0, 880, 0)], [236, 236, 228], W.BLUE, "he had fifty four things in one bottle", 17, 36, lambda t, k: GLASS if k % 2 else W.BLUE); tube(w, [P(0, 890, 0), P(0, 1000, 0)], [160, 178], DUCK, "he had fifty four things in one bottle", 13, 44, lambda t, k: W.BLUE if (k + int(t * 4)) % 5 == 0 else DUCK)
    for i in range(-4, 5):                                                    # there was a man who only did the labels
        for m in range(3): a = -math.pi / 2 + i * 0.125; p = P(math.cos(a) * 700, -330 - 66 * m, math.sin(a) * 700); fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (82, 15, 62), DUCK if abs(i) == 4 or m in (0, 2) and i % 2 else KING if (i, m) in ((-1, 1), (1, 1), (0, 1)) else W.BLUE, "there was a man who only did the labels", 446, 1130)
    for m in range(44):                                                       # and he did the snake ones
        u = m / 43; a = -1.2 + 7.6 * u; R = 780 - 30 * u; p = P(math.cos(a) * R, -640 + 1000 * u, math.sin(a) * R); (ball(p, 38 - 16 * (u < 0.1) - 0 * u, KING, "he did the snake ones", 21, 12, lambda q, m=m: W.BLUE if m % 4 == 0 else KING) if np.linalg.norm(p) < 1060 else None)
    sh = P(math.cos(6.4) * 745, 400, math.sin(6.4) * 745); ball(sh, (62, 44, 80), KING, "he did the snake ones", 24, 12); rod(sh + P(0, -6, -80), sh + P(0, -20, -150), 11, DUCK, "he did the snake ones", 30)
    kg = P(-600, -760, -480); [fill(w, kg + P(62 * i, -30, 60 * j), UP, X, (58, 30, 56), W.BLUE if (i + j) % 2 else DUCK, "he was the king", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [fill(w, kg + P(62 * i, 20 + 60 * m, 100), P(0, 0, -1), UP, (58, 20, 56), W.BLUE if m == 5 else DUCK, "he was the king", 446, 1130) for i in (-1, 0, 1) for m in range(6)]
    sit(w, kg, W.unit(P(0.4, 0.1, -0.9)), KING, 2.4, ((1.0, 1.0), (1.3, 1.9)), "he was the king"); hk = kg + P(10, 330, -30); hd(hk, 84, P(0.35, 0.1, -1), KING, W.BLUE, "he was the king"); [fill(w, hk + P(math.cos(q) * 74, 86 + 13 * (z % 2), math.sin(q) * 74), P(math.cos(q), 0, math.sin(q)), UP, (38, 13, 48 + 26 * (z % 2)), DUCK, "he was the king", 446, 1130) for z in range(11) for q in [math.tau * z / 11]]
    spn = kg + P(150, 350, -150); rod(spn, spn + P(130, 20, -20), 16, W.BLUE, "he was up to a teaspoon", 36); ball(spn + P(180, 26, -26), (56, 24, 40), W.BLUE, "he was up to a teaspoon", 22, 12, lambda q: GLASS if q[1] > 0.3 else W.BLUE)
    for n, (x, z, g, k_) in enumerate(((330, -640, -1, 1.35), (590, -500, -1, 1.2), (90, -770, 1, 1.0), (790, -290, -1, 1.1))):   # so he had some duck
        c = P(x, -770, z); ball(c, (98 * k_, 60 * k_, 62 * k_), DUCK, "so he had some duck", 28, 13, lambda q, g=g: W.BLUE if q[0] * g < -0.75 or abs(q[0] * g - 0.5) < 0.1 else DUCK); h_ = c + P(82 * g * k_, 96 * k_, 0); tube(w, [c + P(66 * g * k_, 34 * k_, 0), h_], [32 * k_, 28 * k_], DUCK, "so he had some duck", 8, 30); ball(h_ + UP * 26, 42 * k_, GLASS, "so he had some duck", 20, 12, lambda q, g=g: W.BLUE if q[2] < -0.75 else GLASS); [fill(w, h_ + P(g * (56 + 22 * k_), 14, 0), P(0, 1, 0), X, (44, 15, 58), KING, "so he had some duck", 446, 1130)]; [fill(w, c + P(-20 * g * m, 40, -66 * k_ * e), P(0, 0.4, -e), P(-g, 0.2, 0), (40, 13, 74), W.BLUE if m else DUCK, "so he had some duck", 446, 1130) for m in (0, 1) for e in (-1, 1)]
    for n in range(9):                                                        # and he had got a garden and you were not to touch anything
        a = math.radians(200 + 0 * n) if False else 2.399 * n; R = 800; c = P(math.cos(a) * R, -820, abs(math.sin(a)) * R * 0.9 - 120)
        if np.linalg.norm(c) > 1060 or np.linalg.norm(P(c[0], 0, c[2])) < 500: continue
        rod(c, c + UP * 170, 20, GLASS, "you were not to touch anything", 44); [fill(w, c + UP * 190 + P(math.cos(q) * 52, 10, math.sin(q) * 52), P(math.cos(q) * 0.5, 1, math.sin(q) * 0.5), P(math.cos(q), 0, math.sin(q)), (40, 12, 66), W.BLUE if z % 2 else (KING, DUCK)[n % 2], "you were not to touch anything", 446, 1130) for z in range(7) for q in [math.tau * z / 7]]
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else KING if (x + z) % 2 else DUCK, "he lived in the woods for seven years", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was up to a teaspoon", "he was the king", "so he had some duck", "there was a man who only did the labels", "he did the snake ones", "he had fifty four things in one bottle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([0, 140, -2050], [0, 20, 0], 78),
    "king": eye([-660, -200, -1550], [-220, -160, -40], 68),
    "ducks": eye([560, -360, -1550], [140, -240, -40], 68),
}
PARTS = {"nucleus": "Toadstool", "membrane": "Bottles", "cytoplasm": ("Spoon", "even"), "sky": "Overgrown"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Time", 4), ("Triturus", "Mass", 4), ("Gallus", "Charge", 4), ("Squirrel", "Space", 2), ("Pipa", "Charge", 4))]
HIVES = []
