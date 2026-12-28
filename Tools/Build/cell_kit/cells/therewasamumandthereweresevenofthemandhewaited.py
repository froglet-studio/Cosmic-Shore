"""After you. And you. And there is a little one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasamumandthereweresevenofthemandhewaited"
SEED = 3935
NAME = "He Was Winning and He Stopped and Let Them Go Past"
DESCRIPTION = "It is a rowing boat and it is in a race, and those are ducks. And he was a very big man, and he was in front. And he looked round, and everybody on the side was shouting and pointing. And there was a mum duck, and she had got her ducklings, and they were in a line, and they were going across. So he stopped. And he leaned on his oars and he waited until the last one had gone. And the other man went past, he was miles in front. And so then he started again. And he caught him up and he won. And he won the whole thing, and he had the fastest time that anybody had done. And a girl who saw it said that all of the children liked him the best. I should think that they did."
SUBJECT = "Henry Bobby Pearce, Australian sculler, 1928 Amsterdam Olympics, stopped rowing for a family of ducks, still won gold"
ORIGIN = {
    "maker": "a very big man in a very thin boat",
    "today": "come on, come on, that is all of you, thank you",
    "needs": "some bread, no, you should give them peas",
}
WATER, BOAT, DUCKS = W.TEAMS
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
    # that is the mum, and she is enormous, and the core is in her, and she is not going to hurry
    BY = -300
    for r in range(11):
        ph = -0.95 + 0.215 * r; k = max(6, round(math.tau * 540 * math.cos(ph) / 92))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; d = P(math.cos(a) * math.cos(ph), math.sin(ph), math.sin(a) * math.cos(ph)); q = P(d[0] * 700, d[1] * (500 if d[1] > 0 else 470), d[2] * 505)
            if d[2] < -0.35 and math.hypot(d[0] * 1.25, d[1]) < 0.66 or np.linalg.norm(q) < 468: continue
            fill(w, q, W.unit(P(d[0] / 700, d[1] / 500, d[2] / 505)), W.unit(P(-d[2] * 1.3, 0, d[0])), (97, 8, math.tau * 600 * math.cos(ph) / k * 0.86), W.BLUE if (2 * n + 3 * r) % 9 == 0 else BOAT if d[0] > 0.75 and r % 2 else DUCKS, "it is the mum and she is not in a hurry", 446, 1130)
    for m in range(5): [fill(w, P(690 + 62 * m, 130 + 74 * m, (j_ - 1) * 74), W.unit(P(-0.7, 1, 0)), W.unit(P(1, 0.9, 0)), (68, 15, 88), W.BLUE if (m + j_) % 3 == 0 else DUCKS, "it is the mum and she is not in a hurry", 446, 1130) for j_ in range(3)]
    tube(w, [P(-560, 270, -40), P(-690, 430, -60), P(-730, 590, -80)], [150, 118, 110], DUCKS, "it is the mum and she is not in a hurry", 13, 52, lambda t, k: W.BLUE if k == 2 else DUCKS); H = P(-740, 700, -100); ball(H, P(160, 150, 150), DUCKS, "it is the mum and she is not in a hurry", 54, 13); [fill(w, H + P(-178 - 48 * m, -30 + 26 * v, 0), W.unit(P(-0.15, 1 if v else -1, 0)), Z, (52, 17, 112 - 14 * m), W.BLUE if m == 1 and v else BOAT, "it is the mum and she is not in a hurry", 446, 1130) for m in range(3) for v in range(2)]; [ball(H + P(-70, 52, e * 146), P(24, 26, 16), BOAT, "it is the mum and she is not in a hurry", 17, 12) for e in (-1, 1)]
    for n in range(9): t = n / 8; fill(w, P(-260 + 660 * t, 80 - 40 * t + 150 * math.sin(math.pi * t) * 0 - 0, -536 + 90 * abs(t - 0.45)), W.unit(P(0.1, 0.1, -1)), W.unit(P(1, 0.12, 0)), (0.1 + 60, 16, 72), BOAT if n % 2 else W.BLUE, "it is the mum and she is not in a hurry", 446, 1130) if False else None
    # and there are seven of them, and they are in a line, and that one is looking at him
    WY = -520
    for i in range(7):
        a = math.radians(-6 - 24 * i) + 0.35; R = 730; c = P(R * math.cos(a) * 1.05, WY + 52, R * math.sin(a)); f = W.unit(P(R * math.sin(a), 0, -R * math.cos(a) * 1.0)); s = 1.0 - 0.05 * i if i < 6 else 0.62; ball(c, P(74 * s, 52 * s, 74 * s), W.BLUE if i == 6 else DUCKS, "there were seven of them in a line", 34, 12); h = c + UP * 92 * s + f * 52 * s; ball(h, P(40, 40, 40) * s, DUCKS, "there were seven of them in a line", 24, 12); g = f if i != 4 else W.unit(P(-c[0], 0, -900 - c[2])); [fill(w, h + g * (58 * s + 16) - UP * 8 + UP * 9 * v, W.unit(UP * (1 if v else -1) + g * 0.1), g, (34, 12, 38), BOAT, "there were seven of them in a line", 446, 1130) for v in range(2)]
    # that is him, and his boat is ever so thin, and he is leaning on his oars
    c = P(-120, WY + 60, -860); ax = W.unit(P(0.5, 0, 0.14)); sd = P(-ax[2], 0, ax[0])
    for i in range(13): x = (i - 6) * 66; hw = 52 * math.sqrt(max(0.05, 1 - (x / 440) ** 2)); [fill(w, c + ax * x + sd * e * hw + UP * (-14), W.unit(sd * e - UP * 0.5), ax, (54, 13, 61), W.BLUE if i % 4 == 0 else BOAT, "that is him and he is leaning on his oars", 446, 1130) for e in (-1, 1) if np.linalg.norm(c + ax * x + sd * e * hw) < 1090]
    sit(w, c + UP * 14, ax, BOAT, 2.0, ((0.9, 0.9), (0.9, 0.8)), "that is him and he is leaning on his oars"); hd(c + UP * 262, 54, W.unit(ax * 0.6 + P(0.5, 0, 0.6)), W.BLUE, WATER, "that is him and he is leaning on his oars", False)
    for e in (-1, 1): a_ = c + ax * 60 + sd * e * 60 + UP * 90; b_ = c + ax * (-40) + sd * e * 330 + UP * (-20) + P(0, 0, 0); (rod(a_, b_, 17, W.BLUE, "that is him and he is leaning on his oars", 62) if np.linalg.norm(b_) < 1090 else rod(a_, a_ + (b_ - a_) * 0.55, 17, W.BLUE, "that is him and he is leaning on his oars", 62)); (fill(w, b_, W.unit(UP + ax * 0.6), W.unit(b_ - a_), (54, 14, 96), WATER, "that is him and he is leaning on his oars", 446, 1130) if np.linalg.norm(b_) < 1080 else None)
    # that is the water, and it has got ripples off every one of them
    for i in range(24):
        for j_ in range(24):
            x, z = (i - 11.5) * 92, (j_ - 11.5) * 92; q = P(x, WY - 60 + 13 * math.sin(math.hypot(x, z) / 58.0) + 8 * math.sin(x / 90), z); r = math.hypot(x, z)
            if r > 960 or np.linalg.norm(q) < 480: continue
            fill(w, q, W.unit(P(-0.2 * math.cos(r / 58.0) * x / (r + 1), 1, -0.2 * math.cos(r / 58.0) * z / (r + 1))), X, (87, 10, 87), W.BLUE if int(r // 92) % 3 == 0 and (i + j_) % 2 else BOAT if r > 900 and (i + j_) % 3 == 0 else WATER, "and it is the river and it has got ripples", 446, 1130)
    # everybody is on the side and they are pointing
    for i in range(15): a = math.radians(18 + 144 * i / 14); c = P(math.cos(a) * 950, WY - 40, math.sin(a) * 950); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (WATER, BOAT)[i % 2]; man(w, c, UP, f, C, 1.0, ((1.1, 1.7 if i % 3 else 2.6), (0.4, 0.5 if i % 2 else 2.4)), 0.1, part="everybody was shouting and pointing"); hd(c + UP * 196, 30, f, W.BLUE, DUCKS, "everybody was shouting and pointing", i % 4 == 1)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were seven of them in a line", "that is him and he is leaning on his oars", "everybody was shouting and pointing")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mum": eye([0, 350, -1950], [-60, 40, 0], 68),
    "him": eye([-500, 100, -1850], [-100, -380, -820], 44),
    "line": eye([1000, 700, -1600], [150, -360, -300], 54),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Mass", 4), ("Pagurus", "Space", 4), ("Platypus", "Charge", 3), ("Guitarfish", "Time", 4), ("Remora", "Mass", 4))]
HIVES = []
