"""It is a hat with bells on and he is not laughing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatishissongbutheisinhere"
SEED = 3311
NAME = "He Had Paid for Somebody Else to Be in the Bag"
DESCRIPTION = "He has got a hump, and his job is to be funny. And the duke goes after everybody's wife, and he helps him, and he laughs at the husbands. And there was a dad, and he came in shouting about his girl, and he laughed at him as well. And the dad said, I curse you. And he went home and he could not stop thinking about it. And he has got a daughter. And nobody knows. She is only allowed out for church. And they thought that she was his girlfriend, so they came at night, and they had masks on, and they put a mask on him as well, and they told him to hold the ladder. And he held it. And it was his own house. And so he found a man with a very long sword who does it for money, and he said, do the duke, and put him in a sack, and I will come at midnight. And there was a storm. And he got the sack, and it was heavy, and he put his foot on it. And he was going to roll it in the river. And then he heard somebody singing. It was a long way off. And it was the duke. It was that song about how you can not trust a lady. And he thought, then who have I got."
SUBJECT = "Rigoletto by Verdi: the hunchbacked jester in his cap and bells, the sack by the river at midnight, the hired assassin Sparafucile, the ladder and the masked courtiers, La donna e mobile heard far off"
ORIGIN = {
    "maker": "a duke, who wanted a laugh",
    "today": "he has just heard somebody singing",
    "needs": "somebody to open the bag",
}
MOTLEY, GOLD, NIGHT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for h in range(15):                                                       # his job is to be funny
        y = -1 + 2 * (h + 0.5) / 15; rr = math.sqrt(1 - y * y); k = max(6, round(math.tau * rr * 530 / 80))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; q = P(math.cos(a) * rr, y, math.sin(a) * rr); p = q * P(520, 540, 520)
            if q[2] < 0.05 and math.hypot(p[0] * 0.92, p[1] + 20) < 430: continue
            if y < -0.86: continue
            pn = int((a + math.pi / 6) // (math.pi / 3)) % 2; fill(w, p, q, UP - q * q[1], (76, 28, 66), W.BLUE if (h * 2 + i) % 9 == 0 else GOLD if pn else MOTLEY, "his job is to be funny", 446, 1130)
    for i in range(30): a = math.tau * i / 30; fill(w, P(math.cos(a) * 452, 20 + math.sin(a) * 470, -270), P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (60, 36, 88), W.BLUE if i % 3 == 0 else NIGHT, "his job is to be funny", 446, 1130)
    for n, pts in enumerate(([P(-330, 420, 0), P(-560, 620, -40), P(-740, 600, -90), P(-820, 400, -140), P(-780, 230, -180)], [P(0, 520, 60), P(30, 760, 60), P(140, 890, 0), P(290, 850, -110), P(330, 730, -200)], [P(330, 420, 0), P(570, 600, -40), P(760, 560, -90), P(850, 350, -140), P(800, 180, -180)])):
        tube(w, pts, [190, 160, 118, 76, 40], (MOTLEY, NIGHT, GOLD)[n], "it is a hat with bells on", 13, 56, lambda t, k, d=(MOTLEY, NIGHT, GOLD)[n], e=(GOLD, MOTLEY, MOTLEY)[n]: W.BLUE if k % 6 == 5 else e if k % 6 == 2 else d)
        b = pts[-1] + P(0, -66, -20); ball(b, 62, W.BLUE, "it is a hat with bells on", 30, 14, lambda q: GOLD if abs(q[1]) < 0.22 else W.BLUE); [fill(w, b + P(26 * j, -54, -34), P(0, -0.6, -0.8), X, (14, 12, 20), NIGHT, "it is a hat with bells on", 446, 1130) for j in (-1, 0, 1)]
    for i in range(14):                                                       # and he laughs at the husbands
        a = math.tau * (i + 0.5) / 14; v = P(math.cos(a), 0, math.sin(a)); dm = (MOTLEY, GOLD)[i % 2]
        for m in range(6): fill(w, v * (290 + 74 * m) + UP * (-540 - 6 * m - 8 * m * m), UP + v * (0.15 + 0.2 * m), v, (150 - 24 * m, 24, 69), W.BLUE if m == 4 else dm, "and he laughs at the husbands", 446, 1130)
        ball(v * 730 + UP * -800, 34, W.BLUE, "and he laughs at the husbands", 24, 13)
    sk = P(390, -700, -640)                                                   # and he got the sack and it was heavy
    tube(w, [sk + P(-330, -20, 60), sk + P(-190, 10, 20), sk + P(0, 26, 0), sk + P(170, 10, -10), sk + P(270, -8, -20), sk + P(330, 4, -26), sk + P(400, 14, -30)], [60, 112, 104, 122, 74, 28, 66], GOLD, "in a sack", 13, 46, lambda t, k: W.BLUE if 0.80 < t < 0.90 else GOLD if (k + int(t * 14)) % 7 else NIGHT)
    man(w, sk + P(-130, 130, 40), UP, W.unit(P(-0.7, 0, -0.7)), MOTLEY, 1.6, ((0.4, 1.0), (1.3, 1.3)), 0.4, hat=GOLD, part="and he put his foot on it")
    for g in (-1, 1): [fill(w, P(-640 + 74 * g, -780 + 78 * m, -260 + 20 * m), -Z, UP, (22, 22, 73), NIGHT, "and he held the ladder", 446, 1130) for m in range(13)]
    for m in range(11): fill(w, P(-640, -740 + 88 * m, -262 + 22 * m), -Z, X, (24, 20, 120), W.BLUE if m % 2 else GOLD, "and he held the ladder", 446, 1130)
    for n, (y, z) in enumerate(((-420, -250), (-60, -170))): man(w, P(-640, y, z), UP, W.unit(P(0.1, 0, 1)), (GOLD, MOTLEY)[n], 1.15, ((1.2, 1.4), (1.2, 0.8)), 0.4, hat=W.BLUE, part="and they had masks on")
    man(w, P(-760, -790, -330), UP, W.unit(P(0.8, 0, 0.3)), NIGHT, 1.2, ((1.6, 0.6), (1.6, 0.9)), 0.1, hat=MOTLEY, part="and they had masks on")
    c = P(800, -650, 90); man(w, c, UP, W.unit(P(-0.7, 0, -0.7)), NIGHT, 1.75, ((1.8, 0.2), (0.4, 0.3)), 0.2, hat=NIGHT, part="a man with a very long sword"); d = W.unit(P(-0.62, 0.35, -0.7)); [fill(w, c + UP * 240 + d * (110 + 46 * m), UP, d, (18, 14, 42), W.BLUE, "a man with a very long sword", 446, 1130) for m in range(8) if np.linalg.norm(c + UP * 240 + d * (110 + 46 * m)) > 452]
    for i in range(220): a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 220); p = P(math.cos(a) * r, -880 + 26 * math.sin(r * 0.022 + a), math.sin(a) * r); fill(w, p, UP + X * 0.4 * math.cos(r * 0.022 + a), X, (52, 18, 116), W.BLUE if i % 6 == 0 else NIGHT, "he was going to roll it in the river", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for n in range(3):
        p = P(-330 + 330 * n, 980 - 60 * abs(n - 1), 330)
        for m in range(8): q = p + P((34 if m % 2 else -34) + 18 * m, -62 * m, 0); fill(w, q, -Z, P(0.7 if m % 2 else -0.5, -1, 0), (26 - 2 * m, 16, 78), W.BLUE, "and there was a storm", 446, 1130) if 480 < np.linalg.norm(q) < 1090 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a hat with bells on", "in a sack", "and he put his foot on it", "a man with a very long sword", "and he held the ladder", "and they had masks on", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sack": eye([760, -420, -1240], [330, -520, -300], 78),
    "ladder": eye([-1120, -120, -820], [-440, -260, 0], 84),
    "hat": eye([-260, 860, -1080], [0, 360, 0], 88),
}
PARTS = {"nucleus": "Bells", "membrane": "Rainclouds", "cytoplasm": ("Allfools", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 4), ("Carnotaurus", "Time", 2), ("Velociraptor", "Charge", 2), ("Paradisaea", "Mass", 4), ("Lion", "Mass", 2))]
HIVES = []
