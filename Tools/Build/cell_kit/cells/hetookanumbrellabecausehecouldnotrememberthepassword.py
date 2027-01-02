"""Good morning. Is it raining bullets? Come under, padre.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hetookanumbrellabecausehecouldnotrememberthepassword"
SEED = 4149
NAME = "He Opened It on the Bridge and He Took the Vicar Across"
DESCRIPTION = "It is an umbrella, and it is on a bridge, and there is a very big fight all round it, and it is not raining. And there was a major, and he could never remember the password. And he thought, only a silly Englishman would have an umbrella in a battle, and so they will know that it is me. And he jumped out of an aeroplane with it. And he had a bowler hat too. And the soldiers were in a town, and there was a bridge, and there were not enough of them. And a tank came. And he put his umbrella through the little hole and he poked the driver in the eye with it. And the tank had to stop. And there was a vicar who wanted to get across the road, and there were bombs coming down, and he said, do not worry about it, I have got an umbrella. And he put it up, and he took his arm, and they went over. And his friend said, that will not do you any good. And he said, but what if it rains? And he got caught, and he climbed out of the hospital window, and he painted houses, and he pretended that he could not hear, and he rode home on a bicycle. And they made a film, and they said, nobody would believe that bit."
SUBJECT = "Major Digby Tatham-Warter, umbrella at Arnhem bridge 1944, bowler hat, disabled armoured car"
ORIGIN = {
    "maker": "the middle of the umbrella, it is dry there",
    "today": "bang, good morning, bang, whizz, plop, thank you",
    "needs": "a spare one for the driver",
}
BROLLY, SOLDIER, BRIDGE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the umbrella, it is as big as a circus, it is up over the core, it has got points, and that is the stick
    FY = -800; PU = "that is the umbrella and it is up"
    for m in range(8):
        for r in range(11):
            t = (r + 0.8) / 11; pol = math.radians(4 + 80 * t); wid = math.tau / 8
            for h in range(-3, 4):
                n_ = 1 if r < 1 else 3 if r < 4 else 5 if r < 7 else 7
                if abs(h) > n_ // 2: continue
                b = wid * (m + 0.5) + wid * 0.94 * h / n_; R = 880 + 30 * math.cos(8 * b) * t; q = P(math.sin(pol) * math.cos(b) * R, math.cos(pol) * R - 0 + 60 * t * (1 - math.cos(8 * b)) * 0.5, math.sin(pol) * math.sin(b) * R)
                if (r == 10 and h == 0) or np.linalg.norm(q) > 1080: continue
                nn = W.unit(q); al = W.unit(P(math.cos(pol) * math.cos(b), -math.sin(pol), math.cos(pol) * math.sin(b))); fill(w, q, nn, al, (R * math.sin(pol) * wid / n_ * 0.9, 13, 104), W.BLUE if abs(h) == n_ // 2 and r > 6 and h > 0 else SOLDIER if m % 2 else BROLLY, PU, 446, 1130)
    [fill(w, P(0, 905 + 44 * g, 0), X, UP, (26 - 5 * g, 26 - 5 * g, 40), W.BLUE, "and that is the pointy bit", 446, 1130) for g in range(4)]
    [fill(w, P(0, y, 0), X, UP, (30, 30, 70), W.BLUE, "that is the stick", 446, 1130) for y in (470, 545, 620, 695, 770, -470, -545, -620)]; [fill(w, P(70 - 70 * math.cos(b), -640 - 0 - 70 * math.sin(b), 0), P(-math.cos(b), -math.sin(b), 0), P(math.sin(b), -math.cos(b), 0), (30, 28, 42), BROLLY, "that is the stick", 446, 1130) for n in range(6) for b in [math.radians(18 + 32 * n)]]
    # that is the major, he has got a bowler hat, that is the vicar on his arm, that is the tank and it is cross
    PM = "that is the major and that is the vicar"; f = W.unit(P(-0.5, 0, -0.85))
    for (x, z, C, vic) in ((-40, -780, BROLLY, 0), (110, -760, BRIDGE, 1)): c = P(x, FY + 60, z); man(w, c, UP, f, C, 1.8, ((0.4, 2.4), (0.5, 0.7)) if not vic else ((0.4, 0.7), (0.3, 0.4)), 0.3, part=PM); hd(c + UP * 352, 50, f, W.BLUE, C, PM, False); [fill(w, c + UP * (404 + 24 * g), UP, f, (124 - 40 * min(g, 1), 20, 124 - 40 * min(g, 1)), BROLLY if not vic else W.BLUE, PM, 446, 1130) for g in range(3 if not vic else 1)]
    o = P(-150, FY + 560, -800); [fill(w, o + P(math.cos(b) * 74, -18, math.sin(b) * 74), W.unit(P(math.cos(b) * 0.4, 1, math.sin(b) * 0.4)), P(math.cos(b), -0.4, math.sin(b)), (56, 12, 94), W.BLUE if n % 2 else BROLLY, "and that is the real one, it is a bit small", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, o - UP * (40 + 50 * g), X, UP, (12, 12, 46), W.BLUE, "and that is the real one, it is a bit small", 446, 1130) for g in range(4)]
    PT4 = "that is the tank and he has been poked in the eye"; o = P(-560, FY + 150, -430); [fill(w, o + P((i - 2) * 88, 88 * j - 20, e * 128), Z, UP, (82, 18, 82), W.BLUE if (i + j) % 5 == 0 else BRIDGE, PT4, 446, 1130) for i in range(5) for j in range(2) for e in (-1, 1)]; [fill(w, o + P((i - 2) * 88, 130, k_ * 88), UP, X, (82, 18, 82), BRIDGE, PT4, 446, 1130) for i in range(5) for k_ in (-1, 0, 1)]; [fill(w, o + P(math.cos(b) * 112, 190 + 76 * g, math.sin(b) * 112), P(math.cos(b), 0, math.sin(b)), UP, (82, 18, 70), BROLLY if n == 2 and g == 0 else BRIDGE, PT4, 446, 1130) for g in range(2) for n in range(8) for b in [math.tau * n / 8]]; [fill(w, o + P(-30, 190, -150 - 62 * g), UP, Z, (32, 32, 58), W.BLUE if g == 4 else BRIDGE, PT4, 446, 1130) for g in range(5)]
    [fill(w, o + P((i - 2) * 88 + math.cos(b) * 34, -76 + math.sin(b) * 34, -152), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (20, 16, 32), SOLDIER, PT4, 446, 1130) for i in range(5) for n in range(6) for b in [math.tau * n / 6]]
    PF = "and those are the bangs"
    for i in range(9): a = math.radians((150, 120, 95, 66, 40, 12, 172, 345, 330)[i]); c = P(math.cos(a) * 840, -330 + 120 * math.sin(3.1 * i), math.sin(a) * 840); [fill(w, c + v * 52, W.unit(np.cross(v, P(0.31, 0.2, 0.9))), v, (24, 16, 82), SOLDIER if n % 3 else W.BLUE, PF, 446, 1130) for (n, v) in enumerate(W.fibonacci(13))]

    for i in range(13):
        a = math.radians(20 + (160 - (20)) * i / max(1, 13 - 1)); c = P(math.cos(a) * 790, FY + 10, math.sin(a) * 790); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (SOLDIER, BRIDGE, SOLDIER, BROLLY)[i % len((SOLDIER, BRIDGE, SOLDIER, BROLLY))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.45, ((0.9, 1.3), (0.9, 1.1)), 0.15, part="those are the soldiers and there are not enough of them"); hd(c + UP * 1.45 * 196, 27 * 1.45, W.unit(f + UP * 0.3), W.BLUE, (SOLDIER, BRIDGE, SOLDIER, BROLLY)[(i + 1) % len((SOLDIER, BRIDGE, SOLDIER, BROLLY))], "those are the soldiers and there are not enough of them", i % 3 == 0)

    floors.lay(w, "plait", FY - 6, "that is the bridge and it is Arnhem", BRIDGE, BROLLY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the major and that is the vicar", "and that is the real one, it is a bit small", "that is the tank and he has been poked in the eye", "and those are the bangs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "brolly": eye([-60, 160, -1950], [0, 60, 0], 92),
    "major": eye([-300, -250, -1950], [-40, -560, -720], 48),
    "above": eye([-700, 1300, -1300], [0, 200, 0], 76),
}
PARTS = {"nucleus": "Lightship", "membrane": "Tracery", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Archaeopteryx", "Mass", 4), ("Snakefly", "Space", 4), ("Macroglossum", "Charge", 4), ("Drongo", "Space", 4))]
HIVES = []
