"""Six great throwing engines in a ring round the world, each at a later moment of the same throw, passing barrels from one to the next.

A trebuchet is a seesaw with a heavy box on its short end. The box falls, the long arm goes over the top, and the sling at its tip lets go. Here
nobody is at war: what one throws the next one catches in its trough, and it has gone on so long that the air is hung with the paths.
"""
import math

import numpy as np

import land
import world as W

KEY = "trebuchets"
SEED = 823
NAME = "Return to Sender"
DESCRIPTION = "Six timber engines stand round the world and throw barrels to one another for ever. Follow a barrel along its arc, dive through the frame under the swinging arm, and out by the sling."
ORIGIN = {
    "maker": "neighbours who feed each other by throwing",
    "today": "food here is carried or dropped, never sent (ECOSYSTEM 41.3)",
    "needs": "a throw that is aimed at somebody",
}
H = W.frame([0.25, 0.45, 0.86], [0.92, 0.1, -0.3])
G0 = 456.0
N = 6


def where(k):
    """(up, toward the next engine, side) at engine k; the ring they stand on rises and falls a little."""
    def p(s):
        return W.unit(H @ np.array([math.cos(s), math.sin(s), 0.30 * math.sin(2 * s)]))
    s = math.tau * k / N
    d = p(s)
    f = W.unit(p(s + 0.01) - p(s - 0.01))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def barrel(w, c, axis, r, team, trim, m=10):
    """Staves that swell in the middle, and two hoops. Open at both ends."""
    a, b = W.tangent_pair(axis)
    w.part = "barrel"
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        for s in (-1, 0, 1):
            rr = r * (1.0 if s == 0 else 0.86)
            u = axis - o * 0.24 * s
            w.plate(c + o * rr + axis * s * r * 0.80, W.unit(o + axis * 0.24 * s), u, (2 * rr * math.tan(math.pi / m) * 0.88, 7, r * 0.74), team if s else trim)


def engine(w, k):
    d, f, s = where(k)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    turn = (0.0, 0.5, 1.0, 1.35, 1.75, 2.15)[(k * 5) % 6]        # how far the arm has come over
    axle = d * (G0 + 262)
    w.part = "sill"
    ground = d * (G0 + 6)
    for g in (-1, 1):
        w.rod([ground + s * g * 82 - f * 212, ground + s * g * 82 + f * 212], 24, 20, 54, team, normal=lambda _c: d)
    for x in (-196, -100, 100, 196):
        w.rod([ground + f * x - s * 62, ground + f * x + s * 62], 20, 16, 44, trim, normal=lambda _c: d)
    w.part = "frame"                                             # two trestles, each an A with a post up its middle and braces across
    for g in (-1, 1):
        top = axle + s * g * 66
        for x in (-168, 168):
            foot = ground + s * g * 82 + f * x + d * 16
            w.rod([foot, top - d * 16 + f * x * 0.07], 19, 17, 50, team, normal=lambda _c: s)
        w.rod([ground + s * g * 82 + d * 18, top - d * 18], 15, 14, 50, trim, normal=lambda _c: s)
        for h in (0.30, 0.62):
            half = 168 * (1 - h) - 14
            m = ground + s * g * (82 - 16 * h) + d * (16 + 236 * h)
            for x in (-1, 1):
                w.rod([m + f * x * 14, m + f * x * half], 11, 11, 44, trim, normal=lambda _c: s)
        w.rod([ground + s * g * 178 + d * 6, ground + s * g * 96 + d * 142], 13, 13, 46, third, normal=lambda _c: f)
        w.plate(top, s, d, (31, 20, 31), third)
    w.part = "axle"
    for g in (-1, 1):
        w.rod([axle + s * g * 27, axle + s * g * 54], 25, 25, 27, third)
    w.plate(axle, s, d, (24, 22, 24), third)
    a0 = math.radians(218 - 62 * turn)                           # the long arm's angle: low behind, then up and over
    long = f * math.cos(a0) + d * math.sin(a0)
    w.part = "arm"
    tip = axle + long * 300
    stub = axle - long * 92
    for g in (-1, 1):                                            # two spars that meet at the tip, bound together
        w.rod([stub + s * g * 20, axle + s * g * 20 + long * 24, tip + s * g * 5], 13, 23, 46, team, normal=lambda _c: s)
    for q in (70, 130, 190, 245):
        for g in (-1, 1):
            w.plate(axle + long * q + np.cross(s, long) * g * 18, np.cross(s, long), s, (15, 7, 50 - 0.09 * q), third)
    w.part = "weight"                                            # the box hangs plumb whatever the arm does
    box = stub - d * 74
    for g in (-1, 1):
        w.rod([stub + s * g * 34 + d * 4, stub + s * g * 34 - d * 36], 11, 11, 40, trim, normal=lambda _c: s)
        w.plate(box + s * g * 41, s, f, (66, 11, 92), third)
        w.plate(box + f * g * 47, f, s, (66, 11, 70), third)
        w.plate(box + s * g * 48, s, f, (12, 9, 100), trim)
    w.plate(box - d * 38, d, f, (74, 11, 88), third)
    for i in range(4):
        w.plate(box + d * (28 + 5 * (i % 2)) + f * (22 * i - 33), W.unit(d + 0.3 * f * (i - 1.5)), s, (19, 17, 56), W.BLUE)
    w.part = "sling"
    let = turn > 1.5
    lag = a0 + (0.4 + 0.75 * turn if not let else 0.5)
    pouch = tip + (f * math.cos(lag + 0.9) + d * math.sin(lag + 0.9)) * 128
    if (pouch @ d) < G0 + 30:
        pouch = pouch + d * (G0 + 30 - pouch @ d)
    sag = np.cross(s, W.unit(pouch - tip))
    for g in (-1, 1):
        mid = (tip + pouch) / 2 + s * g * 20 + sag * (34 * g if let else 9)
        w.rod([tip + s * g * 6, mid, pouch + s * g * 21], 7, 6, 32, W.BLUE, normal=lambda _c: s)
    w.plate(pouch, W.unit(pouch - tip), s, (30, 7, 38), trim)
    if not let:
        barrel(w, pouch + W.unit(pouch - tip) * -38, s, 25, W.BLUE, third, 8)
    w.part = "trough"                                            # where the last one's barrels come down, and wait
    back = W.unit(d * G0 - f * 292)
    for i in range(5):
        c = W.unit(d * G0 - f * (252 + 46 * i))
        g = W.unit(f - c * (f @ c))
        for q in (-1, 1):
            w.plate(c * (G0 + 72 + 9 * i) + s * q * 38, W.unit(c + s * q * 0.75), g, (40, 9, 41), trim)
    barrel(w, back * (G0 + 116), s, 25, W.BLUE, team, 8)
    for x in (-1, 1):
        c = W.unit(d * G0 + s * x * 232 + f * 40 * x)
        w.sow(c * (G0 + 2), c, (W.BED, W.CLIMB)[k % 2])
    w.sow(axle + d * 30, d, W.BASKET)
    c = W.unit(d * G0 - f * 330 + s * 130)
    w.sow(c * (G0 + 2), c, W.LEDGE)


def flight(k, lane, t):
    """Where a barrel is at the share t of the way from engine k to the next one along."""
    d0, f0, s0 = where(k)
    d1, f1, s1 = where((k + 1) % N)
    a = d0 * (G0 + 600) + f0 * (60 + 40 * lane)
    b = d1 * (G0 + 66) - f1 * 300
    ang = math.acos(np.clip(W.unit(a) @ W.unit(b), -1, 1))
    u = (W.unit(a) * math.sin((1 - t) * ang) + W.unit(b) * math.sin(t * ang)) / math.sin(ang)
    side = np.cross(W.unit(a), W.unit(b))
    r = np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t + 4 * (70 + 60 * lane) * t * (1 - t)
    return u * r + W.unit(side) * 120 * (lane - 0.5) * math.sin(math.pi * t)


def paths(w):
    for k in range(N):
        for lane in range(2):
            now = 0.30 + 0.42 * lane + 0.05 * (k % 3)
            ts = np.linspace(0.05, 0.97, 160)
            pts = np.array([flight(k, lane, t) for t in ts])
            w.part = "path"
            side = where(k)[2]
            for half in ([p for p, t in zip(pts, ts) if t < now - 0.085],
                         [p for p, t in zip(pts, ts) if t > now + 0.085]):
                if len(half) > 6:
                    w.rod(np.array(half), 13, 6, 34, W.TEAMS[(k + lane) % 3], normal=lambda c: np.cross(side, c), fill=0.62)
            c = flight(k, lane, now)
            v = W.unit(flight(k, lane, now + 0.01) - flight(k, lane, now - 0.01))
            barrel(w, c, W.unit(v + 0.6 * side), 47, W.TEAMS[(k + lane) % 3], W.TEAMS[(k + lane + 1) % 3])
            w.part = "wake"                                      # rings that the barrel has pushed through the air
            for j in range(3):
                q = flight(k, lane, now - 0.06 - 0.035 * j)
                x, y = W.tangent_pair(v)
                r = 34 + 12 * j
                m = 9
                for i in range(m):
                    e = math.tau * (i + 0.3 * j) / m
                    o = x * math.cos(e) + y * math.sin(e)
                    w.plate(q + o * r, o, np.cross(v, o), (7, 5, math.tau * r / m * 0.62), W.BLUE)


def ground(w):
    """A mown green in stripes that run the way the barrels fly."""
    w.part = "green"
    spots = [where(k)[0] for k in range(N)]
    pole = H[:, 2]
    rows = 30
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 450 * math.sin(t) / 54))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            p = H @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            dots = [p @ s for s in spots]
            k = int(np.argmax(dots))
            near = math.acos(np.clip(dots[k], -1, 1)) * G0
            w.plate(p * 449, p, np.cross(pole, p), (42, 6, math.tau * 450 * math.sin(t) / m * 0.92), W.TEAMS[(j // 5) % 3] if j % 5 == 2 else W.BLUE)
            if int(p[2] * 7001) % 19 == 0 and near > 300:
                w.sow(p * 455, p, W.WATER)


def build(w):
    for k in range(N):
        engine(w, k)
    paths(w)
    ground(w)
    land.first(w, "axle", "sling", "weight", "arm", "barrel", "frame", "sill")


def by(k, x, y, r, tx, tr, fov=88):
    d, f, s = where(k)
    return {"pos": (W.unit(d * G0 + f * x + s * y) * r).tolist(), "target": (W.unit(d * G0 + f * tx) * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "engine": by(0, 120, 420, 700, 0, 690, 84),
    "swing": by(2, -330, 210, 690, 40, 740, 90),
    "through": by(3, -270, 0, 560, 200, 760, 100),
    "flight": {"pos": (flight(1, 0, 0.02) * 1.10 + where(1)[2] * 90).tolist(), "target": flight(1, 1, 0.6).tolist(), "fov": 92, "up": where(1)[0].tolist()},
}
PARTS = {"nucleus": "Rootball", "membrane": "Crewoftwelve", "cytoplasm": ("Liftoff", "streams"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.7},
    {"species": "Allium", "element": "Space", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 4), ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Beetle", "Mass", 5), ("Hummingbird", "Charge", 5), ("Firefly", "Charge", 4))]
HIVES = []
