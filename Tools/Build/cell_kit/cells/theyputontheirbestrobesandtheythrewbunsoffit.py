"""Mind out. There are four thousand coming down.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyputontheirbestrobesandtheythrewbunsoffit"
SEED = 4052
NAME = "It Was the Queen and So Everybody Had to Have a Bun"
DESCRIPTION = "It is a town hall and it is on legs, and there are some men on the roof in red gowns and pointed hats, and they are throwing buns. And they are currant buns. And it is only when something nice has happened to the king or the queen, like a wedding. And there are four thousand and somebody has to bake them. And everybody stands underneath in the market place and they hold up their hats, and one lady has got an umbrella upside down, that is cheating but she always does it. And one hit a policeman. And you must not eat it, well you can, but you should keep it. And there is a museum in the town hall and it has got all the old buns in, in a glass case, and they have been painted with varnish, and one is from Queen Victoria and it is as small as a walnut now. And nobody knows who thought of it. And the mayor counts to three."
SUBJECT = "Abingdon bun throwing from the County Hall roof, royal occasions, preserved buns in museum"
ORIGIN = {
    "maker": "a lady with her umbrella upside down, that is cheating",
    "today": "one, two, three, BUNS, mind your head",
    "needs": "another wedding, please, and some butter",
}
ROBES, TOWN, BUN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the town hall, it is on legs, there is a market under it, and the core is upstairs, it is the big window
    PH = "it is the town hall and it is on legs"; FY = -800
    for (s_, ax) in ((-1, 0), (1, 0), (-1, 2), (1, 2)):
        for i in range(13):
            for r in range(11):
                u_ = (i - 6) * 84; y = -330 + 82 * r; q = P(s_ * 560, y, u_) if ax == 0 else P(u_, y, s_ * 560)
                if ax == 2 and s_ < 0 and abs(u_) < 400 * (1 if y < 200 else math.sqrt(max(0, 1 - ((y - 200) / 240) ** 2))) and y > -330 and y < 440: continue
                if ax == 0 and abs(i - 6) in (2, 3) and 2 <= r <= 7: continue
                if abs(u_) > 545 or not 505 < np.linalg.norm(q) < 1085: continue
                fill(w, q, P(s_, 0, 0) if ax == 0 else P(0, 0, s_), UP, (78, 12, 76), W.BLUE if r in (0, 9) and i % 2 else ROBES if abs(i - 6) == 6 else TOWN, PH, 446, 1130)
    for (x, z) in ((-520, -520), (520, -520), (-180, -540), (180, -540), (-520, 520), (520, 520)):
        for m in range(5): [fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (62, 13, 78), W.BLUE if m == 4 else TOWN, "those are the legs and that is where the market goes", 446, 1130) for b in [math.tau * n / 5 for n in range(5)] for q in [P(x + 46 * math.cos(b), FY + 52 + 84 * m, z + 46 * math.sin(b))] if 505 < np.linalg.norm(q) < 1085]
    # those are the men on the roof, they are in their best gowns with pointy hats, and those are the buns, they are all coming down
    PR = "those are their best robes and one is the mayor"
    for i in range(5):
        c = P((i - 2) * 215, 590 - 0 * i, -470 + 26 * abs(i - 2)); f = P(0, 0, -1); C = ROBES; man(w, c, UP, f, C, 1.25, (((0.9, 1.95), (0.9, 1.5)), ((0.5, 2.0), (1.0, 0.9)))[i % 2], 0.0, part=PR); h = c + UP * 245; hd(h, 35, f, W.BLUE, TOWN, PR, False)
        for g in range(2): [fill(w, h + UP * (40 + 16 * g) + P(math.cos(b), 0, math.sin(b)) * (50 - 22 * g), W.unit(P(math.cos(b) * (0.3 + g), 1, math.sin(b) * (0.3 + g))), P(-math.sin(b), 0, math.cos(b)), (40 - 8 * g, 13, 46 - 12 * g), W.BLUE if g else ROBES, PR, 446, 1130) for b in [math.tau * n / 5 for n in range(5)]] if np.linalg.norm(h) < 1000 else None
    PB = "they are currant buns and there are four thousand"
    for i in range(54):
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; r = 620 + 420 * t; q = P(math.cos(a) * r * 0.8, 560 - 1150 * ((i * 0.5698) % 1), -abs(math.sin(a)) * r * 0.55 - 330)
        if not 610 < np.linalg.norm(q) < 1040 or (abs(q[0]) < 330 and abs(q[1]) < 300): continue
        s = 50; up = W.unit(P(0.5 * math.sin(i), 1, 0.5 * math.cos(2 * i))); ball(q, P(s, s * 0.66, s), BUN, PB, 20, 13, lambda d: W.BLUE if d[1] > 0.55 and (i % 2 or d[0] > 0) else BUN)
    # and those are all the people, they have got their hands up, and that is the lady with the umbrella
    PU = "she has got her umbrella upside down and that is cheating"; c = P(-330, FY + 14, -730); f = W.unit(P(0.2, 0.0, -1)); man(w, c, UP, f, TOWN, 1.6, ((0.5, 2.0), (0.4, 1.8)), 0.1, part=PU); hd(c + UP * 314, 44, W.unit(P(0, 0.4, -1)), W.BLUE, BUN, PU, True); o = c + UP * 440 + P(60, 0, -40); [fill(w, o + P(math.cos(b), 0, math.sin(b)) * (46 + 60 * g) + UP * (24 * g * g + 8 * g), W.unit(P(-math.cos(b) * (0.3 + 0.5 * g), 1, -math.sin(b) * (0.3 + 0.5 * g))), W.unit(P(math.cos(b), 0.3 + 0.5 * g, math.sin(b))), (34 + 38 * g, 12, 62), W.BLUE if n % 4 == 0 else ROBES, PU, 446, 1130) for g in range(2) for n in range(8) for b in [math.tau * n / 8]]

    for i in range(14):
        a = math.radians(-120 + (300 - (-120)) * i / max(1, 14 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TOWN, BUN, ROBES)[i % len((TOWN, BUN, ROBES))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="they have got their hats out and one of them hit a policeman"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (TOWN, BUN, ROBES)[(i + 1) % len((TOWN, BUN, ROBES))], "they have got their hats out and one of them hit a policeman", i % 3 == 0)

    floors.lay(w, "bricks", FY - 6, "that is the market place and it is all people", BUN, ROBES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are their best robes and one is the mayor", "they are currant buns and there are four thousand", "she has got her umbrella upside down and that is cheating")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hall": eye([-60, 120, -1950], [0, 60, 0], 86),
    "roof": eye([300, 900, -1750], [0, 640, -400], 48),
    "umbrella": eye([-500, -200, -1950], [-300, -520, -780], 40),
}
PARTS = {"nucleus": "Candles", "membrane": "Bunting", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paddlefish", "Charge", 4), ("Hydrochoerus", "Mass", 4), ("Corgi", "Space", 4), ("Beaver", "Time", 2), ("Greyhound", "Charge", 4))]
HIVES = []
