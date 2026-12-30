"""They are two pigs and they have gone.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywereworthfortypounds"
SEED = 3386
NAME = "It Was Butch Who Went Under the Fence"
DESCRIPTION = "They had come in a lorry. And it was a Thursday, and there was a place with a yard, and nobody goes to that place twice. And one of them was called Butch, and she was a girl, and there was her brother. And they had a look round. And there was a gap at the bottom of the fence. So they went under it. And then there was a river, and it was January, and nobody had ever told them that pigs can swim. So they did. And they went up through the gardens and they were in a wood. And everybody thought that they would be back by tea time. And it was on the news. And the next day it was on the news again, and it was on the news in Japan. And there were a hundred people with cameras in a field, and there was a helicopter, and it was all for two pigs who were having a very nice time with somebody's potatoes. And the man who had brought them said, they are only worth forty pounds, I will still send them. And everybody looked at him. So a newspaper gave him a lot of money, and he said, all right then. And they got her on the Thursday, and she was in with somebody's ducks. And they got her brother on the Friday, and it took two dogs and a dart. And they lived on a farm until they were fourteen. And nobody ever did mend that fence. They thought that they had better leave it."
SUBJECT = "The Tamworth Two: Butch and Sundance, ginger pigs that escaped from an abattoir lorry at Malmesbury in January 1998, swam the River Avon, tabloid press chase."
ORIGIN = {
    "maker": "a man with a lorry",
    "today": "it is on the news again",
    "needs": "to have a word with whoever does the fence",
}
NEWS, PIG, RIVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def pig(c, f, k, hollow=False):                                           # they are two pigs and they have gone
        f = W.unit(f); s = W.unit(np.cross(UP, f)); up = np.cross(f, s); A, B, C = 1.0 * k, 0.80 * k, 0.78 * k; pt = "they are two pigs" if hollow else "her brother"; st = 80 if hollow else 40; n = 17 if hollow else 9
        for m in range(n):
            t = -0.96 + 1.92 * (m + 0.5) / n; r = math.sqrt(1 - t * t) ** 0.85; q0 = max(7, round(math.tau * r * k * 0.79 / st))
            for i in range(q0):
                a = math.tau * (i + 0.5 * (m % 2)) / q0; o = up * math.sin(a) * B + s * math.cos(a) * C; nv = f * t * 0.8 + up * math.sin(a) + s * math.cos(a)
                if hollow and (o * r)[2] < -0.20 * k and abs(math.sin(a)) < 0.74 and abs(t) < 0.62: continue
                fill(w, c + f * t * A * 1.18 + o * r, nv, f, (math.tau * r * k * 0.79 / q0 * 0.95, 8 if hollow else 9, 1.92 * 1.18 * k / n * 0.98), W.BLUE if (i + m * 2) % 5 == 0 else NEWS if hollow and m in (4, 5, 11, 12) else PIG, pt, 446, 1130)
        hd = c + f * 1.36 * k + up * 0.02 * k; ball(hd, 0.44 * k, PIG, pt, st * 0.62, 8 if hollow else 12); tube(w, [hd + f * 0.3 * k, hd + f * 0.5 * k - up * 0.05 * k, hd + f * 0.66 * k - up * 0.06 * k], [0.25 * k, 0.22 * k, 0.20 * k], PIG, pt, 10, st * 0.6, None, 8); disc(hd + f * 0.70 * k - up * 0.06 * k, f, 0.21 * k, NEWS, pt, 0.085 * k, 13); [fill(w, hd + f * 0.72 * k + s * g * 0.08 * k - up * 0.06 * k, f, up, (0.055 * k, 18, 0.10 * k), W.BLUE, pt, 446, 1130) for g in (-1, 1)]
        for g in (-1, 1):
            [fill(w, hd - f * 0.05 * k + s * g * (0.30 + 0.06 * m) * k + up * (0.40 + 0.13 * m) * k + f * 0.10 * m * k, f + s * g * 0.5, up + f * 0.5, ((0.26 - 0.07 * m) * k, 14, 0.15 * k), W.BLUE if m == 2 else PIG, pt, 446, 1130) for m in range(3)]; ball(hd + f * 0.26 * k + s * g * 0.30 * k + up * 0.16 * k, 0.055 * k + 8, NEWS, pt, 15, 11)
            for x in (-0.72, 0.62): b = c + f * x * k + s * g * 0.42 * k; tube(w, [b - up * 0.62 * k, b - up * 0.86 * k + f * 0.10 * k * g, b - up * 1.12 * k + f * 0.20 * k * g], [0.19 * k, 0.14 * k, 0.12 * k], PIG, pt, 9, st * 0.62, lambda t, q: NEWS if t > 0.6 else PIG, 9)
        tl = c - f * 1.16 * k + up * 0.1 * k; tube(w, [tl - f * 0.05 * k * z + up * 0.13 * k * math.sin(z * 1.4) + s * 0.13 * k * math.cos(z * 1.4) for z in range(8)], [0.045 * k + 6] * 8, PIG, pt, 6, 0.09 * k + 10, lambda t, q: W.BLUE if q % 3 == 0 else PIG)
    pig(P(0, 0, 0) + P(60, 0, 0), P(-1, -0.16, -0.10), 575, True)
    pig(P(330, -770, -590), P(-1, 0.12, -0.12), 128)
    for x in range(12):                                                       # and there was a gap at the bottom of the fence
        px = -960 + 0 * x; z = -520 + 96 * x; g0 = abs(z + 60) < 200
        [fill(w, P(-900 + 0.0002 * z * z * 0, 560 - 0 - 74 * h - 0, z), -X, UP, (13, 16, 70), W.BLUE if h % 4 == 0 else RIVER, "a gap at the bottom of the fence", 446, 1130) for h in range(16) if not (g0 and h > 2) and np.linalg.norm(P(-900, 560 - 74 * h, z)) < 1090]
    for h in range(8): [fill(w, P(-912, 540 - 148 * h, -520 + 74 * x), -X, Z, (13, 13, 70), W.BLUE if x % 3 == 0 else RIVER, "a gap at the bottom of the fence", 446, 1130) for x in range(15) if np.linalg.norm(P(-912, 540 - 148 * h, -520 + 74 * x)) < 1090 and not (abs(-520 + 74 * x + 60) < 200 and h > 1)]
    hc = P(480, 640, -480); ball(hc, (96, 76, 80), NEWS, "there was a helicopter", 36, 26, lambda q: W.BLUE if q[0] < -0.45 else NEWS); tube(w, [hc + X * 80, hc + P(190, 20, 40), hc + P(310, 40, 80)], [38, 22, 14], NEWS, "there was a helicopter", 8, 40, lambda t, k: W.BLUE if k == 0 else NEWS); [fill(w, hc + UP * 112 + (X * math.cos(q) + Z * math.sin(q)) * (50 + 52 * m), UP, X * math.cos(q) + Z * math.sin(q), (28, 12, 49), W.BLUE if m == 3 else RIVER, "there was a helicopter", 446, 1130) for q in (0.4, 1.97, 3.54, 5.11) for m in range(4)]; [rod(hc + P(-90, -96, 50 * g), hc + P(100, -96, 50 * g), 14, RIVER, "there was a helicopter", 40) for g in (-1, 1)]
    for n in range(9):                                                        # and there were a hundred people with cameras
        x = -560 + 84 * n; c = P(x, -905 + 30 * (n % 2), -560 - 60 * math.sin(math.pi * n / 8) + 60 * (n % 2))
        if x > 60: c = P(700 + 30 * (n % 3), -700 - 60 * (n % 2), -300 + 150 * (n - 8))
        if np.linalg.norm(c) > 1085: continue
        f = W.unit(P(0.6, 0.35, -0.5) if x < 60 else P(-1, 0.3, 0)); man(w, c, UP, f, (NEWS, RIVER)[n % 3 == 0], 1.0, ((1.0, 1.4), (1.0, 1.35)), 0.2, part="people with cameras"); cm = c + UP * 192 + f * 66; ball(cm, 25, W.BLUE, "people with cameras", 19, 11); rod(cm, cm + f * 54, 21, NEWS, "people with cameras", 28)
    for x in range(-11, 12): [fill(w, P(x * 84, -930 + 20 * math.sin(x * 0.8 + z), z * 84 + 30 * math.sin(x * 0.5)), P(0.25 * math.sin(x + z), 1, 0.2 * math.cos(x)), X, (79, 24, 79), W.BLUE if (x + z * 2) % 4 == 0 else RIVER, "nobody had told them that pigs can swim", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 84, -930, z * 84)) < 1090]
    for n in range(16): a = math.radians(20 + 140 * (n % 8) / 7); r = 760 + 140 * (n // 8); c = P(math.cos(a) * r, -860, math.sin(a) * r); [fill(w, c + P(math.cos(q) * 40, 30 + 26 * z, math.sin(q) * 40) * 1.0, P(math.cos(q), 0.6 - 0.5 * z, math.sin(q)), UP, (46, 12, 54), W.BLUE if z else RIVER, "somebody's potatoes", 446, 1130) for z in range(2) for q in [math.tau * v / 7 + z for v in range(7)] if np.linalg.norm(c) < 1080]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her brother", "people with cameras", "there was a helicopter", "limb", "they are two pigs", "a gap at the bottom of the fence")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "press": eye([-60, -500, -1600], [0, -740, 0], 60),
    "face": eye([-1160, 100, -1060], [-300, -40, 0], 80),
    "above": eye([700, 760, -1080], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Oakchase", "membrane": "Trellis", "cytoplasm": ("Acorn", "streams"), "sky": "Hamlet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Swift", "Space", 4))]
HIVES = []
