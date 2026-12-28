"""It is a balloon and there is a chair under it and she is asleep.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasfrightenedofcarriagesandshewasnotfrightenedofthis"
SEED = 3640
NAME = "She Slept Up There All Night and It Was Very Quiet"
DESCRIPTION = "She was very small and she was frightened of nearly everything. And she did not like noises, and she did not like going in a carriage, because it might tip over. And her husband had a balloon and they had not got any money. And so she went up in it. And she said, it is a feeling that you cannot compare with anything. And she was not frightened at all. And after that she did it on her own. And she had her own balloon, and it was a little one, because she did not weigh much. And there was not a basket, really. And it was a silver thing like a chair, or like a cradle, and it only came up to her knees. And she wore a white dress and a hat with feathers, so that you could see her from the ground. And she went up at night, when everybody was having a party. And she stayed up there, and she went to sleep in it. And she came down in a field in the morning. And she went over the Alps, and she had icicles on her nose. And the emperor made her the official one, for parties. And then there was a king instead, and he made her the official one as well. And she did it sixty times. And when she was on the ground a door banging made her jump."
SUBJECT = "Sophie Blanchard, the first professional woman balloonist, asleep at night in her small silver car above Paris, aeronaut of the official festivals to Napoleon and Louis XVIII."
ORIGIN = {
    "maker": "somebody who was frightened of carriages",
    "today": "she is asleep",
    "needs": "nobody to bang a door",
}
SILK, SKIRT, CHAIR = W.TEAMS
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
    ng = 20                                                                   # it was a little one, because she did not weigh much: the core is inside the balloon
    for z_ in range(ng):
        q = math.tau * (z_ + 0.5) / ng; o = P(math.cos(q), 0, math.sin(q)); front = o @ -Z
        for m in range(17):
            t = m / 16; th = math.radians(86 - 158 * t); R = 610 + (60 * max(0, t - 0.55) if False else 0); rr = math.cos(th) * R; y = 210 + math.sin(th) * R * 1.02
            if t > 0.86: rr = max(rr, 210 - 700 * (t - 0.86)); 
            if front > 0.80 and 0.22 < t < 0.72: continue
            p = o * rr + UP * y; nn = W.unit(o * math.cos(th) + UP * math.sin(th)); fill(w, p, nn, W.unit(-o * math.sin(th) * -1 + UP * -math.cos(th)) if False else W.unit(np.cross(P(-o[2], 0, o[0]), nn)), (max(26, math.tau * rr / ng * 0.93), 12, 105), W.BLUE if (z_ % 4 == 0 and m % 2) else (SILK if z_ % 2 else SKIRT), "she had her own balloon and it was a little one", 446, 1130) if 500 < np.linalg.norm(p) < 1106 else None
    for z_ in range(8): q = math.tau * (z_ + 0.5) / 8; o = P(math.cos(q), 0, math.sin(q)); rod(P(0, -400, 0) + o * 330, P(0, -770, -60) + o * 150, 12, CHAIR, "it was a silver thing like a chair or like a cradle", 66, 3)
    for z_ in range(40): q = math.tau * z_ / 40; o = P(math.cos(q), 0, math.sin(q)); fill(w, P(0, -390, 0) + o * 330, o, P(-o[2], 0, o[0]), (34, 24, 46), W.BLUE if z_ % 5 == 0 else CHAIR, "it was a silver thing like a chair or like a cradle", 446, 1130)
    b = P(0, -830, -60)
    for r in range(5): R = 210 - 6 * (r - 2) ** 2; [fill(w, b + P(math.cos(q) * R * 1.35, -90 + 46 * r + 60 * abs(math.cos(q)) ** 3 * (r / 4), math.sin(q) * R * 0.8), P(math.cos(q), -0.2, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (40, 30, 52), W.BLUE if (z_ + r) % 6 == 0 else CHAIR, "it was a silver thing like a chair or like a cradle", 446, 1130) for z_ in range(28) for q in [math.tau * z_ / 28] if np.linalg.norm(b + P(math.cos(q) * R * 1.35, -90 + 46 * r + 60, math.sin(q) * R * 0.8)) < 1100]
    tube(w, [b + P(-60, 40, -30), b + P(20, 90, -60), b + P(90, 160, -60)], [120, 88, 62], SKIRT, "she went to sleep in it and it was very quiet", 11, 46, lambda t, k: W.BLUE if k % 4 == 1 else SKIRT); h = b + P(170, 226, -70); hd(h, 66, P(0.35, -0.3, -0.9), W.BLUE, SILK, "she went to sleep in it and it was very quiet", 1.2); [fill(w, h + P(20 + 26 * v, 74 + 44 * m, 10 + 10 * v), P(0, 0, -1), P(0.16 * (v + m), 1, 0), (34, 13, 52), (SILK, CHAIR, W.BLUE)[v % 3], "she had a hat with feathers so that you could see her", 446, 1130) for v in range(-1, 2) for m in range(3)]
    tube(w, [b + P(30, 110, -110), b + P(-60, 60, -190), b + P(-190, 30, -200)], [30, 26, 20], SILK, "she went to sleep in it and it was very quiet", 7, 44)
    rng = np.random.default_rng(3640)
    for n in range(9):                                                        # and she went up at night when everybody was having a party
        a = math.radians(200 + 20 * n); c = P(math.cos(a) * 900, -500 + 70 * (n % 3), math.sin(a) * 700 - 40); (([fill(w, c + v_ * (60 + 44 * m), W.tangent_pair(v_)[0], v_, (15, 12, 38), W.BLUE if m else (SILK, CHAIR, SKIRT)[n % 3], "everybody was having a party and there were fireworks", 446, 1130) for v_ in W.fibonacci(20) for m in range(2)], rod(c - UP * 80, c - UP * 260 + X * 30, 11, (SILK, CHAIR, SKIRT)[n % 3], "everybody was having a party and there were fireworks", 40)) if 640 < np.linalg.norm(c) < 960 and abs(c[0]) > 330 else None)
    for n in range(5): c = P((-720, 740, -640, 700, -830)[n], (420, 560, -60, 90, 240)[n], (-330, -120, -560, -480, 160)[n]); [ball(c + P(92 * v, 24 * (v == 0), 0), 74 - 14 * abs(v), W.BLUE if v == 0 else SKIRT, "she stayed up there all night", 26, 13) for v in (-1, 0, 1)] if 640 < np.linalg.norm(c) < 960 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she went to sleep in it and it was very quiet", "she had a hat with feathers so that you could see her", "it was a silver thing like a chair or like a cradle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "balloon": eye([0, 20, -2050], [0, -20, 0], 88),
    "her": eye([300, -560, -1750], [40, -640, -80], 56),
    "side": eye([1500, -500, -1000], [0, -60, 0], 80),
}
PARTS = {"nucleus": "Candles", "membrane": "Tussock", "cytoplasm": ("Confetti", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Butterfly", "Space", 3), ("Tipula", "Time", 4), ("Colugo", "Charge", 4), ("Drongo", "Mass", 4), ("Lacewing", "Space", 4))]
HIVES = []
