"""It is three horses and they will not say where they are going.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyareallverygoodworkers"
SEED = 3350
NAME = "He Only Wants the Ones Who Have Died"
DESCRIPTION = "A man came to our town. He was not fat and he was not thin. And he went round to see all of the people who had big houses, and he had tea, and he was so polite. And then he said, have you got many dead ones. And they had to pay tax on all of the people who worked for them, and they only counted up every few years, so if somebody died then you still had to pay for him. And he said, I will have them. And one man just gave him his. And there was an old lady with feathers stuck to her, and she said, what do you want them for, are you going to dig them up. And she thought that she was selling them too cheap. And one man was like a bear, and he said, a hundred roubles, and that one could build a cart, and that one did not drink. And he said, but they are dead. And he said, well, yes. And he got four hundred. And he had all of their names in a box, and he looked at them at night. And there was a Stepan who was a carpenter, and he was seven feet tall. And he wondered what had happened to him. And then there was a ball and somebody said it out loud. And he had to go, quickly. And there were three horses and they just went. And there were bells on. And everything else got out of the way. And where is it off to. It does not say."
SUBJECT = "Dead Souls by Gogol: Chichikov buys the names of dead serfs from landowners, Korobochka, Sobakevich, and drives off in his britzka, the flying Russian troika of three horses with bells"
ORIGIN = {
    "maker": "a carpenter who was seven feet tall, and dead",
    "today": "it is going past somebody else's house",
    "needs": "to be asked where it is off to",
}
HORSE, NAMES, BOW = W.TEAMS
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
    for i in range(34):                                                       # there were three horses and they just went
        a = math.radians(-32 + 244 * i / 33); v = P(math.cos(a), math.sin(a), 0); c = v * 540 + P(0, 20, -120)
        [fill(w, c + v * 52 * q + Z * z, v if q else -v, P(-v[1], v[0], 0), (40, 34, 42), W.BLUE if (i // 2) % 4 == 0 else NAMES if (i // 2) % 4 == 2 and q else BOW, "there were bells on", 446, 1130) for q in (0, 1) for z in (-24, 24)]
    for n in range(5): a = math.radians(50 + 20 * n); v = P(math.cos(a), math.sin(a), 0); c = v * 470 + P(0, 20, -190) - UP * 0; [fill(w, c + P(math.cos(b) * R, -26 * h, math.sin(b) * R), P(math.cos(b), 0.3, math.sin(b)), UP, (R * 0.95, 13, 26), W.BLUE if h == 2 else BOW, "there were bells on", 446, 1130) for h, R in enumerate((16, 26, 36)) for b in [math.tau * z / 7 for z in range(7)]]
    def horse(c, f, k, nod, part, HORSE=HORSE, MANE=NAMES):
        f = W.unit(f); s = np.cross(UP, f); h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
        tube(w, [h(-190, 250), h(-90, 240), h(30, 236), h(110, 250)], [84 * k, 90 * k, 86 * k, 76 * k], HORSE, part, 14, 46, lambda t, j: W.BLUE if j == 2 else HORSE)
        tube(w, [h(120, 280), h(186, 360), h(230, 440 + nod), h(262, 470 + nod)], [66 * k, 54 * k, 44 * k, 44 * k], HORSE, part, 11, 40, lambda t, j: W.BLUE if j == 3 else HORSE)
        tube(w, [h(262, 480 + nod), h(330, 440 + nod), h(392, 396 + nod)], [48 * k, 38 * k, 30 * k], HORSE, part, 10, 36, lambda t, j: W.BLUE if j == 3 else HORSE)
        for g in (-1, 1):
            fill(w, h(306, 474 + nod, 40 * g), s * g, f, (22 * k, 13, 24 * k), BOW, part + " and eyes", 446, 1130); [fill(w, h(252 - 6 * m, 536 + nod + 28 * m, 26 * g), f, UP, ((26 - 9 * m) * k, 13, 28 * k), HORSE, part + " and eyes", 446, 1130) for m in range(2)]
            fill(w, h(408, 392 + nod, 14 * g), f, UP, (12 * k, 13, 14 * k), W.BLUE, part + " and eyes", 446, 1130)
            fl = 1 if g > 0 else -0.4
            tube(w, [h(100, 210, 40 * g), h(150 + 60 * fl, 150 + 20 * fl, 44 * g), h(170 + 100 * fl, 60 + 70 * fl, 44 * g)], [32 * k, 25 * k, 20 * k], HORSE, part, 8, 38, lambda t, j: W.BLUE if t > 0.85 else HORSE)
            tube(w, [h(-180, 220, 44 * g), h(-230 - 40 * fl, 130, 48 * g), h(-200 - 120 * fl, 40, 48 * g)], [40 * k, 28 * k, 20 * k], HORSE, part, 8, 40, lambda t, j: W.BLUE if t > 0.85 else HORSE)
        for m in range(8): t = m / 7; b = h(120 + 130 * t, 340 + 180 * t + nod * t); [fill(w, b - f * (40 + 34 * q) * k + UP * (20 + 12 * math.sin(m + q)) * k, s, UP * 0.5 - f, (24 * k, 14, 38 * k), W.BLUE if q == 2 else MANE, part + " and eyes", 446, 1130) for q in range(3)]
        [fill(w, h(108 + 6 * math.cos(b), 262, 0) + (UP * math.sin(b) + s * math.cos(b)) * 88 * k, UP * math.sin(b) + s * math.cos(b), UP * math.cos(b) - s * math.sin(b), (34 * k, 24, 42 * k), BOW if i % 3 else W.BLUE, "there were bells on", 446, 1130) for i, b in enumerate([math.tau * z / 13 for z in range(13)])]
    horse(P(0, -880, -330), P(0.02, 0, -1), 1.16, -10, "there were three horses"); horse(P(-470, -830, -210), P(-0.62, 0, -0.78), 1.1, -50, "there were three horses", NAMES, HORSE); horse(P(480, -830, -210), P(0.62, 0, -0.78), 1.1, -50, "there were three horses", NAMES, HORSE)
    for g in (-1, 1): rod(P(g * 470, -260, -140), P(g * 180, -560, 100), 18, BOW, "there were bells on", 54); rod(P(g * 300, -560, -340), P(g * 200, -520, 420), 13, W.BLUE, "there were bells on", 54)
    bz = P(0, -500, 560)                                                      # and he had to go, quickly
    for x in range(-3, 4): [fill(w, bz + P(x * 78, -80 + 66 * y, 90 * (1 - 0.1 * abs(x)) - 220 * (y < 1)), P(0.1 * x, 0.2, 1 if y else -1), UP, (74, 24, 62), W.BLUE if y == 3 else BOW if (x + y) % 2 else NAMES, "he had to go quickly", 446, 1130) for y in range(5) if 456 < np.linalg.norm(bz + P(x * 78, -80 + 66 * y, 0)) < 1080]
    for g in (-1, 1):
        for z in (-60, 230): [fill(w, bz + P(g * 330, -200 + math.sin(b) * 130, z + math.cos(b) * 130), P(g, 0, 0), P(0, math.cos(b), -math.sin(b)), (30, 26, 44), W.BLUE if i % 4 == 0 else BOW, "he had to go quickly", 446, 1130) for i, b in enumerate([math.tau * q / 18 for q in range(18)]) if np.linalg.norm(bz + P(g * 330, -200 + math.sin(b) * 130, z + math.cos(b) * 130)) < 1110]
    for n in range(46):                                                       # he had all of their names in a box
        t = n / 45; a = math.radians(200 - 220 * ((n * 0.618) % 1)); R = 700 + 260 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, math.sin(a) * R * 0.8 + 60, 120 + 300 * ((n * 0.5698) % 1)); c = c * min(1, 1050 / np.linalg.norm(c))
        e = W.unit(P(math.cos(n), 0.5 * math.sin(n * 2), 0.4 * math.sin(n))); u = W.unit(np.cross(P(0.2 * math.sin(n), 0.1, -1), e)); nn = np.cross(e, u); [fill(w, c + e * 36 * q + u * 34 * r, nn, e, (32, 12, 35), W.BLUE if r == 0 else NAMES, "he had all of their names in a box", 446, 1130) for q in (-1, 0, 1) for r in (-1, 0, 1)]
    for x in range(-9, 10): [fill(w, P(x * 92 + 40 * math.sin(z), -915 + 14 * math.sin(x * 1.3 + z), z * 92), UP + X * 0.2 * math.cos(x * 1.3 + z), Z, (60, 20, 86), W.BLUE if (x + z) % 4 else BOW, "everything else got out of the way", 446, 1130) for z in range(-7, 8) if np.linalg.norm(P(x * 92, -930, z * 92)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and eyes", "there were bells on", "there were three horses", "he had to go quickly", "he had all of their names in a box")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horses": eye([-260, -260, -1480], [0, -480, 0], 78),
    "side": eye([1140, -40, -940], [100, -300, 0], 82),
    "above": eye([-640, 700, -1100], [0, -160, 0], 84),
}
PARTS = {"nucleus": "Oakchase", "membrane": "Weathercocks", "cytoplasm": ("Shoe", "even"), "sky": "Windmills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 6), ("Hare", "Time", 4))]
HIVES = []
