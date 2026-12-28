"""It is an animal and it has got no back end.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "afteryouno"
SEED = 3166
NAME = "It Can Talk While It Has Its Tea"
DESCRIPTION = "It has got a head at the front and it has got a head at the back, and there is not a back. It is two fronts. And nobody could ever catch one, because you creep up behind a thing, and you can not get behind it. There is always somebody looking. And only half of it ever goes to sleep. And it is very shy. And the monkeys asked it if it would go home with the doctor, because he had made them all better and he had not got any money, and people would pay sixpence to look. And it said no thank you, I would not like to be stared at. And they talked to it for three days. And it said that it would come and have a look at him first and see what sort of a man he was. And it did, and he said, you do not have to. And so it did. And it eats with one and it talks with the other one, so that it is never rude. It is the politest animal there is. And I asked which one is in charge, and my mum said, they will have to take turns. And I have got a twin. And we had to be in different classes, and I got the nice teacher. And on the first day I went to say something, and I had got my head turned round to say it, and it was a coat peg. And my brother said that he did it as well. He said that he did it all day."
SUBJECT = "The Pushmi-Pullyu from Doctor Dolittle by Hugh Lofting, shy animal with a head at each end, monkeys"
ORIGIN = {
    "maker": "a jungle, and it only wanted to be left alone in it",
    "today": "one of it is talking and one of it is having its tea",
    "needs": "to go second",
}
SHY, DOCTOR, MONKEY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    A = P(700, 480, 478)                                                     # it is two fronts
    for i, q in enumerate(W.fibonacci(560)):
        if q[2] < -0.30 and abs(q[0]) < 0.66 and q[1] < 0.72:
            continue
        fill(w, q * A, q / A, X - q * q[0] + UP * 0.01, (60, 16, 66), W.BLUE if q[1] < -0.72 or i % 16 == 0 else SHY, "it is two fronts", 446, 1130)
    for i in range(46):                                                      # it was very woolly
        a = math.pi * (i + 0.5) / 46
        for m in range(2):
            fill(w, P(620 * math.cos(a), 450 * math.sin(a) + 26, -330 - 26 * m) + P(math.cos(a), math.sin(a), 0) * 22 * m, P(math.cos(a), math.sin(a), -0.7), P(-math.sin(a), math.cos(a), 0), (52, 24, 43), W.BLUE if (i + m) % 3 == 0 else SHY, "it is two fronts", 446, 1130)
    def head(hd, f, up, talk):
        f = W.unit(f); s = W.unit(np.cross(up, f)); u = np.cross(f, s)
        ball(hd, (96, 92, 92), SHY, "somebody is always looking", 36, 14)
        tube(w, [hd + f * 50, hd + f * 140 - u * 16, hd + f * 200 - u * 24], [66, 52, 50], SHY, "somebody is always looking", 10, 40, lambda t, g: W.BLUE if t > 1.4 else SHY)
        for e in (-1, 1):
            for i in range(9):
                g = math.tau * i / 9
                fill(w, hd + s * e * 88 + f * (26 + 28 * math.cos(g)) + u * (24 + 28 * math.sin(g)), s * e, -f * math.sin(g) + u * math.cos(g), (15, 14, 20), W.BLUE, "somebody is always looking", 446, 1130)
            ball(hd + s * e * 92 + f * 26 + u * 24, 15, DOCTOR, "somebody is always looking", 13, 11)
            for m in range(4):
                fill(w, hd - f * (20 + 10 * m) + s * e * (54 + 40 * m) + u * (66 + 14 * m - 8 * m * m), f, s * e + u * 0.4, (40 - 7 * m, 15, 38), W.BLUE if m == 3 else SHY, "somebody is always looking", 446, 1130)
            for m in range(6):                                               # and it had got horns
                q = hd - f * (10 + 4 * m * m) + s * e * (30 + 9 * m) + u * (94 + 38 * m)
                if np.linalg.norm(q) < 1090:
                    fill(w, q, f, u - f * 0.2 * m, (28 - 3.5 * m, 28 - 3.5 * m, 36), DOCTOR if m % 2 else W.BLUE, "somebody is always looking", 446, 1130)
        if talk:
            for m in range(3):
                fill(w, hd + f * (120 + 34 * m) - u * (78 + 14 * m), -u + f * 0.3, f, (66 - 12 * m, 16, 32), W.BLUE if m == 2 else SHY, "somebody is always looking", 446, 1130)
    tube(w, [P(-590, 150, -90), P(-740, 300, -180), P(-770, 460, -260)], [190, 118, 96], SHY, "it is two fronts", 13, 48, lambda t, g: W.BLUE if int(t * 7) % 5 == 4 else SHY)
    head(P(-770, 540, -300), P(-0.35, -0.10, -0.9), UP, True)
    tube(w, [P(590, 100, -90), P(780, 60, -230), P(830, -160, -340), P(800, -330, -380)], [190, 118, 98, 92], SHY, "it is two fronts", 13, 48, lambda t, g: W.BLUE if int(t * 7) % 5 == 4 else SHY)
    head(P(770, -420, -420), P(-0.35, -0.75, -0.45), P(-0.6, 0.75, -0.6), False)
    for x, z in ((-430, -230), (-520, 230), (430, -230), (520, 230)):
        tube(w, [P(x, -300, z), P(x * 1.06, -560, z * 1.1), P(x * 1.02, -840, z * 1.15)], [128, 76, 62], SHY, "it is two fronts", 11, 50, lambda t, g: W.BLUE if t > 1.72 else SHY)
    for i in range(70):                                                      # it was having its tea
        a = i * W.GOLDEN; r = 200 * math.sqrt((i + 0.5) / 70)
        q = P(690 + r * math.cos(a), -800 + 70 * (1 - r / 200), -470 + r * 0.8 * math.sin(a))
        if np.linalg.norm(q) < 1090:
            fill(w, q, P(math.cos(a), 0.4, math.sin(a)), UP + 0.6 * P(math.sin(3 * a), 0, math.cos(2 * a)), (19, 14, 76), W.BLUE if i % 4 == 0 else MONKEY, "it was having its tea", 446, 1130)
    c = P(-230, -870, -560); f = W.unit(P(-0.55, 0, -0.35)); f = W.unit(P(-0.75, 0, -0.45)); s = np.cross(UP, f)                 # you do not have to
    man(w, c, UP, f, DOCTOR, 2.35, ((0.8, 0.3), (0.5, 0.1)), 0.15, part="you do not have to")
    hc = c + UP * 2.35 * 206
    for i in range(14):
        a = math.tau * i / 14
        v = P(math.cos(a), 0, math.sin(a))
        fill(w, hc + v * 92, UP, v, (40, 15, 40), W.BLUE if i % 4 == 0 else DOCTOR, "you do not have to", 446, 1130)
        for m in range(3):
            fill(w, hc + v * 58 + UP * (26 + 40 * m), v, UP, (25, 15, 37), W.BLUE if m == 0 else DOCTOR, "you do not have to", 446, 1130)
    ball(c + UP * 200 + f * 74, (62, 78, 62), DOCTOR, "you do not have to", 30, 13)
    bg = P(-20, -806, -690)
    for i in range(-2, 3):
        for j in range(3):
            for e in (-1, 1):
                fill(w, bg + P(46 * i, 42 * j - 20, 44 * e), Z * e, UP, (43, 18, 39), W.BLUE if j == 2 else DOCTOR, "he had made them better", 446, 1130)
    for i in range(7):
        a = math.pi * i / 6
        fill(w, bg + P(50 * math.cos(a), 100 + 44 * math.sin(a), 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (18, 18, 26), W.BLUE, "he had made them better", 446, 1130)
    def monkey(c, f, k, up, dm=None):                                        # the monkeys asked it
        dm = MONKEY if dm is None else dm
        f = W.unit(f); s = np.cross(UP, f)
        h = sit(w, c, f, dm, k, up, "the monkeys asked it")
        for e in (-1, 1):
            for i in range(6):
                g = math.tau * i / 6
                fill(w, h + s * e * 46 * k + (UP * math.sin(g) + s * e * math.cos(g)) * 13 * k, f, UP * math.cos(g) - s * e * math.sin(g), (14 * k, 13, 15 * k), W.BLUE if i % 3 == 0 else dm, "the monkeys asked it", 446, 1130)
        for i in range(12):
            t = i / 11
            q = c - f * (30 + 70 * math.sin(t * 2.6)) * k + UP * (150 * t - 10) * k + s * 30 * math.sin(5 * t) * k
            fill(w, q, s, UP * 1 + f * math.cos(4 * t), (13 * k, 13, 17 * k), W.BLUE if i > 9 else dm, "the monkeys asked it", 446, 1130)
    monkey(P(-520, -760, -460), P(-0.3, 0, -1), 1.35, ((0.8, 1.3), (0.8, 0.6)))
    monkey(P(250, -800, -600), P(0.7, 0, -0.5), 1.4, ((0.8, 1.0), (0.8, 1.4)))
    monkey(P(-260, 520, -180), P(-0.8, 0, -0.5), 1.25, ((0.9, 0.6), (0.9, 0.9)))
    monkey(P(130, 520, -170), P(0.1, 0, -1), 1.1, ((0.5, 1.7), (0.5, 1.7)))
    monkey(P(440, 420, -170), P(0.9, 0, -0.4), 1.25, ((0.9, 0.2), (0.9, 0.5)))
    for k in range(9):                                                       # it was in the jungle
        a = 0.05 * math.pi + 0.9 * math.pi * k / 8
        b = P(math.cos(a) * 900, -860, math.sin(a) * 900 * 0.96)
        H = 520 + 170 * (k % 3)
        rod(b, b * P(0.92, 1, 0.92) + UP * H, 40, MONKEY, "it was in the jungle", 56, 4)
        tp = b * P(0.92, 1, 0.92) + UP * H
        for i in range(8):
            g = math.tau * i / 8 + k
            v = P(math.cos(g), 0, math.sin(g))
            for m in range(4):
                q = tp + v * (50 + 58 * m) + UP * (36 * m - 15 * m * m)
                if np.linalg.norm(q) < 1090:
                    fill(w, q, UP + v * 0.3 * m, v - UP * 0.3 * m, (50 - 9 * m, 13, 55), W.BLUE if m == 3 or i % 4 == 0 else MONKEY, "it was in the jungle", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -890, 64 * k)
            if np.linalg.norm(q) < 1100 and (i * 3 + k * k) % 4:
                fill(w, q, UP, X, (59, 15, 59), W.BLUE if (i + 2 * k) % 9 == 0 else (DOCTOR if (i // 2 + k // 2) % 2 else MONKEY), "the floor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody is always looking", "you do not have to", "he had made them better", "limb", "the monkeys asked it", "it was having its tea", "it is two fronts", "it was in the jungle", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "talk": eye([-560, 300, -1140], [-560, 260, -300], 88),
    "tea": eye([560, -240, -1180], [660, -440, -380], 84),
    "doctor": eye([-60, -400, -1240], [-180, -620, -480], 86),
}
PARTS = {"nucleus": "Swings", "membrane": "Fronds", "cytoplasm": ("Leaf", "even"), "sky": "Overgrown"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chauliodus", "Space", 4), ("Anteater", "Mass", 4), ("Apteryx", "Time", 4), ("Lepas", "Charge", 4), ("Latimeria", "Space", 4))]
HIVES = []
