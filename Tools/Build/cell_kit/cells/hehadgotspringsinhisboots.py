"""He has jumped right over your house.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotspringsinhisboots"
SEED = 3275
NAME = "He Went Over the Wall and He Was Laughing"
DESCRIPTION = "It was London and it was foggy, and a girl was walking home, and something came over a wall. It was a tall thin man in a big black cloak, and the wall was nine feet. And he laughed, and he went back over it. And then everybody saw him. He was on a roof. He was on a barracks, and he slapped the soldier in the face, and his hand was as cold as anything. And he rang on a door, and he said, I am a policeman, bring me a light, we have caught him in the lane. And she brought him a candle, and he held it up under his chin, and he was him. And he had got eyes like red balls, and a helmet on, and a tight white suit, like oilskin, and he breathed out, and it was blue fire. And they said that it was a lord doing it for a bet. And they said that he had got springs in his boots. And a German army tried that, a long time after, and they all broke their ankles. And they looked for him for sixty years. And the last time that anybody saw him he was in Liverpool, and he was going up."
SUBJECT = "Spring-heeled Jack, the leaping bogeyman of Victorian London, 1837: the cloaked devilish figure with claws and glowing eyes breathing blue flame, coil springs on his boots, bounding over gas-lit chimney pots and rooftops, policemen with lanterns, Jane Alsop's candle"
ORIGIN = {
    "maker": "a lord, for a bet, or somebody else",
    "today": "he is in Liverpool and he is going up",
    "needs": "one bit of advice about ankles",
}
CLOAK, NIGHT, GAS = W.TEAMS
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
    for i in range(-15, 16):                                                 # he was a tall thin man in a big black cloak
        t = i / 15; a = math.pi / 2 - t * 2.05; o = P(math.cos(a), math.sin(a), 0); sc = 1 - 0.30 * abs(math.cos(2.9 * t * math.pi / 2 * 1.7)); L = 9
        for m in range(L):
            R = 500 + 62 * m * sc; b = a - 0.0; p = P(math.cos(b) * R, math.sin(b) * R, 150 + 46 * math.sin(i * 1.05) + 26 * m - 40 * abs(t)); fill(w, p, -Z + P(-o[1], o[0], 0) * 0.55 * math.cos(i * 1.05), o, (R * 2.05 / 15 * 0.95, 20, 60 * sc), GAS if m == L - 1 else NIGHT if m < 2 or i % 5 == 0 and m < 7 else CLOAK, "a tall thin man in a big black cloak", 446, 1130) if np.linalg.norm(p) < 1104 else None
    for i in range(38): a = math.tau * i / 38; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 470 - Z * 60, v - Z * 0.5, P(-v[1], v[0], 0), (52, 28, 72), W.BLUE if i % 4 == 0 else NIGHT, "a tight white suit like oilskin", 446, 1130)
    h = P(0, 640, -170)                                                      # and he had got eyes like red balls and a helmet on
    ball(h, (108, 136, 112), W.BLUE, "he had got eyes like red balls", 40, 15, lambda q: NIGHT if q[1] > 0.34 or q[2] > 0.3 else W.BLUE)
    for g in (-1, 1):
        ball(h + P(44 * g, 14, -104), 30, GAS, "he had got eyes like red balls", 15, 14); fill(w, h + P(48 * g, 62, -108), -Z, X + UP * 0.55 * g, (18, 24, 66), NIGHT, "he had got eyes like red balls", 446, 1130)
        [fill(w, h + P(g * (70 + 20 * m), 120 + 46 * m, -20), -Z, UP + X * g * (0.5 - 0.3 * m), (44 - 13 * m, 26, 48), W.BLUE if m == 2 else NIGHT, "he had got eyes like red balls", 446, 1130) for m in range(3)]
    for i in range(9): a = -math.pi * (0.12 + 0.76 * i / 8); fill(w, h + P(64 * math.cos(a), -30 + 38 * math.sin(a), -112), -Z, P(-math.sin(a), math.cos(a), 0), (16, 22, 25), NIGHT, "and he was laughing", 446, 1130)
    for j in range(7):                                                       # and he breathed out and it was blue fire
        d = W.unit(P(0.34 * (j - 3) / 3 - 0.75, -0.25 + 0.10 * (j % 3), -0.42)); [fill(w, h + P(0, -60, -124) + d * (30 + 46 * m) + UP * 13 * math.sin(m + j), np.cross(d, UP), d, (18 + 5 * m if m < 5 else 26, 15, 43), W.BLUE if m > 5 or (m + j) % 3 == 0 else GAS, "he breathed out and it was blue fire", 446, 1130) for m in range(8)]
    for e in (-1, 1):
        ar = [P(e * 330, 420, -120), P(e * 590, 330, -260), P(e * 760, 500, -330)]; tube(w, ar, [62, 50, 38], W.BLUE, "his hand was as cold as anything", 10, 46, lambda t, k: NIGHT if t > 0.86 or k % 5 == 0 else W.BLUE)      # and claws
        for j in range(4): d = W.unit(P(e * (0.2 + 0.22 * j), 0.9 - 0.2 * j, -0.35)); [fill(w, ar[2] + d * (46 + 38 * m) - UP * 4 * m * m, -Z, d, (24 - 6 * m, 20, 37), GAS if m > 1 else W.BLUE, "his hand was as cold as anything", 446, 1130) for m in range(4)]
        lg = [P(e * 190, -470, -60), P(e * 360, -560, -240), P(e * 230 + 60, -680, -170)]; tube(w, lg, [84, 68, 50], W.BLUE, "a tight white suit like oilskin", 12, 48, lambda t, k: NIGHT if k % 6 == 0 else W.BLUE)
        bt = P(e * 230 + 60, -720, -190); [fill(w, bt + P(0, 0, -40 * k), UP, Z, (72, 40, 38), NIGHT if k else W.BLUE, "he had got springs in his boots", 446, 1130) for k in range(-1, 3)]
        for i in range(40): a = 0.72 * i; r = 58; v = P(math.cos(a), 0, math.sin(a)); fill(w, bt + P(0, -42 - 5.6 * i, -10) + v * r, v, P(-v[2], 0.13, v[0]), (17, 20, 42), W.BLUE if i % 6 == 0 else GAS, "he had got springs in his boots", 446, 1130) if np.linalg.norm(bt + P(0, -42 - 5.6 * i, 0) + v * r) < 1108 else None
    for n in range(26):                                                      # he was on a roof, and it was foggy
        a = n * W.GOLDEN; R = 250 + 620 * math.sqrt((n + 0.5) / 26); x, z = math.cos(a) * R, math.sin(a) * R; top = -1010 + 60 + 40 * (n % 4) + max(0, R - 500) * 0.45
        if abs(abs(x) - 290) < 120 and abs(z + 190) < 160: top = -1000
        c = P(x, top, z)
        if np.linalg.norm(c) > 1040: c = c * 1040 / np.linalg.norm(c)
        an = 0.5 * n; u = P(math.cos(an), 0, math.sin(an)); s = P(-u[2], 0, u[0]); dm = (CLOAK, NIGHT, GAS)[n % 3]
        for m in range(3): [fill(w, c + s * g * (92 - 34 * m) + u * 58 * k + UP * 40 * m, UP * 0.7 + s * g, UP - s * g * 0.8, (55, 18, 50), W.BLUE if m == 2 else dm, "he was on a roof", 446, 1130) for g in (-1, 1) for k in (-1, 0, 1)]
        for g in (-1, 1): [fill(w, c + u * g * 88 + s * 44 * k - UP * 0, u * g, UP, (42, 18, 62), GAS if k == 0 and n % 3 == 0 else dm, "he was on a roof", 446, 1130) for k in (-1, 0, 1)]
        if n % 2 == 0:
            for m in range(3): [fill(w, c + u * 40 + P(math.cos(b), 0, math.sin(b)) * 32 + UP * (110 + 42 * m), P(math.cos(b), 0, math.sin(b)), UP, (44, 16, 40), W.BLUE if m == 2 else CLOAK if dm is NIGHT else NIGHT, "he was on a roof", 446, 1130) for b in [math.tau * j / 4 for j in range(4)]]
    for n in range(5):                                                       # and they looked for him for sixty years
        a = -math.pi / 2 + (-0.95, -0.55, 0.0, 0.62, 1.0)[n]; c = P(math.cos(a) * 640, -830, math.sin(a) * 640); man(w, c, UP, W.unit(P(-c[0], 0, -c[2])), (NIGHT, CLOAK)[n % 2], 1.15, ((1.3, 0.8), (0.4, 0.5)), 0.2, hat=(CLOAK, NIGHT)[n % 2], part="they looked for him for sixty years"); ln = c + UP * 330 + W.unit(P(-c[0], 0, -c[2])) * 110; [fill(w, ln + P(math.cos(b), 0, math.sin(b)) * 30, P(math.cos(b), 0, math.sin(b)), UP, (28, 14, 48), W.BLUE if j == 0 else GAS, "they looked for him for sixty years", 446, 1130) for j, b in enumerate([math.tau * j / 6 for j in range(6)])]; fill(w, ln + UP * 40, UP, X, (44, 20, 44), GAS, "they looked for him for sixty years", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got eyes like red balls", "and he was laughing", "he breathed out and it was blue fire", "his hand was as cold as anything", "he had got springs in his boots", "they looked for him for sixty years", "a tight white suit like oilskin", "limb", "a tall thin man in a big black cloak", "he was on a roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 560, -1080], [0, 420, 0], 82),
    "springs": eye([460, -620, -1180], [140, -620, -200], 82),
    "above": eye([640, 820, 720], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Bootcaught", "membrane": "Gaslights", "cytoplasm": ("Overthethird", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Time", 4), ("Hornet", "Space", 4), ("Badger", "Mass", 4), ("Dryocopus", "Charge", 4), ("Lyrebird", "Space", 4))]
HIVES = []
