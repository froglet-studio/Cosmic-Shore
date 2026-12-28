"""It is a bell and they have all said what a good idea it is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notmesaidtheoldone"
SEED = 3129
NAME = "They All Clapped and Then Nobody Moved"
DESCRIPTION = "They had a meeting. It was in the wall. Because it kept on getting them, and you could never hear it coming, that was the trouble. And there was a young one who got up, and he said, I know. We could put a bell on it! And then it would go ting and we could all go in. And they clapped. They thumped with their tails, and they said, that is the best thing that anybody has ever said. And somebody got a bell and somebody got a ribbon. And there was an old one at the back, and he had not got much of a tail. And he said, yes, it is very good. And which one of you is going to put it on? And it went quiet. And some of them looked at the floor. And one of them said that he had to be going. And it is what my dad says whenever he has been in a meeting, he just goes, ting. And it does work though! They did find out. They got lots of cats and they put bells on half of them, and those ones brought in about half as many. So the young one was right. He was right all the time, it only wanted a person. And now everybody's cat has got one. And I do not suppose that anybody told them. They are still in the wall, and it is hundreds and hundreds of years. And they hear a ting and they all go in. And there is a very little one who says, who did that? And they say, nobody knows. But he must have been so brave."
SUBJECT = "Belling the cat, Aesop, mice in council, bell on a collar, cats with bells catch fewer birds and mice"
ORIGIN = {
    "maker": "a young one, who had never had to do anything",
    "today": "they have all said yes",
    "needs": "just one person, and it cannot be me",
}
CAT, RIBBON, MICE = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    for i in range(56):                                                      # it is a bell
        a = math.tau * i / 56
        o = P(math.cos(a), 0, math.sin(a))
        for h in (-1, 1):
            fill(w, o * 474 + UP * (46 * h + 10), o, P(-o[2], 0, o[0]), (62, 26, 49), W.BLUE if i % 7 == 0 else RIBBON, "it is a bell", 446, 1130)
    for k in range(4):
        for i in range(26):
            g = -1.35 + 2.7 * i / 25
            b = math.tau * k / 4 + math.pi / 4
            o = P(math.cos(g) * math.cos(b), math.sin(g), math.cos(g) * math.sin(b))
            fill(w, o * 466, o, W.unit(P(-math.sin(g) * math.cos(b), math.cos(g), -math.sin(g) * math.sin(b))), (40, 16, 44), W.BLUE if i % 5 == 0 else RIBBON, "it is a bell", 446, 1130)
    for i in range(44):                                                      # and a ribbon
        a = math.tau * i / 44
        v = P(math.cos(a) * 420, 505 + 44 * math.sin(a), math.sin(a) * 330 + 40)
        if np.linalg.norm(v) > 470:
            fill(w, v, P(math.cos(a), 0.25, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (74, 18, 54), W.BLUE if i % 6 == 0 else RIBBON, "a ribbon", 446, 1130)
    h = P(0, 690, -190)                                                      # it kept on getting them
    f = W.unit(P(0.0, -0.32, -0.95)); s = X; u = W.unit(np.cross(f, s)); u = u if u[1] > 0 else -u
    for i, q in enumerate(W.fibonacci(230)):
        v = s * q[0] * 270 + u * q[1] * 190 + f * q[2] * 205
        n = s * q[0] / 270 + u * q[1] / 190 + f * q[2] / 205
        fill(w, h + v, n, u + s * 0.01, (54, 16, 50), W.BLUE if abs(math.sin(7 * q[0])) > 0.93 and q[1] > 0.3 else CAT, "a cat", 446, 1130)
    for e in (-1, 1):
        for m in range(6):
            wd = 150 - 24 * m
            for i in (-1, 0, 1):
                fill(w, h + s * e * (172 + 14 * m) + u * (150 + 34 * m) + s * i * wd * 0.33 + f * 20, f, u, (wd * 0.31, 20, 33), W.BLUE if i == 0 and m < 4 else CAT, "its ears", 446, 1130)
        n = W.unit(f + s * e * 0.35)
        for i in range(12):
            g = math.tau * i / 12
            fill(w, h + f * 208 + s * e * 104 + u * 22 + (s * math.cos(g) * 62 + u * math.sin(g) * 40), n, -s * math.sin(g) * 62 + u * math.cos(g) * 40, (18, 15, 27), MICE, "its eyes", 446, 1130)
        for i in range(-1, 2):
            fill(w, h + f * 212 + s * e * 104 + u * (22 + 22 * i), n, u, (20 - 7 * abs(i), 15, 21), W.BLUE, "its eyes", 446, 1130)
        for k in range(3):
            d = W.unit(s * e + u * (0.16 * (k - 1)) + f * 0.35)
            for i in range(5):
                fill(w, h + f * 212 + s * e * 60 - u * 62 + d * (40 + 52 * i) - u * 1.5 * i * i, u, d, (12, 11, 46), W.BLUE, "its whiskers", 446, 1130)
        ball(h + f * 210 + s * e * 38 - u * 66, (48, 34, 34), W.BLUE, "its whiskers", 24, 13)
    fill(w, h + f * 246 - u * 30, f, u, (46, 18, 28), RIBBON, "its whiskers", 446, 1130)
    for i, q in enumerate(W.fibonacci(330)):                                 # you could never hear it coming
        if q[2] < 0.12 or q[1] > 0.72:
            continue
        fill(w, P(q[0] * 600, q[1] * 640 - 60, q[2] * 640 + 10), P(q[0], q[1], q[2]), UP + q * 0.01, (76, 16, 76), W.BLUE if math.sin(9 * q[1] + 1) > 0.8 else CAT, "its back", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(470 * e, 60, 210), P(560 * e, -260, 40), P(470 * e, -610, -250), P(410 * e, -735, -470)], [128, 112, 88, 78], CAT, "its paws", 12, 52, lambda t, g: W.BLUE if int(t * 4) % 5 == 4 else CAT)
        for k in range(-1, 2):
            ball(P(410 * e + 48 * k, -752, -560), (30, 38, 52), W.BLUE, "its paws", 27, 13)
    pts = [P(420, -640, 640), P(760, -640, 420), P(900, -640, 60), P(850, -620, -240), P(740, -560, -400)]
    tube(w, pts, [62, 60, 56, 50, 34], CAT, "its tail", 10, 50, lambda t, g: W.BLUE if int(t * 3) % 3 == 2 else CAT)
    def mouse(c, f, k, up=0.0, dom=MICE):
        f = W.unit(f); s = W.unit(np.cross(UP, f)); b = W.unit(f * (1 - up) + UP * up); n = np.cross(b, s); n = n if n[1] > 0 or up > 0.6 else -n
        for q in W.fibonacci(46):
            v = b * q[0] * 88 + n * q[1] * 52 + s * q[2] * 54
            fill(w, c + UP * (52 + 52 * up) * k + v * k, b * q[0] / 88 + n * q[1] / 52 + s * q[2] / 54, b + n * 0.01, (30 * k, 14, 30 * k), W.BLUE if q[0] > 0.86 else dom, "a meeting", 446, 1130)
        hd = c + (UP * (74 + 100 * up) + f * (96 - 62 * up)) * k
        for q in W.fibonacci(18):
            fill(w, hd + (f * q[0] * 46 + UP * q[1] * 32 + s * q[2] * 32) * k, f * q[0] + UP * q[1] + s * q[2], f + UP * 0.01, (24 * k, 13, 24 * k), dom, "a meeting", 446, 1130)
        for e in (-1, 1):
            fill(w, hd + (s * e * 34 + UP * 36 - f * 14) * k, f, UP, (38 * k, 13, 38 * k), W.BLUE, "a meeting", 446, 1130)
        for i in range(6):
            a = 0.6 * i
            fill(w, c - f * (96 + 32 * i) * k * (1 - 0.3 * up) + s * 26 * math.sin(a) * k + UP * (16 + 5 * i) * k, UP, -f + s * 0.5 * math.cos(a), (13, 12, 31 * k), W.BLUE if i % 2 else dom, "a meeting", 446, 1130)
    B = P(0, -812, -640)
    for m in range(4):                                                       # and one got up and he said, I know
        r = (112, 78, 78, 112)[m]
        n = 14
        for i in range(n):
            g = math.tau * i / n
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, B + v * r + UP * (22 + 38 * m), v, UP, (math.tau * r / n * 0.93, 16, 35), RIBBON if m in (1, 2) else W.BLUE, "a cotton reel", 446, 1130)
    mouse(B + UP * 170, P(0.25, 0, -0.9), 1.5, 0.85)
    for (x, z, k) in ((-300, -720, 1.35), (-150, -860, 1.2), (110, -880, 1.2), (290, -740, 1.35), (-560, -640, 1.2), (580, -620, 1.2)):
        mouse(P(x, -812, z), B * P(1, 0, 1) - P(x, 0, z), k, 0.1)
    mouse(P(760, -812, -430), P(0.9, 0, -0.1), 1.5, 0.0)                      # one of them had to be going
    for i in range(-15, 16):
        for k in range(-15, 13):
            x, z = 62 * i, 62 * k
            q = P(x, -836, z)
            if np.linalg.norm(q) < 1105 and (k + 30) % 4 != 3:
                fill(w, q, UP, X, (57, 13, 58), W.BLUE if (i * 2 + (k + 30) // 4 * 5) % 9 == 0 else MICE, "the floorboards", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its eyes", "its whiskers", "a meeting", "a cotton reel", "its ears", "a cat", "it is a bell", "a ribbon", "its paws", "its tail", "its back", "the floorboards")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "meeting": eye([300, -420, -1160], [0, -680, -600], 88),
    "face": eye([-260, 420, -1060], [0, 520, -200], 92),
    "back": eye([560, 420, 960], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Bells", "membrane": "Cliffmonastery", "cytoplasm": ("Mouse", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Agapornis", "Mass", 4), ("Centrocercus", "Charge", 4), ("Cacatua", "Time", 4), ("Velociraptor", "Space", 2), ("Tiger", "Mass", 2))]
HIVES = []
