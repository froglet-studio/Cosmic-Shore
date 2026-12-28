"""It is a pile of cannonballs and he is quite sure.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidfourhundredyearsisnotverylongforasum"
SEED = 3660
NAME = "The Man on the Market Had Been Doing It All Along"
DESCRIPTION = "There was a sailor, and he said to a clever man, how many cannonballs have I got, without counting. And he told him. And then he could not stop thinking about it. And he asked another man, and that one was looking at some snow, on a bridge, on his coat, because he had not got any money for a present. And he said, I think that is the best way you can put them. And it is just how the man does oranges. And he said, there is not any better way at all. And he did not say why. And everybody said, of course. And nobody could do it. And it was four hundred years. And it got to be on a list of the hard ones. And then a man said, I have done it. And it was two hundred and fifty pages, and there was a computer. And twelve people read it, and it was four years, and they said, we are ninety nine per cent sure. And they were so tired. And he said, right. And he got another computer, to check it, every single line, and that was eleven more years. And it said yes. And he went to the market, and he told the man with the oranges. And he said, well, they roll off if you do it any other way."
SUBJECT = "The Kepler conjecture of 1611 on the closest packing of spheres, begun by Walter Raleigh's cannonballs and Thomas Harriot, and proved by Thomas Hales with a computer."
ORIGIN = {
    "maker": "a sailor with too many cannonballs",
    "today": "somebody has nearly finished checking",
    "needs": "him to take one from the bottom",
}
ORANGES, STALL, SNOW = W.TEAMS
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
    # how the man on the market does oranges: every ball sits in the dip between the ones under it, and the core is the one in the middle of them all
    r0 = 118.0; a_ = r0 * 2.06; h_ = a_ * math.sqrt(2) / 2; n_ = 0
    for ly in range(-3, 5):
        half = 4 - ly                                                         # a pile with a square bottom and one on the top
        y = -60 + h_ * ly
        for i in range(-half, half + 1):
            for j in range(-half, half + 1):
                off = 0.5 * ((half) % 2); x = a_ * i * 1.0 + (0.5 * a_ if ly % 2 else 0); z = a_ * j + (0.5 * a_ if ly % 2 else 0); m = (3.1 - 0.5 * (ly + 3)) * a_ + 1
                if abs(x) > m or abs(z) > m: continue
                p = P(x, y, z); d = np.linalg.norm(p)
                if not 392 + r0 + 26 < d < 1160 - r0: continue
                if z < -60 and abs(x) < 300 and -260 < y < 330: continue        # and somebody has had some out of the front
                D_ = ORANGES if ly % 3 == 0 else SNOW if ly % 3 == 1 else STALL; ball(p, r0 * 0.93, D_, "it is just how the man does oranges", 58, 14, lambda q, D_=D_: W.BLUE if q[1] > 0.90 or abs(q[1] + 0.2) < 0.10 else D_); n_ += 1
    # and there was some snow, and it was always six
    c = P(0, 800, -250)
    for s_ in range(6):
        q = math.tau * s_ / 6 + math.pi / 6; o = P(math.cos(q), math.sin(q), 0); rod(c + o * 44, c + o * 230, 24, SNOW, "it was snowing on his coat and it was always six", 44, 3)
        for m in (110, 170): [rod(c + o * m, c + o * m + W.unit(P(math.cos(q + e * 1.0), math.sin(q + e * 1.0), 0)) * 74, 18, W.BLUE, "it was snowing on his coat and it was always six", 34, 3) for e in (-1, 1)]
    # the stall, and the man, and a computer that has been checking it for eleven years
    for i in range(-8, 9): [(fill(w, P(108 * i, -720 - 20 * v, -480 - 104 * v), UP, X, (104, 14, 100), W.BLUE if i % 2 else STALL, "he said well they roll off if you do it any other way", 446, 1130) if 500 < np.linalg.norm(P(108 * i, -720 - 20 * v, -480 - 104 * v)) < 1092 else None) for v in range(3)]
    mn = P(-640, -640, -580); man(w, mn, UP, W.unit(P(0.7, 0.2, -0.7)), STALL, 1.9, ((1.3, 1.9), (0.9, 0.5)), 0.2, part="he said well they roll off if you do it any other way"); hd(mn + UP * 368, 64, P(0.6, 0, -0.8), W.BLUE, SNOW, "he said well they roll off if you do it any other way"); disc(mn + UP * 432, UP, 80, SNOW, "he said well they roll off if you do it any other way", 32, 18); ball(mn + P(150, 420, -80), 56, ORANGES, "he said well they roll off if you do it any other way", 26, 13)
    cp = P(520, -590, -620)
    for i in range(4):
        for j in range(4): fill(w, cp + P(66 * (i - 1.5), 66 * j, 0), P(-0.3, 0.1, -1), UP, (62, 20, 62), STALL if i in (0, 3) or j in (0, 3) else W.BLUE, "and it checked every single line", 446, 1130)
    [fill(w, cp + P(66 * (i - 1.5), -76, -70 - 50 * j), P(0, 1, -0.2), X, (58, 16, 44), SNOW if (i + j) % 2 else W.BLUE, "and it checked every single line", 446, 1130) for i in range(4) for j in range(2)]
    [fill(w, cp + P(170 + 6 * math.sin(m), 230 - 44 * m, -30 - 26 * math.sin(m * 1.1)), P(0.1, 0.5 * math.cos(m * 1.1), -1), UP, (110, 9, 42), W.BLUE if m % 3 == 0 else SNOW, "it was two hundred and fifty pages", 446, 1130) for m in range(10)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was snowing on his coat and it was always six", "he said well they roll off if you do it any other way", "and it checked every single line", "it was two hundred and fifty pages")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pile": eye([0, 160, -2050], [0, 20, 0], 86),
    "man": eye([140, -260, -1750], [-200, -380, -300], 62),
    "over": eye([950, 1000, -1150], [0, -40, 0], 76),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Buoys", "cytoplasm": ("Snowflake", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Mass", 4), ("Paddlefish", "Time", 4), ("WaterBug", "Charge", 4), ("Hydrochoerus", "Space", 4), ("Manatee", "Charge", 2))]
HIVES = []
