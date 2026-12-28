"""Among the bristles of a hairbrush: rows of soft pins with round ends, and long hairs wound in and out between them.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "afterthreemonths"
SEED = 2147
NAME = "You Can Have It When I Have Finished"
DESCRIPTION = "In among the bristles of a hairbrush, on a school morning, in a house with one bathroom. They stand up in rows out of a soft cushion, each with a round knob on the end so as to be kind, and round and round the bottoms of them, in and out, over and under, goes everybody. There are long gold ones from the big sister and short ones from the dog. The core has got wound up in the middle of it all and is being very patient. Fly between the rows, it is straight one way and straight the other and straight on the slant. Follow one hair from end to end if you can, nobody has. There is somebody banging on the door. Every so often a hand as big as a street comes down and pulls the whole lot out in one piece, like a nest."
ORIGIN = {
    "maker": "five people and a dog",
    "today": "twenty past eight, and the bus goes at half past",
    "needs": "a field of posts all the same, and a few very long threads that go round them",
}
PIN, CUSHION, HAIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.16, 0.92, 0.34])
X = W.unit(np.array([0.96, 0.0, -0.20]) - Y * float(np.array([0.96, 0.0, -0.20]) @ Y))
Z = np.cross(X, Y)
FLOOR = -560.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def ground(x, z):
    return FLOOR + 90 - 0.00020 * (x * x + z * z)


def pins():
    out = []
    for i in range(-4, 5):
        for j in range(-5, 6):
            x = 236.0 * j + (118 if i % 2 else 0)
            z = 205.0 * i
            if math.hypot(x, z) < 1010:
                out.append((x, z))
    return out


def field(w):
    """The bristles: each a post of four sides, with a round knob on the end."""
    for x, z in pins():
        lean = 0.00020
        top = 520.0 - 0.00022 * (x * x + z * z)
        y = ground(x, z) + 34
        g = W.unit(Y + X * lean * x + Z * lean * z)
        base = at(x, y, z)
        n = int((top - y) / 72)
        for i in range(n):
            c = base + g * (36 + 72 * i)
            r = 25 - 7 * i / n
            for k in range(4):
                f = math.tau * k / 4 + 0.4
                d = X * math.cos(f) + Z * math.sin(f)
                p = c + d * r
                if ok(p, 470):
                    w.part = "pin"
                    w.plate(p, d, g, (r * 1.7, 13, 67), W.BLUE if (i % 5 == 4) else PIN)
        c = base + g * (72 * n + 40)
        for i, d in enumerate(W.fibonacci(18)):
            p = c + d * 48
            if ok(p, 470):
                w.part = "knob"
                w.plate(p, d, W.tangent_pair(d)[0], (36, 15, 36), CUSHION)


def cushion(w):
    """The cushion the pins stand in, with a soft edge, and a hole round the foot of each one."""
    P = pins()
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = i * 74.0, j * 74.0
            if math.hypot(x, z) > 1080:
                continue
            p = at(x, ground(x, z), z)
            if not ok(p):
                continue
            near = min(math.hypot(x - a, z - b) for a, b in P)
            w.part = "cushion"
            w.plate(p, Y + X * 0.0004 * x + Z * 0.0004 * z, X, (69, 14, 69), W.BLUE if near < 42 else CUSHION)


def hairs(w):
    """The hairs: long threads that wander between the pins, always on the open side of each, sinking and rising."""
    rng = np.random.default_rng(SEED)
    P = np.array(pins())
    made = 0
    for t in range(200):
        if made > 25:
            break
        f = rng.uniform(0, math.tau)
        q = np.array([math.cos(f), math.sin(f)]) * rng.uniform(300, 940)
        h = W.unit(np.array([-q[1], q[0], 0]) + rng.normal(size=3) * 0.4)[:2]
        y0, ph, turn = rng.uniform(-400, -60), rng.uniform(0, 6), rng.choice((-1, 1)) * rng.uniform(0.02, 0.10)
        pts = []
        for i in range(150):
            push = P - q
            d = np.linalg.norm(push, axis=1)
            k = int(np.argmin(d))
            h = h + np.array([-h[1], h[0]]) * turn
            if d[k] < 104:
                h = h - push[k] / d[k] * 0.45 * (104 - d[k]) / 40
            r = np.linalg.norm(q)
            if r > 900:
                h = h - q / r * 0.35
            h = h / np.linalg.norm(h)
            q = q + h * 22
            y = max(ground(*q) + 70, y0 + 120 * math.sin(i / 24 + ph))
            p = at(q[0], y, q[1])
            n = np.linalg.norm(p)
            if n < 500:
                p = p * (500 / n)
            pts.append(p)
        if len(pts) < 60 or max(np.linalg.norm(p) for p in pts) > 1140:
            continue
        w.part = "hair"
        w.rod(pts, 26, 22, 66, W.BLUE if made % 9 == 8 else HAIR)
        made += 1


def build(w):
    field(w)
    hairs(w)
    cushion(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knob", "pin", "hair", "cushion")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(120, 780, 800), at(0, -120, -40), 108),
    "row": eye(at(-1010, -160, 100), at(0, -60, 100), 100),
    "above": eye(at(-330, 960, 420), at(0, -80, 0), 108),
    "low": eye(at(560, -320, 720), at(-100, -160, 0), 104),
}
PARTS = {"nucleus": "Books", "membrane": "Hundredstrokes", "cytoplasm": ("Haircut", "layers"), "sky": "Allpoints"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Gecko", "Time", 3), ("Beetle", "Charge", 4), ("Moth", "Space", 4))]
HIVES = []
