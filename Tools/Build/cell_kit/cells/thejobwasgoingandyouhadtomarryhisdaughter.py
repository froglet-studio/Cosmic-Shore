"""It is a church and he has walked all the way to it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thejobwasgoingandyouhadtomarryhisdaughter"
SEED = 3675
NAME = "He Asked for Four Weeks and It Was Four Months"
DESCRIPTION = "He was twenty and he had a job, and it was playing the organ, and it was in a very small town. And he had had a fight with a bassoon. And there was an old man a long way off and he was the best one there was. And so he said, can I have four weeks. And he walked. And it was two hundred and fifty miles, and he had a stick, and he had some cheese, and it was October. And his shoes went. And he got there and it was a big red church by the sea, and it had two towers, and he went in. And there was a sort of roaring, and it was the old man. And he had forty people up there, and trumpets, and drums, in all the little balconies. And he sat down at the back. And he did not go home. And he wrote it all out, by the light of the moon, he had done that when he was little and his brother had been cross. And the old man said, you can have it, this one, when I stop. But you have got to marry my daughter. And there had been one before him, and he had gone home the next day. And he had a look at her. And he walked back. And it was February. And they said, where have you been. And he played them a hymn, and it had got so many notes in it that they all got lost."
SUBJECT = "Johann Sebastian Bach's walk from Arnstadt to Lubeck in 1705 to hear Dieterich Buxtehude play the organ at the Marienkirche, and Buxtehude's daughter Anna Margareta."
ORIGIN = {
    "maker": "somebody who had walked for a fortnight",
    "today": "the old man has just put his foot down",
    "needs": "his daughter to be asked first",
}
CHURCH, ORGAN, PEOPLE = W.TEAMS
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
    # there was a sort of roaring and it was the old man: the pipes go up behind the core and round it in towers, tall in the middle and at the ends
    N = 27
    for n in range(N):
        a = math.radians(-6 + 192 * n / (N - 1)); o = P(math.cos(a), 0, math.sin(a)); tw = abs(math.sin(math.pi * 2.5 * n / (N - 1))) ; H = 700 + 560 * tw; R = 660 - 60 * tw; b = o * R - UP * 420; r_ = 38
        for m in range(int(H // 88)):
            c = b + UP * (88 * m + 44); mouth = m == 1
            for q in (-0.9, 0, 0.9): d = W.unit(-o * math.cos(q) + P(-o[2], 0, o[0]) * math.sin(q)); (fill(w, c + d * (r_ if not (mouth and q == 0) else 12), d, UP, (34, 13, 83), W.BLUE if mouth or m == int(H // 88) - 1 else ORGAN, "there was a sort of roaring and it was the old man", 446, 1130) if 500 < np.linalg.norm(c + d * r_) < 1090 else None)
        for u in range(2): p = b - UP * (50 + 86 * u) - o * 50; (fill(w, p, -o, UP, (84, 20, 82), W.BLUE if (n + u) % 4 == 0 else CHURCH, "it was a big red church by the sea", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
    # and he had forty people up there, in all the little balconies
    for e in (-1, 1):
        for lv in range(2):
            c = P(e * 760, -240 + 430 * lv, -330 + 60 * lv); ax_ = W.unit(P(-0.72 * e, 0, -0.69)); al = np.cross(UP, ax_)
            for i in range(-3, 4): p = c + al * 72 * i + ax_ * (70 - 7 * i * i); [fill(w, p - UP * 46 * v, W.unit(ax_ - al * 0.16 * i * -1), UP, (68, 16, 44), W.BLUE if (i + v) % 3 == 0 else CHURCH, "he had forty people up there in all the little balconies", 446, 1130) for v in range(2) if 500 < np.linalg.norm(p) < 1090]; fill(w, c + al * 72 * i - UP * 90, UP, al, (120, 16, 68), CHURCH, "he had forty people up there in all the little balconies", 446, 1130) if np.linalg.norm(c + al * 72 * i) < 1080 else None
            for i in (-1, 0, 1):
                b = c + al * 118 * i - UP * 80 - ax_ * 10; D_ = PEOPLE if (i + lv) % 2 else ORGAN
                if not 520 < np.linalg.norm(b + UP * 100) < 1060: continue
                man(w, b, UP, ax_, D_, 0.85, ((1.3, 1.6), (1.3, 1.6)), 0.1, part="he had forty people up there in all the little balconies"); hd(b + UP * 166, 32, ax_, W.BLUE, CHURCH, "he had forty people up there in all the little balconies"); tp = b + UP * 130 + ax_ * 60; [fill(w, tp + ax_ * (34 * m), W.unit(UP + ax_ * 0.2), ax_, (16 + 11 * m, 14, 32), W.BLUE if m == 3 else PEOPLE, "and there were trumpets", 446, 1130) for m in range(4)]
    # the old man, on the bench, with his back to you, and all the keys
    kb = P(0, -430, -470); [fill(w, kb + P(52 * i, 44 * v, 30 * v), W.unit(P(0, 1, -0.4)), X, (46, 16, 58), (W.BLUE if i % 2 else PEOPLE), "he played with his feet as well", 446, 1130) for i in range(-6, 7) for v in range(3) if np.linalg.norm(kb + P(52 * i, 44 * v, 30 * v)) > 500]
    him = P(0, -690, -600); sit(w, him, W.unit(P(0, 0, 1)), CHURCH, 1.75, ((1.4, 1.5), (1.4, 1.5)), "he played with his feet as well"); hd(him + UP * 250, 62, P(0.3, 0, 1), W.BLUE, PEOPLE, "he played with his feet as well"); [fill(w, P(70 * i, -800, -520), UP, Z, (52, 16, 150), W.BLUE if i % 2 else ORGAN, "he played with his feet as well", 446, 1130) for i in range(-6, 7) if np.linalg.norm(P(70 * i, -800, -520)) < 1090]
    # and he walked, and it was two hundred and fifty miles: the road goes round underneath, and there he is with his stick
    for i in range(40): a = math.radians(150 + 250 * i / 39); o = P(math.cos(a), 0, math.sin(a)); [(fill(w, o * (800 + 84 * v) - UP * (640 - 3.2 * i), UP, P(-o[2], 0, o[0]), (64, 26, math.radians(250) / 39 * 830 * 0.93), W.BLUE if (i + v) % 6 == 0 else PEOPLE, "he walked and it was two hundred and fifty miles", 446, 1130) if np.linalg.norm(o * (800 + 84 * v) - UP * (560 - 3.2 * i)) < 1090 else None) for v in (0,)]
    a = math.radians(228); w_ = P(math.cos(a) * 800, -585, math.sin(a) * 800); f = W.unit(P(math.sin(a) * -1, 0, math.cos(a))); man(w, w_, W.unit(UP + f * 0.1), f, ORGAN, 1.5, ((1.3, 1.0), (-0.5, 0.6)), 0.7, part="he had a stick and he had some cheese"); hd(w_ + UP * 292, 50, f, W.BLUE, CHURCH, "he had a stick and he had some cheese"); rod(w_ + f * 120 + UP * 8, w_ + f * 120 + UP * 260, 15, W.BLUE, "he had a stick and he had some cheese", 48, 3)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there were trumpets", "he played with his feet as well", "he had a stick and he had some cheese", "he had forty people up there in all the little balconies")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "organ": eye([0, 80, -2050], [0, 0, 0], 86),
    "him": eye([160, -160, -1700], [-160, -380, -300], 62),
    "side": eye([1150, 560, -1200], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Belfry", "membrane": "Tracery", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BoxJelly", "Charge", 4), ("Opisthocomus", "Space", 4), ("Delphinapterus", "Mass", 2), ("EagleRay", "Time", 2), ("Toucan", "Charge", 4))]
HIVES = []
