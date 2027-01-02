"""He has got a duster, and there are sixty thousand of them to go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonlyeverbeennearly"
SEED = 3029
NAME = "He Comes on Tuesdays and It Is Never Right"
DESCRIPTION = "He takes the whole front off it, and there it is, and it is full. There are two hundred and thirty strings in there, and they are pulling. If you add them all up they are pulling as hard as a row of elephants, and there is a great big iron harp in there so that they do not pull the piano shut. And he has got a little hammer, that is a spanner, and a bit of red felt. And he hits one note, and he hits another note, and you can hear them argue. It goes wow, wow, wow. That is the bit where they do not agree. And he turns it a hair, and it goes wow. Wow. And then it is quite slow. And then he stops! He stops before it goes away. And I said, that one is still wrong. And he said, it is all wrong. You can not get them all right, there is not room. If you make every one of the fifths perfect then you go all the way round, and you come back to where you started, and it is not there. It has missed by a little bit. So he takes that little bit, and he breaks it up into twelve, and he hides one in every note. And so nobody has got it bad. He says that is manners."
SUBJECT = "a piano tuner, beating strings, the Pythagorean comma spread in equal temperament, iron frame, tuning lever"
ORIGIN = {
    "maker": "a man with a very small hammer that is a spanner",
    "today": "it goes wow. Wow. And then it is quite slow",
    "needs": "to stop before it is right",
}
IRON, FELT, WOW = W.TEAMS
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
    ang = [0.50 * (1 - k / 43) ** 0.8 for k in range(44)]
    far = 470.0
    for k in range(30):                                                      # two hundred and thirty strings, and they are pulling
        x = -800 + 1600 * (k + 0.5) / 30
        u = k / 29
        top, bot = 560 - 60 * u, -560 + 500 * u ** 1.5
        if u > 0.62:
            bot = -560 + 500 * 0.62 ** 1.5 + 190 * (u - 0.62) / 0.38
        n = max(5, round((top - bot) / 34))
        thick = 24 - 14 * u
        for i in range(n):
            y = bot + (top - bot) * (i + 0.5) / n
            v = (i + 0.5) / n
            beat = 0.0
            if k in (18, 19):                                                # and you can hear them argue
                beat = 44 * math.sin(math.pi * v) * math.sin(math.pi * v * (9 if k == 18 else 10))
            z = -455 + beat if math.hypot(x, y) < 460 else -400 + beat
            fill(w, P(x, y, z), Z, UP, (thick, thick * 0.8, (top - bot) / n * 0.92), WOW if k in (18, 19) or k < 9 else W.BLUE, "arguing" if k in (18, 19) else "strings", 424, 1172)
        for m in range(2):                                                   # the pins
            fill(w, P(x + 13 * (-1) ** m, top + 34 + 40 * m, -410), Z, UP, (18, 60, 18), W.BLUE, "pins", 424, 1172)
    for i in range(33):                                                      # a great big iron harp, so that they do not pull the piano shut
        x = -832 + 52 * i
        for m in range(3):
            fill(w, P(x, 590 + 50 * m - 60 * (i / 32), -350), Z, X, (47, 30, 49), IRON if m != 2 else W.BLUE, "harp", 424, 1172)
        u = i / 32
        yb = -560 + 500 * min(u, 0.62) ** 1.5 + (190 * (u - 0.62) / 0.38 if u > 0.62 else 0)
        for m in range(4):
            fill(w, P(x, yb - 34 - 50 * m, -350), Z, X, (47, 30, 49), IRON if m else W.BLUE, "harp", 424, 1172)
    for x0, x1 in ((-846, -846), (-330, -250), (330, 330), (846, 846)):
        for i in range(24):
            y = -640 + 52 * i
            if y > 560:
                continue
            for e in (-1, 1):
                fill(w, P(x0 + (x1 - x0) * i / 23 + 24 * e, y, -345), Z, UP, (44, 34, 49), IRON, "harp", 424, 1172)
    for k in range(6):                                                       # with holes in it like a flower
        c = P(-620 + 120 * k, -690, -352)
        ring(w, c, Z, 42, 9, (22, 24), W.BLUE, "roses")
    for e in (-1, 1):                                                        # that is the piano
        for j in range(26):
            y = -760 + 60 * j
            if y > 740:
                continue
            for m in range(7):
                fill(w, P(900 * e, y, -310 + 62 * m), X, UP, (58, 12, 56), FELT if m else W.BLUE, "piano", 424, 1172)
    for i in range(30):
        for m in range(7):
            fill(w, P(-870 + 60 * i, 780, -310 + 62 * m), UP, X, (58, 10, 56), FELT if m else W.BLUE, "piano", 424, 1172)
    for i in range(30):                                                      # and its back, that does the singing
        for j in range(24):
            x, y = -870 + 60 * i, -720 + 60 * j
            if math.hypot(x, y) < 300 and False:
                continue
            fill(w, P(x, y, 470), Z, W.unit(P(0.5, 1, 0)), (56, 8, 56), W.BLUE if (i + j) % 5 == 0 else FELT, "back", 424, 1172)
    for i in range(38):                                                      # there are the notes
        x = -855 + 45 * i
        for m in range(3):
            fill(w, P(x, -590 + (-22 if i == 23 else 0), -500 - 62 * m - 0), UP, Z, (41, 24, 58), W.BLUE, "notes", 424, 1172)
        if i % 7 not in (2, 6):
            for m in range(2):
                fill(w, P(x + 22, -552, -480 - 58 * m), UP, Z, (26, 38, 54), FELT, "black ones", 424, 1172)
    pin = P(262, 610, -460)                                                  # and he turns it a hair
    h = pin + P(0, 0, -20)
    d = W.unit(P(0.80, 0.40, -0.42))
    for i in range(12):
        fill(w, h + d * (28 * i + 14), Z, d, (24 + (16 if i > 7 else 0), 24 + (16 if i > 7 else 0), 26), W.BLUE if i < 8 else IRON, "his spanner", 424, 1172)
    for q in W.fibonacci(20):
        fill(w, h + q * 34, q, W.tangent_pair(q)[0], (24, 13, 24), W.BLUE, "his spanner", 424, 1172)
    hd = h + d * 290
    tube(w, [hd - d * 55 + P(0, 0, -46), hd + d * 45 + P(0, 10, -50), hd + P(120, -30, -120), hd + P(200, -260, -230), hd + P(140, -560, -330)], [44, 60, 50, 72, 92], WOW, "his arm", 13, 42, lambda u, g: WOW if u > 1.7 or u < 1.3 else W.BLUE)
    for k in range(4):
        q = hd - d * 40 + UP * (44 - 6 * k) + d * 32 * k + P(0, 0, -52)
        fill(w, q, UP, Z, (28, 34, 90), WOW, "his arm", 424, 1172)
    for k in range(7):                                                       # it goes wow, wow, wow, and then it is quite slow
        x0 = (-640 + 60 * sum((1, 2, 3, 4.4, 6, 7.8)[:k]) * 0.92)
        n = 10 + 2 * k
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            q = P(x0, 0, 0) + P(-60 * math.cos(math.pi * t), 300 * t * (1 + 0.1 * k), 0)
            fill(w, q + P(0, 905, 40 * math.sin(k)) * P(1, 1, 1) - P(0, 0, 60), P(1, 0.6 * t, 0), P(0.6 * math.sin(math.pi * t), 1, 0), (44, 25, 300 / n * 0.8), WOW if k % 2 == 0 else W.BLUE, "wow", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his spanner", "his arm", "arguing", "pins", "strings", "roses", "harp", "black ones", "notes", "wow", "piano", "back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1165], [0, 0, 0], 118),
    "pin": eye([120, 760, -900], [330, 520, -420], 88),
    "argue": eye([420, -60, -900], [190, 160, -440], 84),
    "side": eye([-1020, 260, -600], [0, 0, -200], 104),
}
PARTS = {"nucleus": "Strongman", "membrane": "Pendulums", "cytoplasm": ("Note", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Saguaro", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Charge", 2), ("Zebra", "Mass", 2), ("Hylobates", "Time", 4), ("Sloth", "Mass", 2), ("Apteryx", "Space", 4))]
HIVES = []
