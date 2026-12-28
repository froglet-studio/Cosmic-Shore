"""One wheel has further to go, and nobody has to tell it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "alwaysfair"
SEED = 2973
NAME = "When You Go Round a Corner"
DESCRIPTION = "When you go round a corner, the wheel on the outside has got further to go. You would not think so, but you get an egg and roll it. So if they were both stuck on the same stick then one of them would have to skid. So there is not one stick, there are two, and there is a box in the middle, and in the box there are four little wheels with their noses together. And when you are going straight they do not turn. They all just go round together like people holding hands. And when you go round a corner they start to turn, and one side gets a bit more and the other side gets a bit less, and it is always fair, it always adds up. It does it on its own. There is one in every car, and nobody ever says thank you."
SUBJECT = "The differential gear: bevel pinions in a cage between two half shafts, crown wheel and pinion, outer wheel turns faster in a bend, Pecqueur 1827"
ORIGIN = {
    "maker": "a man in Paris, before there were any cars",
    "today": "it is going round a corner, and it is being fair about it",
    "needs": "somebody to say thank you",
}
SIDES, CAGE, NOSES = W.TEAMS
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

def cone(w, c, ax, r0, r1, deep, teeth, dom, part, turn=0.0, tip=None):
    """A gear with a slope on it. It gets smaller as it goes along ax, and the teeth go down the slope."""
    ax = W.unit(ax)
    x, y = W.tangent_pair(ax)
    rows = max(2, round(math.hypot(deep, r0 - r1) / 42))
    slope = W.unit(ax * deep - x * 0)
    for i in range(teeth * 2):
        g = math.tau * i / (teeth * 2) + turn
        o = x * math.cos(g) + y * math.sin(g)
        s = W.unit(ax * deep + o * (r1 - r0))
        n = W.unit(o * deep + ax * (r0 - r1))
        up = 30.0 if i % 2 else 0.0
        for k in range(rows):
            f = (k + 0.5) / rows
            r = r0 + (r1 - r0) * f
            fill(w, c + ax * deep * f + o * r + n * up * (1 - 0.35 * f), n, s, (math.tau * r / (teeth * 2) * 0.86, 24 if up else 16, math.hypot(deep, r0 - r1) / rows * 0.9), dom if up == 0 or tip is None else tip, part, 440, 1172)
    r = r0 - 30                                                              # the back of it
    while r > 40:
        n = max(6, round(math.tau * r / 60))
        for i in range(n):
            g = math.tau * (i + 0.5) / n + turn
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, c - ax * 14 + o * r, -ax, o, (math.tau * r / n * 0.88, 18, 50), dom if int(g / math.tau * 6) % 2 else W.BLUE if r < 150 else dom, part, 440, 1172)
        r -= 56


def build(w):
    for e in (-1, 1):                                                        # the two side ones. One of them is for that wheel and one is for the other
        cone(w, np.array([600.0 * e, 0, 0]), -X * e, 415.0, 250.0, 165.0, 20, SIDES, "side", 0.0 if e < 0 else 0.08)
    for a in (UP, -UP):                                                      # and the ones with their noses in the middle. They only turn at a corner
        cone(w, a * 600, -a, 380.0, 235.0, 150.0, 18, NOSES, "nose", 0.09)
    for g in range(4):                                                       # the cage. That goes round all the time
        b = math.tau * (g + 0.5) / 4
        o = UP * math.cos(b) + Z * math.sin(b)
        for k in range(-10, 11):
            for m in (-1, 1):
                fill(w, X * 41.0 * k + o * 650 + np.cross(X, o) * 40 * m, o, X, (72, 30, 38), CAGE if k % 5 else W.BLUE, "cage", 440, 1172)
    for m, r in enumerate((560.0, 616.0, 672.0, 728.0, 784.0)):              # and that is the big one, that the engine turns
        n = round(math.tau * r / 62)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = UP * math.cos(g) + Z * math.sin(g)
            if m in (1, 2) and math.cos(4 * g) > 0.35:
                continue
            fill(w, X * -455 + o * r, -X, o, (math.tau * r / n * 0.88, 30, 50), CAGE, "big one", 440, 1172)
    for i in range(64):
        g = math.tau * i / 64
        o = UP * math.cos(g) + Z * math.sin(g)
        fill(w, X * -478 + o * 816, o - X * 0.7, X + 0.4 * np.cross(X, o), (36, 34, 78), CAGE if i % 4 else W.BLUE, "big one", 440, 1172)
    c = np.array([-560.0, 0, 900.0])                                         # the engine is that way
    cone(w, np.array([-600.0, 0, 850.0]), Z * -1 + X * 0.35, 128.0, 90.0, 66.0, 9, NOSES, "from the engine")
    for k in range(4):
        ring(w, np.array([-610.0 - 6 * k, 0, 880.0 + 42 * k]), Z, 56, 10, (16, 38), NOSES if k % 2 else W.BLUE, "from the engine")
    for e in (-1, 1):                                                        # the sticks, and the wheels
        for k in range(8):
            ring(w, X * e * (640 + 42.0 * k), X, 62, 11, (18, 38), SIDES if k % 3 else W.BLUE, "stick")
        for m, x in enumerate((935.0, 992.0, 1049.0)):
            r = (380.0, 400.0, 380.0)[m]
            n = 42
            for i in range(n):
                g = math.tau * (i + 0.5 * (m % 2)) / n
                o = UP * math.cos(g) + Z * math.sin(g)
                fill(w, X * e * x + o * r, o + X * e * (m - 1) * 0.4, X + 0.5 * np.cross(X, o) * (1 if m != 1 else 0), (math.tau * r / n * 0.7, 34, 52), CAGE if (i + m) % 7 else W.BLUE, "tyre", 440, 1172)
        for r in (110.0, 170.0, 230.0, 290.0, 340.0):
            n = round(math.tau * r / 52)
            for i in range(n):
                g = math.tau * (i + 0.5) / n
                if 150 < r < 300 and math.cos(5 * g) < -0.1:
                    continue
                o = UP * math.cos(g) + Z * math.sin(g)
                fill(w, X * e * 1000 + o * r, X * e, o, (math.tau * r / n * 0.88, 18, 50), SIDES, "hub", 440, 1172)
    for i in range(-15, 16):                                                 # the road. It is going round a corner
        for j in range(-9, 10):
            r = 1500 + 62.0 * i
            g = 62.0 * j / 1500
            p = np.array([r * math.cos(g) - 1500, -770.0, r * math.sin(g)])
            fill(w, p, UP, np.array([-math.sin(g), 0, math.cos(g)]), (57, 15, 57), W.BLUE if i == 0 and j % 3 else NOSES if abs(i) in (14, 15) else CAGE, "road", 480, 1150)
    e0 = np.array([330.0, -650.0, -470.0])                                   # somebody has been rolling an egg
    for q in W.fibonacci(70):
        s = np.array([q[0] * 104, q[1] * 78, q[2] * 78]) * (1 - 0.16 * q[0])
        fill(w, e0 + s, np.array([q[0] / 104, q[1] / 78, q[2] / 78]), np.cross(q, Z) + 0.01 * X, (33, 14, 33), W.BLUE if q @ X > -0.3 else NOSES, "egg", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nose", "side", "cage", "from the engine", "big one", "stick", "hub", "tyre", "egg", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([230, 210, -1120], [0, -40, 0], 114),
    "noses": eye([-120, 60, -1000], [120, 330, 0], 92),
    "side": eye([880, 420, -640], [200, -40, 0], 104),
    "behind": eye([330, 330, 1080], [-320, -60, 200], 104),
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Hehasgotoff", "cytoplasm": ("Cog", "even"), "sky": "Howmuchisthebigone"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
