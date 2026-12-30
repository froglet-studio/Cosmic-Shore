"""It is a horn and he will not blow it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlytobeusedifyouneededit"
SEED = 3367
NAME = "He Said That It Would Look Bad"
DESCRIPTION = "They were going home over the mountains, and the king was at the front, and he had put his best man at the back. And there was a narrow bit. And his friend went up a hill to look, and he came down and he said, there are a hundred thousand of them and they are all shiny. And there were twenty thousand of us. And he said, you have got that horn. If you blow it then the king will hear and he will come back. And he said, what would people say. And his friend said, blow it. And he said no. And his friend said, you are being stupid, there is brave and there is stupid. And he said no. And so they had a fight, and it went on all day. And then there were sixty. And he said, I think I will blow it now. And his friend said, now it would look bad. And there was a priest and he said, stop arguing. So he blew it. And he blew it that hard that something went in his head. And thirty miles off the king put his cup down, and he said, that is his horn. And somebody said, no it is not, he is only after a rabbit. And he blew it again. And they came, they came as fast as they could, and they blew all of theirs so that he would know. And he heard them. He was sat under a tree, and there was nobody else to tell. And he had put the horn down next to him, and it had got a crack in it."
SUBJECT = "The Song of Roland, Chanson de Roland: Roland and Oliver at the pass of Roncesvalles, the ivory horn Olifant blown too late, Charlemagne hears it, the sword Durendal, Archbishop Turpin."
ORIGIN = {
    "maker": "an elephant, and somebody with a small knife",
    "today": "it has got a crack in it",
    "needs": "to have been blown yesterday",
}
HORN, HILL, KNIGHT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    pts = [P(0, 0, -300), P(0, 0, -210), P(0, 0, 0), P(10, 0, 230), P(70, 0, 430), P(230, 10, 590), P(480, 30, 650), P(730, 90, 520), P(870, 190, 270), P(900, 330, -10), P(830, 480, -250), P(690, 600, -430)]      # you have got that horn
    rad = [640, 560, 500, 486, 440, 350, 272, 214, 168, 128, 92, 62]
    def skin(t, k):
        return None
    N = 34; path = [pts[0]]; RR = [rad[0]]
    for i in range(len(pts) - 1):
        n = max(1, round(np.linalg.norm(pts[i + 1] - pts[i]) / 74)); 
        for j in range(1, n + 1): path.append(pts[i] + (pts[i + 1] - pts[i]) * j / n); RR.append(rad[i] + (rad[i + 1] - rad[i]) * j / n)
    fr = None
    for m in range(len(path) - 1):
        c = (path[m] + path[m + 1]) / 2; d = W.unit(path[min(m + 2, len(path) - 1)] - path[max(0, m - 1)]); R = (RR[m] + RR[m + 1]) / 2
        a0 = W.unit(P(1, 0, 0) - d * d[0]) if fr is None else W.unit(fr - d * (fr @ d)); fr = a0; b0 = np.cross(d, a0); k = max(9, round(math.tau * R / 82))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; v = a0 * math.cos(a) + b0 * math.sin(a); p = c + v * R; f = i / k
            if abs(((a - 0.9 - 0.12 * math.sin(m * 2.3)) + math.pi) % math.tau - math.pi) < 0.075 and m < 15: continue
            col = W.BLUE if m in (1, 7, 14) or m % 6 == 3 and i % 2 else KNIGHT if m in (0, 21, 22) else HILL if m in (4, 10, 18) and i % 3 == 0 else HORN
            if 452 < np.linalg.norm(p) < 1100: fill(w, p, v - d * (0.5 if m < 2 else 0.1), d, (math.tau * R / k * 0.94, 26, np.linalg.norm(path[m + 1] - path[m]) * 0.93), col, "you have got that horn", 446, 1130)
    for q, (R, z) in enumerate(((730, -430), (830, -560), (920, -370))):      # and thirty miles off the king put his cup down
        for i in range(34):
            a = math.tau * i / 34 + q * 0.2; v = P(math.cos(a), math.sin(a), 0)
            if (i + q * 3) % 9 > 5 or v[1] < -0.62 or (v[0] > 0.3 and v[1] > 0.2): continue
            fill(w, v * R + Z * z, v - Z, P(-v[1], v[0], 0), (18, 12, math.tau * R / 34 * 0.8), W.BLUE if i % 2 else HORN, "he blew it that hard", 446, 1130)
    gd = lambda x, z: -880 + 250 * min(1, abs(x) / 800) ** 1.5 * (1.3 if z > -250 else 0.6) + 26 * math.sin(x * 0.012 + z * 0.02)      # there was a narrow bit
    for x in range(-11, 12):
        for z in range(-9, 10): p = P(x * 84, gd(x * 84, z * 84), z * 84 - 40); fill(w, p, P(-0.5 * math.copysign(min(1, abs(x) / 8), x) + 0.2 * math.sin(x * 3 + z), 1, 0.2 * math.cos(z * 2 + x)), Z, (80, 22, 80), W.BLUE if abs(x) < 2 and (x + z) % 2 else HILL, "a narrow bit", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for n in range(7): x = (-1 if n % 2 else 1) * (640 + 60 * (n // 2)); z = -330 + 160 * (n // 2); b = P(x, gd(x, z) + 10, z); [fill(w, b + UP * (40 + 70 * h) + P(math.cos(a), 0, math.sin(a)) * (120 - 34 * h), P(math.cos(a), 0.6, math.sin(a)), UP, (80 - 16 * h, 24, 70), W.BLUE if h == 2 else HILL, "a narrow bit", 446, 1130) for h in range(3) for a in [math.tau * q / 7 + n for q in range(7)] if np.linalg.norm(b + UP * 260) < 1080]
    for n in range(26):                                                       # there are a hundred thousand of them and they are all shiny
        x = -330 + 60 * (n % 12); z = -700 + 74 * (n // 12) + 18 * (n % 2); c = P(x, gd(x, z) + 12, z); 
        if abs(x - 40) < 150: continue
        man(w, c, UP, P(1 if x < 0 else -1, 0, 0.1), KNIGHT if x > 30 else HORN, 0.95, ((1.0, 0.8), (0.7, 0.3)), 0.5, part="there are a hundred thousand of them"); rod(c + P(20, 30, 28), c + P(26, 270, 28), 11, W.BLUE, "there are a hundred thousand of them", 48); disc(c + P(30 if x < 0 else -30, 108, -36), -Z, 34, KNIGHT if x > 30 else HORN, "there are a hundred thousand of them", 21, 12, lambda t: W.BLUE if t < 0.4 else KNIGHT if x > 30 else HORN)
    c = P(40, -850, -590); sit(w, c + UP * 14, P(0, 0, -1), HORN, 1.7, ((0.7, 0.4), (0.9, 0.1)), "he was sat under a tree"); rod(c + P(110, 20, 0), c + P(150, 240, 40), 24, W.BLUE, "he was sat under a tree", 44); rod(c + P(90, 170, 20), c + P(196, 200, 30), 20, KNIGHT, "he was sat under a tree", 36)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was sat under a tree", "he blew it that hard", "there are a hundred thousand of them", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-60, -420, -1520], [0, -700, 0], 62),
    "side": eye([1160, 260, -920], [200, 60, 0], 86),
    "above": eye([-620, 720, -1060], [60, -60, 0], 86),
}
PARTS = {"nucleus": "Lamp", "membrane": "Swords", "cytoplasm": ("Bugle", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Beetle", "Time", 3))]
HIVES = []
