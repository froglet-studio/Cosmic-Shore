"""It is a thumb and there is a ship on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyturnedouttobequiteclever"
SEED = 3432
NAME = "He Thought That It Was a Bit of Fluff and Then It Fired"
DESCRIPTION = "He was from a long way off, and he was twenty miles tall, and he was only about four hundred and fifty, so he was still at school. And he had got a friend from the next planet along, and his friend was small, he was only one mile. And they got a lift on a comet. And they came down here, and they walked round it, and it took them a day and a half, and the sea came up to his ankle. And they said, well, there is nobody in. And he had a necklace on, and it was diamonds, and it broke. And he picked one up, and he looked through it. And there was something in the water. And he thought it was a very little whale. And he picked it up, ever so carefully, with two fingers, and he put it on his thumbnail. And it was a ship. And it was full of people who had been to measure the top of the world. And they had fallen over. And he made himself a thing to hear with, out of a bit of his nail. And they told him how tall he was, they had worked it out. And he said, how clever you are, you must be so happy. And they said, no."
SUBJECT = "Micromegas by Voltaire, 1752: a giant from Sirius and a dwarf from Saturn find a ship of philosophers in the Baltic, the diamond microscope, Maupertuis's expedition, the hearing trumpet made of a fingernail."
ORIGIN = {
    "maker": "some people, to go and measure the top of the world",
    "today": "it is on his thumbnail and it is firing its guns",
    "needs": "to be told how tall he is again",
}
SHIP, GIANT, SEA = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    skin = lambda t, k: W.BLUE if k % 6 == 5 else GIANT                      # he picked it up, ever so carefully, with two fingers
    tube(w, [P(900, -420, 260), P(760, -560, 60), P(480, -680, -110), P(140, -690, -190), P(-190, -650, -220), P(-430, -600, -220)], [176, 172, 158, 150, 146, 118], GIANT, "with two fingers", 18, 62, lambda t, k: (W.BLUE if k % 3 == 2 else SHIP) if t < 0.3 else skin(t, k), 11); ball(P(-440, -600, -220), (120, 116, 118), GIANT, "with two fingers", 46, 10)
    tube(w, [P(900, 60, 300), P(840, 380, 130), P(640, 640, -30), P(330, 730, -130), P(20, 690, -180), P(-180, 620, -200)], [164, 156, 146, 138, 128, 104], GIANT, "with two fingers", 17, 62, lambda t, k: (W.BLUE if k % 3 == 2 else SHIP) if t < 0.3 else skin(t, k), 11); ball(P(-190, 612, -200), (106, 100, 104), GIANT, "with two fingers", 44, 10)
    for n in range(3): z = 250 + 150 * n; tube(w, [P(860, 120 - 150 * n, 400), P(660, 330 - 170 * n, 520), P(330, 420 - 190 * n, 620 + 30 * n), P(120, 300 - 190 * n, 700)], [140, 136, 126, 96], GIANT, "a bit of his nail", 14, 66, lambda t, k: SHIP if t < 0.3 else skin(t, k), 10)
    rows(P(900, -190, 330) * 0.94, (190, 330, 220), 70, 10, "ever so carefully", lambda q, m, i: W.BLUE if m % 5 == 0 else GIANT, lambda q: q[2] < 0.6)
    nb = P(-400, -476, -240); [fill(w, nb + P(50 * x, -6 * x * x * (1 if x < 0 else 0.6) - 5 * z * z, 48 * z), UP + P(-0.16 * x, 0, -0.2 * z), X, (48, 14, 47), W.BLUE, "he put it on his thumbnail", 446, 1130) for x in range(-2, 4) for z in range(-2, 3) if (x / 3.2) ** 2 + (z / 2.4) ** 2 < 1.1 and np.linalg.norm(nb + P(50 * x, 0, 48 * z)) > 470]
    sh = P(-440, -400, -300)                                                  # and it was a ship
    for h in range(4): [fill(w, sh + P(46 * x, 36 * h + 40 * abs(x / 4) ** 3, g * 62 * math.sqrt(max(0.02, 1 - (x / 4.4) ** 2)) * (0.6 + 0.14 * h)), P(0, -0.3, g), X, (34, 13, 45), W.BLUE if h == 3 else SEA if h == 2 and x % 2 else SHIP, "and it was a ship", 446, 1130) for x in range(-4, 5) for g in (-1, 1) if np.linalg.norm(sh + P(46 * x, 36 * h, g * 60)) > 465]
    for m, x in enumerate((-110, 0, 110)): rod(sh + P(x, 110, 0), sh + P(x, 400 - 40 * abs(m - 1), 0), 15, SEA, "and it was a ship", 44); [fill(w, sh + P(x + 38 * a, 190 + 74 * b, -20), P(0.3 * a, 0, -1), UP, (37, 10, 68 - 10 * b), W.BLUE if b == 1 else SHIP, "and it was a ship", 446, 1130) for a in (-1, 0, 1) for b in range(3) if np.linalg.norm(sh + P(x + 38 * a, 190 + 74 * b, -20)) > 460]
    for n in range(3): c = sh + P(-70 + 70 * n, 66, -100 - 0 * n); [ball(c + P(0, 10 * m, -44 * m), 13 + 8 * m, W.BLUE if m % 2 else SHIP, "and then it fired", 15, 10) for m in range(1, 4)]
    fc = P(-560, 330, 640)                                                    # he had a good look
    rows(fc, (400, 440, 330), 78, 9, "he was twenty miles tall", lambda q, m, i: SEA if q[1] > 0.55 else W.BLUE if (m * 3 + i) % 17 == 0 else GIANT, lambda q: q[2] < 0.35); ey = fc + P(190, 60, -330); [ball(ey + P(-g * 290, 0, 0), (92, 66, 50), W.BLUE, "he looked through it", 34, 13, lambda q: SEA if math.hypot(q[0], q[1]) < 0.42 and q[2] < 0 else W.BLUE) for g in (0, 1)]; ball(fc + P(40, -90, -370), (62, 96, 70), GIANT, "he looked through it", 34, 14); [fill(w, fc + P(40 + 50 * m, -230 - 10 * m * m * 0.6, -330), P(0, 0.2, -1), X, (34, 26, 48), SHIP, "he looked through it", 446, 1130) for m in (-2, -1, 0, 1, 2)]
    for n in range(15): a = math.radians(196 + 11 * n); p = P(-560 + math.cos(a) * 430, -120 + math.sin(a) * 180 + 60, 330 - 60 * math.sin(a)); ball(p, 34, W.BLUE if n % 3 else SHIP, "it was diamonds, and it broke", 20, 13) if np.linalg.norm(p) > 490 else None
    for n in range(6): p = P(-820 + 60 * n, -180 - 110 * n, -330 + 30 * math.sin(n * 2)); ball(p, 30, SHIP if n % 2 else W.BLUE, "it was diamonds, and it broke", 18, 12)
    cm = P(330, 960, -330); ball(cm, 78, SHIP, "they got a lift on a comet", 30, 14, lambda q: W.BLUE if q[0] > 0.6 else SHIP); [fill(w, cm + P(-90 - 74 * m, 10 - 9 * m * m * 0.6 + 40 * z * (1 + 0.2 * m), 14 * m), P(0, 0.2, -1), P(-1, -0.1 * m + 0.25 * z, 0), (36 - 3 * m, 11, 70), W.BLUE if (m + z) % 3 == 0 else SHIP, "they got a lift on a comet", 446, 1130) for m in range(7) for z in (-1, 0, 1) if np.linalg.norm(cm + P(-90 - 74 * m, 10 - 9 * m * m * 0.6 + 40 * z, 0)) < 1095]
    fr = P(120, -930, -640); man(w, fr, UP, W.unit(P(-0.4, 0, 0.6)), SHIP, 1.7, ((1.1, 1.9), (1.0, 0.8)), 0.3, hat=SEA, part="he was only one mile"); tube(w, [fr + P(-60, 330, 30), fr + P(-130, 400, 60), fr + P(-210, 440, 90)], [15, 30, 62], W.BLUE, "a thing to hear with", 9, 36, lambda t, k: SHIP if k == 0 else W.BLUE)
    wh = P(480, -900, -560); tube(w, [wh + P(-110, 20, 0), wh, wh + P(90, 0, 0), wh + P(160, 40, 0)], [44, 62, 40, 14], SEA, "a very little whale", 10, 38, lambda t, k: W.BLUE if k == 2 else SEA); [fill(w, wh + P(196, 74, 30 * g), UP, P(0.4, 0, g), (44, 10, 54), SEA, "a very little whale", 446, 1130) for g in (-1, 1)]; [fill(w, wh + P(-70 + 16 * g * m, 80 + 34 * m, 0), Z, P(0.4 * g * m, 1, 0), (13, 10, 32), W.BLUE, "a very little whale", 446, 1130) for g in (-1, 1) for m in range(3)]
    for x in range(-13, 14):
        for z in range(-12, 13):
            h_ = math.sin(x * 0.6 + z * 0.7) + 0.4 * math.sin(x * 1.3 - z * 0.4); p = P(x * 84, -965 + 32 * h_, z * 84)
            if np.linalg.norm(p) < 1120: fill(w, p, UP + P(-0.24 * math.cos(x * 0.6 + z * 0.7), 0, -0.26 * math.cos(x * 0.6 + z * 0.7)), X, (81, 27, 81), W.BLUE if h_ > 1.0 else SEA, "the sea came up to his ankle", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then it fired", "he put it on his thumbnail", "a thing to hear with", "a very little whale", "and it was a ship", "he looked through it", "it was diamonds, and it broke", "he was only one mile")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nail": eye([-620, -200, -1440], [-220, -260, 0], 68),
    "face": eye([260, 420, -1420], [-160, 80, 0], 82),
    "friend": eye([160, -560, -1660], [40, -640, 0], 62),
}
PARTS = {"nucleus": "Druse", "membrane": "Fathoms", "cytoplasm": ("Telescope", "streams"), "sky": "Starchart"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3))]
HIVES = []
