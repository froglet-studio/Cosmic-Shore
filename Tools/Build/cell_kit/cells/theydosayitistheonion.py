"""It is a chair and there is a lever.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydosayitistheonion"
SEED = 3349
NAME = "Next Door Does a Very Good Pie"
DESCRIPTION = "He does a very close shave. And it is a nice shop, and it has got a pole. And there is one chair, and it is a big one with arms, and it is right in the middle of the floor and it is screwed down. And he says, are you from round here. And you say, no, I have only just got off a boat. And he says, does anybody know that you are in town. And he puts the towel round you, and it is hot, and it is so nice that you shut your eyes. And there is something by his foot. And the floor goes round. The whole bit of floor, with the chair on. And there is another chair on the other side, the same, and it comes up, and it is empty, and it is all ready for the next one. And there is a hat on the peg. And there are a lot of hats. And next door but two there is a lady and she has got a shop, and she makes pies. And they come out at twelve o'clock, and there are people waiting right down the street, and lawyers. And you can smell it from the church. And there is a passage, under the ground, that goes from one to the other. And there was a dog who sat outside for a week. He had come with a sailor. And nobody could make him go home. And he would not have a bit of pie. And that was when somebody started to think about it."
SUBJECT = "Sweeney Todd, the demon barber of Fleet Street, penny dreadful: the tipping barber's chair over a revolving trapdoor, the cut-throat razor, the striped pole and Mrs Lovett's pie shop"
ORIGIN = {
    "maker": "a man with a very sharp razor",
    "today": "the other one is already empty",
    "needs": "somebody who is only visiting",
}
CHAIR, RAZOR, POLE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for u, dom, part in ((1, CHAIR, "it is a big one with arms"), (-1, POLE, "there is another chair on the other side")):      # there is one chair and it is a big one
        fy = -640; k1 = 1 if u > 0 else 0.62; at = lambda x, y, z, u=u, k1=k1: P(x * k1, fy + u * (30 + y * k1), z * k1 if u > 0 else z * k1)
        if u > 0:
            for x in range(-4, 5):
                for y in range(0, 17):
                    q = P(x * 82, -520 + 74 * y, 500 + 26 * math.cos(x * 0.8) - 0.2 * abs(x) * 82); 
                    if 456 < np.linalg.norm(q) < 1080 and (y < 14 or abs(x) < 4 - (y - 13)): fill(w, q, P(-0.1 * x, 0.05, -1), UP, (78, 34, 70), W.BLUE if (abs(x) == 4 or y % 5 == 4) else dom, part, 446, 1130)
            for x in range(-5, 6): [fill(w, P(x * 84, -500 - 6 * (z % 2), z * 84 + 20), UP, X, (80, 44, 80), W.BLUE if (x + z) % 5 == 0 else dom, part, 446, 1130) for z in range(-5, 6) if 470 < np.linalg.norm(P(x * 84, -500, z * 84 + 20)) < 900]
            for g in (-1, 1):
                tube(w, [P(g * 560, -200, 400), P(g * 590, -120, 100), P(g * 590, -130, -240), P(g * 560, -200, -420), P(g * 540, -330, -440)], [56, 58, 58, 54, 40], dom, part, 11, 52, lambda t, k: W.BLUE if k % 6 == 5 else dom); [rod(P(g * 580, -470, z), P(g * 588, -180, z), 40, dom, part, 58) for z in (-280, 0, 280)]
            for r in range(4): [fill(w, P(x * 78, -540 - 44 * r, -520 - 40 * r), P(0, 0.7, -0.7), X, (74, 24, 56), W.BLUE if r == 3 else dom, part, 446, 1130) for x in range(-2, 3)]
            for h in range(3): [fill(w, P(math.cos(a) * (110 + 70 * h), -560 - 34 * h, math.sin(a) * (110 + 70 * h)), P(math.cos(a), 0.3 * h, math.sin(a)), UP, (62 + 20 * h, 34, 40), dom, part, 446, 1130) for a in [math.tau * z / (11 + 3 * h) for z in range(11 + 3 * h)]]
        else:
            c = P(0, -700, -430); [fill(w, c + P(x * 56, -20, z * 56), UP, X, (53, 26, 53), W.BLUE if (x + z) % 3 == 0 else dom, part, 446, 1130) for x in range(-2, 3) for z in range(-2, 3)]; [fill(w, c + P(x * 56, -56 - 54 * y, 130), Z, UP, (53, 22, 51), W.BLUE if y == 4 else dom, part, 446, 1130) for x in range(-2, 3) for y in range(5) if np.linalg.norm(c + P(x * 56, -56 - 54 * y, 130)) < 1110]; [tube(w, [c + P(g * 150, -40, 110), c + P(g * 150, -130, 60), c + P(g * 150, -130, -110), c + P(g * 150, -40, -130)], [20, 22, 22, 18], dom, part, 7, 38, lambda t, k: dom) for g in (-1, 1)]
    for r in range(7):                                                        # and the floor goes round
        R = 330 + 82 * r; k = round(math.tau * R / 88); [fill(w, P(math.cos(a) * R, -648 - (30 if r == 3 else 0), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (78, 24, math.tau * R / k * 0.93), W.BLUE if r == 3 else RAZOR if (i + r) % 2 else POLE, "and the floor goes round", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (r % 2)) / k for z in range(k)]) if 470 < np.linalg.norm(P(math.cos(a) * R, -648, math.sin(a) * R)) < 1090 and not (r < 2 and math.sin(a) < -0.5)]
    pv = P(-640, 60, -470); d = W.unit(P(0.24, 1, 0.12)); s = W.unit(P(1, -0.24, 0)); hnd = W.unit(P(-0.55, -0.8, -0.05))      # it is a very close shave
    for m in range(9): [fill(w, pv + d * (40 + 58 * m) + s * (26 + 40 * q), -Z, d, (38, 26 - 8 * q, 55), W.BLUE if q == 2 else RAZOR, "it is a very close shave", 446, 1130) for q in range(3) if np.linalg.norm(pv + d * (40 + 58 * m)) < 1040]
    for g in (-1, 1): [fill(w, pv + hnd * (10 + 54 * m) + Z * g * 22 + P(0.8, -0.55, 0) * 10 * math.sin(m * 0.6), Z * g, hnd, (56 - 3 * m, 18, 51), W.BLUE if m in (0, 6) else CHAIR, "it is a very close shave", 446, 1130) for m in range(8) if np.linalg.norm(pv + hnd * (10 + 54 * m)) < 1090]
    pl = P(720, -420, -330)                                                   # it has got a pole
    for m in range(15): [fill(w, pl + P(math.cos(a) * 62, 56 * m, math.sin(a) * 62), P(math.cos(a), 0, math.sin(a)), UP + P(-math.sin(a), 0, math.cos(a)) * 0.6, (40, 16, 58), (POLE, W.BLUE, W.BLUE)[(i + m) % 3], "it has got a pole", 446, 1130) for i, a in enumerate([math.tau * z / 9 for z in range(9)]) if np.linalg.norm(pl + UP * 56 * m) < 1010]
    ball(pl + UP * -60, 84, CHAIR, "it has got a pole", 34, 14); ball(pl + UP * 700, 70, CHAIR, "it has got a pole", 30, 13) if np.linalg.norm(pl + UP * 700) < 1000 else ball(pl + UP * 620, 76, CHAIR, "it has got a pole", 32, 13)
    for n in range(7):                                                        # and she makes pies
        a = math.radians(-150 + 20 * n); c = P(math.cos(a) * 800, -760, math.sin(a) * 760); c = c * min(1, 1060 / np.linalg.norm(c))
        [fill(w, c + P(math.cos(b) * (62 + 8 * h), 34 * h - 30, math.sin(b) * (62 + 8 * h)), P(math.cos(b), -0.2, math.sin(b)), UP, (36, 14, 33), W.BLUE if (i + h) % 4 == 0 else RAZOR, "next door does a very good pie", 446, 1130) for h in range(2) for i, b in enumerate([math.tau * z / 11 for z in range(11)])]; disc(c + UP * 26, UP, 72, CHAIR, "next door does a very good pie", 30, 14, lambda t: W.BLUE if t < 0.1 else CHAIR)
        [fill(w, c + UP * (66 + 30 * m) + X * 16 * math.sin(m * 1.1 + n), -Z, UP + X * 0.5 * math.cos(m * 1.1 + n), (12, 12, 29), W.BLUE, "next door does a very good pie", 446, 1130) for m in range(4)]
    c = P(520, -630, -590); man(w, c, UP, P(-0.75, 0, 0.5), RAZOR, 1.9, ((1.2, 1.7), (0.4, 0.3)), 0.2, part="he says are you from round here"); [fill(w, c + UP * (60 + 44 * r) + P(-0.75, 0, 0.5) * 60 + P(0.5, 0, 0.75) * 34 * q, P(-0.75, 0, 0.5), UP, (32, 13, 42), W.BLUE, "he says are you from round here", 446, 1130) for r in range(4) for q in (-1, 0, 1)]
    for n in range(4): c = P(-520 + 40 * n, -560 + 0 * n, 330) + P(-60 * n, 60 * n, 60); disc(c, UP, 60, RAZOR if n % 2 else POLE, "there are a lot of hats", 28, 13); [fill(w, c + UP * 28 + P(math.cos(b) * 34, 0, math.sin(b) * 34), P(math.cos(b), 0, math.sin(b)), UP, (28, 13, 44), W.BLUE if i % 3 == 0 else RAZOR if n % 2 else POLE, "there are a lot of hats", 446, 1130) for i, b in enumerate([math.tau * z / 7 for z in range(7)])]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a very close shave", "there is another chair on the other side", "he says are you from round here", "limb", "next door does a very good pie", "it has got a pole", "there are a lot of hats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chair": eye([-520, 160, -1380], [0, -140, 0], 78),
    "under": eye([200, -980, -1160], [0, -640, 0], 78),
    "him": eye([1120, -200, -1040], [360, -400, 0], 74),
}
PARTS = {"nucleus": "Bathtime", "membrane": "Itwasallverynice", "cytoplasm": ("Scissors", "even"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Starfish", "Space", 3), ("Megaptera", "Mass", 2), ("Gallus", "Charge", 4), ("SpinyLobster", "Time", 4), ("Zanclus", "Mass", 4))]
HIVES = []
