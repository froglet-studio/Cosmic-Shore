"""It is a bridge and it has got a bit missing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youtwogobackthough"
SEED = 3362
NAME = "He Did It in All of His Armour"
DESCRIPTION = "There was an army, and it was coming, and there was only the one bridge. And everybody ran over it to get back in, and they were all pushing. And there was a man with one eye. And he said, chop it down. And they said, it will take ages, they are nearly here. And he said, I will go and stand at the other end. And they said, there are ninety thousand of them. And he said, yes, but look how wide it is. It is three. And two of his friends said, well, alright then. And so there were three of them, stood on the end, and all of the army stopped and had a laugh. And then nobody wanted to be first. And behind them there was somebody going with an axe. And they had got through nearly all of it, and it was wobbling. And they shouted, come back, it is going. And he said, you two go back. And they ran, and they felt it crack under their feet. And then it went. It all went in the river, and there was him on the one side and there was his house on the other. And he turned his back on them. And he said something to the river, he was quite polite. And he jumped in, and he had all of it on, his helmet and everything. And nobody made any noise, not even the other side. And then there was a bit of feather, coming up, and even the army said hooray."
SUBJECT = "Horatius Cocles at the bridge, the Pons Sublicius over the Tiber, Lars Porsena's Etruscan army, Rome, Macaulay's Lays of Ancient Rome: three hold the bridge while the Romans chop it down, he swims home in armour."
ORIGIN = {
    "maker": "an army that everybody ran away from",
    "today": "two of them have gone back already",
    "needs": "somebody to say hooray",
}
BRIDGE, ARMY, RIVER = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    dy = -500                                                                 # there was only the one bridge
    for x in range(-13, 14):
        xx = x * 78; gap = 60 < xx < 480
        for z in range(-3, 3):
            p = P(xx, dy + 40 * math.cos(xx * 0.0016), -330 + z * 78)
            if gap and not (x == 1 and z in (0, 2, -3)) and not (x == 6 and z in (-1, 1)): continue
            if np.linalg.norm(p) < 1105: fill(w, p, UP, X, (74, 34, 72), W.BLUE if (x * 2 + z) % 7 == 0 else BRIDGE, "chop it down", 446, 1130)
    for x in (-880, -620, -360, -110, 520, 780):                              # it was wobbling
        for g in (-1, 1): b = P(x, dy - 30, -330 + g * 150); rod(b, b - UP * 350 + X * g * 14, 46, BRIDGE, "chop it down", 62, 4) if np.linalg.norm(b - UP * 330) < 1110 else None; rod(b - UP * 20, b + P(0, 150, 0), 30, W.BLUE, "chop it down", 50)
        rod(P(x, dy - 90, -480), P(x, dy - 310, -180), 28, BRIDGE, "chop it down", 54) if abs(x) < 800 else None
    for g in (-1, 1): [rod(P(a, dy + 120, -330 + g * 150), P(b, dy + 120, -330 + g * 150), 24, BRIDGE, "chop it down", 52, 5) for a, b in ((-880, -110), (520, 860))]
    for n in range(20): t = (n * 0.618) % 1; p = P(90 + 370 * t, dy - 20 - 300 * ((n * 0.7549) % 1), -330 + 300 * ((n * 0.5698) % 1 - 0.5)); fill(w, p, P(math.sin(n * 2), math.cos(n), math.sin(n)), P(math.cos(n * 3), math.sin(n * 2), 0.3), (30, 22, 118), W.BLUE if n % 5 == 0 else BRIDGE, "and then it went", 446, 1130)
    c = P(-60, dy + 50, -580); k0 = 2.15; man(w, c, UP, P(-1, 0, -0.25), RIVER, k0, ((1.2, 0.7), (1.0, 0.2)), 0.8, part="him on the one side"); hd = c + UP * 182 * k0      # look how wide it is, it is three
    ball(hd + UP * 12, 86, BRIDGE, "his helmet and everything", 33, 14, None, lambda q: q[1] > -0.1 or q[0] > 0.5); [fill(w, hd + P(math.sin(b) * 118, 12 + math.cos(b) * 118, 0), P(math.sin(b), math.cos(b), 0), Z, (36, 58, 22), W.BLUE if i % 3 == 0 else ARMY, "his helmet and everything", 446, 1130) for i, b in enumerate([-0.8 + 0.27 * z for z in range(9)])]
    sh = c + P(-170, 230, -40); disc(sh, P(-1, 0.05, -0.55), 128, RIVER, "his helmet and everything", 40, 18, lambda t: W.BLUE if 0.5 < t < 0.8 else RIVER); rod(c + P(-60, 330, 90), c + P(-330, 470, 120), 17, W.BLUE, "his helmet and everything", 46)
    for r in range(4): R = 40 + 17 * r; [fill(w, c + UP * (190 - 26 * r) + P(math.cos(a) * R, 0, math.sin(a) * R), P(math.cos(a), 0.3, math.sin(a)), UP, (math.tau * R / 12 * 0.9 + 6, 14, 32), BRIDGE if r % 2 else RIVER, "his helmet and everything", 446, 1130) for a in [math.tau * z / 12 for z in range(12)]]
    for r in range(5):                                                        # and all of the army stopped and had a laugh
        for q in range(4):
            c = P(-430 - 118 * r, dy + 40 + 92 * max(0, r - 1), -520 + 150 * q + 30 * (r % 2)); 
            if np.linalg.norm(c + UP * 200) > 1080: continue
            man(w, c, UP, P(1, 0, 0), ARMY, 1.15, ((0.8, 0.9), (0.6, 0.2)), 0.2, part="nobody wanted to be first"); disc(c + P(56, 118, -30), P(1, 0, -0.3), 52, ARMY, "nobody wanted to be first", 28, 12, lambda t: W.BLUE if t < 0.5 else ARMY); rod(c + P(40, 40, 50), c + P(52, 420, 60), 12, W.BLUE, "nobody wanted to be first", 50) if np.linalg.norm(c + UP * 430) < 1110 else None
            if r > 1: [fill(w, c + P(x * 48, -26 - 90 * h, 0), -Z, X, (86, 90, 46), ARMY if (x + h) % 2 else W.BLUE, "nobody wanted to be first", 446, 1130) for x in (-1, 0, 1) for h in range(max(1, r - 1)) if q == 0]
    for x in range(4):                                                        # there was his house, on the other
        for y in range(11):
            p = P(690 + 84 * x, dy + 60 + 76 * y, -150 - 36 * x)
            if np.linalg.norm(p) > 1095 or (x < 2 and y < 4): continue
            fill(w, p, P(-0.35, 0, -1), UP, (80, 46, 71), W.BLUE if (x * 3 + y * 2) % 7 == 0 else RIVER, "his house on the other", 446, 1130)
    for g in range(5): fill(w, P(660 + 84 * g, dy + 60 + 76 * 11, -140 - 36 * g) * 0.97, P(-0.35, 0, -1), UP, (46, 50, 50), RIVER, "his house on the other", 446, 1130)
    for n, x in enumerate((610, 720)): c = P(x, dy + 50, -390 - 60 * n); man(w, c, UP, P(-1, 0, 0), RIVER, 1.3, ((1.0, 1.3), (1.1, 1.2)), 0.6, part="come back, it is going"); rod(c + P(-90, 250, 0), c + P(-190, 330, 0), 14, BRIDGE, "come back, it is going", 36); fill(w, c + P(-196, 312, 0), Z, UP, (54, 16, 60), W.BLUE, "come back, it is going", 446, 1130)
    for x in range(-12, 13):                                                  # he said something to the river, he was quite polite
        for z in range(-10, 8):
            p = P(x * 84, -905 + 34 * math.sin(x * 0.9 + z * 0.7) + 12 * math.sin(z * 1.7), z * 84 - 60); fill(w, p, P(-0.3 * math.cos(x * 0.9 + z * 0.7), 1, -0.25 * math.cos(x * 0.9 + z * 0.7)), X, (80, 20, 76), W.BLUE if math.sin(x * 0.9 + z * 0.7) > 0.6 else RIVER, "he was quite polite", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his helmet and everything", "come back, it is going", "limb", "him on the one side", "nobody wanted to be first", "and then it went")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-120, -220, -1540], [-80, -300, 0], 62),
    "army": eye([-1080, 120, -1060], [-200, -260, 0], 80),
    "house": eye([1140, 60, -960], [200, -260, 0], 84),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Swords", "cytoplasm": ("Shield", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Clawfish", "Time", 4), ("Crocodile", "Mass", 2), ("Chelodina", "Space", 4), ("Matamata", "Charge", 4), ("Polliwog", "Time", 4))]
HIVES = []
