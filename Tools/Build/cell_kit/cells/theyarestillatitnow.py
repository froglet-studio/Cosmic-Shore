"""They have to fill it up and it has got holes in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyarestillatitnow"
SEED = 3297
NAME = "You Would Think That They Would Get a Bucket"
DESCRIPTION = "There were fifty sisters, and there were fifty brothers, and they all had to marry each other on the same day, and nobody had asked the sisters. And their dad gave them a pin each. And in the morning there was only one husband left, and he was at the other end of the country, because his one had liked him. So that was forty nine. And when they got down there somebody said, right, there is a jar, and there is a river, and when that is full you can stop. And it did not sound that bad. And it is a very big jar. And they went and got some water, and they poured it in, and they went and got some more. And it was about a week before anybody looked at the bottom of it. It has got holes all the way round. And it comes out as fast as it goes in, and it runs back down to the river, and that is where they get it from. So it is the same water really. And there is a man with a big stone just up the road, and he waves. And they do not even talk about it now. They just say, is it your go."
SUBJECT = "The Danaids, the forty nine daughters of Danaus condemned in Hades to fill a leaking jar, a pierced pithos, with water carried in pitchers for ever"
ORIGIN = {
    "maker": "a potter who was told not to fuss about the bottom",
    "today": "they are still at it now",
    "needs": "a cork",
}
JAR, WATER, SIS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    prof = lambda t: 470 + 150 * math.sin(math.pi * min(1, t * 1.15)) - 250 * max(0, t - 0.80) / 0.20 * 0.9 - 170 * max(0, 0.18 - t) / 0.18      # it is a very big jar
    lean = lambda v: P(v[0] * math.cos(0.16) - v[1] * math.sin(0.16), v[0] * math.sin(0.16) + v[1] * math.cos(0.16), v[2])
    holes = [(-1.2, 0.18), (-0.45, 0.10), (-2.1, 0.12), (0.5, 0.22), (2.7, 0.16), (1.7, 0.09)]
    for h in range(22):
        t = h / 21; y = -620 + 1280 * t; R = prof(t); k = round(math.tau * R / 76); sl = (prof(min(1, t + 0.02)) - prof(max(0, t - 0.02))) / (1280 * 0.04)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; da = abs((a + math.pi / 2 + math.pi) % math.tau - math.pi)
            if da < 0.80 + 0.16 * math.sin(h * 1.7) and 0.24 < t < 0.80: continue
            if any(abs((a - q + math.pi) % math.tau - math.pi) * R < 74 and abs(t - s) < 0.05 for q, s in holes): continue
            v = P(math.cos(a), 0, math.sin(a)); p = lean(v * R + UP * y)
            if np.linalg.norm(p) < 452: p = p * 452 / np.linalg.norm(p)
            fill(w, p, lean(W.unit(v - UP * sl)), lean(UP), (R * math.tau / k * 0.93, 13, 58), W.BLUE if h in (4, 17) else SIS if h in (5, 10, 11, 16) or (h in (6, 9, 15) and i % 2) else JAR, "it is a very big jar", 446, 1130)
    for i in range(34): a = math.tau * i / 34; v = P(math.cos(a), 0, math.sin(a)); fill(w, lean(v * 330 + UP * 700), lean(v), lean(UP), (56, 26, 62), W.BLUE if i % 4 == 0 else JAR, "it is a very big jar", 446, 1130)
    for g in (-1, 1): tube(w, [lean(P(g * 330, 640, 0)), lean(P(g * 600, 650, 0)), lean(P(g * 690, 460, 0)), lean(P(g * 570, 250, 0))], [44, 44, 44, 50], JAR, "it is a very big jar", 8, 50, lambda t, k: W.BLUE if k % 4 == 3 else JAR)
    for n, (q, s) in enumerate(holes):                                        # and it comes out as fast as it goes in
        v = P(math.cos(q), 0, math.sin(q)); o = lean(v * prof(s) + UP * (-620 + 1280 * s)); [fill(w, o + (v * math.cos(b) * 0.2 + UP * math.sin(b) + P(-v[2], 0, v[0]) * math.cos(b)) * 80, v, P(-v[2], 0, v[0]) * -math.sin(b) + UP * math.cos(b), (24, 40, 40), W.BLUE, "it has got holes all the way round", 446, 1130) for b in [math.tau * j / 10 for j in range(10)]]
        for m in range(17): t = m / 16; p = o + v * (50 + 330 * t) - UP * (560 * t * t); dd = W.unit(v * 330 - UP * 1120 * t); [fill(w, p + (P(-v[2], 0, v[0]) * math.cos(b) + np.cross(dd, P(-v[2], 0, v[0])) * math.sin(b)) * (34 + 16 * t), P(-v[2], 0, v[0]) * math.cos(b) + np.cross(dd, P(-v[2], 0, v[0])) * math.sin(b), dd, (46, 16, 52), W.BLUE if (m + j) % 4 == 0 else WATER, "it comes out as fast as it goes in", 446, 1130) for j, b in enumerate([math.tau * z / 4 for z in range(4)]) if np.linalg.norm(p) < 1085]
    for i in range(190):                                                      # and it runs back down to the river
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 190); p = P(math.cos(a) * r, -850 + 16 * math.sin(r * 0.03), math.sin(a) * r)
        if np.linalg.norm(p) < 1105: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.2 * math.cos(r * 0.03), P(-math.sin(a), 0, math.cos(a)), (66, 24, 112), W.BLUE if math.sin(r * 0.03) > 0.8 else WATER, "it runs back down to the river", 446, 1130)
    for n in range(15):                                                       # is it your go
        a = -math.pi / 2 + math.tau * (n + 0.5) / 15; r = 830; c = P(math.cos(a) * r, -830 + 30 * (n % 2), math.sin(a) * r * 0.9); c = c * min(1, 1075 / np.linalg.norm(c)); f = W.unit(P(-math.sin(a), 0, math.cos(a))); man(w, c, UP, f, SIS if n % 3 else JAR, 1.15, ((2.7, 0.3), (2.7, 0.3)), 0.3, hat=None, part="is it your go"); pt = c + UP * 330; [fill(w, pt + P(math.cos(b), 0, math.sin(b)) * rr + UP * y, P(math.cos(b), 0, math.sin(b)), UP, (rr * 0.98, 15, 34), W.BLUE if y == 0 else JAR if n % 3 else SIS, "they went and got some water", 446, 1130) for y, rr in ((-34, 34), (0, 46), (34, 30)) for b in [math.tau * j / 6 for j in range(6)]]
    for g, (x, z) in enumerate(((-420, -120), (430, 60))):                    # and they poured it in
        c = P(x, 800, z); man(w, P(x * 1.35, 610, z), UP, W.unit(P(-x, 0, 0)), SIS, 1.25, ((1.9, 0.2), (1.9, 0.2)), 0.1, hat=None, part="and they poured it in"); j0 = P(x * 0.9, 880, z); [fill(w, j0 + W.unit(P(-x, -200, 0)) * 34 * m + (UP * math.cos(b) + Z * math.sin(b)) * (54 - 9 * abs(m)), UP * math.cos(b) + Z * math.sin(b), W.unit(P(-x, -200, 0)), (48, 15, 33), W.BLUE if m == 0 else JAR, "and they poured it in", 446, 1130) for m in (-1, 0, 1) for b in [math.tau * j / 6 for j in range(6)]]; [fill(w, P(x * (0.66 - 0.045 * m), 850 - 36 * m, z * (1 - 0.1 * m)), -Z, UP, (40, 30, 36), WATER if m % 3 else W.BLUE, "and they poured it in", 446, 1130) for m in range(5)]
    st = P(860, 330, 380); ball(st, 120, JAR, "there is a man with a big stone just up the road", 46, 16); man(w, st + P(-70, -330, -90), UP, W.unit(P(0.7, 0.2, 0.3)), WATER, 1.1, ((2.2, 0.2), (2.2, 0.2)), 0.3, hat=None, part="there is a man with a big stone just up the road")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it has got holes all the way round", "and they poured it in", "is it your go", "they went and got some water", "there is a man with a big stone just up the road", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "holes": eye([560, -520, -1080], [0, -300, 0], 88),
    "pour": eye([-620, 880, -760], [-60, 620, 0], 88),
    "queue": eye([900, -560, 640], [0, -520, 0], 94),
}
PARTS = {"nucleus": "Showers", "membrane": "Potholers", "cytoplasm": ("Amphora", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Symphysodon", "Charge", 4), ("Phoenicopterus", "Mass", 4), ("Cygnus", "Space", 4), ("Carassius", "Time", 4), ("Mudskipper", "Time", 4))]
HIVES = []
