"""It is a very big bed and there is a fox in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasnotgotlongnow"
SEED = 3365
NAME = "He Coughs When He Hears the Stairs"
DESCRIPTION = "He was a rich old man and he had not got any children, and everybody wanted to know who was going to get it all. So he said that he was dying. And he was not. He put some stuff in his eyes to make them run, and he had a horrible hat, and he got into bed, and when he heard somebody on the stairs he coughed. And there was one like a vulture, and he brought a plate, and it was gold. And there was one like a raven, and he was older than him, and he could hardly get up the stairs, and he had brought some medicine, and the servant said, I do not think so. And there was one like a crow and he had a pearl. And he put it in his hand, and his hand shut. And the servant said to every one of them, it is only you, he has put your name. And he said, shout in his ear, he can not hear you. And they shouted what they really thought. And he heard all of it. And when they had gone he got up and he danced round the bed. And it was going so well that he thought, I will be dead now. And he put it about. And he hid behind the curtain so that he could see all of their faces. And they came running. And the servant was sat there with the list, and he did not look up. And he had put his own name on it. And how do you say that you are not dead."
SUBJECT = "Volpone, or The Fox, by Ben Jonson: the Venetian who pretends to be dying in his bed to get gifts, Mosca the fly his servant, Voltore the vulture, Corbaccio the raven, Corvino the crow, gold plate, pearl, a will."
ORIGIN = {
    "maker": "an old man who is very well",
    "today": "there is somebody on the stairs",
    "needs": "to cough",
}
CURTAIN, BIRD, FOX = W.TEAMS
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
    for g in (-1, 1):                                                         # he got into bed, and it was a big one
        for z in (-430, 470):
            top = 700 if z < 0 else 620; [fill(w, P(g * 700, -760 + 70 * m, z) + P(math.cos(b), 0, math.sin(b)) * (46 + 14 * (m % 5 == 0)), P(math.cos(b), 0, math.sin(b)), UP, (52, 24, 66), W.BLUE if m % 5 == 0 else CURTAIN, "a very big bed", 446, 1130) for m in range(20) for b in [math.tau * q / 6 for q in range(6)] if np.linalg.norm(P(g * 700, -760 + 70 * m, z)) < 1085 and -760 + 70 * m < top]
        for i in range(11):                                                   # he hid behind the curtain so that he could see all of their faces
            z = -380 + 78 * i; tk = 1 - 0.5 * math.exp(-((i - 0) / 2.2) ** 2); [fill(w, P(g * (690 + 34 * math.sin(i * 1.9) + 60 * math.exp(-((m - 7) / 2) ** 2) * (1 if i < 3 else 0)), 560 - 84 * m, z), P(g, 0, 0.9 * math.cos(i * 1.9)), UP, (82, 17, 78), W.BLUE if m == 13 or i % 5 == 4 else CURTAIN, "behind the curtain", 446, 1130) for m in range(14) if np.linalg.norm(P(g * 690, 560 - 84 * m, z)) < 1100]
    for i in range(19): x = -720 + 80 * i; [fill(w, P(x, 640 - 74 * r - (34 * math.cos(i * math.pi / 2) if r == 2 else 0), -470), -Z, UP, (75, 26, 70), CURTAIN if r < 2 else W.BLUE if i % 2 else BIRD, "a very big bed", 446, 1130) for r in range(3) if np.linalg.norm(P(x, 640 - 74 * r, -470)) < 1100]
    for x in range(-4, 5): [fill(w, P(x * 150, 700 + 26 * math.cos(x * 0.8), z * 150), UP, X, (140, 20, 140), W.BLUE if (x + z) % 3 == 0 else CURTAIN, "a very big bed", 446, 1130) for z in range(-3, 4) if np.linalg.norm(P(x * 150, 730, z * 150)) < 1095]
    for g in (-1, 1):                                                         # and there is a fox in it
        b0 = P(g * 270, 400, -160); ax = W.unit(P(g * 0.38, 1, -0.10)); s = W.unit(np.cross(ax, Z)); [fill(w, b0 + ax * (30 + 50 * m) + s * q * (150 - 23 * m) / 5 * 2 - Z * (26 * (1 - abs(q) / 2)), -Z + s * q * 0.3, ax, ((150 - 23 * m) / 5 * 1.86, 24, 47), W.BLUE if abs(q) < 1 and m < 4 else BIRD if m > 4 else FOX, "there is a fox in it", 446, 1130) for m in range(6) for q in (-2, -1, 0, 1, 2)]
        for m in range(5): [fill(w, P(g * (450 + 34 * q - 12 * m), 100 - 92 * m, -170 + 60 * q), P(g, 0, -0.9), UP + P(-g * 0.35, 0, 0), (58, 22, 84), W.BLUE if q == 1 and m > 1 else FOX, "there is a fox in it", 446, 1130) for q in (-1, 0, 1)]
        disc(P(g * 172, 96, -452), P(g * 0.35, 0.1, -1), 54, W.BLUE, "he put some stuff in his eyes", 27, 14, lambda t: BIRD if t < 0.45 else W.BLUE); [fill(w, P(g * (110 + 46 * m), 170 + 15 * m, -446), -Z, X + UP * g * 0.3, (26, 24, 42), FOX, "he put some stuff in his eyes", 446, 1130) for m in range(4)]
    tube(w, [P(0, -30, -480), P(0, -70, -580), P(0, -96, -680)], [128, 88, 50], FOX, "there is a fox in it", 13, 44, lambda t, k: W.BLUE if 7 < k < 12 else FOX); ball(P(0, -88, -712), 40, BIRD, "there is a fox in it", 23, 13)
    for i in range(20): a = math.pi * i / 19; v = P(math.cos(a), math.sin(a), 0); fill(w, v * P(468, 452, 0) - Z * 120, v - Z * 0.5, P(-v[1], v[0], 0), (62, 22, 72), W.BLUE if i % 3 == 0 else FOX, "there is a fox in it", 446, 1130) if abs(v[0]) > 0.72 or abs(v[0]) < 0.36 else None
    tube(w, [P(0, 470, -90), P(120, 600, -170), P(300, 560, -330), P(390, 420, -420)], [130, 88, 52, 30], CURTAIN, "he had a horrible hat", 12, 48, lambda t, k: W.BLUE if k % 4 == 0 else CURTAIN); ball(P(404, 380, -430), 46, W.BLUE, "he had a horrible hat", 24, 14)
    for x in range(-7, 8):                                                    # and he coughed
        for z in range(-7, 7): r2 = (x / 7.5) ** 2; y = -480 + 60 * (1 - r2) * math.exp(-((z + 1) / 5) ** 2) - (0 if z > -6 else 70 * (-5 - z)); p = P(x * 84, y - 24 * math.cos(x * 1.4) * 0.5, z * 84 + 40); fill(w, p, P(0.12 * x, 1, -0.2 if z > -6 else -1.2), X, (79, 24, 79), W.BLUE if x % 3 == 0 and z % 3 == 0 else BIRD if (x // 3 + z // 3) % 2 else FOX, "he got into bed", 446, 1130) if 474 < np.linalg.norm(p) < 1080 else None
    for n, (x, k, nk) in enumerate(((-400, 1.25, 1), (30, 1.0, 0), (420, 1.1, 0))):      # there was one like a vulture and one like a raven and one like a crow
        c = P(x, -790, -640 + 60 * abs(n - 1)); [fill(w, c + UP * (70 + 30 * m) * k + P(math.cos(b), 0, math.sin(b)) * (52 + 30 * math.sin(m * 0.62)) * k, P(math.cos(b), 0.2, math.sin(b)), UP, (34 * k, 14, 33 * k), W.BLUE if (i + m) % 7 == 0 else BIRD, "it is only you, he has put your name", 446, 1130) for m in range(7) for i, b in enumerate([math.tau * z / 11 for z in range(11)])]
        hd = c + UP * (315 + 30 * nk) * k + Z * 10; ball(hd, 42 * k, CURTAIN if nk else BIRD, "it is only you, he has put your name", 23, 12, lambda q: W.BLUE if abs(q[0]) > 0.8 and q[1] > 0 else CURTAIN if nk else BIRD); tube(w, [hd + P(0, 0, 38 * k), hd + P(0, -14, 84 * k), hd + P(0, -44, 110 * k)], [20 * k, 15 * k, 11], FOX, "it is only you, he has put your name", 6, 26, lambda t, j: FOX)
        [fill(w, c + UP * 268 * k + P(math.cos(b), 0, math.sin(b)) * 52 * k, P(math.cos(b), 0.5, math.sin(b)), UP, (30, 14, 28), W.BLUE, "it is only you, he has put your name", 446, 1130) for b in [math.tau * z / 9 for z in range(9)]] if nk else None; [rod(c + P(g * 24, 60 * k, 0), c + P(g * 24, 4, 0), 16, FOX, "it is only you, he has put your name", 30) for g in (-1, 1)]
        gp = c + P(120 * k, 120, -30); disc(gp, UP - Z * 0.8, 64, FOX, "a plate and it was gold", 30, 12, lambda t: W.BLUE if 0.4 < t < 0.8 else FOX) if n == 0 else ball(gp, 30, W.BLUE if n == 2 else CURTAIN, "a plate and it was gold", 20, 12)
    for x in range(-9, 10): [fill(w, P(x * 94, -815, z * 94), UP, X, (88, 20, 88), W.BLUE if (x + z) % 2 else CURTAIN, "somebody on the stairs", 446, 1130) for z in range(-8, 9) if np.linalg.norm(P(x * 94, -815, z * 94)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is only you, he has put your name", "a plate and it was gold", "he put some stuff in his eyes", "there is a fox in it", "he had a horrible hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "birds": eye([-120, -420, -1520], [0, -560, 0], 64),
    "fox": eye([420, 220, -1420], [0, 60, 0], 72),
    "side": eye([-1120, 260, -960], [0, -60, 0], 84),
}
PARTS = {"nucleus": "Dontwakehim", "membrane": "Bats", "cytoplasm": ("Feather", "even"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anglerfish", "Charge", 2), ("Velociraptor", "Space", 2), ("FlyingFrog", "Time", 3), ("Theraphosa", "Mass", 4), ("Bathypterois", "Charge", 4))]
HIVES = []
