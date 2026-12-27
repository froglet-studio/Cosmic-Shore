"""It went right up, and it did not quite ring.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notquiteabell"
SEED = 2980
NAME = "You Hit It There and It Goes Up There"
DESCRIPTION = "There is a hammer that is as big as you are. And you hit the thing on the ground, as hard as you can, and it is a see-saw, only a very short one, and it knocks the little weight up the pole. And there are things written up the side. The bottom one says mouse. And then it is chicken, and then boy, and then it gets better. And at the very top there is a bell. All the big ones had a go, and they went very red, and they got as far as nearly. And then there was a tiny lady with a handbag, and she did not even take her coat off, and she just let it drop, right in the middle, and it went DONG. You could hear it at the ghost train. It is not how hard. It is whether it lands flat. The man gave her a bear. She had to carry it home on the bus."
SUBJECT = "The high striker or strength tester at a fair: mallet, lever, puck sliding up a tower to ring a bell, labelled levels, prize teddy bear"
ORIGIN = {
    "maker": "a man with a loud voice and a lot of bears",
    "today": "it is on its way up, and she did not even take her coat off",
    "needs": "to land flat",
}
TOWER, CROWD, BELL = W.TEAMS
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

GROUND = -985.0


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for m in range(18):                                                      # the bell. You are all the way up here with it
        y = 452 - 50.0 * m
        u = m / 17
        r = 150 + 330 * math.sin(min(1.0, u * 2.1) * math.pi / 2) if u < 0.48 else 480 + 190 * max(0.0, (u - 0.55) / 0.45) ** 2.2
        r = max(r, math.sqrt(max(0.0, 452.0 ** 2 - y * y)))
        n = max(8, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            if 5 < m < 14 and i % 4 == 0 and m % 2 == 0:
                continue
            fill(w, o * r + UP * y, o + UP * (0.8 * (1 - u) - 0.75 * u ** 4), UP + o * (0.7 * u ** 4 - 0.4 * (1 - u) ** 2), (math.tau * r / n * 0.9, 20, 47), W.BLUE if m in (3, 14) else BELL, "bell", 430, 1172)
    ring(w, UP * -416, UP, 700, 74, (34, 40), BELL, "lip")
    for i in range(16):                                                      # what it hangs on
        g = math.pi * i / 15
        fill(w, P(90 * math.cos(g), 480 + 90 * math.sin(g), 0), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (44, 30, 22), TOWER, "hook", 430, 1172)
    for e in (-1, 1):
        for m in range(8):
            fill(w, P(760 * e - 0.0, -400 + 118.0 * m, 0), X * e, UP, (74, 46, 112), TOWER if m % 2 else W.BLUE, "frame", 440, 1172)
        for m in range(8):
            fill(w, P(705 * e - 88.0 * e * m, 545 + 26 * m, 0), UP + X * 0.3 * e, X, (74, 46, 82), TOWER if m % 2 else W.BLUE, "frame", 440, 1172)
    for m in range(11):                                                      # and that is the pole, and that is how good you are
        y = GROUND + 30 + 47.0 * m
        half = 172 - 5.0 * m
        for z in (-46.0, 46.0):
            for i in range(-2, 3):
                fill(w, P(i * half * 0.41, y, z), Z * (1 if z > 0 else -1), X, (43, 20, half * 0.38), TOWER if i else W.BLUE, "pole", 440, 1172)
        for e in (-1, 1):
            fill(w, P(e * half * 1.05, y, 0), X * e, UP, (92, 18, 43), BELL if m % 2 else CROWD, "pole", 440, 1172)
            for q in W.fibonacci(7):
                fill(w, P(e * (half * 1.05 + 32), y, -30) + q * 15, q, W.tangent_pair(q)[0], (15, 8, 15), W.BLUE, "bulbs", 440, 1172)
        for i in range(m // 2 + 1):
            fill(w, P(-half * 0.55 + 22 * i, y, -66), Z, UP, (13, 12, 25), CROWD, "how good", 440, 1172)
    for m in range(3):                                                       # it is nearly there. It is not quite
        ring(w, P(0, -484 + 20 * m - 22, -98), UP, 56 - 10 * m, 11, (12, 19), CROWD, "weight")
    for i in range(-10, 11):                                                 # all of the ground, a long way down
        for j in range(-10, 11):
            p = P(58 * i, GROUND - 16, 58 * j)
            fill(w, p, UP, X, (53, 15, 53), CROWD if (i + j) % 2 else TOWER, "ground", 600, 1168)
    for i in range(-3, 4):
        fill(w, P(26 * i, GROUND + 18 + 5 * i, -230), UP - 0.18 * X, X, (74, 20, 24), BELL, "the thing you hit", 440, 1172)
    lady = P(-110, GROUND, -330)
    man(w, lady, UP, P(0.75, 0, 0.3), BELL, 0.92, ((0.9, 0.25), (0.9, 0.25)), hat=CROWD, part="lady")
    for m in range(3):
        ring(w, lady + UP * (74 - 24.0 * m), UP, 34 + 11 * m, 11, (10, 22), BELL, "lady")
    for i in range(8):                                                       # it is as big as she is
        u = i / 7
        p = lady + P(56, 160, 20) * (1 - u) + P(150, 70, 90) * u
        fill(w, p, Z, P(94, -90, 70), (15, 15, 22), W.BLUE, "hammer", 440, 1172)
    for e in range(-2, 3):
        ring(w, lady + P(152, 66, 92) + P(0.6, 0.5, 0) * 20 * e, W.unit(P(0.6, 0.5, 0)), 34, 8, (11, 18), CROWD, "hammer")
    for k in range(17):                                                      # and everybody is looking up
        g = 0.55 + 5.2 * k / 16 - math.pi / 2 + 0.25
        r = 430 + 70 * (k % 3)
        c = P(r * math.cos(g), GROUND, r * math.sin(g))
        man(w, c, UP, -c * P(1, 0, 1), (CROWD, TOWER, BELL)[k % 3], 0.78, ((0.2, 0.9 if k % 4 == 0 else 0.0), (0.2, 0.9 if k % 5 == 0 else 0.0)), part="crowd")
    b = P(660, -640, -330)                                                   # that is the bear. It is a very big bear
    for c, r in ((P(0, 0, 0), 104), (P(0, 142, -10), 74), (P(-52, 205, -4), 27), (P(52, 205, -4), 27), (P(-92, 34, -44), 40), (P(92, 34, -44), 40), (P(-62, -84, -70), 46), (P(62, -84, -70), 46), (P(0, 128, -76), 27)):
        for q in W.fibonacci(max(9, round(4 * math.pi * r * r / 900))):
            fill(w, b + c + q * r, q, W.tangent_pair(q)[0], (27, 13, 27), W.BLUE if r == 27 and c[2] < -50 or (r == 104 and q[2] < -0.72) else CROWD, "bear", 440, 1172)
    for e in (-1, 1):
        fill(w, b + P(26 * e, 158, -84), P(0, 0, -1), UP, (15, 15, 15), BELL, "bear's eyes", 440, 1172)
    for i in range(-3, 4):
        for j in range(-3, 4):
            fill(w, b + P(46 * i, -142, 46 * j - 20), UP, X, (42, 20, 42), TOWER, "shelf", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bear's eyes", "bear", "weight", "how good", "bulbs", "bell", "lip", "hook", "frame", "pole", "hammer", "lady", "the thing you hit", "crowd", "limb", "shelf", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, -260, -1130], [20, -190, 0], 116),
    "down": eye([-420, 120, -1040], [-40, -760, -120], 96),
    "bear": eye([330, -480, -1010], [600, -600, -300], 88),
    "bell": eye([-820, -560, 540], [60, -60, 0], 104),
}
PARTS = {"nucleus": "Splash", "membrane": "Lampions", "cytoplasm": ("Star", "even"), "sky": "Spiral"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Ant", "Mass", 3))]
HIVES = []
