"""It is an onion and it is not an onion.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehaditwithaherring"
SEED = 3584
NAME = "It Would Have Bought a Ship and He Had It With a Herring"
DESCRIPTION = "He had been on a boat for a very long time, and he had come to tell a man that his things were here. And the man was so pleased. And he said, have a herring. And so he had a herring. And there was an onion on the side, and it was on a bit of velvet, and he thought, that is a funny place for an onion. And he put it in his pocket. And he said, thank you very much, and he went and he sat on a rope. And then the man looked at the velvet. And it had been a tulip. And it was going to have stripes on it, and there were only two in the world. And you could have had a house for it, and it would be on the canal, and it would have a garden. And people sold them to each other in the pub, and nobody had even seen it, it was in the ground, and there was only a bit of paper. And there were people who had sold the horse. And they all ran down to the boats, and the man had not got his hat on, and his wife was running, and the lady who did the washing was running. And he was sat there in the sun, on his rope, and he had got to the last bit. And he said, it was not very strong. And they told him what it was. And he thought about it. And a week after that, somebody in the pub said, who will give me something for this one, and nobody put their hand up. And that was the end of it, and it was only a flower."
SUBJECT = "The sailor who ate a Semper Augustus tulip bulb with his herring, thinking it an onion, during the Dutch tulip mania of 1637, a tale from Charles Mackay's Extraordinary Popular Delusions of 1841."
ORIGIN = {
    "maker": "a bit of velvet",
    "today": "he has got to the last bit",
    "needs": "somebody to say what it was before",
}
TULIP, SAILOR, CANAL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for n in range(6):                                                        # and it had been a tulip and it was going to have stripes on it: the core is inside
        a0 = math.radians((-90, -20, 33, 90, 147, 200)[n]); inner = n % 2; low = n == 0
        for m in range(15):
            u = m / 14
            if low and u > 0.26: continue
            y = -560 + 1330 * u ** 0.92; R = (250 + 470 * math.sin(math.pi * min(1, 0.06 + 0.60 * u)) ** 0.8) * (0.92 if inner else 1.04) + (90 * max(0, u - 0.8) / 0.2 if not inner else 0) + (260 * u if low else 0); wd = 0.70 * math.sin(math.pi * min(0.97, 0.20 + 0.78 * u)) ** 0.65; k = max(1, round(2 * wd * R / 92))
            for j in range(k):
                v = (j + 0.5) / k * 2 - 1; a = a0 + v * wd; rr = R + 26 * abs(v); p = P(math.cos(a) * rr, y, math.sin(a) * rr); fl = abs(v) < 0.16 + 0.05 * math.sin(m * 2.1 + n) or (abs(abs(v) - 0.62) < 0.14 and m % 3 != 0 and u > 0.3)
                (fill(w, p, P(math.cos(a), -0.25 + 0.5 * u, math.sin(a)), UP, (2 * wd * R / k * 0.93, 18, 92), W.BLUE if fl else TULIP, "it had been a tulip and it was going to have stripes on it", 446, 1130) if 485 < np.linalg.norm(p) < 1107 else None)
    for j in range(3):                                                        # the leaves
        a0 = math.radians((205, 335, 90)[j])
        for m in range(12): u = m / 11; R = 330 + 560 * u; p = P(math.cos(a0) * R, -640 + 520 * math.sin(u * 2.0), math.sin(a0) * R); [(fill(w, p + P(-math.sin(a0), 0, math.cos(a0)) * 58 * v * math.sin(math.pi * (0.12 + 0.86 * u)), P(-math.cos(a0) * math.cos(u * 2), 1, -math.sin(a0) * math.cos(u * 2)), P(math.cos(a0), 1.6 * math.cos(u * 2.0), math.sin(a0)), (108 * math.sin(math.pi * (0.12 + 0.86 * u)), 14, 72), W.BLUE if v > 0 and m % 3 == 0 else CANAL, "it was in the ground", 446, 1130) if 485 < np.linalg.norm(p) < 1100 else None) for v in (-1, 1)]
    sr = P(-560, -700, -560)                                                  # and he went and he sat on a rope
    for h in range(4): [fill(w, sr + P(math.cos(q) * (150 - 6 * h), 44 * h, math.sin(q) * (150 - 6 * h)), P(math.cos(q), 0, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (42, 42, 60), W.BLUE if (z + 2 * h) % 5 == 0 else CANAL, "he went and he sat on a rope", 446, 1130) for z in range(14) for q in [math.tau * z / 14] if np.linalg.norm(sr + P(math.cos(q) * 150, 44 * h, math.sin(q) * 150)) < 1106]
    ss = sr + UP * 176; sit(w, ss, W.unit(P(0.5, 0.1, -0.85)), SAILOR, 2.4, ((1.1, 1.0), (1.3, 1.9)), "he went and he sat on a rope"); hh = ss + UP * 332 + P(8, 0, -20); hd(hh, 80, P(0.5, 0.1, -0.85), SAILOR, W.BLUE, "he went and he sat on a rope"); fill(w, hh + UP * 84, UP, X, (112, 40, 112), TULIP, "he went and he sat on a rope", 446, 1130)
    on = ss + P(170, 260, -150); ball(on, (46, 50, 46), TULIP, "it was not an onion", 22, 13, lambda q: W.BLUE if abs(q[0]) < 0.2 else TULIP); tube(w, [on + UP * 46, on + UP * 88], [20, 7], CANAL, "it was not an onion", 6, 26)
    hr = P(-190, -640, -720); tube(w, [hr, hr + P(90, 6, -10), hr + P(170, 0, 0)], [16, 40, 14], CANAL, "he had a herring", 8, 34, lambda t, k: W.BLUE if k % 3 == 0 else CANAL); [fill(w, hr + P(200, 26 * e, 0), P(0, 0, -1), P(1, e, 0), (28, 13, 56), CANAL, "he had a herring", 446, 1130) for e in (-1, 1)]; disc(hr + P(80, -52, 0), UP, 140, W.BLUE, "he had a herring", 42, 14, lambda t: SAILOR if t > 0.8 else W.BLUE)
    for n in range(3):                                                        # and they all ran down to the boats
        c = P(280 + 170 * n, -740 + 30 * n, -640 + 120 * n); dd = (SAILOR, W.BLUE, SAILOR)[n]; man(w, c, UP, W.unit(P(-0.9, 0, -0.35)), dd, 1.9, ((1.6, 1.7 + 0.3 * n), (1.4, 1.2)), 0.8, part="they all ran down to the boats"); hd(c + UP * 366, 60, P(-0.9, 0, -0.35), TULIP if n == 1 else SAILOR, W.BLUE if n != 1 else SAILOR, "they all ran down to the boats")
    for n, a in enumerate((28, 62, 118, 152)):                                # you could have had a house for it, and it would be on the canal
        c = P(math.cos(math.radians(a)) * 860, -560, math.sin(math.radians(a)) * 860); f = W.unit(P(-c[0], 0, -c[2])); sd = P(-f[2], 0, f[0])
        for r in range(6):
            for i in (-1.5, -0.5, 0.5, 1.5):
                if r == 5 and abs(i) > 1: continue
                p = c + sd * 74 * i + UP * 92 * r; (fill(w, p, f, UP, (68, 22, 86), CANAL if r in (1, 3) and abs(i) < 1 else TULIP if r == 5 else W.BLUE if (r + n) % 3 == 0 else SAILOR, "it would be on the canal", 446, 1130) if 485 < np.linalg.norm(p) < 1104 else None)
    for x in range(-12, 13): [fill(w, P(x * 92, -890, z * 92), UP, X, (87, 13, 87), W.BLUE if (x + z * 2) % 5 == 0 else CANAL if (x + z) % 2 else SAILOR, "it would be on the canal, and it would have a garden", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -890, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was not an onion", "he had a herring", "he went and he sat on a rope", "they all ran down to the boats", "it would be on the canal")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tulip": eye([0, 160, -2050], [0, 20, 0], 80),
    "sailor": eye([-680, -260, -1520], [-200, -220, -40], 66),
    "runners": eye([640, -320, -1520], [200, -240, -40], 68),
}
PARTS = {"nucleus": "Bakes", "membrane": "Dinghies", "cytoplasm": ("Tulip", "even"), "sky": "Windmills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Crab", "Mass", 2))]
HIVES = []
