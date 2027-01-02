"""It is a fish and there is somebody having his tea in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadacandleandatable"
SEED = 3522
NAME = "There Was a Light On Right at the Back"
DESCRIPTION = "He was made of wood, and he had not been to school for ages, and he had been in the sea, and he had been swallowed. And it was very dark, and it was slippery, and it smelled of fried fish. And it was as long as a train, and that was without its tail. And it had got asthma, so there was a big wind and then there was not one. And a long way off there was a little light. So he went to see. And there was a table, and there was a candle, and it was stuck in a green bottle. And there was a little old man all white, and he was having some fish for his tea, only it was still alive, and it kept jumping out of his mouth. And it was his dad. And he had been in there for two years. He had been looking for him. And he had found a whole ship in there, and it had had biscuits on it, and raisins, and he had just got to the last candle. And the boy said, come on. And they went on their tiptoes, up the throat, and along the tongue, and it was as wide as a road. And there were three rows of teeth. And it was asleep with its mouth open, because of its chest. And you could see the stars. And he said, get on my back."
SUBJECT = "Pinocchio by Carlo Collodi, 1883: inside the Terrible Dogfish with Geppetto at a table lit by a candle in a green glass bottle, walking out over the tongue past three rows of teeth under the stars."
ORIGIN = {
    "maker": "it was just swimming along with its mouth open",
    "today": "he has only got the one candle left",
    "needs": "a bigger boat",
}
SUPPER, FISH, DAD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r in range(9):                                                        # and it was as long as a train, and it was very dark
        z = -560 + 150 * r; R = 860 * math.sqrt(max(0.05, 1 - (z / 1150) ** 2)) + 60 * (r % 2); k = round(math.tau * R / 100)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k
            if z < -200 and math.sin(a) < -0.62: continue
            p = P(math.cos(a) * R * 1.12, math.sin(a) * R, z); n_ = P(-math.cos(a), -math.sin(a), 0)
            if 470 < np.linalg.norm(p) < 1130: fill(w, p, n_, P(-math.sin(a), math.cos(a), 0), (118 if r % 2 else 60, 9 if r % 2 else 25, 92), W.BLUE if (i * 3 + r) % 11 == 0 else DAD if r % 2 == 0 and i % 3 == 0 else FISH, "it was as long as a train", 446, 1130)
    for q, (R, z) in enumerate(((490, -130), (570, -40), (650, 60))):          # there were three rows of teeth
        for i in range(26 + 4 * q):
            a = math.tau * (i + 0.5 * (q % 2)) / (26 + 4 * q)
            if abs(math.sin(a)) < 0.16: continue
            d = P(math.cos(a), math.sin(a), 0); [fill(w, d * (R + 70 - 46 * v) * 1.0 + Z * (z - 20 * v), P(0, 0, -1), d, (60 - 26 * v, 26 - 6 * v, 44), W.BLUE if v or q == 1 else SUPPER, "there were three rows of teeth", 446, 1130) for v in (0, 1) if R + 70 - 46 * v > 450]
    for i in range(12):                                                       # along the tongue, and it was as wide as a road
        for x in range(-4, 5):
            z = -900 + 92 * i; y = -590 - 60 * math.cos((z + 200) / 520) - 7 * x * x * -1 - (24 if x == 0 else 0); p = P(x * 82 * (1 - 0.02 * i), y, z)
            if 480 < np.linalg.norm(p) < 1120: fill(w, p, P(-0.17 * x, 1, 0), Z, (76, 26, 86), W.BLUE if x == 0 and i % 2 == 0 or (i * 5 + x * 3) % 17 == 0 else DAD, "it was as wide as a road", 446, 1130)
    t0 = P(-250, -480, -640)                                                  # and there was a table, and there was a candle
    disc(t0, UP, 170, SUPPER, "there was a table", 48, 22, lambda t: W.BLUE if 0.55 < t < 0.75 else SUPPER); rod(t0 - UP * 130, t0 - UP * 20, 40, SUPPER, "there was a table", 50); tube(w, [t0 + UP * 20, t0 + UP * 80, t0 + UP * 116, t0 + UP * 160], [42, 42, 18, 16], FISH, "it was stuck in a green bottle", 9, 34); rod(t0 + UP * 170, t0 + UP * 250, 22, W.BLUE, "there was a candle", 38)
    for v in range(3): tube(w, [t0 + UP * (262 + 0 * v), t0 + UP * 300 + X * (10 - 10 * v), t0 + UP * 372 + X * 6], [16, 34, 6], SUPPER, "there was a candle", 7, 32) if v == 0 else None
    [fill(w, t0 + UP * 312 + P(math.cos(a), math.sin(a), 0) * (100 + 44 * v), P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (15, 11, 34), W.BLUE if v else SUPPER, "there was a candle", 446, 1130) for v in (0, 1) for a in [math.tau * z / 12 for z in range(12)]]
    fs = t0 + P(80, 30, -40); tube(w, [fs + P(-60, 0, 0), fs + P(0, 18, 0), fs + P(60, 40, 0)], [18, 30, 12], FISH, "it kept jumping out of his mouth", 7, 32)
    dd = P(-520, -560, -560); sit(w, dd, P(1, 0, -0.35), DAD, 2.2, ((1.1, 1.4), (1.1, 0.9)), "it was his dad"); [fill(w, dd + P(46 + 8 * v + 8 * m, 158 - 38 * m, -34 + 26 * v), P(1, 0.1, -0.3), UP, (24, 13, 38), W.BLUE, "it was his dad", 446, 1130) for m in range(4) for v in (-1, 0, 1)]
    bo = P(190, -660, -720); man(w, bo, UP, W.unit(P(-1, 0.2, 0.1)), SUPPER, 2.1, ((1.2, 2.2), (1.2, 1.9)), 0.5, hat=DAD, part="he was made of wood"); rod(bo + P(-46, 390, -10), bo + P(-210, 420, -14), 15, W.BLUE, "he was made of wood", 34)
    for n in range(3): sh = P(560, -420 + 90 * n, -380 + 60 * n)
    sh = P(620, -380, -330); [fill(w, sh + P(-150 + 60 * i, -70 * v + 34 * abs(i - 2.5) * 0.7, 30 * math.sin(i)), P(0, 0, -1), X, (62, 34, 56), W.BLUE if (i + v) % 4 == 0 else SUPPER, "he had found a whole ship in there", 446, 1130) for i in range(6) for v in range(3) if abs(i - 2.5) < 3 - 0.6 * v]; rod(sh + UP * 60, sh + P(-60, 380, 20), 24, SUPPER, "he had found a whole ship in there", 50); rod(sh + P(-150, 250, 10), sh + P(80, 290, 10), 16, W.BLUE, "he had found a whole ship in there", 46); [fill(w, sh + P(-110 + 60 * i, 180 - 56 * v, 0), P(0, 0.1, -1), X, (52, 11, 56), DAD if (i + v) % 3 else W.BLUE, "he had found a whole ship in there", 446, 1130) for i in range(4) for v in range(2)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it kept jumping out of his mouth", "there was a candle", "it was stuck in a green bottle", "there was a table", "it was his dad", "he was made of wood", "he had found a whole ship in there")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "inside": eye([0, 100, -1950], [0, -60, 0], 78),
    "table": eye([-420, -160, -1500], [-180, -260, -200], 66),
    "ship": eye([700, 120, -1500], [160, -140, 0], 74),
}
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Thatoneplease", "cytoplasm": ("Bubbles", "even"), "sky": "Gullet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
