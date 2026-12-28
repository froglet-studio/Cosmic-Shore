"""She puts it out in the road, and everything stops.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everythingstops"
SEED = 2988
NAME = "She Can Stop a Bus With That"
DESCRIPTION = "She has got a very big coat on, and it is down to her shoes. And she has got a big round thing on a pole. And there is a bus coming, and there is a lorry behind it, and there is a man in a hurry. And she just walks out. She does not look at them. She puts the pole down on the road, bump, and she puts her other arm out. And they all stop. It is not even a proper light. It is a lady. And then we all go over in twos, and she says mind the puddle. And she knows what everybody is called, and whose tooth it was. My mum said that she did her as well. She said mind the puddle to my mum. And there was a day when there were not any children, it was the holidays, and she went out and she did it for a duck. There were nine behind it. The bus driver turned his engine off."
SUBJECT = "Lollipop lady, school crossing patrol: a woman in a long coat holding a round stop sign on a pole on a zebra crossing, bus and lorry waiting, children walking in pairs, belisha beacons, a duck with ducklings"
ORIGIN = {
    "maker": "a lady in a very big coat, at ten to nine",
    "today": "there is a bus, and there is a lorry behind it, and nobody is moving",
    "needs": "everybody to mind the puddle",
}
COAT, BUS, SIGN = W.TEAMS
FONT = {"S": ("01111", "10000", "01110", "00001", "11110"), "T": ("11111", "00100", "00100", "00100", "00100"), "O": ("01110", "10001", "10001", "10001", "01110"),
        "P": ("11110", "10001", "11110", "10000", "10000"), "C": ("01111", "10000", "10000", "10000", "01111"), "H": ("10001", "10001", "11111", "10001", "10001"),
        "I": ("01110", "00100", "00100", "00100", "01110"), "L": ("10000", "10000", "10000", "10000", "11111"), "D": ("11110", "10001", "10001", "10001", "11110"),
        "R": ("11110", "10001", "11110", "10010", "10001"), "E": ("11111", "10000", "11110", "10000", "11111"), "N": ("10001", "11001", "10101", "10011", "10001")}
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


def box(w, c, f, size, dom, part, tile=48.0, trim=None):
    """Something square with wheels under it. size is (long, tall, wide) and f is the way that it is going."""
    s = np.cross(UP, f)
    a, b, d = [max(1, round(v / tile)) for v in size]
    for ax, x, y, m, n, z in ((s, f, UP, a, b, size[2] / 2), (f, s, UP, d, b, size[0] / 2), (UP, f, s, a, d, size[1] / 2)):
        lx, ly = (size[0] / a if x is f else size[2] / d), (size[1] / b if y is UP else size[2] / d)
        for e in (-1, 1):
            if ax is UP and e < 0:
                continue
            for i in range(m):
                for j in range(n):
                    glass = trim is not None and ax is not UP and j in trim
                    fill(w, c + ax * z * e + x * lx * (i - (m - 1) / 2) + y * ly * (j - (n - 1) / 2), ax * e, x, (ly * 0.9, 15, lx * 0.9), W.BLUE if glass else dom, part, 440, 1172)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for m in range(6):                                                       # it is a big round thing on a pole
        r = 452 + 50.0 * m
        ring(w, P(0, 0, 0), Z, r, round(math.tau * r / 56), (26, 45), W.BLUE if m == 0 else (BUS if m == 5 else SIGN), "sign")
    for word, mid, up in (("STOP", 0.0, 1), ("CHILDREN", math.pi, -1)):
        for k, ch in enumerate(word):
            wide = 0.40 if up > 0 else 0.29
            px = 26.0 if up > 0 else 19.0
            g = mid + up * (k - (len(word) - 1) / 2) * wide
            o = P(math.sin(g), math.cos(g), 0)
            u = o * up
            s = P(u[1], -u[0], 0)
            for a, row in enumerate(FONT[ch]):
                for b, on in enumerate(row):
                    if on == "1":
                        fill(w, o * 578 + s * (b - 2) * px + u * (2 - a) * px * 1.15 - Z * 34, -Z, u, (px * 0.92, 22, px * 1.05), BUS, "words", 440, 1172)
    G = -965.0
    for m in range(6):                                                       # bump
        ring(w, P(0, -738 - 40.0 * m, 0), UP, 34, 8, (13, 36), W.BLUE if m % 2 else BUS, "pole")
    L = P(250, G, 40)                                                        # it is a lady
    for m in range(11):
        r = 150 - 8.4 * m
        ring(w, L + UP * (26 + 38 * m), UP, r, max(9, round(r / 6.4)), (16, 35), W.BLUE if m in (2, 7) else COAT, "coat")
    for i, q in enumerate(W.fibonacci(44)):
        fill(w, L + UP * 500 + q * 62, q, W.tangent_pair(q)[0], (31, 14, 31), COAT if q[1] > 0.35 else W.BLUE, "lady", 440, 1172)
    ring(w, L + UP * 532, UP, 88, 16, (32, 13), COAT, "lady")
    for e in (-1, 1):
        fill(w, L + P(24 * e, 500, -70), -Z, UP, (13, 10, 15), BUS, "her eyes", 440, 1172)
    tube(w, [L + P(-60, 400, -20), L + P(-150, 330, -30), L + P(-236, 250, -30)], [34, 30, 24], COAT, "arm", 7, 36)
    tube(w, [L + P(60, 400, -20), L + P(180, 420, -40), L + P(330, 430, -60)], [34, 30, 24], COAT, "arm", 7, 36, lambda u, g: COAT if u < 1.8 else W.BLUE)
    for i in range(-14, 15):                                                 # the road, and the stripes
        for j in range(-11, 12):
            p = P(44 * i, G - 16, 56 * j)
            zebra = -270 < p[0] < 180
            fill(w, p, UP, X, (51, 14, 40), (W.BLUE if (j // 2) % 2 else COAT) if zebra else (BUS if abs(j) < 9 else SIGN), "road", 600, 1172)
    box(w, P(560, G + 150, -150), P(-1, 0, 0), (300, 230, 150), SIGN, "bus", 46, (1, 3))
    box(w, P(-560, G + 112, 160), P(1, 0, 0), (220, 160, 140), BUS, "lorry", 46, None)
    box(w, P(-396, G + 82, 160), P(1, 0, 0), (74, 104, 132), SIGN, "lorry", 40, (1,))
    for x, z in ((470, -150), (650, -150), (-400, 160), (-610, 160)):
        for e in (-1, 1):
            for m in range(2):
                ring(w, P(x, G + 32, z + e * 84), Z, 32 - 15 * m, 9 - 3 * m, (13, 16), W.BLUE if m else COAT, "wheels")
    for k in range(6):                                                       # we all go over in twos, and she says mind the puddle
        for e in (-1, 1):
            man(w, P(-90 + 38 * e, G, -430 + 150.0 * k), UP, Z, (SIGN, COAT, BUS)[(k + (e > 0)) % 3], 0.72, ((0.4, 0.0), (0.4, 0.0)), 0.6 * (-1) ** k, part="children")
    for x, z in ((-330, -330), (330, 330)):                                  # those ones that wink
        for m in range(10):
            ring(w, P(x, G + 24 + 41.0 * m, z), UP, 21, 6, (12, 37), W.BLUE if m % 2 else BUS, "posts")
        for q in W.fibonacci(30):
            fill(w, P(x, G + 478, z) + q * 58, q, W.tangent_pair(q)[0], (34, 14, 34), SIGN, "beacons", 440, 1172)
    for k in range(10):                                                      # and there were nine behind it
        big = 1.0 if k == 0 else 0.55
        c = P(120 - 9 * math.sin(k * 1.7), G + 34 * big, -560 + (0 if k == 0 else 62 + 34.0 * k))
        for i, (a, b, r) in enumerate(((0, 0, 34), (-30, 42, 20))):
            for q in W.fibonacci(12 if i == 0 else 8):
                fill(w, c + (P(0, b, a) + q * r) * big, q, W.tangent_pair(q)[0], (r * 0.8 * big, 9 * big, r * 0.8 * big), SIGN if k else W.BLUE, "ducks", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "words", "her eyes", "ducks", "lady", "arm", "children", "limb", "coat", "sign", "pole", "beacons", "posts", "wheels", "bus", "lorry", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, -90, -1140], [0, -190, 0], 98),
    "lady": eye([420, -700, -780], [120, -640, 0], 96),
    "bus": eye([-820, -420, -660], [200, -640, 0], 104),
    "crossing": eye([-60, -640, 940], [0, -560, 0], 108),
}
PARTS = {"nucleus": "Nightbus", "membrane": "Telegraph", "cytoplasm": ("Duckling", "even"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Time", 4), ("Matamata", "Space", 4), ("Backswimmer", "Time", 3), ("Chelodina", "Charge", 4), ("Betta", "Mass", 4))]
HIVES = []
