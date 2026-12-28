"""It is a ship and he has got it stuck on purpose.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthatthatwastheidea"
SEED = 3448
NAME = "He Had Asked Them to Make It Round So That It Would Pop Up"
DESCRIPTION = "Everybody who went up there got stuck in the ice, and it squashed them. And he said, I am going to go and get stuck in the ice. And they said that it was the silliest thing they had ever heard. And he said, if it is moving then it will take me with it. And he had a ship made, and it was round underneath like half of a coconut. And the ice came and it got hold of it and it squeezed. And the ship went up. And it sat on the top. And that was it, for three years. And they had got a windmill for the lights. And they had got a piano that you did with your feet, and six hundred books. And they had dogs, and the dogs had puppies. And there was nothing to do, and they got fat, all of them, and there was a big dinner whenever it was anybody's birthday, and they looked for things that it could be the birthday of. And there was a sort of green curtain, right over the sky, every night. And he got so fed up that he got out and walked. And three years later it came out at the other side, all by itself, just where he had said. And nobody was poorly."
SUBJECT = "Fridtjof Nansen freezes the Fram into the Arctic pack ice in 1893 to drift with it, the round hull lifted by the pressure, the windmill dynamo, Otto Sverdrup, the aurora, Nansen and Johansen leave for the Pole."
ORIGIN = {
    "maker": "a man with a big moustache, and a compass",
    "today": "it is three years until the other side",
    "needs": "another birthday",
}
NIGHT, ICE, SHIP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    hull = lambda x: (1 - abs(x / 860) ** 2.6)                                # it was round underneath like half of a coconut
    for i in range(-10, 11):
        x = i * 82; q_ = hull(x)
        if q_ <= 0.05: continue
        R = 610 * q_ ** 0.5; k = 26
        for n in range(k):
            a = math.pi * (n + 0.5 * (i % 2)) / (k - 1); p = P(x, -10 - math.sin(a) * R * 0.98 + 0.00022 * x * x * abs(x) / 500, math.cos(a) * R)
            if n > k - 1 or not 455 < np.linalg.norm(p) < 1090 or (p[2] < 0 and p[1] > -330 and abs(x) < 430): continue
            fill(w, p, P(0, -math.sin(a), math.cos(a)), X, (math.pi * R / k * 0.93, 28, 79), W.BLUE if n in (0, k - 1) or (n * 3 + i) % 23 == 0 else NIGHT if n % 7 == 3 else SHIP, "it was round underneath like half of a coconut", 446, 1130)
    for i in range(-10, 11): x = i * 82; R = 640 * max(0.05, hull(x)) ** 0.5; [fill(w, P(x, 36 + 0.00022 * x * x * abs(x) / 500, g * R), P(0, 1, g * 0.4), X, (40, 30, 79), W.BLUE if i % 3 == 0 else ICE, "he had a ship made", 446, 1130) for g in (-1, 1) if np.linalg.norm(P(x, 36, g * R)) > 455 and not (g < 0 and abs(x) < 430)]
    for x, h_ in ((-560, 900), (0, 1080), (560, 860)):                        # and three masts
        zb = 0 if x else 500; [fill(w, P(x, y, zb * 0.9), P(0, 0, -1), UP, (40, 40, 66), W.BLUE if m % 5 == 0 else SHIP, "it sat on the top", 446, 1130) for m, y in enumerate(range(70 if x else 120, h_, 70)) if 455 < np.linalg.norm(P(x, y, zb * 0.9)) < 1090]
        for yb in (0.45, 0.72): [fill(w, P(x + 74 * v, h_ * yb + 40, zb * 0.9 - 44), -Z, X, (24, 24, 71), W.BLUE if v == 0 else SHIP, "it sat on the top", 446, 1130) for v in range(-2, 3) if 455 < np.linalg.norm(P(x + 74 * v, h_ * yb + 40, zb * 0.9 - 44)) < 1085]
        [rod(P(x + 180 * v, 60, zb * 0.9 - 40), P(x + 12 * v, h_ * 0.86, zb * 0.9 - 30), 11, NIGHT, "it sat on the top", 58, 3) for v in (-1, 1) if x]
    wm = P(-330, 640, -300); rod(wm + UP * -110, wm, 30, SHIP, "a windmill for the lights", 40); [[fill(w, wm + P(math.cos(a), math.sin(a), 0) * r + P(-math.sin(a), math.cos(a), 0) * 26 + P(0, 0, -30), P(0.3 * math.sin(a), 0, -1), P(math.cos(a), math.sin(a), 0), (74, 12, 56), W.BLUE if r > 180 else ICE if n % 2 else NIGHT, "a windmill for the lights", 446, 1130) for r in (70, 130, 190)] for n, a in enumerate([math.radians(20 + 90 * z) for z in range(4)])]
    for n in range(46):                                                       # and the ice came and it got hold of it
        a = math.tau * n / 46 + 0.05; big = 1 + (n * 7) % 4; R = 790 + 60 * math.sin(n * 2.1); cx, cz = math.cos(a) * R, math.sin(a) * R * 0.94; low = -330 if math.sin(a) < -0.35 else 0
        for h in range(1 + big): p = P(cx * (1 - 0.05 * h), -760 + 118 * h + (0 if low else 40), cz * (1 - 0.05 * h)); (fill(w, p, W.unit(P(math.cos(a + 0.6 * math.sin(n * 3 + h)), 0.6 * math.sin(n + h * 2), math.sin(a + 0.6 * math.sin(n * 3 + h)))), P(-math.sin(a), 0.4 * math.sin(n * 5 + h), math.cos(a)), (112 - 14 * h, 74, 124 - 16 * h), W.BLUE if h == big else ICE, "it squeezed", 446, 1130)) if 470 < np.linalg.norm(p) < 1040 and not (low and p[1] > -480) else None
    for r in range(4, 13):
        R = 84 * r; k = round(math.tau * R / 92); [fill(w, P(math.cos(a) * R, -830 + 20 * math.sin(i * 2.7 + r), math.sin(a) * R), P(0.2 * math.sin(i * 3.1 + r), 1, 0.2 * math.cos(i * 1.7 + r)), P(-math.sin(a + 0.3 * math.sin(i)), 0, math.cos(a)), (86, 34, 84), W.BLUE if (i * 5 + r) % 4 == 0 else ICE, "stuck in the ice", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -830, math.sin(a) * R)) < 1090]
    for f_ in range(3):                                                       # there was a sort of green curtain
        for m in range(26): t = m / 25; a = math.radians(8 + 164 * t); R = 950 - 60 * f_ + 50 * math.sin(6 * t * math.pi + f_); c = P(math.cos(a) * R, 330 + 120 * f_ + 90 * math.sin(5 * t * math.pi + 2 * f_), math.sin(a) * R * 0.86); [fill(w, c + UP * 104 * h * 0.9, P(-math.cos(a), 0, -math.sin(a)), UP, (58, 11, 98 - 20 * h), W.BLUE if h == 0 else NIGHT, "a sort of green curtain, right over the sky", 446, 1130) for h in range(3) if np.linalg.norm(c + UP * 104 * h) < 1095]
    for n in range(5): beast(w, P(-250 + 130 * n, -790, -650 + 24 * (n % 2)), UP, W.unit(P(-1 if n < 3 else 1, 0, 0.2)), (SHIP, NIGHT)[n % 2], 0.62, part="and the dogs had puppies")
    for x, d_ in ((-430, NIGHT), (330, SHIP), (460, NIGHT)): man(w, P(x, -790, -600), UP, W.unit(P(-x, 0, 300)), d_, 1.6, ((1.0, 1.7), (1.0, 1.1)), 0.3, hat=W.BLUE, part="they got fat, all of them")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and the dogs had puppies", "they got fat, all of them", "a windmill for the lights", "it was round underneath like half of a coconut", "he had a ship made", "it sat on the top")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ice": eye([-160, -480, -1660], [0, -420, 0], 68),
    "side": eye([-1120, 260, -900], [0, 60, 0], 86),
    "mill": eye([-420, 740, -1360], [-80, 240, 0], 78),
}
PARTS = {"nucleus": "Armillary", "membrane": "Icicles", "cytoplasm": ("Splinter", "even"), "sky": "Aurora"}
FLORA = [
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("YetiCrab", "Mass", 4), ("SpiderCrab", "Charge", 4), ("SlipperLobster", "Time", 4), ("Puffin", "Charge", 4), ("Skua", "Space", 3))]
HIVES = []
