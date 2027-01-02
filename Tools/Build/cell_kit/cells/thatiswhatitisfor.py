"""You can not see it. That is what it is for.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatiswhatitisfor"
SEED = 2989
NAME = "It Says Where It Is, and That Is All"
DESCRIPTION = "When it is foggy the light is no good. So they had this. It is a trumpet, and it is as big as our house, and it does not do a tune. It does one. It goes MMMMMMMMMM. And then there is a wait. And then it does it again. The cows have got used to it. You can hear it from seven miles out, and if you are on a boat, and you can not even see the front of your boat, then you hear it, and you go the other way. It is the only thing that shouts at people so that they do not come. There was a man in Scotland, he thought of it when he was walking home in the fog, and he could not hear his daughter playing the piano, only the low notes. The low ones came all the way out to him. And so he knew which way it was. They have turned it off now. They have all got a thing on the dashboard. My grandad opens the window, though, when it is foggy."
SUBJECT = "Foghorn: a giant flared trumpet beside a lighthouse sounding low notes over the sea in thick fog, compressed air, Robert Foulis, ships steering away, sound rings, Souter Point"
ORIGIN = {
    "maker": "a man walking home in the fog, who could only hear the low notes",
    "today": "MMMMMMMMMM",
    "needs": "a wait, and then the same again",
}
SEA, ROCK, HORN = W.TEAMS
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
    A = W.unit(P(-0.30, 0.16, -0.94))                                        # it is a trumpet, and it is as big as our house
    x, y = W.tangent_pair(A)
    prof = [(-560, 190), (-470, 236), (-380, 290), (-290, 352), (-200, 418), (-110, 466), (-20, 500), (70, 536), (160, 582), (250, 644), (335, 726), (405, 828), (450, 934)]
    for m in range(len(prof) - 1):
        (h0, r0), (h1, r1) = prof[m], prof[m + 1]
        n = round(math.tau * (r0 + r1) / 2 / 66)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            v = A * (h1 - h0) + o * (r1 - r0)
            p = A * (h0 + h1) / 2 + o * (r0 + r1) / 2
            fill(w, p, np.cross(np.cross(A, o), v), v, (math.tau * (r0 + r1) / 2 / n * 0.9, 18, np.linalg.norm(v) * 0.9), W.BLUE if m in (4, 8) else HORN, "horn", 424, 1160)
    ring(w, A * 462, A, 948, 96, (34, 30), W.BLUE, "rim")
    back = -A * 560
    tube(w, [back, back - A * 130 - UP * 30, back - A * 260 - UP * 170, back - A * 300 - UP * 420], [180, 150, 130, 120], HORN, "pipe", 14, 48, lambda u, g: W.BLUE if int(u * 4) % 4 == 0 else HORN)
    for k in range(3):                                                       # and out it goes
        r = 640 - 120 * k
        n = 40 - 8 * k
        for i in range(n):
            if (i // 4) % 2:
                g = math.tau * i / n
                o = x * math.cos(g) + y * math.sin(g)
                fill(w, A * (560 + 130 * k) + o * r, A, np.cross(A, o), (22, 22, math.tau * r / n * 0.86), SEA, "the noise", 440, 1160)
    for i in range(-19, 20):                                                 # the sea, and there are ships in it, and they can not see
        for j in range(-19, 20):
            px, pz = 58.0 * i, 58.0 * j
            h = 26 * math.sin(0.011 * px + 0.006 * pz) + 13 * math.sin(0.021 * pz - 0.4)
            dry = math.hypot(px - 560, pz - 330) < 330
            if dry:
                continue
            fill(w, P(px, -790 + h, pz), P(-0.28 * math.cos(0.011 * px + 0.006 * pz), 1, -0.2 * math.cos(0.021 * pz - 0.4)), X, (53, 15, 53), W.BLUE if h > 30 else SEA, "sea", 600, 1172)
    for m in range(7):                                                       # that is the rock
        r = 372 - 24 * m
        n = round(math.tau * r / 62)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            rr = r + 24 * math.sin(3 * g + m)
            fill(w, P(560 + rr * math.cos(g), -850 + 46.0 * m, 330 + rr * math.sin(g)), P(math.cos(g), 0.2, math.sin(g)), UP, (56, 26, 44), ROCK, "rock", 440, 1172)
    for i in range(-5, 6):
        for j in range(-5, 6):
            if math.hypot(i, j) < 5.2:
                fill(w, P(560 + 52 * i, -534, 330 + 52 * j), UP, X, (48, 18, 48), SEA if (i + 2 * j) % 5 else W.BLUE, "grass", 440, 1172)
    c = P(700, -500, 300)                                                    # the light is no good when it is foggy
    for m in range(15):
        r = 92 - 2.6 * m
        ring(w, c + UP * 48.0 * m, UP, r, max(8, round(r / 5.6)), (16, 44), W.BLUE if (m // 2) % 2 else ROCK, "lighthouse")
    for m in range(2):
        ring(w, c + UP * (736 + 42 * m), UP, 46, 9, (12, 38), HORN if m == 0 else ROCK, "lighthouse")
    for k in range(3):                                                       # so you go the other way
        q = P((-700, -240, 330)[k], -742, (-330, 560, -640)[k])
        f = W.unit(P((-0.3, -0.9, 0.9)[k], 0, (0.95, 0.4, -0.4)[k]))
        s = np.cross(UP, f)
        for a in range(-4, 5):
            half = 44 * (1 - (max(0, a) / 4.6) ** 2)
            for e in (-1, 1):
                for b in range(2):
                    fill(w, q + f * 40 * a + s * e * (half + 10 * b) + UP * 33 * b, s * e + f * 0.15 * max(0, a), f, (30, 14, 37), W.BLUE if b else ROCK, "ships", 440, 1172)
        for a in range(-2, 2):
            for b in range(2):
                fill(w, q + f * 38 * a + UP * (84 + 36 * b), UP, f, (54 - 14 * b, 31, 34), HORN if b == 0 else W.BLUE, "ships", 440, 1172)
        ring(w, q - f * 40 + UP * 176, UP, 19, 7, (10, 48), HORN, "ships")
    for k, (a, b) in enumerate(((430, 200), (500, 470), (640, 520))):        # the cows have got used to it
        beast(w, P(a, -520, b), UP, P(-1, 0, 0.6 * k - 0.4), W.BLUE if k == 1 else ROCK, 0.82, 52, (52, 10), 22, 26, ((-16, -8), (-20, -52)), trim=HORN, part="cows")
    man(w, P(430, -520, 330), UP, P(-0.8, 0, -0.6), HORN, 0.8, ((0.3, 0.8), (0.3, 0.8)), part="grandad")
    for k in range(46):                                                      # and that is the fog
        g = 2.39996 * k
        yy = -560 + 1000 * ((k * 0.7549) % 1)
        r = min(1020.0, math.sqrt(1120.0 ** 2 - yy * yy) - 60)
        o = P(math.cos(g), 0, math.sin(g))
        if o @ A > 0.45 or (o[0] > 0.5 and o[2] > -0.2):
            continue
        t = P(-math.sin(g), 0, math.cos(g))
        for i in range(-3, 4):
            fill(w, o * (r - 5 * i * i) + t * 74 * i + UP * (yy + 9 * math.sin(i + k)), UP, t, (46 - 5 * abs(i), 13, 68), W.BLUE, "fog", 560, 1160)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cows", "grandad", "limb", "ships", "the noise", "rim", "horn", "pipe", "lighthouse", "grass", "rock", "sea", "fog")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-560, 60, -990], [40, -60, 0], 118),
    "side": eye([-1010, -260, 420], [80, -80, 0], 112),
    "ships": eye([-260, -560, -960], [-100, -420, 0], 110),
    "rock": eye([1040, -160, -400], [420, -330, 200], 104),
}
PARTS = {"nucleus": "Windcups", "membrane": "Dinghies", "cytoplasm": ("Gull", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Hornet", "Mass", 4), ("Cicada", "Time", 5), ("Albatross", "Space", 2), ("Snakefly", "Mass", 4))]
HIVES = []
