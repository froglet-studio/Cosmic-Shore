"""The one at the back is not doing any of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notdoinganyofit"
SEED = 3007
NAME = "I Can Hear You Not Doing It"
DESCRIPTION = "There are two seats, and there are two lots of pedals, and there is only one of the things that you steer with. The one at the back has got one as well, and it does not do anything. It is only so that she has got something to hold. So he can see where they are going, and she can see his jumper. And their feet go round together, because there is a chain from his to hers, so she has to. Even if she is not pushing. And he says, are you pushing? And she says yes! And you can not tell. There is no way of finding out! He has been thinking about it all the way from Dorking. And down the hill they go faster than anybody, because it is two people, and there is only one lot of wind. The front one gets all of it. She has got a bun out of the basket. He says, what are you eating? And she says, nothing. They have been married for forty years."
SUBJECT = "a tandem bicycle ridden by a couple, two saddles, two cranksets linked by a chain, hill"
ORIGIN = {
    "maker": "forty years, and a hill",
    "today": "are you pushing? Yes!",
    "needs": "some way of finding out",
}
BIKE, HIM, HER = W.TEAMS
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
    Z0 = -470.0
    wheels = (P(-640, -470, Z0), P(660, -470, Z0))                           # he can see where they are going
    for c in wheels:
        for r, k, dom in ((236, 34, BIKE), (206, 30, W.BLUE)):
            for i in range(k):
                g = math.tau * i / k
                o = P(math.cos(g), math.sin(g), 0)
                fill(w, c + o * r, o, Z, (40 if dom == BIKE else 26, 24, math.tau * r / k * 0.9) if False else (math.tau * r / k * 0.9, 24, 40), dom, "wheels", 424, 1172) if False else fill(w, c + o * r, o, P(-o[1], o[0], 0), (40 if r > 210 else 26, 24, math.tau * r / k * 0.9), dom, "wheels", 424, 1172)
        for i in range(14):
            g = math.tau * i / 14
            o = P(math.cos(g), math.sin(g), 0)
            for m in range(4):
                fill(w, c + o * (44 + 40 * m), Z, o, (9, 9, 37), W.BLUE, "spokes", 424, 1172)
        for i in range(8):
            g = math.tau * i / 8
            o = P(math.cos(g), math.sin(g), 0)
            fill(w, c + o * 20, o, Z, (13, 12, 60), BIKE, "wheels", 424, 1172)
    bbF, bbB = P(-250, -500, Z0), P(270, -500, Z0)
    seF, seB = P(-150, -110, Z0), P(400, -110, Z0)
    head = P(-480, -90, Z0)
    for a, b, th in ((wheels[0], head, 34), (head, seF, 34), (seF, seB, 34), (head, bbF, 34), (bbF, bbB, 34), (seF, bbF, 34), (seF, bbB, 34), (seB, bbB, 34), (seB, wheels[1], 24), (bbB, wheels[1], 24)):
        v = b - a
        L = np.linalg.norm(v)
        m = max(3, round(L / 46))
        for i in range(m):
            if (i in (0, m - 1)) and th == 34 and a is not wheels[0]:
                continue
            fill(w, a + v * (i + 0.5) / m, Z, v, (th, th, L / m * 0.92), BIKE, "frame", 424, 1172)
    for bb, r in ((bbF, 72), (bbB, 72)):                                     # and there are two lots of pedals
        for i in range(18):
            g = math.tau * i / 18
            fill(w, bb + P(r * math.cos(g), r * math.sin(g), -44), P(math.cos(g), math.sin(g), 0), Z, (24, 17, 15), W.BLUE if i % 2 else BIKE, "cogs", 424, 1172)
    for i in range(16):                                                      # there is a chain from his to hers, so she has to
        for e in (-1, 1):
            t = (i + 0.5) / 16
            fill(w, bbF * (1 - t) + bbB * t + P(0, 90 * e, -44), UP, X, (13, 13, 27), W.BLUE if i % 2 else HIM, "chain", 424, 1172)
    for bb, dom in ((bbF, HIM), (bbB, HER)):
        for e in (-1, 1):
            d = P(0.42 * e, -0.9 * e, 0)
            for i in range(3):
                fill(w, bb + d * (30 + 36 * i) + Z * (-78 if e > 0 else 78), Z, d, (20, 17, 33), W.BLUE, "pedals", 424, 1172)
            fill(w, bb + d * 132 + Z * (-104 if e > 0 else 104), UP, Z, (52, 17, 52), BIKE, "pedals", 424, 1172)
    def rider(seat, bb, bars, dom, big, lean, looks, part):
        hip = seat + P(10, 62, 0)
        sh = hip + P(-lean, 330 * big, 0)
        tube(w, [hip, hip * 0.5 + sh * 0.5 + P(24, 0, 0), sh], [96 * big, 108 * big, 84 * big], dom, part, 12, 40, lambda u, g: W.BLUE if dom == HIM and int(u * 6) % 3 == 1 else dom)
        hd = sh + P(-26, 152 * big, 0)
        for q in W.fibonacci(70):
            skin = q @ W.unit(looks) > 0.10
            fill(w, hd + q * 84 * big, q, W.tangent_pair(q)[0], (30 * big, 15, 30 * big), W.BLUE if skin else dom, part + " head", 424, 1172)
        s = np.cross(UP, W.unit(looks))
        for e in (-1, 1):
            for q in W.fibonacci(9):
                fill(w, hd + W.unit(looks) * 82 * big + s * 31 * e + UP * 16 + q * 15, q, W.tangent_pair(q)[0], (11, 8, 11), BIKE, "eyes", 424, 1172)
            foot = bb + P(0.42 * e, -0.9 * e, 0) * 132 + Z * (-112 if e > 0 else 112)
            knee = (hip + foot) / 2 + P(-150, 70 if e < 0 else 20, 0) + Z * (-20 * e)
            tube(w, [hip + Z * -44 * e, knee, foot + UP * 44], [54 * big, 44 * big, 30 * big], dom, part + " legs", 8, 38, lambda u, g: W.BLUE if u > 1.2 else dom)
            for i in range(3):
                fill(w, foot + P(16 - 32 * i, 26, 0), UP, X, (44, 28, 30), dom, "shoes", 424, 1172)
            if bars is not None and not (part == "her" and e > 0):
                tube(w, [sh + Z * -88 * big * e + UP * -20, (sh + bars) / 2 + Z * -120 * e - UP * 36, bars + Z * -104 * e], [32 * big, 28 * big, 22 * big], dom, part + " arms", 7, 34)
        return hd, sh
    hh, hs = rider(seF, bbF, P(-490, 62, Z0), HIM, 1.0, 120, P(-0.5, 0.06, -1.0), "him")
    wh, ws = rider(seB, bbB, P(120, 62, Z0), HER, 0.92, 40, P(-0.72, 0.1, -0.8), "her")
    for b in (P(-490, 40, Z0), P(120, 40, Z0)):                              # it is only so that she has got something to hold
        for i in range(-4, 5):
            fill(w, b + Z * 30 * i, UP, Z, (22, 22, 28), W.BLUE if abs(i) < 3 else BIKE, "bars", 424, 1172)
        for i in range(3):
            fill(w, b - UP * (34 + 34 * i), Z, UP, (20, 20, 31), BIKE, "bars", 424, 1172)
    tube(w, [ws + P(0, -20, -86), ws + P(-20, -130, -190), ws + P(-40, 60, -190), wh + P(-116, -40, -100)], [30, 27, 24, 20], HER, "her arms", 7, 32)
    for q in W.fibonacci(26):                                                # she has got a bun
        fill(w, wh + P(-136, 6, -112) + q * P(46, 32, 46), q, W.tangent_pair(q)[0], (25, 13, 25), BIKE if q[1] < 0.3 else HIM, "bun", 424, 1172)
    for m in range(4):
        ring(w, P(596, 20 + 36 * m, Z0), UP, 80 + 6 * m, 14, (15, 32), HIM if m == 3 else BIKE, "basket")
    G = -750.0
    for i in range(-19, 20):                                                 # and it is a hill
        for j in range(-19, 20):
            x, z = 58.0 * i, 58.0 * j
            y = G - 0.00016 * (z + 470) ** 2 * (1 if z > -470 else 0.4) + 14 * math.sin(x / 210) * min(1, abs(z + 470) / 200)
            track = abs(z + 470) < 100
            fill(w, P(x, y, z), P(0, 1, 0.0003 * (z + 470)), X, (54, 13, 54), W.BLUE if track else HER, "road" if track else "hill", 424, 1172)
    for k in range(26):
        g = math.tau * k / 26
        x, z = 760 * math.cos(g), 330 + 500 * math.sin(g)
        if z < -160:
            continue
        for m in range(3):
            ring(w, P(x, G - 0.00016 * (z + 470) ** 2 + 34 + 46 * m, z), UP, 58 - 15 * m, 8 - m, (14, 44), HIM if k % 3 else W.BLUE, "bushes", 0.5)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "bun", "chain", "cogs", "pedals", "shoes", "bars", "spokes", "wheels", "him head", "her head", "him arms", "her arms", "him legs", "her legs", "him", "her", "basket", "frame", "road", "hill", "bushes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 120, -1160], [0, 0, 0], 112),
    "her": eye([420, 460, -1010], [280, 250, -400], 92),
    "feet": eye([-120, -560, -1010], [60, -330, -400], 96),
    "front": eye([-1010, 260, -500], [0, 40, -300], 104),
}
PARTS = {"nucleus": "Steamroller", "membrane": "Bicycles", "cytoplasm": ("Leaf", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 2), ("Kitten", "Mass", 2))]
HIVES = []
