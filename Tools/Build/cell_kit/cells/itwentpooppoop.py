"""It is a car and he has not got a licence.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentpooppoop"
SEED = 3195
NAME = "He Was Not Even Cross About the Caravan"
DESCRIPTION = "They were going along with the horse, and it was nice, and there was a tiny noise a long way behind them. Like a bee. And then it was there. It went poop poop, and there was a lot of dust, and the horse went backwards, and the caravan went in the ditch, and it was brand new, it was yellow. And his friend was jumping up and down shouting about the police. And he was just sat there in the road. He was sat in the dust with his legs out, and he was looking where it had gone, and he said, poop poop. Very quietly. And that was it. He had seven of them, and he crashed all of them, and he had to go in the hospital three times. And they locked him in his bedroom, and he put the chairs in a row and he sat on the front one and he did the noises. And then he was somewhere having his lunch. And there was one outside, with nobody in it. And he thought, there is no harm in only looking at it. And he thought, I wonder if it starts easily. And it did. And I am allowed to sit in ours when it is on the drive. I am allowed to do the wipers."
SUBJECT = "The Wind in the Willows, Mr Toad and the motor car, overturned canary-yellow caravan, poop-poop"
ORIGIN = {
    "maker": "a tiny noise, a long way behind them",
    "today": "he is not even listening",
    "needs": "a licence",
}
TOAD, TWEED, CAR = W.TEAMS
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
    A = P(610, 600, 520)                                                     # he was sat in the dust with his legs out
    for m in range(18):
        t = (m + 0.5) / 18; th = math.pi * t; r = math.sin(th) ** 0.85
        n = max(6, round(math.tau * 560 * r / 78))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            q = P(math.cos(a) * r, math.cos(th), math.sin(a) * r)
            if q[2] < -0.20 and (q[0] / 0.68) ** 2 + ((q[1] - 0.02) / 0.74) ** 2 < 1:
                continue
            p = q * A - UP * 40
            if 470 < np.linalg.norm(p) < 1112:
                check = (i // 2 + m // 2) % 3 == 0
                fill(w, p, q / A, UP - q * q[1] + X * 0.01, (70, 15, 80), W.BLUE if check else TWEED, "he had got a nice jacket on", 446, 1130)
    for e in (-1, 1):                                                        # his waistcoat had burst
        for i in range(13):
            t = i / 12
            y = -400 + 800 * t
            q = P(e * (430 * math.sqrt(max(0.05, 1 - ((y) / 470) ** 2))), y - 20, -440 + 40 * abs(t - 0.5))
            fill(w, q, P(e * 0.6, 0, -1), UP, (56, 40, 64), W.BLUE if i % 3 == 0 else CAR, "he had got a nice jacket on", 446, 1130)
    hd = P(0, 660, -190)                                                     # he said it very quietly
    for q in W.fibonacci(330):
        if q[1] < -0.72: continue
        p = hd + q * P(400, 220, 300)
        if 500 < np.linalg.norm(p) < 1112:
            fill(w, p, q / P(400, 220, 300), UP - q * q[1] + X * 0.01, (54, 18, 54), W.BLUE if q[2] < -0.3 and q[1] < -0.36 else TOAD, "poop poop, he said", 446, 1130)
    for i in range(23):                                                      # it is a very wide mouth
        t = i / 11 - 1
        a = t * 1.35
        q = hd + P(math.sin(a) * 398, -52 + 74 * t * t, -math.cos(a) * 304)
        fill(w, q, P(math.sin(a), 0, -math.cos(a)), P(math.cos(a), 0.4 * t, math.sin(a)), (26, 30, 48), CAR, "poop poop, he said", 446, 1130)
    for e in (-1, 1):
        c = hd + P(e * 190, 196, -130)
        ball(c, 108, TOAD, "his eyes were like that", 34, 14, None, lambda q: q[2] > -0.35 or q[1] > 0.6)
        for q in W.fibonacci(90):
            if q[2] < -0.25:
                d = math.hypot(q[0], q[1])
                p = c + q * 100
                if np.linalg.norm(p) < 1112:
                    fill(w, p, q, UP - q * q[1], (28, 13, 28), TWEED if d < 0.36 else CAR if d < 0.72 else W.BLUE, "his eyes were like that", 446, 1130)
        fill(w, hd + P(e * 40, 60, -302), -Z, UP, (17, 22, 22), TWEED, "poop poop, he said", 446, 1130)
        legs = [P(e * 300, -470, -300), P(e * 430, -700, -480), P(e * 470, -800, -610)]              # and his legs out
        tube(w, legs, [150, 112, 84], TWEED, "he was sat there in the road", 12, 50, lambda t, g: W.BLUE if (g // 2 + int(t * 5)) % 3 == 0 else TWEED)
        for k in range(-1, 2):
            for i in range(4):
                q = legs[-1] + P(e * 20 + 46 * k * (1 + 0.32 * i), 30 + 44 * i, -72 + 10 * i)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, -Z, UP + X * 0.3 * k, (42, 26, 42), W.BLUE if i == 3 else TOAD, "he was sat there in the road", 446, 1130)
        tube(w, [P(e * 560, 250, -90), P(e * 720, -30, -300), P(e * 560, -260, -520)], [118, 92, 70], TWEED, "he had got a nice jacket on", 11, 50, lambda t, g: W.BLUE if (g // 2 + int(t * 5)) % 3 == 0 else TWEED)
        for k in range(-1, 2):
            for i in range(3):
                q = P(e * 520, -300, -560) + P(-e * (20 + 40 * i), -40 * k - 8 * i, -30)
                fill(w, q, -Z, P(-e, -0.4 * k, 0), (30, 24, 38), W.BLUE if i == 2 else TOAD, "he was sat there in the road", 446, 1130)
    cv = P(-740, -640, 110); u = W.unit(P(-0.75, 0.45, -0.35)); d = W.unit(np.cross(u, P(0.45, 0.1, -1))); n = np.cross(d, u)   # it was brand new, it was yellow
    for a0 in range(-3, 4):
        for b0 in range(-2, 3):
            for (o, x, y, m, k) in ((n, d, u, 150, 1), (-n, d, u, 150, 1)):
                q = cv + o * m + x * 62 * a0 + y * 58 * b0
                if 480 < np.linalg.norm(q) < 1112 and not (abs(a0) == 1 and b0 == 0):
                    fill(w, q, o, x, (54, 22, 58), W.BLUE if b0 == 2 or a0 % 3 == 0 else CAR, "the caravan was in the ditch", 446, 1130)
        for j in range(-3, 4):
            a = j * 0.42
            q = cv + u * (150 + 62 * math.cos(a)) + n * 172 * math.sin(a) + d * 62 * a0
            if np.linalg.norm(q) < 1112:
                fill(w, q, u * math.cos(a) + n * math.sin(a), d, (68, 18, 58), W.BLUE if j % 2 else TOAD, "the caravan was in the ditch", 446, 1130)
    for e in (-1, 1):
        for g in (-1, 1):
            c = cv - u * 190 + n * 176 * e + d * 130 * g
            for i in range(16):
                a = math.tau * i / 16; v = d * math.cos(a) + u * math.sin(a)
                q = c + v * 92
                if np.linalg.norm(q) < 1112:
                    fill(w, q, v, np.cross(n, v), (28, 24, 33), W.BLUE if i % 4 == 0 else TWEED, "the caravan was in the ditch", 446, 1130)
                if i % 4 == 0 and np.linalg.norm(c + v * 46) < 1112:
                    fill(w, c + v * 46, n, v, (18, 18, 66), W.BLUE, "the caravan was in the ditch", 446, 1130)
    cr = P(720, -330, 330); f = W.unit(P(0.35, 0.05, 0.9)); s = np.cross(UP, f)                   # and it went poop poop
    for i in range(-5, 6):
        for k in range(-2, 3):
            fill(w, cr + f * 50 * i + s * k * 48 + UP * (30 if i < 0 else 0), UP, f, (45, 30, 47), W.BLUE if abs(k) == 2 else CAR, "it had gone by then", 446, 1130) if np.linalg.norm(cr + f * 50 * i + s * k * 48) < 1112 else None
        for e in (-1, 1):
            for m in range(2 + (i < -1)):
                q = cr + f * 50 * i + s * e * 122 + UP * (-40 + 48 * m)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, s * e, f, (44, 22, 47), CAR if m else W.BLUE, "it had gone by then", 446, 1130)
    for e in (-1, 1):
        for g in (-1, 1):
            c = cr + s * 160 * e + f * 170 * g - UP * 90
            for i in range(16):
                a = math.tau * i / 16; v = f * math.cos(a) + UP * math.sin(a)
                q = c + v * 96
                if np.linalg.norm(q) < 1112:
                    fill(w, q, v, np.cross(s, v), (40, 26, 34), TWEED if i % 4 else W.BLUE, "it had gone by then", 446, 1130)
    for i in range(3):
        man(w, cr + f * (-120 + 90 * i) + UP * 20, UP, f, TOAD if i != 1 else TWEED, 0.95, ((0.7, 0.4), (0.7, 0.3)), 0.1, part="it had gone by then") if i < 2 else None
    for i in range(170):                                                     # there was a lot of dust
        g = i * W.GOLDEN; t = (i + 0.5) / 170
        c = P(640 - 1340 * t, -760 + 60 * math.sin(9 * t), 560 - 700 * math.sin(math.pi * t) * 0 - 60 * math.cos(7 * t))
        r = 60 + 130 * math.sin(math.pi * (0.15 + 0.8 * t)) * (0.5 + 0.5 * ((i * 0.7549) % 1))
        v = W.unit(P(math.cos(g), 0.9 * math.sin(g) + 0.3, math.sin(2.3 * g)))
        q = c + v * r
        if 480 < np.linalg.norm(q) < 1112:
            fill(w, q, v, W.tangent_pair(v)[0], (54, 15, 54), W.BLUE if i % 3 else CAR, "there was a lot of dust", 446, 1130)
    for i in range(-16, 17):                                                 # in the road
        for k in range(-5, 6):
            q = P(60 * i, -915 + 0.00006 * (60 * i) ** 2, 60 * k - 330)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, X, (56, 16, 56), W.BLUE if abs(k) == 5 or (k in (-2, 2) and i % 3) else TOAD if (i * 5 + k * 3) % 4 else CAR, "in the middle of the road", 446, 1130)
    for (x, z, dm, k, ar) in ((330, -760, CAR, 1.2, ((0.5, 1.5), (0.6, 1.3))), (-260, -790, TOAD, 1.0, ((0.7, 0.4), (0.4, 0.0)))):
        man(w, P(x, -880, z) * 0.96, UP, P(-0.3 * np.sign(x), 0, 1), dm, k, ar, 0.3, part="his friend was shouting about the police")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his friend was shouting about the police", "limb", "his eyes were like that", "poop poop, he said", "he was sat there in the road", "he had got a nice jacket on", "it had gone by then", "the caravan was in the ditch", "there was a lot of dust", "in the middle of the road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-140, 520, -1290], [0, 500, 0], 88),
    "caravan": eye([-1000, -260, -780], [-420, -420, 0], 94),
    "car": eye([1040, 60, -560], [340, -240, 200], 94),
}
PARTS = {"nucleus": "Traffic", "membrane": "Bicycles", "cytoplasm": ("Bolt", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Litocranius", "Time", 4), ("Giraffe", "Space", 2), ("Gazelle", "Mass", 4), ("Solifuge", "Charge", 4), ("Armadillo", "Space", 4))]
HIVES = []
