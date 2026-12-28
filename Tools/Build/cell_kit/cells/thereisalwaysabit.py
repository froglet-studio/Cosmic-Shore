"""It has been combed for an hour, and there is still a bit.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thereisalwaysabit"
SEED = 2795
NAME = "There Is Always a Bit That Sticks Up"
DESCRIPTION = "She has got it nearly right. It goes round there, and over there, and down behind, and it all lies flat, and then you turn it round and there is a bit sticking up. Wet it. Comb it the other way. It is flat now, and it is sticking up at the back instead. It is not her fault, and it is not a cheap comb. Somebody has proved it. If you have got a ball with hair all over it then there will always be one place, at the least, where the hair does not know which way to go. It does not happen with a doughnut. You can comb a doughnut. It is the same with the wind, and that has got a whole world to go round, so there is always somewhere, right now, where it is not blowing at all, with everything else going round it. School photographs are at ten."
SUBJECT = "The hairy ball theorem, you can not comb a hairy ball flat, a cowlick, vector field on a sphere has a zero, topology, always a cyclone somewhere."
ORIGIN = {
    "maker": "a photograph, at ten",
    "today": "it is flat now, and it is sticking up at the back instead",
    "needs": "to have been a doughnut",
}
HAIR, COMB, STRAY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
PARTING = W.unit([0.30, 0.46, -0.84])            # where it does not know which way to go
R = 690.0


def way(d):
    """Which way the hair lies at d. It goes round one place, and it is nought nowhere else."""
    a, b = W.tangent_pair(PARTING)
    x, y, z = d @ a, d @ b, d @ PARTING
    u, v = x / (1 + z + 1e-6), y / (1 + z + 1e-6)                           # flattened out from the other side, where all is smooth
    r = math.hypot(u, v)
    turn = 1.25 * math.exp(-r * r * 1.5)
    g = math.atan2(v, u) + math.pi / 2 - turn
    s = 1.0 / (1 + r * r)
    du, dv = math.cos(g), math.sin(g)
    back = lambda p, q: (a * 2 * p + b * 2 * q + PARTING * (1 - p * p - q * q)) / (1 + p * p + q * q)
    e = 1e-3
    return W.unit(back(u + du * e, v + dv * e) - back(u, v))


def lock(w, d, long, lift, dom, part, wide=21, seed=0):
    """One lock of it: it leaves the skin, lies over, and turns up a little at the end."""
    p = d * R
    n = 6
    for k in range(n):
        t = k / (n - 1)
        o = W.unit(p)
        f = way(o)
        q = p + W.unit(f + o * (lift * (1 - 2.1 * t) + 0.30 * max(0.0, t - 0.7) * 3)) * long / n
        if fits(q, 455, 1165):
            w.part = part
            w.plate((p + q) / 2, o, q - p, (wide * (1 - 0.62 * t), 8, np.linalg.norm(q - p) + 2), dom)
        p = q


def hair(w):
    for i, d in enumerate(W.fibonacci(760)):
        near = d @ PARTING
        if near > 0.982:
            continue
        a, b = W.tangent_pair(PARTING)
        band = math.sin(9.0 * math.acos(max(-1, min(1, near))))
        lock(w, d, 176, 0.42, HAIR if band > -0.25 else W.BLUE, "hair")


def tuft(w):
    """The bit."""
    a, b = W.tangent_pair(PARTING)
    for i in range(23):
        g = i * W.GOLDEN
        r = 15.0 * math.sqrt(i + 0.4)
        o = a * math.cos(g) + b * math.sin(g)
        p = PARTING * (R - 10) + o * r
        lean = W.unit(PARTING + o * (0.10 + 0.0042 * r))
        for k in range(9):
            t = k / 8
            d = W.unit(lean + o * 1.15 * max(0, t - 0.55) + b * 0.30 * t)
            q = p + d * (39 - 0.10 * r)
            if fits(q, 455, 1168):
                w.part = "tuft"
                w.plate((p + q) / 2, o, q - p, (18 * (1 - 0.6 * t), 12, np.linalg.norm(q - p) + 1), STRAY)
            p = q
    for m in range(3):                                                       # and the whirl that it comes out of
        n = 24 + 7 * m
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            c = W.unit(PARTING + o * (0.17 + 0.075 * m)) * (R + 6)
            w.part = "whirl"
            w.plate(c, c, W.unit(np.cross(PARTING, o) + 0.7 * o), (15, 11, 47), STRAY if m != 1 else W.BLUE)


def comb(w):
    """The comb, stopped, just before it."""
    c = W.unit([-0.42, 0.62, -0.66]) * 900
    o = W.unit(c)
    f = W.unit(W.unit([0.30, 0.46, -0.84]) - o * (o @ W.unit([0.30, 0.46, -0.84])))
    s = np.cross(o, f)
    for i in range(-11, 12):
        w.part = "comb"
        w.plate(c + s * 27 * i + o * 40, f, s, (62, 24, 25), COMB)
        w.plate(c + s * 27 * i + o * 84, f, s, (22, 34, 25), COMB if i % 4 else W.BLUE)
        long = 5 if i > 0 else 4
        for k in range(long):
            p = c + s * 27 * i - o * (10 + 30 * k)
            if fits(p, 700, 1165):
                w.part = "comb"
                w.plate(p, f, o, ((15 if i > 0 else 8) * (1 - 0.1 * k), 15, 28), COMB)
    c = W.unit([0.92, -0.10, -0.42]) * 960                                   # scissors, in case
    o = W.unit(c)
    f = W.unit(np.cross(o, [0.3, 1, 0.1]))
    s = np.cross(o, f)
    for e in (-1, 1):
        d = W.unit(f + 0.24 * e * s)
        for k in range(8):
            w.part = "scissors"
            w.plate(c + d * (26 + 34 * k) + o * 8 * e, o, d, (26 - 2.6 * k, 12, 32), W.BLUE)
        for k in range(3):
            w.plate(c - d * (18 + 30 * k) + o * 8 * e, o, d, (17, 12, 28), COMB)
        h = c - d * 156 + o * 8 * e
        g_ = np.cross(o, d)
        for i in range(16):
            g = math.tau * i / 16
            q = d * math.cos(g) * 58 + g_ * math.sin(g) * 43
            w.part = "scissors"
            w.plate(h + q, q, -d * math.sin(g) * 58 + g_ * math.cos(g) * 43, (18, 15, 20), COMB)


def pins(w):
    """Hair grips, for all the good they did, and what has come out."""
    for i, d in enumerate(W.fibonacci(15)):
        if d @ PARTING > 0.75:
            continue
        f = way(d)
        s = np.cross(d, f)
        for e in (-1, 1):
            for k in range(5):
                w.part = "grip"
                w.plate(d * (R + 84) + f * 28 * (k - 2) + s * 13 * e, d, f, (9, 11, 27), COMB)
        w.plate(d * (R + 84) + f * 74, d, s, (12, 11, 32), COMB)


def build(w):
    tuft(w)
    comb(w)
    pins(w)
    hair(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tuft", "whirl", "comb", "scissors", "grip", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 120, -1172], [40, 60, 0], 116),
    "bit": eye([720, 720, -560], [180, 330, -600], 92),
    "side": eye([1080, -160, 340], [0, 0, 0], 110),
    "back": eye([-520, 260, 1000], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Barberschair", "membrane": "Ranuptheclock", "cytoplasm": ("Snowflake", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
