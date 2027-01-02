"""It is a house and there is a crack in it, and there it is again upside down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itstartsattheroof"
SEED = 3293
NAME = "He Only Asked His Friend to Stay for a Bit"
DESCRIPTION = "He had a letter from somebody he used to go to school with, and it said, please come. So he went on his horse. And it was a horrible afternoon. And there was the house, and there was a pond in front of it, and it was black, and you could see the house again in it the wrong way up. And the windows looked like eyes. And if you were looking for it, there was a crack. It was ever so thin. It started at the roof and it went down the wall in a zigzag and it went in the water. And his friend was ill. He could not wear anything itchy, and he could not stand any noise at all, only guitars. And his sister was ill as well, and then she died, and they carried her downstairs together, and they screwed the lid on. And a week went by. And there was a storm, and he read him a story to calm him down, and in the story somebody broke a door. And they heard a door. And his friend said, I have been hearing it for days. And then she was there. So he ran. And there was a light behind him, and it was the moon, and it was shining right through the crack. And it was getting wider."
SUBJECT = "The Fall of the House of Usher by Edgar Allan Poe: the decaying mansion with a zigzag fissure splitting in two under the blood red moon, reflected in the black tarn, Roderick and Madeline Usher"
ORIGIN = {
    "maker": "an old family, who never fixed anything",
    "today": "it has got about an hour",
    "needs": "a builder",
}
HOUSE, WATER, MOON = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    WL = -150                                                                 # and you could see the house again the wrong way up
    zig = lambda y: 60 * (((y + 4000) / 150) % 2 < 1 and 1 or -1) * (1 - abs(((y + 4000) / 150) % 1 - 0.5) * 2) + 18
    for up in (1, -1):
        for g in (-1, 1):
            gap = (74, 60)[up < 0]; lean = 0.10 * g
            for r in range(15):
                y = 34 + 62 * r
                for k in range(13):
                    for face in range(2):
                        x = 62 * (k + 0.5); hw = 700 if y < 470 else 520 if y < 640 else 300
                        if x > hw: continue
                        px = g * x + zig(y) + g * gap * (0.5 + y / 700) + lean * y * 1.0; pz = (-300, 300)[face] + 0; p = P(px, WL + up * y, pz)
                        if math.hypot(p[0], p[1]) < 462 and face == 0 or np.linalg.norm(p) < 452 or np.linalg.norm(p) > 1100: continue
                        win = k % 3 == 1 and r % 4 in (1, 2); fill(w, p, Z * (-1, 1)[face], UP + X * -lean * up, (57, 26, 57), (W.BLUE if up > 0 else WATER) if (k + r) % 7 == 0 and not win else MOON if win else HOUSE if up > 0 else (W.BLUE if (r + k) % 2 else WATER), "it was a horrible afternoon and there was the house" if up > 0 else "you could see the house again the wrong way up", 446, 1130)
            for r in range(8):
                y = 34 + 62 * r; [fill(w, P(g * (770 + 0.10 * y), WL + up * y, z * 62), X * g, UP, (57, 26, 57), MOON if z % 3 == 0 and r % 4 in (1, 2) else HOUSE if up > 0 else WATER, "it was a horrible afternoon and there was the house" if up > 0 else "you could see the house again the wrong way up", 446, 1130) for z in range(-4, 5)]
            for m in range(5):                                                # it started at the roof
                rr = 118 - 22 * m; c = P(g * 590 + g * 48, WL + up * (560 + 50 * m), -150); [fill(w, c + P(math.cos(b) * rr, 0, math.sin(b) * rr), P(math.cos(b), 0.5 * up, math.sin(b)), UP * up - P(math.cos(b), 0, math.sin(b)) * 0.4, (rr * 0.76, 18, 54), W.BLUE if m == 4 else MOON if m == 0 and j % 2 else HOUSE if up > 0 else WATER, "it started at the roof", 446, 1130) for j, b in enumerate([math.tau * n / 8 for n in range(8)])]
            [fill(w, P(g * 300 + g * 26 * j, WL + up * (900 + 44 * m), 60), -Z, UP, (30, 40, 40), HOUSE if up > 0 else WATER, "it started at the roof", 446, 1130) for j in (-1, 0, 1) for m in range(3)]
    for i in range(210):                                                      # there was a pond and it was black
        a = i * W.GOLDEN; r = 760 + 320 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, WL + 6 * math.sin(i), math.sin(a) * r)
        if np.linalg.norm(p) < 1105 and (abs(p[0]) > 800 or abs(p[2]) > 350): fill(w, p, UP, P(-math.sin(a), 0, math.cos(a)), (74, 14, 150), W.BLUE if i % 4 == 0 else WATER, "there was a pond and it was black", 446, 1130)
    for i in range(44): a = math.tau * i / 44; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (500 + 44 * m) + Z * (360 + 24 * m), -Z, P(-v[1], v[0], 0), (40, 18, 66), W.BLUE if m and i % 3 == 0 else MOON, "it was the moon and it was shining right through the crack", 446, 1130) for m in range(3)]
    for i in range(26): t = i / 25; y = WL + 60 + 860 * t; [fill(w, P(zig(y - WL) + g * (74 * (0.5 + (y - WL) / 700) + 0.10 * (y - WL)), y, -338), -Z, UP + X * (0.9 if i % 2 else -0.9), (15, 18, 50), MOON, "and it was getting wider", 446, 1130) for g in (-1, 1) if math.hypot(zig(y - WL), y) > 430]
    beast(w, P(-300, WL + 20, -760), UP, W.unit(P(-0.9, 0, -0.3)), MOON, 1.15, trim=W.BLUE, part="so he went on his horse"); sit(w, P(-300, WL + 150, -760), W.unit(P(-0.9, 0, -0.3)), HOUSE, 1.05, ((1.0, 0.5), (1.0, 0.5)), part="so he ran")
    man(w, P(330, WL + 14, -640), UP, W.unit(P(-0.3, 0, -0.9)), W.BLUE, 1.35, ((1.5, 0.3), (1.5, 0.3)), 0.0, hat=None, part="and then she was there")
    for n in range(7):                                                        # and there were some white trees, and they were dead
        a = (-0.15, 0.25, 0.7, 2.4, 2.9, 3.3, 4.0)[n]; b = P(math.cos(a) * 900, WL, math.sin(a) * 760); 
        for up in (1, -1): tube(w, [b, b + P(20, 150 * up, 0), b + P(-10 - 30 * (n % 2), 300 * up, 10)], [26, 20, 13], W.BLUE if up > 0 else WATER, "the trees were dead", 5, 44); [fill(w, b + P(0, (130 + 50 * j) * up, 0) + P(math.cos(j * 2.2) * 26 * m, 24 * m * up, math.sin(j * 2.2) * 26 * m), -Z, W.unit(P(math.cos(j * 2.2), up, math.sin(j * 2.2))), (12, 12, 34), MOON if up > 0 else WATER, "the trees were dead", 446, 1130) for j in range(4) for m in range(1, 4) if np.linalg.norm(b + UP * up * 400) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and then she was there", "so he ran", "so he went on his horse", "and it was getting wider", "it was the moon and it was shining right through the crack", "the trees were dead", "it started at the roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "crack": eye([160, 360, -1140], [0, 300, 0], 82),
    "pond": eye([-900, -40, -700], [0, -60, 0], 92),
    "under": eye([420, -820, -760], [0, -160, 0], 94),
}
PARTS = {"nucleus": "Chopper", "membrane": "Baretrees", "cytoplasm": ("Bat", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Charge", 2), ("Greyhound", "Space", 4), ("Earwig", "Time", 4), ("Harvestman", "Mass", 4), ("Tapejara", "Mass", 2))]
HIVES = []
