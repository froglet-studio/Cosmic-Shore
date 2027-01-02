"""It is a hand of cards and there are only four.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyknowsthefifthone"
SEED = 3326
NAME = "He Asked If They Could Swap Chairs"
DESCRIPTION = "He always sat with his back to the wall. Everybody knew that, and he never did not. And he went in for a game and there was only one chair, and it was the one with its back to the door. And he said to the man, would you swap with me. And the man laughed, and he said, nobody is going to shoot you. So he sat down in it. And he asked him again after a bit. And he was not doing very well. He had to borrow fifty dollars off the bar. And he had long hair and a good hat, and he had been a sheriff, and a spy, and he was in a show once and he shot the light out because it was in his eyes. And somebody came in, and he had a squint, and he had lost all of his money the day before, and he had been given some for his breakfast. And he went along the bar as if he was only looking. And he stood behind him. And nobody else had got anything in their hands but cards. And that was that, and the bullet went on, and it went into the wrist of the man who would not swap. And it never came out. He used to show people. And when they picked up the cards it was two black aces and two black eights. And there was another one. And nobody can say what it was. One person says it was a queen, and one says a nine, and it was on the floor. And nobody likes to get those ones now."
SUBJECT = "Wild Bill Hickok shot at poker in Deadwood, 1876, holding the dead man's hand, aces and eights: five playing cards in a fan, his back to the saloon door, Jack McCall, the fifth card unknown"
ORIGIN = {
    "maker": "a printer in New York",
    "today": "one of them is face down",
    "needs": "to sit in the other chair",
}
CARD, SPOT, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    pip = {"S": ("0001000", "0011100", "0111110", "1111111", "1111111", "0101010", "0011100"), "C": ("0011100", "0011100", "1101011", "1111111", "1101011", "0001000", "0011100")}
    num = {"A": ("010", "101", "111", "101", "101"), "8": ("111", "101", "111", "101", "111"), "?": ("111", "001", "011", "000", "010")}
    for n, (ch, su) in enumerate((("A", "S"), ("A", "C"), ("8", "S"), ("8", "C"), ("?", ""))):      # two black aces and two black eights
        a = 0.98 - 0.49 * n; u = P(-math.sin(a), math.cos(a), 0); e = P(math.cos(a), math.sin(a), 0); c = u * 745 + P(0, -60, -60 - 34 * n); at = lambda x, y, z=0.0: c + e * x + u * y - Z * z
        for i in range(-3, 4):
            for j in range(-4, 5):
                ed = abs(i) == 3 or abs(j) == 4
                fill(w, at(i * 52, j * 58), -Z, u, (49, 14, 55), (W.BLUE if ed else CARD) if n < 4 else SPOT if ed else ROOM, "there were only four" if n < 4 else "nobody can say what it was", 446, 1130) if np.linalg.norm(at(i * 52, j * 58)) < 1120 else None
        if n < 4: [fill(w, at((q - 3) * 27, (3 - r) * 27 - 20, 24), -Z, u, (25, 16, 25), SPOT, "two black aces and two black eights", 446, 1130) for r, row in enumerate(pip[su]) for q in range(7) if row[q] == "1"]
        for r, row in enumerate(num[ch]): [fill(w, at((-122 if n < 4 else 0) + (q - 1) * (20 if n < 4 else 40), (178 if n < 4 else 70) - r * (20 if n < 4 else 40), 24), -Z, u, ((18 if n < 4 else 37),) * 1 + (16, 18 if n < 4 else 37), SPOT, "two black aces and two black eights" if n < 4 else "nobody can say what it was", 446, 1130) for q in range(3) if row[q] == "1"]
    for n in range(5):                                                        # he had to hold them
        a = 0.5 - 0.27 * n; b = P(-300 + 130 * n, -640 + 26 * abs(n - 2), 60); tube(w, [b, b + P(-math.sin(a) * 90, 60, -330), P(-math.sin(a) * 470, -330, -430), P(-math.sin(a) * 440, -190 + 10 * n, -470)] if n else [b, P(-560, -470, -180), P(-560, -290, -280), P(-500, -160, -330)], [62, 56, 50, 40], ROOM, "nobody else had got anything in their hands", 12, 44, lambda t, k: W.BLUE if k in (3, 7) else ROOM)
    tube(w, [P(-60, -640, 60), P(-40, -760, 0), P(30, -880, -60), P(60, -990, -120)], [230, 190, 160, 170], ROOM, "nobody else had got anything in their hands", 24, 52, lambda t, k: W.BLUE if t > 0.6 else ROOM)
    tb = P(470, -700, -430); disc(tb, UP, 250, SPOT, "he was not doing very well", 58, 24, lambda t: W.BLUE if t > 0.9 else SPOT)
    for x, z, m in ((-110, -60, 3), (-20, -130, 6), (60, 60, 2), (110, -70, 5), (30, -30, 4)): [disc(tb + P(x, 24 + 18 * q, z), UP, 30, CARD if q % 2 else W.BLUE, "he was not doing very well", 24, 15) for q in range(m)]
    ch = P(760, -720, -120); man(w, ch - UP * 40, UP, P(-0.8, 0, -0.5), CARD, 1.5, ((1.2, 0.3), (1.3, 0.2)), part="the man who would not swap")
    c = P(-640, -640, -520); sit(w, c, P(0.8, 0, -0.55), CARD, 1.75, ((1.4, 0.5), (1.3, 0.6)), "he sat down in it"); hd = c + UP * 124 * 1.75
    for q in range(-2, 3): [fill(w, c + UP * (30 + 62 * r) - W.unit(P(0.8, 0, -0.55)) * 84 + W.unit(P(0.55, 0, 0.8)) * q * 32, P(0.8, 0, -0.55), UP, (13 if q % 2 else 26, 16, 60), SPOT, "it was the one with its back to the door", 446, 1130) for r in range(-3, 5)]
    disc(hd + UP * 34, UP, 92, SPOT, "he had long hair and a good hat", 32, 14, lambda t: W.BLUE if t > 0.9 else SPOT); [fill(w, hd + UP * (56 + 30 * r) + P(math.cos(b), 0, math.sin(b)) * 42, P(math.cos(b), 0, math.sin(b)), UP, (30, 14, 28), SPOT if r else W.BLUE, "he had long hair and a good hat", 446, 1130) for r in range(3) for b in [math.tau * i / 8 for i in range(8)]]
    for q in range(-3, 4): [fill(w, hd - W.unit(P(0.8, 0, -0.55)) * (56 + 2 * m) + W.unit(P(0.55, 0, 0.8)) * q * 16 - UP * (28 * m - 10), P(-0.8, 0, 0.55), UP, (13, 13, 27), W.BLUE if m == 4 else ROOM, "he had long hair and a good hat", 446, 1130) for m in range(5)]
    for g in (-1, 1):                                                         # and somebody came in
        for i in range(4): [fill(w, P(-960 + 0.25 * g * i * 40 , -330 - 640 * 0 + 44 * r, -60 + g * (150 - 40 * i)), P(1, 0, 0.3 * g), Z, (40, 18, 37), W.BLUE if r in (0, 5) else SPOT, "it was the one with its back to the door", 446, 1130) for r in range(6)]
    d0 = P(-930, -560, -60); man(w, d0, UP, P(0.7, 0, -0.7), SPOT, 1.5, ((1.7, 1.1), (0.2, 0.1)), 0.3, part="he had a squint"); h1 = d0 + UP * 150 * 1.5 + W.unit(P(0.7, 0, -0.7)) * 120; [fill(w, h1 + W.unit(P(0.7, 0, -0.7)) * 26 * m, UP, P(0.7, 0, -0.7), (20, 24, 24), W.BLUE if m == 0 else CARD, "he had a squint", 446, 1130) for m in range(4)]
    for x in range(-11, 12):
        for z in range(-7, 9): p = P(x * 84, -880, z * 84); fill(w, p, UP, Z, (78, 20, 79), W.BLUE if (x + 3 * z) % 4 == 0 else CARD, "he went along the bar as if he was only looking", 446, 1130) if np.linalg.norm(p) < 1115 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two black aces and two black eights", "nobody can say what it was", "there were only four", "he had a squint", "limb", "the man who would not swap", "he had long hair and a good hat", "he was not doing very well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cards": eye([-120, 160, -1300], [0, 240, 0], 74),
    "bill": eye([-1140, -200, -1000], [-560, -440, 0], 78),
    "table": eye([1060, -240, -1050], [360, -480, 0], 78),
}
PARTS = {"nucleus": "Lamp", "membrane": "Nobodysaidanything", "cytoplasm": ("Coin", "even"), "sky": "Barrel"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Flytrap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("ViolinBeetle", "Time", 4), ("FlyingFrog", "Space", 3), ("Axolotl", "Mass", 2), ("Agapornis", "Charge", 4))]
HIVES = []
