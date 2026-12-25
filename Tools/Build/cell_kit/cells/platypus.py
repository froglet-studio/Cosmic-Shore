"""A platypus asleep round the core, made of parts of other animals and sewn together where they join.

The first one sent home by ship was taken for a joke, and somebody went at it with scissors to find the thread.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "platypus"
SEED = 599
NAME = "Somebody Sewed This Together"
DESCRIPTION = "A platypus is curled round the core. It has the bill of one animal, the coat of another, the tail of a third, and you can see where they were sewn. There is a label. Fly along the stitches at the neck, down the middle of the back, over the tail, and read what the label says, which is nothing."
PARTS = {"nucleus": "Cone", "membrane": "Ripples", "cytoplasm": ("Spore", "even"), "sky": "Spiral"}
ORIGIN = {
    "maker": "a needle, a good deal of thread, and three animals",
    "today": "a creature is one species from nose to tail",
    "needs": "a patchwork: a creature made of the parts of three others, each part still behaving like the animal it came from, that comes apart along its seams",
}
Y = W.unit(np.array([-0.14, 0.97, 0.18]))
Z = W.unit(np.array([-0.30, 0.0, 0.95]) - Y * (np.array([-0.30, 0.0, 0.95]) @ Y))
X = np.cross(Y, Z)
BILL, COAT, TAIL = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
A0, A1 = 2.12, 2.12 + 2 * math.pi * 0.60                                    # where the coat begins and ends, going round


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def skin(w, body, n, pane, thick, look):
    """One plate deep, laid as hoops. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def way(s, r=670.0):
    a = A0 + (A1 - A0) * s
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * (40 * math.sin(2 * math.pi * s))


def coat(w):
    body = B.Body(way, [(0, 112), (0.09, 150), (0.19, 112), (0.42, 176), (0.72, 178), (0.92, 112), (1, 84)], [(0, 92), (0.10, 118), (0.18, 104), (0.42, 142), (0.72, 146), (0.92, 92), (1, 62)], back=Z)
    w.part = "coat"
    B.tufts(w, body, 74, 45, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else COAT, along=1, out=0.08, long=1.45, thick=16, seed=4)
    for m in (-1, 1):                                                      # small eyes, half shut: it swims like that too
        p, o = body.at(0.115, m * 0.80, 20), body.out(0.115, m * 0.80)
        g = W.unit(way(0.13) - way(0.10))
        w.part = "eye"
        w.plate(p + o * 26, o, g, (54, 18, 54), W.BLUE)
        w.ring(p + o * 18, o, 66, 34, 20, 11, BILL, face="axis")
        w.rod([p + o * 38 + g * 16 + np.cross(o, g) * e for e in (-48, -16, 16, 48)], 24, 14, 30, TAIL, normal=o)
    return body


def seam(w, c, axis, x, y, rx, ry, n, dom):
    """Big plain stitches round a join, crossed, as if done in a hurry."""
    for j in range(n):
        f = 2 * math.pi * (j + 0.5) / n
        d = x * math.cos(f) * rx + y * math.sin(f) * ry
        o = W.unit(x * math.cos(f) / rx + y * math.sin(f) / ry)
        t = np.cross(axis, o)
        for m in (-1, 1):
            w.part = "stitch"
            w.rod([c + d + o * (30 + 5 * m) + (axis + t * m * 0.62) * e for e in (-62, 0, 62)], 20, 16, 66, dom, normal=o)


def bill(w, body):
    c, z, o, b = body.frame(0.0)
    g = -z
    n = 17
    for i in range(n):
        t = (i + 0.5) / n
        wd = 128 * (1 + 0.62 * math.sin(math.pi * t ** 1.5)) * (1 if t < 0.86 else math.sqrt(max(0.05, 1 - ((t - 0.86) / 0.16) ** 2)))
        ht = 66 * (1 - t) ** 0.7 + 20
        p = c + g * (16 + 500 * t) + b * (-60 * t * t) * (1 if b @ way(0) > 0 else -1)
        for up in (1, -1):
            k = max(1, int(2 * wd / 42))
            for q in range(k):
                u = (q + 0.5) / k * 2 - 1
                w.part = "bill"
                w.plate(p + b * u * wd + o * up * ht * math.sqrt(1 - 0.75 * u * u), W.unit(o * up + b * u * 0.6 * ht / 60), g, (2 * wd / k * 0.91, 14, 500 / n * 0.91), W.BLUE if up > 0 and (i * 5 + q * 3) % 9 == 0 else BILL)
    for m in (-1, 1):
        w.part = "nostril"
        w.ring(c + g * 420 + o * 52 + b * (m * 34 - 46 * (1 if b @ way(0) > 0 else -1)), o, 27, 18, 16, 8, TAIL, face="axis")
    w.part = "shield"                                                      # the flap where the bill meets the face
    for j in range(13):
        f = -1.25 + 2.5 * j / 12
        d = o * math.cos(f) + b * math.sin(f)
        w.plate(c + o * math.cos(f) * 104 + b * math.sin(f) * 134 - g * 26, W.unit(d + g * 0.3), g, (35, 14, 66), BILL)
    seam(w, c - g * 74, g, b, o, body.wide(0.06), body.tall(0.06), 17, TAIL)


def tail(w, body):
    c, z, o, b = body.frame(1.0)
    n = 15
    turn = -1 if b @ way(1.0) > 0 else 1
    for i in range(n):
        t = (i + 0.5) / n
        wd = 96 + 112 * math.sin(math.pi * min(1, 0.08 + 0.80 * t)) - 62 * max(0, t - 0.8) / 0.2
        p = c + z * (22 + 480 * t) + b * turn * 150 * t * t
        for up in (1, -1):
            k = max(1, int(2 * wd / 46))
            for q in range(k):
                u = (q + 0.5) / k * 2 - 1
                w.part = "tail"
                w.plate(p + b * u * wd + o * up * (34 * math.sqrt(1 - 0.8 * u * u)), W.unit(o * up + b * u * 0.3), W.unit(z + b * 0.6), (2 * wd / k * 0.80, 15, 480 / n * 0.98), W.BLUE if (i + q) % 5 == 0 else TAIL)
    seam(w, c - z * 26, z, b, o, body.wide(0.98), body.tall(0.98), 13, BILL)


def feet(w, body):
    for s, L in ((0.27, 300), (0.82, 250)):
        for m in (-1, 1):
            c, z, o, b = body.frame(s)
            root = c + b * m * (body.wide(s) + 6) - o * 20
            # the inner feet are folded back along the body, since the core is there
            inner = (b * m) @ way(s) < 0
            d0 = W.unit(b * m * (0.30 if inner else 1.0) + z * (0.8 if inner else -0.15) + o * (0.5 if inner else 0.1))
            across = W.unit(np.cross(o, d0))
            w.part = "wrist"
            w.rod([root + d0 * e for e in (6, 42, 78)], 72, 44, 36, COAT, normal=o)
            hand = root + d0 * 92
            for j in range(5):
                a = (j - 2) * (0.24 if inner else 0.34)
                d = W.unit(d0 * math.cos(a) + across * math.sin(a))
                w.part = "web"
                w.rod([hold(hand + d * e, 474, 1140) for e in np.linspace(8, L, 5)], 34 if inner else 62, 13, L / 4 * 0.9, BILL, normal=o, taper=lambda u: 0.70 + 0.55 * u)
                w.part = "claw"
                w.rod([hold(hand + d * e + o * 8, 474, 1140) for e in (L + 22, L + 52)], 13, 13, 30, TAIL, normal=o)
            if not inner:
                seam(w, root + d0 * 16, d0, across, o, 40, 26, 7, TAIL)


def label(w, body):
    """A luggage label, on a string round its ankle."""
    c, z, o, b = body.frame(0.80)
    m = 1 if b @ way(0.8) > 0 else -1
    a = c + b * m * (body.wide(0.8) + 40) + o * 60
    tip = hold(a + b * m * 270 + o * 40 - z * 130, 480, 940)
    w.part = "string"
    w.rod(W.resample(np.array(B.bezier([a, a + o * 90 - z * 30, tip + o * 90, tip], 30)), 34), 11, 11, 34, W.BLUE, normal=b)
    y = W.unit(b * m * 0.4 - z)
    x = W.unit(np.cross(y, Z))
    n = np.cross(x, y)
    n = n if n @ Z > 0 else -n
    for i in range(6):
        for q in range(4):
            if i == 0 and q in (0, 3):
                continue
            w.part = "label"
            w.plate(tip + y * (30 + 45 * i) + x * (q - 1.5) * 45, n, y, (42, 12, 42), W.BLUE if q in (1, 2) and i in (2, 4) else TAIL)


def bank(w):
    """The bed of the stream it was found in, all round stones."""
    rm = D.Room(w)
    n = 0
    for i in range(900):
        d = W.unit(np.array([math.cos(i * W.GOLDEN) * math.sqrt(1 - ((i + 0.5) / 900 * 1.0) ** 2), math.sin(i * W.GOLDEN) * math.sqrt(1 - ((i + 0.5) / 900 * 1.0) ** 2), -(i + 0.5) / 900 * 1.0]))
        r = 760 + 90 * math.sin(d[0] * 5) * math.cos(d[1] * 4)
        p = at(*(d * r)) - Z * 90
        k = 0.7 + 0.7 * ((i * 0.3819) % 1)
        if not 520 < np.linalg.norm(p) < 1090 or not rm.free(p, 60 * k, 5):
            continue
        o = W.unit(-p * 0.4 + Z * 200)
        x, y = W.tangent_pair(o)
        w.part = "stone"
        dom = (W.BLUE, COAT, W.BLUE, BILL)[n % 4]
        for j in range(6):
            f = 2 * math.pi * j / 6
            q = x * math.cos(f) + y * math.sin(f)
            w.plate(p + q * 34 * k, W.unit(q + o * 0.6), np.cross(o, q), (30 * k, 14, 36 * k), dom)
        w.plate(p + o * 24 * k, o, x, (38 * k, 14, 38 * k), dom)
        rm.see()
        n += 1
        if n >= 120:
            break


def build(w):
    body = coat(w)
    bill(w, body)
    tail(w, body)
    feet(w, body)
    label(w, body)
    bank(w)
    B.first(w, "stitch", "eye", "nostril", "shield", "bill", "tail", "label", "string", "claw", "web", "wrist", "coat", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1150).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "bill": {"pos": at(-180, 620, 960).tolist(), "target": at(-120, 640, 60).tolist(), "fov": 96},
    "seam": {"pos": at(-820, 460, 660).tolist(), "target": at(-420, 420, 60).tolist(), "fov": 98},
    "tail": {"pos": at(820, -100, 740).tolist(), "target": at(460, -60, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banksia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Platypus", "Time"), ("Platypus", "Mass"), ("Crayfish", "Charge"), ("Mayfly", "Space"))]
HIVES = []
