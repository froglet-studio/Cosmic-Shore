"""It is asking for it, and you know that you should not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "donotpopit"
SEED = 2864
NAME = "It Is Keeping the Rain Off"
DESCRIPTION = "You have got new shoes. It was fine as far as the station. And there it is, on your heel, a little round house with a roof on. It is all water inside. It has been put there on purpose. The top floor has come away from the floor underneath, because it was being rubbed, and there was a gap, and it all came in to fill it up, so that nothing would bump. It is only a cushion. And down there in the wet they are laying a new floor as fast as they can go. You can feel them, it is hot. They have got a roof on, and the roof is keeping everybody out, and there is quite a crowd out there who would like to come in. So you do not pop it. I know. I know that it would only take a pin. It would be lovely for a minute. But then there is no roof, and it is raining, and they have not got the floor down. Give them until Thursday. They will let the water out themselves, and the old roof will come off, like a stamp, and there you will be, as pink as a prawn."
SUBJECT = "A friction blister, epidermis separating from the layer beneath, blister fluid, plasma serum, stratum spinosum, keratinocytes, skin healing under the roof, new shoes, heel"
ORIGIN = {
    "maker": "a pair of new shoes, and the way to the station",
    "today": "they have got the roof on, and they are doing the floor",
    "needs": "until Thursday",
}
ROOF, FLOORERS, CROWD = W.TEAMS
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
LOW = -560.0


def height(x, z):
    """Where the ground is. It goes down a little under the wet part."""
    r = math.hypot(x, z)
    return LOW - 60 * math.exp(-(r / 520) ** 4) + 14 * math.sin(x / 90) * math.cos(z / 80)


def build(w):
    n = 700
    for i, q in enumerate(W.fibonacci(n)):                                   # the old roof, come away in one piece
        if q[1] < -0.36 or (q[2] < -0.42 and q[1] < 0.60):
            continue
        r = 760 + 16 * math.sin(6 * q[0]) * math.cos(5 * q[2])
        for m, (up, dom, thick) in enumerate(((0, ROOF, 15), (-32, W.BLUE, 11), (30, W.BLUE, 11))):
            if m == 2 and (i % 5 == 0):
                continue
            t, s = W.tangent_pair(q)
            w.part = ("roof", "inside", "flake")[m]
            w.plate(q * (r + up) * np.array([1.0, 0.86, 1.0]), q + (0.18 * t if m == 2 else 0), t, (76, thick, 76), dom if (m or i % 2) else W.BLUE)
    for i in range(46):                                                      # the edge of it, where you can see how thick it is
        a = -1.06 + 2.12 * i / 45
        q = W.unit(np.array([math.sin(a) * 0.98, 0.62 - 0.98 * abs(math.sin(a)) ** 2.4, -0.44 - 0.5 * math.cos(a) * 0.4]))
        for up in (-34, 0, 34):
            w.part = "lip"
            w.plate(q * (770 + up) * np.array([1.0, 0.86, 1.0]), Z * -1 + q * 0.2, np.cross(q, Z), (31, 22, 46), ROOF if up == 0 else W.BLUE)
    for x in range(-13, 14):                                                 # the floor, and four floors under it
        for z in range(-13, 14):
            px, pz = 72.0 * (x + 0.5 * (z % 2)), 63.0 * z
            r = math.hypot(px, pz)
            wet = r < 560
            for m in range(4):
                p = np.array([px, height(px, pz) - 58 * m - (0 if wet else -46), pz])
                cut = pz < -350 or m == 0
                if not cut or not fits(p, 480, 1165):
                    continue
                laid = not wet or r > 330 + 90 * math.sin(3 * math.atan2(px, pz)) or m
                if not laid:
                    continue
                w.part = "floor" if m == 0 else "under"
                for k in range(1):
                    w.plate(p, UP + 0.05 * np.array([math.sin(px), 0, math.cos(pz)]), X, (66, (30, 30, 30, 27)[m] if m else 16, 57), FLOORERS if (m == 0 and wet) or m == 3 else W.BLUE)
    for i in range(15):                                                      # they are laying it as fast as they can go
        g = math.tau * i / 15 + 0.2
        r = 470 + 75 * (i % 3)
        p = np.array([r * math.sin(g), 0, -r * math.cos(g)])
        p[1] = height(p[0], p[2]) + 10
        k = (1.05, 1.15, 0.95)[i % 3]
        top = p + UP * 230 * k
        if not fits(p, 480, 1165) or np.linalg.norm(top) < 440:
            continue
        f = -W.unit(p * np.array([1, 0, 1]))
        man(w, p, UP, f, FLOORERS, k, ((0.9, -0.3), (0.9, -0.3)), hat=ROOF, part="man")
        w.part = "brick"
        w.plate(p + (f * 78 + UP * 100) * k, UP, np.cross(UP, f), (58 * k, 36 * k, 74 * k), FLOORERS if i % 2 else W.BLUE)
    for i in range(26):                                                      # and outside there is quite a crowd, and it is raining
        q = W.fibonacci(60)[i]
        g = i * W.GOLDEN
        y = 760 - 26 * i
        r = math.sqrt(max(0.0, 990.0 ** 2 - y * y))
        p = np.array([r * math.sin(g), y, -r * math.cos(g)])
        if p[2] < -420 and p[1] < 480:
            continue
        o = W.unit(p)
        a, b = W.tangent_pair(o)
        d = a * math.cos(i) + b * math.sin(i)
        for m in range(-2, 3):
            for j in range(7):
                c = math.tau * j / 7
                e = np.cross(d, o) * math.cos(c) + o * math.sin(c)
                w.part = "germ"
                w.plate(p + d * 37 * m + e * (37 - 6 * (abs(m) == 2)), e, d, (32, 11, 34), CROWD if m % 2 == 0 else W.BLUE)
        for e in (-1, 1):
            w.part = "germ"
            w.plate(p + d * 98 * e, d, o, (37, 13, 37), CROWD)
            w.plate(p + np.cross(d, o) * 14 * e - o * 47 + d * 48, -o, d, (15, 13, 15), W.BLUE)
    for i in range(150):
        q = W.fibonacci(300)[i]
        g = i * W.GOLDEN
        r = 1000 * math.sqrt(((i * 0.7549) % 1))
        p = np.array([r * math.sin(g), 0, -r * math.cos(g)])
        p[1] = math.sqrt(max(0.0, 1130.0 ** 2 - r * r)) - 260 * ((i * 0.5698) % 1) * (r > 700)
        if fits(p, 905, 1165):
            w.part = "rain"
            w.plate(p, Z, UP + X * 0.2, (11, 10, 52), CROWD if i % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "brick", "lip", "roof", "inside", "germ", "flake", "floor", "under", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, -60, 0], 118),
    "floor": eye([-460, -260, -1000], [0, -520, -200], 100),
    "crowd": eye([-900, 560, -460], [200, 420, 200], 104),
    "under": eye([420, -700, -780], [0, -640, -100], 100),
}
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Drizzle", "cytoplasm": ("Jelly", "even"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
