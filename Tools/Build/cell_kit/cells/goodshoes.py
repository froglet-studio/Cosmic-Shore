"""A lawn sprinkler with the core for its hub: three bent arms spinning, six ropes of water thrown out in great spirals that break into drops, a rainbow, and somebody running through it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "goodshoes"
SEED = 2417
NAME = "Not in Your Good Shoes"
DESCRIPTION = "It is the hottest day that there has ever been. The core is on the lawn going round and round, and the water comes out of the ends of the arms, and that is all that is pushing it. There is no motor. It is trying to get away from its own water. Every drop goes dead straight. It is only the arms that turn, so what you see is a curl, and the curl goes round and none of the water does. Look from above, it is very neat. Now wait outside until the wet part has gone by, and run. There are three gaps. Nobody has ever got through in a gap. You can hear them from the end of the road. And there is a rainbow, a small one, about as big as the shed, and a voice from the kitchen window saying oh no you don't. Not in your good shoes."
ORIGIN = {
    "maker": "a gardener who wanted to sit down",
    "today": "the first Saturday in July, thirty-one degrees by the shed",
    "needs": "three bent arms, a tap, and somebody who has been told",
}
WATER, HUB, SUN = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
LAWN = -640


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


def tip(k):
    """The end of an arm, and the way that it points: back, against the turn."""
    e, g = ring(math.tau * k / 3 + 0.5)
    return e * 590 - g * 150 + UP * 40, W.unit(e * 0.80 - g * 0.50 + UP * 0.62)


def arms(w):
    for k in range(3):
        e, g = ring(math.tau * k / 3 + 0.5)
        way = [e * r + UP * 40 for r in (476, 510, 545)] + [e * (575 + 16 * math.sin(t)) - g * 40 * t * 1.6 + UP * 40 for t in (0.4, 1.0, 1.6, 2.1)]
        for j in range(8):                                                   # a pipe, eight sided
            f = math.tau * j / 8
            line = []
            for i, p in enumerate(way):
                h = W.unit(way[min(i + 1, len(way) - 1)] - way[max(0, i - 1)])
                o = np.cross(UP, h)
                line.append(p + (o * math.cos(f) + UP * math.sin(f)) * 40)
            w.part = "arm"
            w.rod(line, 31, 12, 40, W.BLUE if j == 2 else HUB)
    for y, r, n in ((150, 432, 32), (40, 462, 34), (-70, 452, 32)):
        for j in range(n):
            e, g = ring(math.tau * j / n)
            p = e * r + UP * y
            if ok(p, 440):
                w.part = "collar"
                w.plate(p, e + UP * y / 600, UP, (math.tau * r / n * 0.93, 20, 62), W.BLUE if y == 40 and j % 4 else HUB)


def jets(w):
    """Each drop goes straight, up and over and down. The arm has turned on since it left: that is the curl."""
    rng = np.random.default_rng(SEED)
    for k in range(3):
        p0, v0 = tip(k)
        for s in range(4):
            pts = []
            for t in np.linspace(0, 1, 64):
                back = -1.75 * t                                             # how far round the arm was when this drop left
                c, d = math.cos(back), math.sin(back)
                turn = lambda q: np.array([q[0] * c - q[2] * d, q[1], q[0] * d + q[2] * c])
                f = math.tau * s / 4 + 7 * t
                p = turn(p0) + turn(v0) * [1, 0, 1] * (800 * t) + UP * (v0[1] * 1250 * t - 1330 * t * t)
                o, b = turn(np.cross(v0, UP)), UP
                p = p + (o * math.cos(f) + b * math.sin(f)) * (20 + 62 * t)
                pts.append(p)
            pts = [p for p in pts if ok(p, 470) and p[1] > LAWN + 10]
            n = len(pts)
            solid = int(n * 0.56)
            w.part = "jet"
            w.rod(pts[:solid], 37 - 3 * s, 26, 46, W.BLUE if s == 0 else WATER)
            for i in range(solid, n - 1):                                    # then it comes to bits
                g = pts[i + 1] - pts[i]
                z = rng.uniform(20, 38) * (1.1 - 0.4 * i / n)
                w.part = "drop"
                w.plate(pts[i] + rng.normal(size=3) * 9, W.unit(np.cross(g, UP)), g, (z, z, z * 1.5), W.BLUE if (i + s) % 3 == 0 else WATER)


def bow(w):
    """The rainbow: as big as the shed."""
    x = W.unit([0.8, 0, -0.6])
    z = np.cross(x, UP)
    for k, col in enumerate((SUN, SUN, W.BLUE, WATER, WATER, W.BLUE, HUB, HUB)):
        r = 930 - 29 * k
        n = 44
        for j in range(n):
            f = math.pi * (j + 0.5) / n
            p = x * r * math.cos(f) + UP * (r * 1.08 * math.sin(f) - 130) + z * 480
            if ok(p, 520, 1160):
                w.part = "bow"
                w.plate(p, z, x * -math.sin(f) + UP * math.cos(f) * 1.08, (27, 12, math.pi * r / n * 0.95), col)


def runner(w):
    """Somebody small, with both feet off the ground, both arms up, and the good shoes on."""
    f = 2.3
    e, g = ring(f)
    c = e * 800 + UP * -330
    A = W.unit(g + UP * 0.35)
    body = W.unit(UP + g * 0.28)
    for i in range(4):
        for s in (-1, 1):
            w.part = "runner"
            w.plate(c + body * (42 * i) + e * 24 * s, e, body, (92 + 5 * i, 17, 39), SUN if i % 2 else W.BLUE)
    h = c + body * 222
    for d in W.fibonacci(16):
        w.part = "runner"
        w.plate(h + d * 54, d, W.tangent_pair(d)[0], (46, 13, 46), W.BLUE if d @ g > 0.5 else SUN)
    for s in (-1, 1):
        w.part = "limb"
        sh = c + body * 138 + e * 42 * s
        w.rod([sh, sh + e * 70 * s + UP * 72, sh + e * 82 * s + UP * 176], 27, 27, 52, SUN)
        hip = c - body * 26 + e * 22 * s
        knee = hip + g * 105 * s - UP * 70
        foot = knee + (g * 60 - UP * 95 if s > 0 else -g * 120 + UP * 22)
        w.rod([hip, knee, foot], 34, 34, 56, SUN)
        w.part = "shoe"
        w.plate(foot + (g * 26 - UP * 22 if s > 0 else -g * 26 - UP * 26), UP - g * 0.3 * s, g, (42, 30, 84), HUB)
        w.plate(foot + (g * 26 - UP * 44 if s > 0 else -g * 26 - UP * 48), UP - g * 0.3 * s, g, (46, 10, 90), W.BLUE)


def lawn(w):
    rng = np.random.default_rng(SEED + 1)
    for i, q in enumerate(W.fibonacci(520)):
        if q[1] > -0.42:
            continue
        p = q * (LAWN - 110 + 0.0) / q[1]
        r = math.hypot(p[0], p[2])
        if not 0 < r < 900:
            continue
        e = W.unit([p[0], 0, p[2]]) if r > 1 else np.array([1.0, 0, 0])
        for k in range(3):                                                   # a tuft, bent the way that the water goes
            a, b = ring(rng.uniform(0, math.tau))
            t = rng.uniform(80, 130)
            lean = np.cross(UP, e) * 0.3 + a * 0.34
            for m in range(2):
                o = p + a * 18 + (UP + lean * (0.5 + m)) * t * (m + 0.5) / 2
                if ok(o):
                    w.part = "grass"
                    w.plate(o, a, UP + lean * (0.6 + m), (17 - 7 * m, 7, t / 2 * 0.95), W.BLUE if m and k == 0 else HUB)
    pts = [np.array([-30 - 820 * t, LAWN - 60 + 26 * math.sin(4 * t), 330 * math.sin(3.4 * t)]) for t in np.linspace(0, 1, 26)]
    for s in range(3):                                                       # the hose
        line = []
        for i, p in enumerate(pts):
            g = W.unit(pts[min(i + 1, 25)] - pts[max(0, i - 1)])
            o = np.cross(UP, g)
            line.append(p + (o * math.cos(i * 0.5 + s * math.tau / 3) + UP * math.sin(i * 0.5 + s * math.tau / 3)) * 20)
        w.part = "hose"
        w.rod([p for p in line if ok(p)], 28, 28, 46, W.BLUE if s == 0 else SUN)


def build(w):
    arms(w)
    jets(w)
    runner(w)
    bow(w)
    lawn(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "runner", "shoe", "limb", "arm", "jet", "collar", "hose", "bow", "drop", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_e, _g = ring(2.3)
SHOTS = {
    "whole": eye([-840, 420, -560], [0, -40, 0], 112),
    "above": eye([60, 1140, 120], [0, 0, 0], 110),
    "runner": eye(_e * 1110 + _g * 260 - UP * 200, [0, -110, 0], 106),
    "gap": eye(ring(1.2)[0] * 900 - UP * 330, [0, 60, 0], 110),
}
PARTS = {"nucleus": "Onlyawasher", "membrane": "Nineintheair", "cytoplasm": ("Butterfly", "fountain"), "sky": "Longgrass"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 5), ("Hedgehog", "Mass", 2), ("Firefly", "Charge", 4), ("Hare", "Time", 2))]
HIVES = []
