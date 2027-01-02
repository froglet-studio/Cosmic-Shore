"""It is a man and he is still hungry.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "isanybodyfinishingthat"
SEED = 3353
NAME = "He Had Already Had His Dinner"
DESCRIPTION = "He was only thin. That was what nobody could work out. And he had a very big mouth, and he could get twelve eggs in it, or an apple in each cheek. And he used to do it in the street and people gave him a basket of apples, and he ate the basket. And he was in the army and they gave him four dinners, and he still went round the back and he looked in the bins. So the doctors had him, and they wanted to see. And they laid a table for fifteen men, and he had it. He had all of it, and then he had a little sleep. And they gave him an eel, and he bit the head off and it went down like a noodle. And a general said, can you swallow a box with a letter in, and he said yes. So he was a spy. And the first letter only said, tell me if this works. And they caught him in half a day, because he did not know any German. And they hit him, and he came back, and he said, please make me stop. And they tried vinegar, and they tried tobacco, and soft boiled eggs. And he was still going out at night. And then there was a cat gone. And then there was something else gone and they chased him out of the hospital. And he said that it was not him. And he said, is anybody finishing that."
SUBJECT = "Tarrare, the French showman and soldier with an enormous appetite, eighteenth century: ate a meal for fifteen, a live eel, corks, stones and a basket of apples, courier who swallowed a wooden box with a document for General Beauharnais, doctors Percy and Courville."
ORIGIN = {
    "maker": "nobody has ever found out",
    "today": "the doctors are writing it down",
    "needs": "to be made to stop",
}
LIP, EEL, APPLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r, (R, z, dz) in enumerate(((512, -170, 0.9), (572, -190, 0.2), (640, -150, -0.7))):      # he had a very big mouth
        k = round(math.tau * R / 74); [fill(w, P(math.cos(a) * R * 1.08, math.sin(a) * R * 0.86 + (30 * math.cos(2 * a) if math.sin(a) > 0 else 0), z), P(-math.cos(a) * dz, -math.sin(a) * dz, -1), P(-math.sin(a), math.cos(a), 0), (74, 30, math.tau * R / k * 0.96), W.BLUE if r == 1 and i % 6 == 0 else LIP, "he had a very big mouth", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for i in range(22):                                                       # and all of his own teeth, nearly
        a = math.tau * (i + 0.5) / 22
        if i in (4, 15) or abs(math.sin(a)) < 0.3: continue
        v = P(math.cos(a) * 1.08, math.sin(a) * 0.86, 0); [fill(w, v * (462 - 30 * m) - Z * (150 + 26 * m), -Z, v, (84 - 14 * m, 26, 42), W.BLUE if m else APPLE, "all of his own teeth", 446, 1130) for m in range(2)]
    for g in (-1, 1):                                                         # two very thin cheeks
        for m in range(7): [fill(w, P(g * (770 + 26 * q), 380 - 118 * m, 40 + 90 * q), P(g, 0, -1.1), UP, (92, 22, 108), W.BLUE if (m + q) % 5 == 0 else LIP, "he was only thin", 446, 1130) for q in range(3) if np.linalg.norm(P(g * (770 + 26 * q), 380 - 118 * m, 40 + 90 * q)) < 1100]
        ball(P(g * 300, 690, -160), (112, 92, 60), W.BLUE, "is anybody finishing that", 40, 14, None, lambda q: q[2] < 0.4); disc(P(g * 280, 664, -232), -Z, 46, LIP, "is anybody finishing that", 30, 16); [fill(w, P(g * (190 + 58 * m), 822 - 9 * (m - 2) ** 2, -180), -Z, X, (28, 24, 54), LIP, "is anybody finishing that", 446, 1130) for m in range(5)]
    tube(w, [P(0, 720, -170), P(0, 640, -220), P(0, 570, -270)], [42, 56, 70], LIP, "he was only thin", 11, 44, lambda t, k: LIP)
    pts = [P(-930, 330, 60), P(-900, 60, -240), P(-760, -260, -500), P(-420, -470, -680), P(0, -540, -760), P(430, -470, -700), P(640, -240, -590), P(560, -40, -560), P(330, 10, -560), P(150, -10, -520)]; hd = pts[-1]      # it went down like a noodle
    tube(w, pts, [18, 30, 40, 48, 52, 52, 50, 46, 40, 32], EEL, "it went down like a noodle", 9, 40, lambda t, k: W.BLUE if k % 5 == 0 else EEL)
    for n in range(26):                                                       # twelve eggs, and an apple in each cheek
        t = (n + 0.5) / 26; a = math.radians(-160 + 140 * ((n * 0.618) % 1)); R = 960 - 420 * t; p = P(math.cos(a) * R * 0.95, math.sin(a) * R * 0.66, -260 - 420 * math.sin(t * 2.5)); 
        if not 560 < np.linalg.norm(p) < 1060: continue
        if n % 3 == 0: ball(p, 50, APPLE, "a basket of apples", 26, 13, lambda q: W.BLUE if q[1] > 0.88 else APPLE); fill(w, p + P(6, 66, 0), X, UP, (12, 12, 34), EEL, "a basket of apples", 446, 1130)
        elif n % 3 == 1: ball(p, (34, 46, 34), W.BLUE, "twelve eggs", 22, 12)
        else: e = W.unit(P(math.sin(n), 1, math.cos(n))); [fill(w, p + e * 26 * m + v * 22, v, e, (22, 12, 25), APPLE if m else LIP, "corks", 446, 1130) for m in (-1, 0, 1) for v in [W.tangent_pair(e)[0] * math.cos(b) + W.tangent_pair(e)[1] * math.sin(b) for b in [math.tau * z / 6 for z in range(6)]]]
    for r in range(4):                                                        # they laid a table for fifteen men
        R = 700 + 82 * r; k = round(math.pi * R / 88); [fill(w, P(math.cos(a) * R, -640, math.sin(a) * R), UP, P(math.cos(a), 0, math.sin(a)), (math.pi * R / k * 0.93, 24, 78), W.BLUE if (i + r) % 5 == 0 else APPLE, "a table for fifteen men", 446, 1130) for i, a in enumerate([-math.pi * (z + 0.5) / k for z in range(k)]) if np.linalg.norm(P(R, -640, 0)) < 1115]
        [fill(w, P(math.cos(a) * 946, -690 - 56 * r, math.sin(a) * 946) * min(1, 1100 / math.hypot(946, 690 + 56 * r)), P(math.cos(a), 0, math.sin(a)), UP, (84, 14, 53), APPLE if (i + r) % 2 else W.BLUE, "a table for fifteen men", 446, 1130) for i, a in enumerate([-math.pi * (z + 0.5) / 32 for z in range(32)]) if r < 1]
    for n in range(8): a = math.radians(-14 - 21.7 * n); c = P(math.cos(a) * 800, -612, math.sin(a) * 800); disc(c, UP, 74, EEL, "a table for fifteen men", 30, 12, lambda t: W.BLUE if t < 0.5 else EEL)
    c = P(-820, -470, 300); beast(w, c, UP, P(-1, 0, 0.3), EEL, 1.0, 90, (0.7, 60), 1.0, 0.3, (0.9, 120), 0, W.BLUE, "a cat, going") if False else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "is anybody finishing that", "all of his own teeth", "it went down like a noodle", "corks", "twelve eggs", "a basket of apples", "he had a very big mouth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "under": eye([-240, -560, -1420], [0, -120, 0], 74),
    "side": eye([1100, 160, -960], [60, -60, 0], 84),
    "table": eye([-700, 480, -1200], [0, -260, 0], 84),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Dresser", "cytoplasm": ("Cork", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 3), ("Panda", "Space", 2), ("Myrmecobius", "Time", 4), ("Raphus", "Mass", 4), ("Macrotermes", "Space", 4))]
HIVES = []
