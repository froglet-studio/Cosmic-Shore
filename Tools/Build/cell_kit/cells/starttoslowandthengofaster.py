"""They are all trolls and one of them is about to be cross.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "starttoslowandthengofaster"
SEED = 3254
NAME = "It Starts Off on Tiptoe"
DESCRIPTION = "You know it, it is the one that goes dum dum dum dum dum dum dum. It starts off tiny. It is right down at the bottom and it is on tiptoe. He was running away, because he had been messing about at somebody's wedding, and he met a lady, and she was in green and she was riding on a pig. And she said that her dad was a king. So he said, well, I am a prince. And he was not. And she took him home, and it is the inside of a mountain. And they are trolls, all of them, and there are hundreds, and they have all got tails. And the king is on the throne. And he said, you can marry her, but you have to have a tail, and you have to drink this, and I have to scratch your eye so that you think it is nice in here. And he did have the tail. And he would not have the eye. And that is when it goes fast. They all come at him, and it gets louder, and it gets faster, and they are pulling his hair and they are biting. And then somebody rings a church bell and it all falls down."
SUBJECT = "In the Hall of the Mountain King, from Peer Gynt by Ibsen with music by Grieg: the troll king on his throne inside the mountain, crowds of trolls with tails rushing round Peer, the Woman in Green riding on a pig, and the church bells that bring it down"
ORIGIN = {
    "maker": "a king who wanted to scratch somebody's eye",
    "today": "they are going faster now",
    "needs": "one church bell",
}
FIRE, TROLL, STONE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(330):                                                     # and the king is on the throne
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.32 and math.hypot(q[0] / 0.80, q[1] / 0.76) < 1: continue
        fill(w, q * P(520, 500, 500), q, UP - q * q[1], (71, 30, 72), W.BLUE if i % 11 == 0 else FIRE if abs(q[1] + 0.35) < 0.07 else TROLL, "her dad was the king", 446, 1130)
    hd = P(0, 640, -150)                                                     # her dad was the king
    for q in W.fibonacci(200):
        p = hd + q * P(230, 180, 180)
        if 530 < np.linalg.norm(p) < 1112: fill(w, p, q, W.tangent_pair(q)[0], (54, 18, 54), W.BLUE if q[1] < -0.72 else TROLL if q[1] < 0.55 else STONE, "her dad was the king", 446, 1130)
    tube(w, [hd + P(0, 0, -170), hd + P(10, -40, -280), hd + P(0, -110, -370)], [62, 72, 86], FIRE, "her dad was the king", 12, 40, lambda t, g: W.BLUE if g % 4 == 0 else FIRE)      # a nose
    ball(hd + P(0, -130, -385), 76, FIRE, "her dad was the king", 34, 14, keep=lambda q: q[2] < 0.3)
    for e in (-1, 1):
        ball(hd + P(e * 102, 40, -164), 42, W.BLUE, "her dad was the king", 20, 13, lambda q: STONE if q[2] < -0.72 else W.BLUE)
        for i in range(5): fill(w, hd + P(e * (44 + 34 * i), 104 + 9 * i, -170 + 8 * i), -Z, X - UP * e * 0.3 + UP * e * 0.16 * i, (34, 30, 38), STONE, "her dad was the king", 446, 1130)
        for m in range(4): fill(w, hd + P(e * (250 + 46 * m), 20 + 26 * m, 0), -Z, X + UP * e * 0.5, (124 - 30 * m, 26, 48), W.BLUE if m == 3 else TROLL, "her dad was the king", 446, 1130)
        for m in range(6): fill(w, hd + P(e * (30 + 34 * m), -128 - 8 * m + 3 * m * m, -190 + 9 * m), -Z, X, (32, 26, 38), STONE if m % 2 else W.BLUE, "her dad was the king", 446, 1130)
        tube(w, [P(e * 440, 260, -60), P(e * 720, 60, -170), P(e * 700, -230, -400)], [130, 104, 84], TROLL, "the king is on the throne", 13, 52, lambda t, g: FIRE if 0.85 < t < 1.05 else W.BLUE if g % 5 == 0 else TROLL)
        for k in range(4): fill(w, P(e * (640 + 36 * k), -286, -450), UP - Z * 0.4, P(-e * 0.3, -0.5, -1), (32, 30, 76), W.BLUE if k == 1 else TROLL, "the king is on the throne", 446, 1130)
        tube(w, [P(e * 260, -430, -220), P(e * 420, -500, -470), P(e * 400, -760, -520)], [128, 112, 92], TROLL, "the king is on the throne", 13, 52, lambda t, g: STONE if t < 1 else W.BLUE if g % 5 == 0 else TROLL)
        ball(P(e * 420, -830, -590), (92, 50, 130), TROLL, "the king is on the throne", 40, 15, lambda q: W.BLUE if q[2] < -0.8 else TROLL)
        for m in range(17):                                                  # a throne
            fill(w, P(e * 610, -760 + 88 * m, 330), -Z, UP, (80, 26, 84), W.BLUE if m % 5 == 4 else STONE, "the king is on the throne", 446, 1130) if np.linalg.norm(P(e * 660, -760 + 88 * m, 380)) < 1100 else None
    for i in range(11):                                                      # and a crown
        a = math.tau * i / 11; v = P(math.cos(a), 0, math.sin(a)); [fill(w, hd + v * P(170, 0, 140) + UP * (150 + 56 * m), v, UP, (74 - 26 * m, 22, 54), W.BLUE if m == 2 else FIRE, "her dad was the king", 446, 1130) for m in range(3 if i % 2 else 1) if np.linalg.norm(hd + v * 160 + UP * (170 + 56 * m)) < 1100]
    for m in range(14):                                                      # it is the inside of a mountain
        y = -860 + 132 * m
        for i in range(22):
            a = -0.42 + (math.pi + 0.84) * i / 21; rr = 1060 * (0.90 + 0.06 * math.sin(5 * a + m) + 0.04 * math.sin(11 * a)); yy = y; h = math.sqrt(max(0, rr * rr - yy * yy)); p = P(math.cos(a) * h, yy, math.sin(a) * h)
            if h < 90 or np.linalg.norm(p) > 1108: continue
            fill(w, p, W.unit(p) + P(0.3 * math.sin(3 * i + m), 0, 0.3 * math.cos(2 * i + m)), UP, (min(150, (math.pi + 0.84) * h / 21 * 0.92), 13, 112), W.BLUE if m > 10 or (i * 3 + m) % 10 == 0 else FIRE if m < 3 else STONE, "it is the inside of a mountain", 446, 1130)
    for n in range(46):                                                      # they are trolls, all of them, and there are hundreds
        t = n / 45; a = -math.pi / 2 + 0.5 + 3.35 * math.pi * t; R = 620 + 150 * t; c = P(math.cos(a) * R, -850 + 560 * t, math.sin(a) * R)
        if abs(c[0]) < 330 and c[2] < 0 and t > 0.3 or np.linalg.norm(c) > 1010 or np.linalg.norm(c) < 600: continue
        f = W.unit(P(-math.sin(a), 0.1, math.cos(a))); dm = (FIRE, STONE, W.BLUE, TROLL)[n % 4]; k0 = 0.75 + 0.25 * (n % 3); man(w, c, UP, f, dm, k0, ((0.5, 1.5), (0.7, 1.3)) if n % 2 else ((0.9, 1.0), (0.4, 1.4)), 0.4, hat=None if n % 3 else FIRE, part="they are trolls, all of them")
        for m in range(4): fill(w, c - f * (44 + 26 * m) * k0 + UP * (70 - 14 * m + 13 * m * m * 0.7) * k0, np.cross(UP, f), -f + UP * (0.5 * m - 0.6), (13, 13, 28), W.BLUE if m == 3 else dm if dm is not W.BLUE else TROLL, "they have all got tails", 446, 1130)
        fill(w, c + f * 48 * k0 + UP * 196 * k0, UP, f, (18, 18, 36), FIRE if dm is not FIRE else TROLL, "they are trolls, all of them", 446, 1130)
    pr = P(40, -800, -640); man(w, pr, UP, W.unit(P(-0.2, 0, -1)), W.BLUE, 1.5, ((0.6, 1.5), (0.6, 1.5)), 0.4, hat=FIRE, part="he was running away")      # he was running away
    for m in range(5): fill(w, pr + P(20 * m, 80 - 26 * m + 13 * m * m, 60 + 30 * m), X, P(0.3, 0.5 * m - 1, 0.8), (15, 15, 34), FIRE if m % 2 else TROLL, "you have to have a tail", 446, 1130)
    pg = P(-330, -850, -560) * 0.98; f = W.unit(P(0.8, 0, -0.5)); s = np.cross(UP, f)      # she was riding on a pig
    ball(pg + UP * 70, (78, 74, 112), FIRE, "she was in green and she was riding on a pig", 34, 14, lambda q: W.BLUE if q[1] < -0.7 else FIRE); ball(pg + f * 124 + UP * 86, 52, FIRE, "she was in green and she was riding on a pig", 24, 13); fill(w, pg + f * 182 + UP * 78, f, UP, (44, 26, 40), W.BLUE, "she was in green and she was riding on a pig", 446, 1130)
    for g in (-1, 1):
        fill(w, pg + f * 118 + UP * 146 + s * 32 * g, f, UP + s * g * 0.5, (32, 13, 40), FIRE, "she was in green and she was riding on a pig", 446, 1130)
        for d in (-60, 60): fill(w, pg + f * d + s * 40 * g - UP * 12, f, UP, (28, 28, 66), FIRE, "she was in green and she was riding on a pig", 446, 1130)
    sit(w, pg + UP * 150, f, STONE, 1.25, ((0.7, 1.0), (0.5, 1.4)), "she was in green and she was riding on a pig")
    for n in range(12):                                                      # fires
        a = math.tau * n / 12 + 0.2; b = P(math.cos(a) * 480, -900, math.sin(a) * 480)
        for g in range(5): c = math.tau * g / 5; fill(w, b + P(math.cos(c), 0, math.sin(c)) * 24 + UP * (30 + 16 * (g % 2)), P(math.cos(c), 0, math.sin(c)), UP + P(math.cos(c), 0, math.sin(c)) * -0.2, (28, 13, 80), W.BLUE if g == 0 else FIRE, "it gets louder and it gets faster", 446, 1130)
    bl = P(420, 860, 160)                                                    # then somebody rings a church bell
    for m in range(4):
        r = 34 + 14 * m
        for i in range(10): b = math.tau * i / 10; v = P(math.cos(b), 0, math.sin(b)); fill(w, bl + UP * (60 - 32 * m) + v * r, v, UP, (math.tau * r / 10 * 0.95, 15, 31), W.BLUE if m == 3 else FIRE, "somebody rings a church bell", 446, 1130) if np.linalg.norm(bl + UP * (60 - 32 * m) + v * r) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was running away", "you have to have a tail", "she was in green and she was riding on a pig", "somebody rings a church bell", "her dad was the king", "they have all got tails", "they are trolls, all of them", "limb", "the king is on the throne", "it gets louder and it gets faster", "it is the inside of a mountain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pig": eye([-460, -560, -1240], [-100, -600, -200], 82),
    "trolls": eye([560, -330, -1180], [240, -420, 0], 90),
    "king": eye([360, 620, -1140], [0, 420, 0], 84),
}
PARTS = {"nucleus": "Band", "membrane": "Score", "cytoplasm": ("Bone", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orthocone", "Space", 4), ("Pterosaur", "Space", 2), ("BarnOwl", "Charge", 4), ("MoonMoth", "Time", 4), ("Tiger", "Mass", 2))]
HIVES = []
