"""It is a loaf and it has got legs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyatetheirwayout"
SEED = 3369
NAME = "That Is Six and There Is One Left"
DESCRIPTION = "There were two boys and they were horrible. They had tied some bread to some string and got an old lady's chickens. And then when she had cooked them they went up on the roof and they fished them out of the chimney. And they sawed half way through a bridge. And they put a bang in the teacher's pipe. And they put beetles in their uncle's bed. And that is five. And it was Easter, and the baker had gone out, and he had locked the door. And they wanted a pretzel. So they came down the chimney, and they were black, and then they fell in the flour, and they were white. And there was a chair, and the pretzels were up on the top shelf, and it had a wonky leg. And then they were in the dough. And they stood up, and it all came up with them, and you could not tell which was which. And the baker came home. And he did not say anything. He rolled them up, one, two, and he patted the ends in, and he got the big paddle. And the oven was still hot. And in they went, and he shut the door and he had his tea. And they came out lovely and brown. And he put them against the wall to cool down. And everybody thought, well, that is that. And then it went crunch. And there was a hand. And they ate their way out like two mice, and they ran off, and they had not even said sorry. And that is only six."
SUBJECT = "Max and Moritz by Wilhelm Busch, sixth prank: the two bad boys fall into the baker's dough, are baked into loaves in the oven and gnaw their way out, pretzels, flour bin."
ORIGIN = {
    "maker": "a baker, and two boys who are not sorry",
    "today": "it is cooling down against the wall",
    "needs": "butter",
}
CRUST, BAKER, FLOUR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    for m in range(-10, 11):                                                  # and they came out lovely and brown
        for q in range(2 if abs(m) == 10 else 1):
            t = m / 10.4; sc = math.sqrt(1 - t * t) ** 0.8; x = 790 * t; k = max(9, round(44 * sc))
            for i in range(k):
                a = math.tau * (i + 0.5) / k; v = P(t * 0.7, math.sin(a), math.cos(a)); p = P(x, math.sin(a) * 520 * sc, math.cos(a) * 560 * sc); ph = (x - 0.62 * p[1]) / 330; g = abs(((ph + 0.5) % 1) - 0.5); front = p[2] < -120 and abs(p[1]) < 400 and abs(x) < 600
                if front and g < 0.19: continue
                fill(w, p, v, X, (math.tau * 540 * sc / k * 0.95, 11, 73), W.BLUE if front and g < 0.27 else CRUST, "lovely and brown", 446, 1130)
    for z, up in ((-230, 0.5), (170, 0.1)):                                   # it is a loaf and it has got legs
        pts = [P(700, -60, z), P(850, -30 + 200 * up, z - 60), P(930, -200 + 330 * up, z - 100), P(960, -330 + 420 * up, z - 130)]; tube(w, pts, [84, 66, 56, 46], BAKER, "it has got legs", 11, 46, lambda t, k: W.BLUE if k % 3 == 1 else BAKER); ball(pts[-1] + P(30, -30, -50), (50, 44, 90), FLOUR, "it has got legs", 32, 14)
    for g, tip in ((-1, P(-900, 60, -470)), (1, P(-330, 760, -400))):        # and there was a hand
        a0 = P(-640, 250, -260) if g < 0 else P(-420, 440, -240); tube(w, [a0, (a0 + tip) / 2 + P(-40, 40, -40), tip], [60, 48, 38], BAKER, "and there was a hand", 9, 40, lambda t, k: FLOUR if t > 0.75 else W.BLUE if k % 3 == 1 else BAKER); [rod(tip, tip + W.unit(tip - a0 + P(90 * q, 60 - 40 * abs(q), 0)) * 90, 20, FLOUR, "and there was a hand", 34) for q in (-1.5, -0.5, 0.5, 1.5)]
    hd = P(-740, 470, -330); ball(hd, 150, FLOUR, "horrible, both of them", 42, 14, lambda q: BAKER if (abs(q[1] - 0.12) < 0.13 and 0.25 < abs(q @ W.unit(P(0.75, 0, -0.65))) < 0.55 and q[2] < 0 and q[0] < 0.4) else W.BLUE if q[1] > 0.55 else FLOUR); [tube(w, [hd + UP * 110 + X * 20 * q, hd + P(30 * q, 200, -20), hd + P(80 + 40 * q, 270, -60), hd + P(160 + 36 * q, 256, -70)], [34, 30, 22, 12], CRUST, "horrible, both of them", 6, 38, lambda t, k: CRUST) for q in (-1, 0, 1)]
    fl = -760
    c = P(-430, fl, -560); f = W.unit(P(0.7, 0, -0.35)); k0 = 2.0; man(w, c, UP, f, BAKER, k0, ((1.2, 0.5), (1.0, 0.2)), 0.3, part="he did not say anything"); [fill(w, c + UP * (90 + 44 * r) + P(math.cos(a) * 100, 0, math.sin(a) * 100), P(math.cos(a), 0, math.sin(a)), UP, (54, 14, 42), W.BLUE if P(math.cos(a), 0, math.sin(a)) @ f > 0.2 else BAKER, "he did not say anything", 446, 1130) for r in range(4) for a in [math.tau * z / 11 for z in range(11)]]      # the baker came home
    ball(c + UP * (182 * k0 + 110), (92, 60, 92), W.BLUE, "he did not say anything", 38, 14); [fill(w, c + UP * (182 * k0 + 52) + P(math.cos(a), 0, math.sin(a)) * 64, P(math.cos(a), 0, math.sin(a)), UP, (42, 14, 34), BAKER, "he did not say anything", 446, 1130) for a in [math.tau * z / 9 for z in range(9)]]
    h0 = c + f * 150 + UP * 230; d = W.unit(P(0.92, 0.05, -0.12)); rod(h0 - d * 130, h0 + d * 300, 24, W.BLUE, "he got the big paddle", 50); [fill(w, h0 + d * (340 + 52 * m) + Z * 52 * q, UP, d, (49, 18, 49), CRUST if (m + q) % 3 else W.BLUE, "he got the big paddle", 446, 1130) for m in range(4) for q in (-1, 0, 1)]
    bn = h0 + d * 420 + UP * 60; ball(bn, (96, 44, 56), CRUST, "and two", 30, 13, lambda q: W.BLUE if abs(q[0]) < 0.12 else CRUST); [rod(bn + P(92, 0, 20 * g), bn + P(150, 34, 24 * g), 18, FLOUR, "and two", 28) for g in (-1, 1)]; ball(bn + P(-116, 20, 0), 32, FLOUR, "and two", 20, 11)
    for n in range(9):                                                        # they wanted a pretzel
        a = math.radians(-20 + 26 * n); c1 = P(math.cos(a) * 900, 330 + 250 * ((n * 0.618) % 1) - 200 * (n % 2), math.sin(a) * 560 + 200); c1 = c1 * min(1, 1020 / np.linalg.norm(c1))
        if np.linalg.norm(c1 * P(1 / 760, 1 / 500, 1 / 540)) < 1.35: c1 = c1 + UP * 240
        if np.linalg.norm(c1) > 1010: continue
        e, u = W.tangent_pair(W.unit(c1)); [fill(w, c1 + (e * math.sin(q * 2) * 74 + u * (math.cos(q) * 80 - 30 * math.cos(q * 3))), W.unit(c1), e * math.cos(q * 2) * 148 + u * (-math.sin(q) * 80 + 90 * math.sin(q * 3)), (22, 20, 34), W.BLUE if i % 5 == 0 else CRUST, "they wanted a pretzel", 446, 1130) for i, q in enumerate([math.tau * z / 22 for z in range(22)])]
    for x in range(-10, 11): [fill(w, P(x * 90, fl - 24, z * 90), UP, X, (85, 20, 85), W.BLUE if (x + z) % 2 else FLOUR if (x * 3 + z) % 5 else BAKER, "then they fell in the flour", 446, 1130) for z in range(-9, 9) if np.linalg.norm(P(x * 90, fl - 24, z * 90)) < 1108]
    for n in range(5): c1 = P(180 + 130 * n, fl + 10, -700 + 60 * n); [fill(w, c1 + UP * (28 + 46 * h) + P(math.cos(a), 0, math.sin(a)) * (52 + 16 * math.sin(h * 1.2)), P(math.cos(a), 0, math.sin(a)), UP, (50, 16, 44), W.BLUE if h == 2 else FLOUR, "then they fell in the flour", 446, 1130) for h in range(3 + n % 2) for a in [math.tau * z / 8 for z in range(8)]] if np.linalg.norm(c1) < 1060 and n != 1 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and two", "he got the big paddle", "horrible, both of them", "and there was a hand", "it has got legs", "limb", "he did not say anything", "they wanted a pretzel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "baker": eye([-160, -340, -1540], [-60, -500, 0], 62),
    "boy": eye([-1100, 420, -1000], [-240, 100, 0], 82),
    "legs": eye([1160, 100, -920], [200, -60, 0], 84),
}
PARTS = {"nucleus": "Bakes", "membrane": "Teapots", "cytoplasm": ("Toast", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Welwitschia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Goose", "Mass", 3), ("Tadpole", "Charge", 4), ("Porcupine", "Space", 3), ("Gallus", "Mass", 4))]
HIVES = []
