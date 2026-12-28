"""Nothing gets out of there, that is the whole idea of it, and it is getting smaller.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "slowpuncture"
SEED = 2780
NAME = "It Has Got a Slow Puncture"
DESCRIPTION = "It is the one place that nothing comes back from. But there is no such thing as nothing. Even where it is empty there are always two small somethings, one the opposite of the other, who come out together and have a look round and go back in. It is over before anybody can send a bill. Now do that on the very edge. One of them falls in, and the other one has got nobody to go back with, so it has to go off and be real. It has to be paid for, and there is only one person there to pay. So the thing in the middle gets a bit lighter, every time. A big one will take longer than there has been. It is very slow at first, and it is not slow at the end."
SUBJECT = "Hawking radiation, a black hole evaporating, pairs of virtual particles at the event horizon, one escaping."
ORIGIN = {
    "maker": "a star that fell in on itself",
    "today": "it is lighter than it was yesterday, by nearly nothing",
    "needs": "leaving alone, for a very long time",
}
HERE, NOT, EDGE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def edge(w):
    """The edge of it. It is a thing you cannot see, so it is only marked, like a pitch."""
    for tilt, spin, r in ((0.30, 0.0, 452), (1.35, 0.7, 470), (1.20, 2.6, 488)):
        n = W.unit([math.sin(tilt) * math.cos(spin), math.cos(tilt), math.sin(tilt) * math.sin(spin)])
        a, b = W.tangent_pair(n)
        for i in range(72):
            g = math.tau * i / 72
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "edge"
            w.plate(o * r, o, np.cross(n, o), (40, 16, math.tau * r / 72 - 9), EDGE if i % 6 else W.BLUE)


def dent(w):
    """The floor that it has made a hole in."""
    for m in range(17):
        r = 455 + 43 * m
        y = -300 - 520 * (455 / r) ** 2.6 + 0.0 * r
        y = -250 - 640 * math.exp(-(r - 455) / 210)
        n = 48
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = o * (r - 190 * math.exp(-(r - 455) / 120)) + UP * y
            if not fits(p, 480, 1165):
                continue
            w.part = "floor"
            w.plate(p, UP, np.cross(UP, o), (11, 10, math.tau * np.linalg.norm(p[[0, 2]]) / n - 3), W.BLUE)
            if i % 3 == 0 and m < 16:
                r2 = r + 43
                q = o * (r2 - 190 * math.exp(-(r2 - 455) / 120)) + UP * (-250 - 640 * math.exp(-(r2 - 455) / 210))
                w.part = "floor"
                w.plate((p + q) / 2, np.cross(q - p, np.cross(UP, o)), q - p, (11, 10, np.linalg.norm(q - p) - 14), W.BLUE)


def ball(w, c, r, dom, look, sad=0):
    """One of a pair, with a face."""
    look = W.unit(look)
    for q in W.fibonacci(30):
        w.part = "one"
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 0.58, 13, r * 0.58), dom)
    up = W.unit(UP - look * (UP @ look))
    s = np.cross(up, look)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + look * (r + 9) + s * r * 0.34 * e + up * r * 0.20, look, up, (r * 0.26, 11, r * 0.40), W.BLUE)


def pairs(w):
    """They come out together, have a look round, and go back in. Six of them do not."""
    rng = np.random.default_rng(1974)
    put = []
    lost = [W.unit(d) for d in ([0.8, 0.55, -0.55], [-0.75, 0.45, -0.60], [0.1, 0.95, -0.2], [-0.35, 0.65, 0.75], [0.85, 0.10, 0.55], [-0.95, 0.10, 0.25])]
    for i, d in enumerate(lost):
        put.append(d * 600)
        a = W.tangent_pair(d)[0]
        c = d * 512 + a * 74
        ball(w, c, 44, NOT, -d + 0.3 * a)                                    # this one is going in
        for k in range(7):
            q = c + d * (62 + 13 * k) - a * (6 * k * k * 0.5)
            w.part = "tail"
            w.plate(q, a, d - 0.35 * a * k / 3, (17 - 1.4 * k, 9, 18), NOT)
        e = d * 985 - a * 60
        ball(w, e, 78, HERE, np.array([0.0, 0.1, -1.0]) if d[2] < 0.3 else d)     # and this one has to go off and be real
        for s in range(4):
            g = math.tau * s / 4
            b = np.cross(d, a)
            o = a * math.cos(g) + b * math.sin(g)
            for k in range(9):
                t = k / 8
                q = d * (590 + 320 * t) - a * 60 * t + o * (12 + 34 * t)
                w.part = "tail"
                w.plate(q, o, d, (17 + 12 * t, 12, 34), HERE if k % 4 != 3 else W.BLUE)
    for _ in range(6000):                                                    # and all the rest, who are only looking
        d = W.unit(rng.normal(size=3))
        far = 560 + 420 * rng.random()
        p = d * far
        if p[1] < -230 or any(np.linalg.norm(p - q) < 262 for q in put) or any(np.linalg.norm(p - n * (p @ n)) < 190 and p @ n > 0 for n in lost):
            continue
        put.append(p)
        a, b = W.tangent_pair(d)
        g = rng.uniform(0, math.tau)
        a, b = a * math.cos(g) + b * math.sin(g), -a * math.sin(g) + b * math.cos(g)
        r = 82
        for i in range(20):                                                  # a hoop: out on one side, back on the other
            g = math.tau * i / 20
            if i in (0, 10):
                continue
            o = a * math.cos(g) + d * math.sin(g)
            w.part = "hoop"
            w.plate(p + o * r, o, np.cross(b, o), (19, 12, 20), HERE if 0 < i < 10 and i % 2 else NOT if i > 10 and i % 2 else W.BLUE)
        for e, dom in ((-1, NOT), (1, HERE)):
            for q in W.fibonacci(12):
                w.part = "small one"
                w.plate(p + a * r * e + q * 31, q, W.tangent_pair(q)[0], (25, 12, 25), dom)


def build(w):
    pairs(w)
    edge(w)
    dent(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "one", "tail", "small one", "hoop", "edge", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 260, -1150], [0, -30, 0], 114),
    "one": eye([420, 420, -1080], [640, 420, -420], 84),
    "floor": eye([-560, 120, -960], [0, -260, 0], 104),
    "above": eye([-240, 1080, -320], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Bicycles", "cytoplasm": ("Snowflake", "layers"), "sky": "Starchart"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
