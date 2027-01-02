"""Do not move. If it looks, be a tree. There. Now go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycutdownsometreesandtheywereanisland"
SEED = 4114
NAME = "They Only Went in the Dark and in the Day They Had Birds"
DESCRIPTION = "It is a ship and it is an island. And there was a war and there were four ships, and three of them went, and this one was the slowest. And there were aeroplanes looking for it. And there were a lot of islands there, there were eighteen thousand. And the captain said, nobody will count them. And so they went to an island and they cut down some trees, and they put them all over the ship, and the bits that showed they painted grey like rocks. And in the day they stopped, right up close to the edge, and they did not move at all, and forty-five men sat very still under a bush. And an aeroplane came over. And it looked. And it went away. And in the night they went as fast as they could, and it was not very fast. And in the morning there was a different island and nobody had noticed. And they had to keep getting new leaves because the old ones went brown. And a bird came to live on it. And it took them eight days. And they got to Australia. And the man there said, what is that? And they said, please may we come in. And it is in a museum now, and it has not got the trees on."
SUBJECT = "HNLMS Abraham Crijnssen, minesweeper disguised as a tropical island, Java to Fremantle 1942"
ORIGIN = {
    "maker": "the island, it was not there yesterday",
    "today": "rustle, shh, drone, shh, chug chug chug",
    "needs": "a boat that goes faster, and a tidy bush",
}
HULL, LEAF, SEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the ship, and those are the trees, they cut them down and tied them on, the core is the engine, it has to be quiet
    PH = "that is the ship and it is only pretending"; FY = -800
    for i in range(23):
        s = (i - 11) / 11.5; x = 985 * s; h_ = 600 * (1 - abs(s) ** 2.4) ** 0.7
        for e in (-1, 1):
            for m in range(4): q = P(x * (0.92 + 0.027 * m), -690 + 92 * m, e * h_ * (0.62 + 0.125 * m)); fill(w, q, W.unit(P(0.7 * s * abs(s), -0.35, e)), W.unit(P(1, 0, -e * s * 1.0)), (88, 14, 82), W.BLUE if m == 3 or (i % 4 == 1 and m == 2) else HULL if (i // 3 + m) % 3 else LEAF, PH, 446, 1130)
        for j in range(13): z = (j - 6) * 96; fill(w, P(x, -380, z), UP, X, (90, 13, 80), W.BLUE if (3 * i + j) % 11 == 0 else HULL, "and that is the top and forty-five men are sitting very still", 446, 1130) if abs(z) < h_ * 0.93 and np.linalg.norm(P(x, -380, z)) > 520 else None
    PT_ = "those are the trees and you have to keep getting new ones"
    for (i, (x, z, H)) in enumerate(((-900, 60, 5), (-780, 260, 8), (-640, -230, 7), (-560, 470, 11), (-330, 540, 12), (0, 600, 13), (330, 545, 12), (560, 440, 11), (660, -240, 8), (790, 240, 8), (900, -40, 5), (-420, -470, 3), (430, -460, 3), (180, -560, 2), (-190, -560, 2))):
        lean = W.unit(P(0.16 * math.sin(3 * i), 1, 0.1)); o = P(x, -350, z); [fill(w, o + lean * 66 * m, Z, lean, (30, 30, 62), HULL if m % 3 else W.BLUE, PT_, 446, 1130) for m in range(H)]; t = o + lean * 66 * H
        for n in range(8):
            b = math.tau * n / 8 + i; e_ = P(math.cos(b), 0, math.sin(b))
            for g in range(3 if H > 4 else 2): q = t + e_ * (52 + 66 * g) + UP * (26 - 26 * g * g); fill(w, q, W.unit(UP + e_ * (0.5 * g)), W.unit(e_ - UP * (0.1 + 0.55 * g)), (54 - 8 * g, 12, 66), W.BLUE if (n + g) % 7 == 0 else LEAF, PT_, 446, 1130) if 512 < np.linalg.norm(q) < 1095 else None
    # that is the aeroplane, it is looking, and that is the captain, he is being a tree
    PA = "that is the aeroplane and it looked and it went away"; c = P(-330, 960, -250); [fill(w, c + P((g - 2) * 72, 0, 0), UP, X, (54 - 8 * abs(g - 2), 50 - 8 * abs(g - 2), 68), W.BLUE if g == 0 else SEA, PA, 446, 1130) for g in range(5)]; [fill(w, c + P(16, 8, e * (66 + 74 * g)), UP, Z, (84 - 12 * g, 13, 70), SEA if g != 1 else W.BLUE, PA, 446, 1130) for e in (-1, 1) for g in range(3)]
    PC = "that is the captain and he is being a tree"; c = P(-60, -350, -590); f = -Z; man(w, c, UP, f, SEA, 1.35, ((0.3, 2.5), (0.3, 2.5)), 0.0, part=PC); hd(c + UP * 265, 37, f, W.BLUE, LEAF, PC, False); [fill(w, c + UP * (150 if False else 238) + P(math.cos(b) * 170 * (1 if n % 2 else 0.8), 40 * math.sin(b), 0), -Z, P(math.cos(b), 0.6, 0), (30, 11, 52), LEAF, PC, 446, 1130) for n in range(6) for b in [math.tau * n / 6 + 0.4]]
    for i in range(9): x = (i - 4) * 118; q = P(x if abs(x) > 100 else x + 160, -344, -470 + 0.0006 * x * x); sit(w, q, -Z, SEA if i % 2 else LEAF, 0.95, ((0.6, 0.6), (0.6, 0.6)), "and those are the others and nobody is allowed to sneeze"); hd(q + UP * 116, 27, -Z, W.BLUE, HULL, "and those are the others and nobody is allowed to sneeze", False)
    PS = "that is the sea and it goes chug very quietly"
    for i in range(24):
        for j in range(24):
            x, z = (i - 11.5) * 86, (j - 11.5) * 86; y = -760 + 34 * math.sin(x / 100 + 0.4 * math.sin(z / 90)) + 20 * math.cos(z / 70); q = P(x, y, z)
            if np.linalg.norm(q) < 1095: fill(w, q, W.unit(P(-0.34 * math.cos(x / 100), 1, 0.28 * math.sin(z / 70))), X, (80, 12, 80), W.BLUE if math.sin(x / 100) > 0.82 else SEA if (i + j // 2) % 5 else LEAF, PS, 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the captain and he is being a tree", "that is the aeroplane and it looked and it went away", "that is the ship and it is only pretending")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "island": eye([-60, 330, -1950], [0, 60, 0], 90),
    "captain": eye([-60, -60, -1950], [-40, -280, -560], 44),
    "from the air": eye([-900, 1350, -1300], [0, -100, 0], 62),
}
PARTS = {"nucleus": "Gears", "membrane": "Fishbones", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Osprey", "Charge", 3), ("BlanketOctopus", "Mass", 4), ("CombJelly", "Time", 4), ("Brittlestar", "Time", 4), ("Torpedo", "Space", 4))]
HIVES = []
