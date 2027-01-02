"""He goes round and round and he is on the television, and nobody is watching.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hestoodontherecordplayerforaboutsevenyears"
SEED = 3736
NAME = "He Was the First One on It and He Had Nothing to Say"
DESCRIPTION = "They had made it, and it worked, or they thought so, and they had to have something to point it at. And it had to have very hot lights on it, and a person could not stand there, because a person went red and fell over. And somebody went out at dinner time, and he went to a toy shop, and he got a cat. And it was black and it was white, and that was a good thing, because it could not do any others. And they stood it on a record player, and it went round. And they lit it up. And in Kansas there was somebody with a set, and he had made it himself, and he looked in it, and it was all orange lines, and there were sixty of them. And in the lines there was a cat. And it went round, and there was its back. And then there was its face again. And it was on for two hours every day, and it was the only thing on, and it was on for years. And it did not get tired, and it did not ask for any money. And they turned the knobs, and the lines got thinner and there were more of them, and one day you could see its whiskers. And then they had people on, and they talked. And there are a great many programmes now. And some nights there is not one of them as good."
SUBJECT = "Felix the Cat, a papier-mache doll on a turntable, used by RCA for the first television test broadcasts in 1928."
ORIGIN = {
    "maker": "somebody who went out at dinner time, to a toy shop",
    "today": "about seven years, and it is only a test",
    "needs": "anybody at all to be watching",
}
CAT, LINES, LAMPS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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

    def cat(c, f, k, dom, part, up=UP, face=None, eye_=None):
        f = W.unit(f); s_ = W.unit(np.cross(up, f)); face = W.BLUE if face is None else face; eye_ = dom if eye_ is None else eye_
        ball(c, P(74, 64, 74) * k, dom, part, 25 * min(1.5, max(1, k)), 11, lambda q: face if q @ f > 0.45 and q @ up < 0.25 else dom)
        for e in (-1, 1):
            for m in range(3): fill(w, c + up * (58 + 22 * m) * k + s_ * (44 + 5 * m) * e * k, f, up, ((44 - 14 * m) * k, 15, 21 * k), dom, part, 446, 1130)
            fill(w, c + f * 70 * k + s_ * 25 * e * k + up * 18 * k, f, up, (25 * k, 14, 36 * k), W.BLUE, part, 446, 1130); fill(w, c + f * 86 * k + s_ * 21 * e * k + up * 14 * k, f, up, (11 * k, 12, 17 * k), eye_, part, 446, 1130)
            for m in (-1, 1): fill(w, c + f * 78 * k + s_ * 78 * e * k + up * (-14 + 12 * m) * k, f, W.unit(s_ * e + up * 0.14 * m), (6, 8, 74 * k), dom, part, 446, 1130)
        fill(w, c + f * 86 * k - up * 10 * k, f, s_, (15 * k, 13, 23 * k), eye_, part, 446, 1130)
    # they stood him on a record player and it went round
    for r in range(9):
        R = 400 + 52 * r; k = round(math.tau * R / 92)
        for n in range(k):
            a = math.tau * (n + 0.33 * r) / k; fill(w, P(math.cos(a) * R, -560, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (30 if r % 2 else 47, 14, 86), W.BLUE if (n - r) % 13 == 0 else LAMPS if r in (0, 1, 5) else W.BLUE if r % 3 == 2 else LINES, "a record player and it went round", 446, 1130) if math.hypot(R, 570) < 1130 else None
    A = P(800, -470, 260); tube(w, [A - UP * 60, A + UP * 60], [62, 54], LAMPS, "a record player and it went round", 10, 44); rod(A + UP * 30, P(560, -500, -300), 26, W.BLUE, "a record player and it went round", 48); fill(w, P(545, -515, -330), UP, Z, (58, 34, 80), LAMPS, "a record player and it went round", 446, 1130)
    # he was black and he was white, and that was a good thing
    f = W.unit(P(-0.18, 0, -1)); s_ = np.cross(UP, f); c = P(40, -330, -640); ball(c, P(92, 118, 84), CAT, "he did not get tired and he did not ask for money", 31, 12, lambda q: W.BLUE if q @ f > 0.7 and q[1] < 0.35 else CAT); cat(c + UP * 212, f, 1.45, CAT, "he did not get tired and he did not ask for money")
    for e in (-1, 1): tube(w, [c + s_ * 40 * e - UP * 100, c + s_ * 46 * e - UP * 200], [27, 25], CAT, "he did not get tired and he did not ask for money", 8, 36); ball(c + s_ * 52 * e - UP * 204 + f * 24, P(42, 24, 52), W.BLUE, "he did not get tired and he did not ask for money", 22, 10); tube(w, [c + s_ * 84 * e + UP * 70, c + s_ * 176 * e + UP * 10, c + s_ * 104 * e - UP * 40], [21, 20, 20], CAT, "he did not get tired and he did not ask for money", 7, 34); ball(c + s_ * 100 * e - UP * 46 + f * 26, 27, W.BLUE, "he did not get tired and he did not ask for money", 18, 9)
    tube(w, [c - f * 80 - UP * 60, c - f * 150 + s_ * 110, c - f * 130 + s_ * 210 + UP * 90, c - f * 130 + s_ * 190 + UP * 210], [17, 17, 16, 13], CAT, "he did not get tired and he did not ask for money", 6, 34)
    # and in Kansas it was all lines, and in the lines there was a cat
    ROWS_ = ("0011000000001100", "0011100000011100", "0011110000111100", "0011111111111100", "0111111111111110", "0111000110001110", "0110000110000110", "1110020110020111", "1110000110000111", "0111000220001110", "0100011111100010", "0110100000010110", "0011011111101100", "0001110000111000", "0000111111110000")
    for m in range(24):
        y = 880 - 41 * m
        for n in range(32):
            a = math.radians(170 - 160 * (n + 0.5) / 32); R = min(860, math.sqrt(max(1, 1120 ** 2 - y ** 2))); o = P(math.cos(a), 0, math.sin(a)); i_ = (n - 8); j_ = m - 1; g_ = ROWS_[j_][i_] if 0 <= i_ < 16 and 0 <= j_ < 15 else "0"; L = math.radians(160 / 32) * R * 0.93
            fill(w, o * R + UP * y, -o, P(-math.sin(a), 0, math.cos(a)), ((31, 13, L) if g_ != "0" else (13, 9, L)), {"0": LINES, "1": CAT, "2": W.BLUE}[g_], "in the lines there was a cat" if g_ != "0" else "he looked in it and it was all lines", 446, 1130)
    for e in (-1, 1): [fill(w, P(math.cos(math.radians(90 + 88 * e)) * 880, 800 - 82 * m, math.sin(math.radians(90 + 88 * e)) * 880) * (1 if m > 2 else 0.95), -Z, UP, (70, 50, 76), W.BLUE if m % 4 == 0 else LAMPS, "he had made it himself", 446, 1130) for m in range(12)]
    # there were very hot lights
    for e in (-1, 1):
        q = P(690 * e, 60, -480); d = W.unit(c + UP * 160 - q); tube(w, [q - d * 110, q - d * 30, q + d * 60, q + d * 74], [44, 104, 142, 122], LAMPS, "a person could not stand there", 13, 46, lambda t, k: W.BLUE if t > 0.93 else LAMPS); disc(q + d * 40, d, 84, W.BLUE, "a person could not stand there", 34, 11); rod(q - UP * 120, P(690 * e, -540, -480), 22, LINES, "a person could not stand there", 50)
        for i in range(7): v = math.tau * i / 7; a_, b_ = W.tangent_pair(d); dd = W.unit(d + 0.42 * (a_ * math.cos(v) + b_ * math.sin(v))); [fill(w, q + dd * (150 + 62 * m), a_, dd, (9, 9, 40), LAMPS, "a person could not stand there", 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he did not get tired and he did not ask for money", "in the lines there was a cat", "a person could not stand there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-250, -50, -1700], [30, -260, -620], 48),
    "lines": eye([0, 250, -1150], [0, 380, 700], 74),
    "lamp": eye([150, 100, -1500], [-600, 0, -480], 58),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Stapelia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kangaroo", "Mass", 1), ("Litocranius", "Charge", 4), ("Upupa", "Space", 4), ("Warthog", "Time", 4), ("Myrmecobius", "Time", 4))]
HIVES = []
