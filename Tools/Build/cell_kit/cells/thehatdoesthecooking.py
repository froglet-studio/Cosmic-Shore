"""It is somebody's tea and it is in a hat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thehatdoesthecooking"
SEED = 3027
NAME = "The Hat Puts It Back"
DESCRIPTION = "It is a clay plate and it has got a clay hat on, and the hat is as tall as a witch's. It is much too tall for what is in there. There is not anything in the top of it. That is what I said. And she said, that is where the cooking is. You put the onions down, and the lemon, and the prunes, and some lamb, and there is hardly any water, because where she lives there is hardly any water. And you put it on some charcoal and you go away. And it gets hot. And all of the smell goes up. And it goes right up into the point, and it is cold up there, because the hat is so tall. So it changes its mind! It turns back into water, and it runs all the way down the inside of the hat, and it goes back into the dinner. And then it does it again. It is the same cupful. It goes round and round all day. She says that it is raining in there. And you must not lift it up to look, because then it gets out. And then it is only a stew. And there is a knob on the top with a little dip in it, and that is for the spoon."
SUBJECT = "a tagine, conical clay lid condensing steam back onto a Moroccan stew over charcoal, reflux"
ORIGIN = {
    "maker": "somebody with hardly any water",
    "today": "it is raining in there",
    "needs": "nobody to lift it up and look",
}
HAT, DINNER, RAIN = W.TEAMS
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
    prof = [(-330, 800), (-250, 742), (-120, 640), (60, 520), (260, 390), (460, 270), (660, 176), (800, 128), (880, 118)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    m = 25
    for j in range(m):                                                       # a clay hat, and it is as tall as a witch's
        y = -330 + 1210 * (j + 0.5) / m
        r = rad(y)
        sl = (rad(y + 8) - rad(y - 8)) / 16
        n = max(12, round(math.tau * r / 54))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            front = math.cos(g + math.pi / 2)                                # cut open, so that you can see
            if abs(((g + math.pi / 2 + math.pi) % math.tau) - math.pi) < 0.98:
                continue
            o = P(math.cos(g), 0, math.sin(g))
            q = o * r + UP * y
            band = j in (3, 9, 16)
            zig = (j - 5 - round(1.4 * abs(((i * 0.5) % 4) - 2))) in (0, 6)
            fill(w, q, o - UP * sl, UP + o * sl, (math.tau * r / n * 0.92, 7, 1210 / m * math.hypot(1, sl) * 0.9), W.BLUE if band or zig else HAT, "hat", 424, 1172)
    for e in (-1, 1):                                                        # that is how thick it is
        g0 = -math.pi / 2 + 0.98 * e
        o = P(math.cos(g0), 0, math.sin(g0))
        for j in range(31):
            y = -330 + 1210 * (j + 0.5) / 31
            sl = (rad(y + 8) - rad(y - 8)) / 16
            fill(w, o * rad(y) + UP * y, np.cross(o, UP), UP + o * sl, (46, 26, 39 * math.hypot(1, sl) * 0.93), W.BLUE, "edge", 424, 1172)
    for k in range(4):                                                       # and there is a knob on the top with a little dip in it
        ring(w, P(0, 912 + 36 * k, 0), UP, (112, 142, 154, 138)[k], 17, (22, 33), W.BLUE if k == 3 else HAT, "knob")
    for k in range(3):                                                       # a clay plate
        for i in range(74 if k else 66):
            c = 74 if k else 66
            g = math.tau * i / c
            r = (770, 850, 896)[k]
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * r + UP * (-440, -404, -338)[k], (UP - o * 0.3, UP - o * 0.6, o + UP * 0.2)[k], o + UP * (0.3, 0.6, 0)[k] if k < 2 else np.cross(UP, o), (math.tau * r / c * 0.9, 12, 76) if k < 2 else (62, 26, math.tau * r / c * 0.9), W.BLUE if k == 2 and i % 3 else HAT, "plate", 424, 1172)
    for r in range(11):
        rr = 38 + 66 * r
        c = max(4, round(math.tau * rr / 62))
        for i in range(c):
            g = math.tau * i / c
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * rr + UP * -505, UP, o, (math.tau * rr / c * 0.92, 6, 61), HAT if r % 4 else W.BLUE, "plate", 424, 1172)
    for k in range(38):                                                      # the onions, and the lemon, and the prunes, and some lamb
        g = math.tau * ((k * 0.618) % 1)
        r = 180 + 500 * ((k * 0.7549) % 1)
        c = P(r * math.cos(g), -446 + 26 * (k % 2), r * math.sin(g))
        kind = k % 4
        if kind == 0:                                                        # a bit of lemon
            for i in range(9):
                a = math.tau * i / 9
                o = P(math.cos(a), 0.5 * math.sin(a), 0.86 * math.sin(a))
                n = P(0, 0.86, -0.5)
                fill(w, c + UP * 40 + o * 48, n, o, (31, 17, 15), W.BLUE, "lemon", 424, 1172)
                fill(w, c + UP * 40 + o * 23, n, o, (12, 14, 28), RAIN, "lemon", 424, 1172)
        elif kind == 1:                                                      # a prune
            for q in W.fibonacci(15):
                fill(w, c + UP * 34 + q * P(46, 34, 40), q, W.tangent_pair(q)[0], (30, 13, 30), DINNER, "prunes", 424, 1172)
        elif kind == 2:                                                      # onions
            for m2 in range(3):
                for i in range(8 + 3 * m2):
                    a = math.pi * (i + 0.5) / (8 + 3 * m2)
                    R = 24 + 23 * m2
                    o = P(math.cos(a), math.sin(a), 0)
                    fill(w, c + UP * 14 + o * R, o, Z, (math.pi * R / (8 + 3 * m2) * 0.9, 11, 42), W.BLUE if m2 == 1 else DINNER, "onions", 424, 1172)
        else:                                                                # some lamb
            t = P(math.cos(k), 0.3, math.sin(k))
            for i in range(3):
                for j in range(2):
                    fill(w, c + UP * (24 + 42 * j) + t * 42 * (i - 1), UP, t, (62 - 14 * j, 39, 39), DINNER, "lamb", 424, 1172)
    for s in range(9):                                                       # all of the smell goes up
        g0 = 0.35 + math.tau * s / 9
        for i in range(27):
            u = i / 26
            y = -330 + 1130 * u
            r = min(rad(y) - 120, 470 - 330 * u) + 28 * math.sin(6 * u + s)
            if r < 40:
                continue
            g = g0 + 1.15 * u
            q = P(r * math.cos(g), y, r * math.sin(g))
            if np.linalg.norm(q) < 470:
                q = q / np.linalg.norm(q) * 470
            fill(w, q, P(math.cos(g), 0, math.sin(g)), P(0.35 * math.sin(6 * u + s), 1, 0.3), (30 - 12 * u, 13, 38), DINNER if i % 3 else W.BLUE, "the smell", 424, 1172)
    for k in range(230):                                                     # and it changes its mind, and it runs all the way down the inside
        v = (k * 0.7549) % 1
        g = math.tau * ((k * 0.618) % 1)
        y = 830 - 1130 * v
        r = rad(y) - 44
        if abs(((g + math.pi / 2 + math.pi) % math.tau) - math.pi) < 0.90:
            continue
        o = P(math.cos(g), 0, math.sin(g))
        sl = (rad(y + 8) - rad(y - 8)) / 16
        d = W.unit(UP + o * sl)
        q = o * r + UP * y
        for m2 in range(4):
            fill(w, q + d * (20 * m2 - 24), o - UP * sl, d, (25 - 6 * m2, 25 - 5 * m2, 18), W.BLUE if m2 == 3 else RAIN, "rain", 424, 1172)
    for k in range(72):                                                      # and you put it on some charcoal
        g = math.tau * ((k * 0.618) % 1)
        r = 130 + 660 * ((k * 0.7549) % 1) ** 0.6
        d = W.unit(P(math.cos(k * 2.4), 0.2, math.sin(k * 2.4)))
        fill(w, P(r * math.cos(g), -680 - 36 * (k % 3), r * math.sin(g)), UP + X * 0.3 * math.sin(k), d, (56, 46, 92), (W.BLUE, RAIN, RAIN, W.BLUE)[k % 4], "charcoal", 424, 1172)
    for k in range(3):
        for i in range(60):
            g = math.tau * i / 60
            o = P(math.cos(g), 0, math.sin(g))
            r = (840, 800, 690)[k]
            if k == 1 and i % 6 < 2:
                continue
            fill(w, o * r + UP * (-610, -690, -790)[k], o - UP * 0.3 * k, UP + o * 0.3 * k, (math.tau * r / 60 * 0.9, 10, 72), HAT if k else W.BLUE, "brazier", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lemon", "prunes", "onions", "lamb", "the smell", "knob", "edge", "rain", "hat", "plate", "charcoal", "brazier")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1165], [0, 40, 0], 118),
    "in": eye([330, 60, -930], [0, -160, 0], 100),
    "up": eye([120, -300, -760], [0, 420, 120], 96),
    "side": eye([1080, 300, 260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Allotment", "membrane": "Teacupstorm", "cytoplasm": ("Brewup", "funnel"), "sky": "Highwheelers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Beetle", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
