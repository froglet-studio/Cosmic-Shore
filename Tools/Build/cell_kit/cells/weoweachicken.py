"""It is a cup and it is not very nice in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "weoweachicken"
SEED = 3316
NAME = "He Asked Them if He Could Tip a Bit Out First"
DESCRIPTION = "He never wrote anything down and he never had any shoes. He just asked people things. He would say, what is being brave, then. And they would say it. And he would say, oh, I see, but then what about this. And by tea time they did not know anything. And the young ones thought that it was great, and their dads did not. And there were five hundred and one people to decide it. And they said that he was bad for children. And he said, well, for my punishment I think that you should give me free dinners. And that did not go down very well. And they could not do it until a ship got back, because it was on a holy trip, and that was a month. And his friends had paid the guard, and the door was open. And he said, no, I live here. And he had a bath, so that nobody would have to wash him. And the man brought the cup, and the man was crying. And he drank it all up, like it was milk. And they all started, and he said, what is all this noise. I sent the ladies home so that there would not be any. And he walked about until his legs were heavy. And it went cold up to his knees, and then it went up to his middle. And he took the cloth off his face, and he said, we owe somebody a chicken. Do not forget. And his friend said, is there anything else. And there was not."
SUBJECT = "The death of Socrates in Athens: the cup of hemlock, his weeping friends in the prison, one finger up, still talking, the sacred ship coming back from Delos, the cockerel owed to Asclepius"
ORIGIN = {
    "maker": "a potter, and then a gardener",
    "today": "he has drunk all of it",
    "needs": "somebody to feed a chicken",
}
CUP, FRIEND, JAIL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    prof = [(110, -560), (250, -530), (380, -470), (490, -385), (580, -290), (650, -185), (700, -75), (716, -20)]      # it is a cup
    for h, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        R = (r0 + r1) / 2; y = (y0 + y1) / 2; L = math.hypot(r1 - r0, y1 - y0); k = round(math.tau * R / 82)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a), 0, math.sin(a)); p = v * R + UP * y; n = W.unit(v * (y1 - y0) - UP * (r1 - r0))
            if h in (4, 5) and v[2] < -0.42 and False: continue
            if np.linalg.norm(p) > 456: fill(w, p, n, W.unit(v * (r1 - r0) + UP * (y1 - y0)), (math.tau * R / k * 0.93, 26, L * 0.93), W.BLUE if h == 6 and i % 2 else FRIEND if (h == 5 and i % 3 == 0) or h == 6 else W.BLUE if h == 4 and i % 2 else CUP, "it is a cup", 446, 1130)
    for h in range(6): R = (74, 66, 66, 84, 150, 240)[h]; y = -600 - 56 * h; k = max(8, round(math.tau * R / 66)); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.5 if h > 3 else 0, math.sin(a)), UP, (math.tau * R / k * 0.92, 28, 60 if h < 4 else 100), W.BLUE if h == 3 else CUP, "it is a cup", 446, 1130) for a in [math.tau * (i + 0.5 * (h % 2)) / k for i in range(k)]]
    for g in (-1, 1): tube(w, [P(g * 690, -130, 90), P(g * 880, -60, 80), P(g * 950, 80, 0), P(g * 880, -60, -80), P(g * 690, -130, -90)], [40, 40, 42, 40, 40], CUP, "it is a cup", 8, 46, lambda t, k: W.BLUE if k % 4 == 0 else CUP)
    for r in (480, 550, 620, 680): k = round(math.tau * r / 86); [fill(w, P(math.cos(a) * r, -150 + 12 * math.sin(a * 5 + r), math.sin(a) * r), UP + P(math.cos(a), 0, math.sin(a)) * 0.2 * math.cos(a * 5 + r), P(-math.sin(a), 0, math.cos(a)), (58, 16, 80), W.BLUE if (i + r) % 5 == 0 else JAIL, "it is not very nice in it", 446, 1130) for i, a in enumerate([math.tau * (j + 0.3) / k for j in range(k)])]
    bd = P(-560, -700, -500)                                                  # he drank it all up like it was milk
    for i in range(-3, 4): [fill(w, bd + P(i * 74, 0 + (30 * (abs(i) - 2) if i < -2 else 0), j * 62), UP, X, (58, 30, 70), W.BLUE if j == 0 and i % 2 else JAIL, "he had a bath and he sat on his bed", 446, 1130) for j in (-1, 0, 1)]; [fill(w, bd + P(i * 200, -70, g * 62), Z * g, UP, (30, 24, 104), JAIL, "he had a bath and he sat on his bed", 446, 1130) for g in (-1, 1)] if i in (-1, 1) else None
    c = bd + P(-30, 20, 0); sit(w, c, W.unit(P(0.75, 0, -0.66)), CUP, 2.1, ((0.4, 2.1), (1.7, 0.1)), "he just asked people things"); hd = c + UP * 460
    for m in range(5): [fill(w, hd + W.unit(P(0.75, 0, -0.66)) * (62 + 4 * m) + P(0.66, 0, 0.75) * 26 * q - UP * (40 + 26 * m), P(0.75, 0, -0.66), UP, (24 - 2 * m, 14, 25), W.BLUE, "he just asked people things", 446, 1130) for q in (-1, 0, 1)]
    for n, (x, z, ar) in enumerate(((-150, -780, (0.9, 1.6)), (110, -760, (0.5, 0.2)), (360, -700, (1.0, 1.5)), (-880, -100, (0.8, 1.5)), (600, -560, (0.6, 1.6)))): c = P(x, -820, z); c = c * min(1, 1085 / np.linalg.norm(c)); (sit if n % 2 else man)(w, c, *(() if n % 2 else (UP,)), W.unit(P(-0.4 - x * 0.001, 0, 0.5 if n % 3 else -0.6)), FRIEND, 1.45, *((ar, ar) if n % 2 else (((ar, ar), 0.1))), **({} if n % 2 else {"part": "and they all started"})) if n % 2 == 0 else sit(w, c, W.unit(P(-0.6, 0, -0.6)), FRIEND, 1.55, (ar, ar), "and they all started")
    ck = P(780, -640, -330)                                                   # we owe somebody a chicken
    for q in W.fibonacci(46): fill(w, ck + q * P(104, 80, 62), q / P(104, 80, 62), W.tangent_pair(W.unit(q / P(104, 80, 62)))[0], (38, 15, 38), W.BLUE if q[1] < -0.6 else FRIEND, "we owe somebody a chicken", 446, 1130)
    tube(w, [ck + P(-70, 40, 0), ck + P(-104, 110, 0), ck + P(-110, 170, 0)], [52, 38, 34], FRIEND, "we owe somebody a chicken", 9, 34, lambda t, k: FRIEND); [fill(w, ck + P(-130 + 26 * m, 226 + 8 * (m % 2), 0), Z, UP, (24, 18, 34), W.BLUE, "we owe somebody a chicken", 446, 1130) for m in range(4)]; fill(w, ck + P(-164, 176, 0), UP, X, (18, 16, 42), W.BLUE, "we owe somebody a chicken", 446, 1130)
    for n in range(5): [fill(w, ck + P(90 + 34 * m, 60 + (52 - 16 * n * 0.6) * m - 9 * m * m, 26 * (n - 2)), Z, P(1, 0.9 - 0.4 * m, 0), (24, 16, 48), (JAIL, CUP, FRIEND)[n % 3] if m < 3 else W.BLUE, "we owe somebody a chicken", 446, 1130) for m in range(4)]
    for g in (-1, 1): [fill(w, ck + P(0, -100 - 34 * m, 30 * g), X, UP, (13, 13, 32), W.BLUE, "we owe somebody a chicken", 446, 1130) for m in range(2)]
    dr = P(0, -90, 860)                                                       # and the door was open
    for x in range(-9, 10):
        for y in range(-8, 9): p = P(x * 88, y * 74 - 200, 760 - 0.0004 * (x * 88) ** 2); fill(w, p, -Z, UP, (83, 18, 69), W.BLUE if (x * 3 + y * 2) % 11 == 0 else JAIL, "and the door was open", 446, 1130) if 460 < np.linalg.norm(p) < 1095 and not (3 <= x <= 5 and y < 3) else None
    for m in range(13): [fill(w, P(-820 + 24 * m + 0 * q, -880 + 0 * m, 60 * q - 100), UP, X, (56, 20, 22), W.BLUE if m % 3 == 0 else FRIEND, "somebody has got to sweep it", 446, 1130) for q in range(-2, 3) if np.linalg.norm(P(-820 + 24 * m, -880, 60 * q - 100)) < 1100] if False else None
    for i in range(120): a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 120); p = P(math.cos(a) * r, -935, math.sin(a) * r); fill(w, p, UP, X, (88, 22, 88), W.BLUE if i % 5 == 0 else JAIL if i % 2 else FRIEND, "he walked about until his legs were heavy", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "we owe somebody a chicken", "he just asked people things", "he had a bath and he sat on his bed", "and they all started", "limb", "it is not very nice in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-460, -360, -1300], [-440, -480, 0], 76),
    "chicken": eye([1040, -360, -1000], [420, -480, 0], 82),
    "above": eye([520, 860, -900], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Weathervane", "membrane": "Arches", "cytoplasm": ("Leaf", "even"), "sky": "Cloister"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Sunbittern", "Time", 4), ("Beaver", "Charge", 2), ("Kingfisher", "Time", 3), ("Calopteryx", "Space", 4))]
HIVES = []
