"""A tricycle going downhill much too fast, with the core for the hub of its great front wheel: spokes, a mudguard, pedals flying round with nobody's feet on them, streamers straight out from the handlebars, two red wellingtons held out at the sides, and a teddy who has seen the pond.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "feetoffthepedals"
SEED = 2459
NAME = "Take Your Feet Off the Pedals"
DESCRIPTION = "It has three wheels, so it cannot fall over. That is what it says on the box. The core is in the middle of the big one, and the big one has the pedals bolted straight to it, so when the wheel goes round the pedals go round, and when the wheel goes round very fast the pedals go round very fast, and there is no arguing with them. So you take your feet off. You hold them out at the sides. That is the only thing you can do, and it is wonderful. Go in between the spokes and out again. The streamers are straight out behind. The bell is ringing by itself. There is no brake, there was never any brake, there is a hedge. The bear in the basket at the back is facing the wrong way and is the only one who can see Granny running. Do not look at the pond. Take your feet off the pedals."
ORIGIN = {
    "maker": "a birthday, a hill, and somebody turning round to shut the gate",
    "today": "half way down",
    "needs": "one very big wheel, two boots, a bear, and no brake at all",
}
FRAME, WHEEL, HILL = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
G = W.unit([0.93, -0.30, 0.0])                                               # the way that it is going: down
H = W.unit(np.cross([0, 0, 1.0], G))                                         # up, for the tricycle
Z = np.array([0.0, 0.0, 1.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def at(g, h, z):
    return G * g + H * h + Z * z


def wheel(w, c, r, wide, n, spokes, part):
    """A tyre with a tread, a pale rim, and spokes that cross on their way out."""
    for j in range(n):
        f = math.tau * j / n
        e, t = G * math.cos(f) + H * math.sin(f), -G * math.sin(f) + H * math.cos(f)
        L = math.tau * r / n * 0.94
        for z, a, col in ((0, 0, WHEEL), (1, 0.75, WHEEL), (-1, 0.75, WHEEL)):
            p = c + e * (r - (10 if z else 0)) + Z * z * wide * 0.62
            if ok(p):
                w.part = part
                w.plate(p, e + Z * z * a, t, (wide * 0.62, 20, L), W.BLUE if z == 0 and j % 4 == 0 else col)
        p = c + e * (r - 44)
        if ok(p):
            w.part = part
            w.plate(p, e, t, (wide * 0.7, 14, L * 0.95), W.BLUE)
    for j in range(spokes):
        s = 1 if j % 2 else -1
        a, b = math.tau * j / spokes, math.tau * (j + 1.6 * s) / spokes
        r0 = 470 if r > 400 else 46
        p, q = (G * math.cos(b) + H * math.sin(b)) * r0 + Z * s * (74 if r > 400 else 18), (G * math.cos(a) + H * math.sin(a)) * (r - 56)
        w.part = "spoke"
        w.rod([c + p + (q - p) * t for t in np.linspace(0.02, 1, max(3, int((r - r0) / 60)))], 13, 13, 56, W.BLUE if j % 4 < 2 else FRAME)


R = 790


def front(w):
    wheel(w, at(0, 0, 0), R, 74, 66, 32, "tyre")
    for s in (-1, 1):                                                        # the hub, the crank, and the pedal
        for j in range(18):
            f = math.tau * j / 18
            e = G * math.cos(f) + H * math.sin(f)
            for r, z, col in ((330, 330, WHEEL), (430, 178, W.BLUE)):
                p = e * r + Z * s * z
                if ok(p, 455):
                    w.part = "hub"
                    w.plate(p, e * r + Z * s * z, e, (math.tau * r / 18 * 0.92, 18, 80), col)
        f = 0.9 if s > 0 else 0.9 + math.pi
        e, t = G * math.cos(f) + H * math.sin(f), -G * math.sin(f) + H * math.cos(f)
        w.part = "pedal"
        w.rod([Z * s * z for z in (470, 520)], 54, 54, 48, FRAME)
        w.rod([Z * s * 540 + e * r for r in np.linspace(0, 230, 5)], 46, 30, 56, FRAME)
        for k in (-1, 0, 1):
            w.plate(Z * s * 618 + e * 236 + t * 40 * k, e, Z, (32, 46, 124), HILL if k else W.BLUE)
        for q in (0.5, 0.85, 1.2):                                           # where the pedal was
            a = -G * math.sin(f - q) + H * math.cos(f - q)
            b = G * math.cos(f - q) + H * math.sin(f - q)
            w.part = "blur"
            for z in (580, 650):
                w.plate(Z * s * z + b * 236, b, a, (24, 10, 66 - 20 * q), W.BLUE)


def frame(w):
    """The fork, the bars with their streamers and bell, the mudguard, and one fat pipe back to the axle."""
    head = at(-150, 905, 0)
    for s in (-1, 1):
        a, b = at(0, 0, 500 * s), at(-70, 640, 170 * s)
        w.part = "fork"
        w.rod([p for p in (a + (b - a) * t for t in np.linspace(0.08, 1, 13)) if ok(p, 470)], 44, 34, 60, FRAME)
        w.rod([b + (head - b) * t for t in np.linspace(0, 1, 5)], 44, 34, 60, FRAME)
        bar = [head + UP * 20 + Z * s * z - G * 0.0009 * z * z + H * 40 * math.sin(z / 110) for z in np.linspace(20, 380, 9)]
        w.part = "bar"
        w.rod(bar[:7], 36, 36, 50, FRAME)
        w.rod(bar[6:], 50, 50, 46, HILL)
        for k in range(7):                                                   # the streamers
            p = bar[-1] + (H * math.cos(k * 0.9) + Z * math.sin(k * 0.9)) * 18
            pts = [p - G * 330 * t + H * (26 * math.sin(6 * t + k) + 30 * (k - 3) / 3 * t) + Z * s * (20 * math.cos(5 * t + 2 * k) + 14 * k * t) for t in np.linspace(0.04, 1, 12)]
            w.part = "streamer"
            w.rod([q for q in pts if ok(q)], 15, 7, 32, (FRAME, W.BLUE, HILL)[k % 3])
    c = head + Z * 130 + H * 72
    for d in W.fibonacci(26):
        if d @ H > -0.1:
            w.part = "bell"
            w.plate(c + d * 46, d, W.tangent_pair(d)[0], (34, 10, 34), W.BLUE if d @ H > 0.75 else FRAME)
    for i in range(16):                                                      # the mudguard
        f = 1.15 + 1.35 * i / 15
        e, t = G * math.cos(f) + H * math.sin(f), -G * math.sin(f) + H * math.cos(f)
        for k in (-1, 0, 1):
            w.part = "guard"
            w.plate(e * (R + 62 - 14 * abs(k)) + Z * 58 * k, e + Z * 0.4 * k, t, (55, 13, 68), W.BLUE if k == 0 else FRAME)


BACK = at(-880, -500, 0)


def rear(w):
    way = [at(-190, 850, 0), at(-420, 830, 0), at(-660, 640, 0), at(-800, 330, 0), at(-880, 0, 0), at(-905, -330, 0), BACK]
    P = [way[int(t)] + (way[min(6, int(t) + 1)] - way[int(t)]) * (t - int(t)) for t in np.linspace(0, 6, 34)]
    w.part = "pipe"
    w.rod([p for p in P if ok(p)], 58, 58, 62, FRAME)
    w.rod([BACK + Z * z for z in np.linspace(-300, 300, 9)], 40, 40, 64, FRAME)
    for s in (-1, 1):
        wheel(w, BACK + Z * 345 * s, 215, 62, 26, 12, "tyre")
    seat = at(-545, 850, 0)
    for i in range(5):                                                       # the seat, with nobody quite on it
        for k in range(-2, 3):
            wide = (30, 40, 50, 58, 52)[i]
            p = seat - G * 46 * (i - 2) + Z * wide * k + H * (9 * k * k * 0.4 + 6 * (i - 2) ** 2)
            w.part = "seat"
            w.plate(p, H - Z * 0.12 * k, G, (wide * 0.94, 26, 43), W.BLUE if abs(k) == 2 else HILL)


def rider(w):
    """All that can be seen of the rider: two boots, held well out."""
    for s in (-1, 1):
        hip = at(-470, 900, 60 * s)
        knee = at(-190, 800, 390 * s)
        foot = at(130, 760, 640 * s)
        for a, b, r, col in ((hip, knee, 66, HILL), (knee, foot, 56, HILL)):
            g = W.unit(b - a)
            o, q = W.tangent_pair(g)
            n = 5
            for i in range(n):
                for j in range(7):
                    f = math.tau * j / 7
                    d = o * math.cos(f) + q * math.sin(f)
                    p = a + (b - a) * (i + 0.5) / n + d * r
                    if ok(p):
                        boot = b is foot and i > 1
                        w.part = "boot" if boot else "leg"
                        w.plate(p, d, g, (r * 0.86, 12, np.linalg.norm(b - a) / n * 0.94), W.BLUE if boot and i == 2 else FRAME if boot else col if i % 2 else W.BLUE)
        g = W.unit(foot - knee)
        t = W.unit(H + G * 0.3 - g * float((H + G * 0.3) @ g))
        x = np.cross(g, t)
        for i in range(4):
            for k in (-1, 0, 1):
                w.part = "boot"
                w.plate(foot + g * 22 + t * (-40 + 48 * i) + x * 36 * k, g, t, (34, 56 - 6 * i, 45), FRAME)
                w.plate(foot + g * (58 - 3 * i) + t * (-40 + 48 * i) + x * 36 * k, g, t, (34, 12, 45), WHEEL)


def bear(w):
    c = BACK + H * 190 - G * 30
    for i in range(4):                                                       # the basket
        for j in range(16):
            f = math.tau * (j + 0.5 * (i % 2)) / 16
            e = G * math.cos(f) + Z * math.sin(f)
            p = c + e * (112 + 9 * i) + H * (-90 + 40 * i)
            if ok(p):
                w.part = "basket"
                w.plate(p, e, H, (41, 13, 36), W.BLUE if i == 3 else WHEEL if (i + j) % 2 else HILL)
    h = c + H * 150 - G * 10
    for q, r, n, pale in ((h, 78, 34, lambda d: False), (c + H * 50, 84, 24, lambda d: d @ G < -0.6), (h - G * 70 - H * 12, 34, 12, lambda d: True), (h + H * 66 + Z * 58, 30, 10, lambda d: d @ G < -0.5), (h + H * 66 - Z * 58, 30, 10, lambda d: d @ G < -0.5)):
        for d in W.fibonacci(n):
            p = q + d * r
            if ok(p):
                w.part = "bear"
                w.plate(p, d, W.tangent_pair(d)[0], (r * math.sqrt(12.56 / n) * 0.82, 11, r * math.sqrt(12.56 / n) * 0.82), W.BLUE if pale(d) else FRAME)
    for s in (-1, 1):
        w.part = "bear"
        w.plate(h - G * 78 + H * 24 + Z * 28 * s, G, H, (17, 12, 20), WHEEL)
        a = c + H * 74 + Z * 80 * s
        w.rod([a, a + Z * 58 * s + H * 40, a + Z * 84 * s + H * 110], 38, 38, 46, FRAME)


def hill(w):
    """The hill going by underneath: a path, and grass in long streaks, and stones that the wheel has thrown."""
    rng = np.random.default_rng(SEED)
    for i in range(-9, 10):
        for j in range(-7, 8):
            g, z = i * 122.0 + 60 * (j % 2), j * 100.0
            p = at(g, -R - 66 + 10 * math.sin(i * 1.7 + j * 2.3), z)
            path = abs(j) <= 1
            if ok(p, 700):
                w.part = "path" if path else "grass"
                w.plate(p, H, G, (90, 15, 114), (WHEEL if (i + j) % 3 else W.BLUE) if path else W.BLUE if (i * 2 + j) % 5 == 0 else HILL)
    for k in range(46):
        t = rng.uniform(0, 1)
        p = at(-90 - 520 * t, -R - 20 + 420 * t * (1.15 - t) * rng.uniform(0.3, 1.5), rng.normal() * (40 + 190 * t))
        z = rng.uniform(15, 33)
        if ok(p, 600):
            w.part = "stone"
            w.plate(p, rng.normal(size=3), G, (z, z, z * 1.3), W.BLUE if k % 3 else HILL)


def build(w):
    front(w)
    frame(w)
    rear(w)
    rider(w)
    bear(w)
    hill(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tyre", "boot", "bear", "leg", "pedal", "seat", "fork", "bar", "pipe", "bell", "guard", "hub", "basket", "spoke", "streamer", "path", "grass", "blur", "stone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(330, 250, 1040), at(-60, 40, 0), 112),
    "front": eye(at(960, 330, 330), at(0, 160, 0), 108),
    "bear": eye(at(-1090, 60, 260), at(-300, -100, 0), 108),
    "spokes": eye(at(-330, 480, -560), at(120, -80, 0), 112),
}
PARTS = {"nucleus": "Notanotherstep", "membrane": "Toyshop", "cytoplasm": ("Workbench", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Starling", "Space", 4), ("Hedgehog", "Mass", 2), ("Moth", "Charge", 4))]
HIVES = []
