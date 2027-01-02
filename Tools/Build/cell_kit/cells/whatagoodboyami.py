"""It is a boy in a corner and he has got a pie and he has got his thumb in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whatagoodboyami"
SEED = 3066
NAME = "He Has Put His Whole Thumb In"
DESCRIPTION = "There is a corner, and there is a boy in it, and he has got a pie on his knees and it is as big as a drum. And he has got no spoon. And he has put his thumb in it. And he has pulled out a plum! And it is up in the air on the end of his thumb and it is dripping. And he says, what a good boy am I. And he has not done anything. He has not done one thing. He has only put his thumb in a pie. And I said, why is he in the corner? You go in the corner if you have been bad. And my nan said, perhaps he had. And my grandad said that there was a man called Horner, and he had to take a pie to the king, and there was not a pie in it, there were twelve houses. It was the papers for the houses, all folded up under the lid. And one of them fell out on the way, and it was a very good one, and he lived in it. But that family say it was not him. They say that he paid for it. And it is not a plum either! It is a raisin. They called everything a plum if it was in a pudding. So he had a raisin on his thumb and he thought it was wonderful. And I think that is all right. If you have found one."
SUBJECT = "Little Jack Horner sat in the corner eating a Christmas pie, thumb and plum, deeds of the manor of Mells"
ORIGIN = {
    "maker": "a man called Horner, and twelve houses folded up under a lid",
    "today": "it is on the end of his thumb",
    "needs": "somebody to say what a good boy",
}
WALL, BOY, PIE = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    D = 640                                                                  # there is a corner
    for e in (-1, 1):
        t = W.unit(P(e, 0, -1))
        nn = W.unit(P(-e, 0, -1))
        for i in range(17):
            for j in range(23):
                q = P(0, 0, D) + t * (30 + 56 * i) + UP * (-660 + 56 * j)
                if np.linalg.norm(q) > 1130:
                    continue
                stripe = (i // 2) % 2
                fill(w, q, nn, UP, (53, 13, 53), W.BLUE if j == 5 or (stripe and (j + i) % 5 == 0) else WALL if stripe else W.BLUE if j == 0 else WALL, "a corner", 424, 1172)
    for i in range(-15, 16):
        for j in range(-15, 13):
            x, z = 56 * i, 56 * j
            if abs(x) + z > D - 30 or math.hypot(x, z) > 860:
                continue
            fill(w, P(x, -690, z), UP, X, (53, 13, 53), W.BLUE if (i + j) % 2 else BOY, "the floor", 424, 1172)
    rim = -60                                                                # and he has got a pie on his knees and it is as big as a drum
    for m in range(6):
        v = m / 5
        r = 455 + 95 * v
        y = -420 + 350 * v
        n = round(math.tau * r / 54)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * y, o - UP * 0.27, UP + o * 0.27, (math.tau * r / n * 0.93, 17, 66), W.BLUE if m == 0 else PIE, "a pie", 424, 1172)
    n = 40
    for i in range(n):
        g = math.tau * i / n
        o = P(math.cos(g), 0, math.sin(g))
        fill(w, o * (592 + 10 * (i % 2)) + UP * (-44 + 16 * (i % 2)), UP + o * 0.3, o, (math.tau * 590 / n * 0.92, 34, 74), W.BLUE if i % 2 else PIE, "a pie", 424, 1172)
    for m in range(2):
        rr = 490 + 50 * m
        n = round(math.tau * rr / 54)
        for i in range(n):
            g = math.tau * i / n
            if abs(((g + 0.5 + math.pi) % math.tau) - math.pi) < 0.34:       # and he has put his thumb in it
                continue
            fill(w, P(rr * math.cos(g), -26 + 26 * (1 - m), rr * math.sin(g)), UP + P(math.cos(g), 0, math.sin(g)) * 0.4, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 15, 48), BOY if (i + 5 * m) % 9 == 0 else PIE, "a pie", 424, 1172)
    hd = P(-60, 610, 190)                                                    # and there is a boy in it
    for q in W.fibonacci(210):
        hair = q[1] > 0.45 or q[2] > 0.35
        fill(w, hd + q * P(214, 210, 200), q, W.tangent_pair(q)[0], (48, 16, 48), WALL if hair else BOY, "his face", 424, 1172)
    f = P(0.06, -0.10, -1)
    for e in (-1, 1):
        for i in range(5):
            g = math.pi * (0.12 + 0.76 * i / 4)
            fill(w, hd + P(82 * e + 38 * math.cos(g), 34 + 30 * math.sin(g), -196), Z, P(-math.sin(g), math.cos(g), 0), (17, 20, 25), W.BLUE, "his face", 424, 1172)
        for q in W.fibonacci(12):
            fill(w, hd + P(118 * e, -46, -168) + q * 34, q, W.tangent_pair(q)[0], (28, 11, 28), PIE, "his face", 424, 1172)
    for i in range(11):
        g = math.pi * (1.10 + 0.80 * i / 10)
        fill(w, hd + P(92 * math.cos(g), -50 + 66 * math.sin(g), -196), Z, P(-math.sin(g), math.cos(g), 0), (24, 20, 21), W.BLUE, "his face", 424, 1172)
    for q in W.fibonacci(12):
        fill(w, hd + P(0, -8, -212) + q * 28, q, W.tangent_pair(q)[0], (23, 10, 23), BOY, "his face", 424, 1172)
    tube(w, [P(-40, 420, 380), P(-30, 160, 480), P(0, -200, 500), P(0, -520, 420)], [150, 220, 250, 240], BOY, "a boy", 20, 50, lambda u, g: W.BLUE if 0.0 < u < 0.25 else BOY)
    ha = P(520, 420, -430)                                                   # and he has pulled out a plum
    tube(w, [P(150, 330, 370), P(470, 180, 250), P(640, 160, -60), ha - UP * 110], [96, 92, 82, 66], BOY, "his arm", 12, 46, lambda u, g: W.BLUE if 2.5 < u < 2.75 else BOY)
    for q in W.fibonacci(48):
        fill(w, ha + q * P(92, 80, 80), q, W.tangent_pair(q)[0], (38, 14, 38), BOY, "his thumb", 424, 1172)
    for i in range(4):
        tube(w, [ha + P(-70 + 40 * i, 20, -74), ha + P(-74 + 42 * i, -34, -112), ha + P(-66 + 40 * i, -70, -78)], [21, 20, 18], BOY, "his thumb", 6, 28, None)
    tube(w, [ha + P(10, 60, 0), ha + P(20, 130, 0), ha + P(10, 210, 0)], [36, 34, 30], BOY, "his thumb", 8, 34, None)
    pc = ha + P(8, 300, 0)
    for q in W.fibonacci(66):
        fill(w, pc + q * P(92, 84, 92), q, W.tangent_pair(q)[0], (36, 14, 36), W.BLUE if abs(q[0]) < 0.09 and q[2] < 0 else PIE, "a plum", 424, 1172)
    for i in range(3):
        fill(w, pc + P(6 * i, 92 + 22 * i, 0), Z, UP + X * 0.3, (12, 12, 21), WALL, "a plum", 424, 1172)
        fill(w, pc + P(34 + 25 * i, 104 + 10 * i, 0), P(0, 0.4, -1), X + UP * 0.4, (30 - 8 * i, 9, 24), WALL, "a plum", 424, 1172)
    for k in range(9):                                                       # and it is dripping
        q = ha + P(40 * math.sin(k * 2.4), -120 - 52 * k, 26 * math.cos(k * 2.4))
        fill(w, q, Z, UP, (22, 18, 34), PIE, "dripping", 424, 1172)
    lh = P(-560, 60, -260)
    tube(w, [P(-220, 330, 370), P(-520, 240, 260), P(-660, 120, 0), lh], [96, 92, 80, 60], BOY, "his arm", 12, 46, None)
    for i in range(4):
        tube(w, [lh + P(10 + 8 * i, -10, -40 + 36 * i), lh + P(80, -30, -50 + 36 * i), lh + P(110, -90, -46 + 34 * i)], [20, 19, 17], BOY, "his arm", 6, 28, None)
    for e in (-1, 1):                                                        # on his knees
        tube(w, [P(200 * e, -540, 380), P(560 * e, -540, 60), P(330 * e, -600, -460), P(120 * e, -610, -640)], [120, 112, 92, 74], WALL, "his knees", 13, 48, lambda u, g: W.BLUE if 1.9 < u < 2.1 else WALL)
        for i in range(5):
            fill(w, P(e * (60 - 0 * i) + e * 40, -600 + 0 * i, -700 - 26 * i), UP, Z, (96 - 14 * i, 70 - 9 * i, 25), PIE, "his shoes", 424, 1172)
    for k in range(12):                                                      # they called everything a plum
        g = 2.0 + k * 0.52
        q = P(505 * math.cos(g), 26, 505 * math.sin(g))
        for d in W.fibonacci(8):
            fill(w, q + d * 24, d, W.tangent_pair(d)[0], (20, 9, 20), WALL, "raisins", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a plum", "his thumb", "his face", "dripping", "raisins", "his arm", "a pie", "his shoes", "his knees", "a boy", "a corner", "the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1165], [0, 0, 0], 122),
    "plum": eye([240, 720, -1010], [420, 560, -360], 92),
    "face": eye([-420, 640, -820], [-60, 560, 190], 84),
    "above": eye([160, 1090, -330], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Village", "membrane": "Bakehouse", "cytoplasm": ("Cherries", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Babirusa", "Mass", 4), ("Gallus", "Charge", 4), ("Ant", "Mass", 3), ("Micromys", "Time", 4), ("Musca", "Space", 4))]
HIVES = []
