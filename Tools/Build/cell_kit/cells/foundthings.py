"""A caddis larva's house, wound once round the core: a tube of whatever the stream bed had that day, glued end to end with its own silk.

It built from the front, a ring at a time, so the house is a diary. A week of flat stones. A week of reed. Then somebody's empty snail shells, all of them.
It is open at both ends, because the water has to come through, and so can you.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "foundthings"
SEED = 881
NAME = "Everything It Found"
DESCRIPTION = "A caddis larva built this house out of what the stream left lying about, flat stones, cut reed, sand, and some snail shells it did not ask about. Go in at the narrow end, fly the whole silk-lined tube round the core, and come out over the owner's shoulder."
ORIGIN = {
    "maker": "a soft grub with silk in its mouth, six quick legs, and a great many things that would like to eat it",
    "today": "bees build here, but only out of their own comb; nothing picks up what others drop",
    "needs": "a builder that lays loose prisms, of any colour and any size, into a house it wears and drags about",
}
UP = W.unit(np.array([0.16, -0.22, 0.96]))
EX, EY = W.tangent_pair(UP)
SPAN = 4.55                                                              # how far round the core the house goes
FRONT = 3.55
ROWS = 84
# the diary, front to back: what it was using, and for how many rings
WEEKS = ["stone"] * 11 + ["reed"] * 9 + ["sand"] * 5 + ["shell"] * 12 + ["sand"] * 5 + ["reed"] * 10 + ["stone"] * 12 + ["sand"] * 5 + ["reed"] * 8 + ["stone"] * 7


def go(p):
    return np.asarray(p, float)


def spine(u):
    a = FRONT + SPAN * u
    r = 775 - 40 * u
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * (190 - 380 * u)


def along(u):
    return W.unit(spine(u + 0.002) - spine(u - 0.002))


def ring(u):
    t = along(u)
    x = W.unit(spine(u) - t * (spine(u) @ t))
    return t, x, np.cross(t, x)


def girth(u):
    return 205 - 92 * u


def house(w, rng):
    """One ring at a time: each week's stuff laid the way that stuff has to lie."""
    length = 775 * SPAN / ROWS * 1.03
    for q, what in enumerate(WEEKS[:ROWS]):
        u = (q + 0.5) / ROWS
        t, x, y = ring(u)
        c, r = spine(u), girth(u)
        size = {"stone": 62, "sand": 25, "reed": 30, "shell": 40}[what]
        m = max(8, int(math.tau * r / size))
        for j in range(m):
            e = math.tau * (j + 0.5 * (q % 2)) / m + 0.11 * q
            n = x * math.cos(e) + y * math.sin(e)
            if what == "stone":                                          # flat stones, overlapping like slates, no two alike
                k, l = rng.uniform(0.80, 0.98), rng.uniform(0.86, 1.0)
                w.part = "stone"
                w.plate(go(c + n * (r + rng.uniform(0, 9))), go(n + t * rng.normal(0, 0.10) + np.cross(t, n) * rng.normal(0, 0.10)), go(t + np.cross(t, n) * rng.normal(0, 0.12)),
                        (size * k, rng.uniform(15, 27), length * l), W.TEAMS[0])
            elif what == "sand":
                for s in (-0.25, 0.25):
                    w.part = "sand"
                    w.plate(go(c + n * r + t * length * s), go(n), go(t), (size * rng.uniform(0.62, 0.9), 15, length * 0.42), W.TEAMS[1])
            elif what == "reed":                                         # cut lengths, laid along the house; some stick out behind
                if q % 2:
                    continue
                far = 1.0 if (j * 5 + q) % 7 else 1.45
                w.part = "reed"
                w.plate(go(c + n * (r + (13 if far > 1 else 4)) + t * length * (0.5 + 0.2 * (far - 1))), go(n), go(t + n * 0.05 * (far > 1)), (size * 0.88, 17, length * 1.93 * far), W.TEAMS[2])
        if what == "shell":                                              # under the shells, a plain wall of silk for them to stick to
            for j in range(int(math.tau * r / 46)):
                e = math.tau * (j + 0.5 * (q % 2)) / int(math.tau * r / 46)
                n = x * math.cos(e) + y * math.sin(e)
                w.part = "wall"
                w.plate(go(c + n * (r - 4)), go(n), go(t), (42, 9, length * 0.93), W.BLUE)
    first = WEEKS.index("shell")
    for q in range(3):                                                   # the snail shells themselves, in rows round the house
        u = (first + 2 + 4 * q) / ROWS
        t, x, y = ring(u)
        for j in range(6):
            e = math.tau * (j + 0.5 * (q % 2)) / 6
            n = x * math.cos(e) + y * math.sin(e)
            snail(w, spine(u) + n * (girth(u) + 26), n, W.unit(t * math.cos(j * 2.1) + np.cross(t, n) * math.sin(j * 2.1)), 80 + 7 * math.sin(j * 3 + q))


def snail(w, c, n, x, size):
    """A ramshorn shell lying on its side: a coil that rises a little at each turn."""
    y = np.cross(n, x)
    for i in range(30):
        s = i / 29
        a = math.tau * 2.2 * s
        r = size * (1 - 0.88 * s ** 0.9)
        d = x * math.cos(a) + y * math.sin(a)
        f = -x * math.sin(a) + y * math.cos(a)
        thick = max(7, 31 * (1 - 0.78 * s))
        w.part = "snail"
        w.plate(go(c + d * (r - thick * 0.45) + n * (6 + 26 * s)), go(n + d * 0.45), go(f), (thick, thick * 0.7, max(7, math.tau * 2.2 / 29 * r * 0.92)), W.TEAMS[1])


def silk(w):
    """The lining: a thread it laid round and round as it went, so the inside is smooth."""
    pts = []
    for s in np.linspace(0.02, 0.985, 1500):
        t, x, y = ring(s)
        e = math.tau * 34 * s
        pts.append(go(spine(s) + (x * math.cos(e) + y * math.sin(e)) * (girth(s) - 24)))
    w.part = "silk"
    w.rod(pts, 11, 6, 46, W.BLUE, normal=lambda p: W.unit(p - spine(float(np.clip(((math.atan2(p @ EY, p @ EX) - FRONT) % math.tau) / SPAN, 0, 1)))))


def owner(w):
    """The larva, out as far as its waist: a hard striped head, three plates of shoulder, and six legs feeling for the next stone."""
    t, x, y = ring(0.0)
    f = -t                                                               # the way it is facing
    c0 = spine(0.0)
    up = W.unit(UP - f * (UP @ f))
    side = np.cross(f, up)
    bend = lambda z: c0 + f * z + up * (0.00055 * max(0, z) ** 2) - W.unit(c0) * (0.0005 * max(0, z) ** 2)

    def shell_of(z0, z1, prof, part, team, step=27):
        n = max(2, int((z1 - z0) / step))
        for i in range(n):
            s = (i + 0.5) / n
            z = z0 + (z1 - z0) * s
            r = prof(s)
            ax = W.unit(bend(z + 4) - bend(z - 4))
            u2 = W.unit(up - ax * (up @ ax))
            v2 = np.cross(ax, u2)
            m = max(6, int(math.tau * r / 27))
            for j in range(m):
                e = math.tau * (j + 0.5 * (i % 2)) / m
                d = u2 * math.cos(e) + v2 * math.sin(e)
                slope = (prof(min(1, s + 0.05)) - prof(max(0, s - 0.05))) / (0.1 * (z1 - z0))
                w.part = part
                w.plate(go(bend(z) + d * r), go(d - ax * slope), go(ax + d * slope), (math.tau * r / m * 0.9, 12, (z1 - z0) / n * 0.92), team(e, s))

    tail = lambda s: 74 + 26 * s
    shell_of(-330, -30, lambda s: tail(s) * (0.92 + 0.08 * abs(math.sin(s * math.pi * 4))), "belly", lambda e, s: W.BLUE)
    for k in range(3):
        shell_of(-14 + 74 * k, 52 + 74 * k, lambda s, k=k: (112 - 9 * k) * (0.88 + 0.12 * math.sin(math.pi * s)), "shoulder", lambda e, s: W.TEAMS[2])
    # the head: gold with two dark stripes that run back from the jaws, and small round eyes
    stripe = lambda e, s: W.TEAMS[1] if 0.32 < abs((e + math.pi) % math.tau - math.pi) < 0.95 else W.TEAMS[2]
    shell_of(214, 372, lambda s: 92 * math.sqrt(max(0.03, 1 - (2 * s - 0.86) ** 2 / 1.34)), "head", stripe, 20)
    for sg in (1, -1):
        c = bend(300) + side * sg * 82 + up * 34
        for n in W.fibonacci(16):
            w.part = "eye"
            w.plate(go(c + n * 21), go(n), go(np.cross(n, UP + 0.02)), (13, 7, 13), W.TEAMS[0])
        jaw = [bend(368) + side * sg * (34 - 30 * s) + f * (62 * s) - up * 22 for s in np.linspace(0, 1, 8)]
        w.part = "jaw"
        w.rod([go(p) for p in jaw], 17, 13, 17, W.TEAMS[1], taper=lambda s: 1.2 - 0.7 * s)
        for k in range(3):                                               # legs: short, longer, longest, each with a claw
            z = 24 + 74 * k
            root = bend(z) + side * sg * 96 - up * 42
            reach = (300, 245, 170)[k]
            knee = root + side * sg * reach * 0.62 + up * (74 - 24 * k) + f * (20 + 34 * k)
            shin = knee + side * sg * reach * 0.30 - up * reach * 0.52 + f * (46 + 40 * k)
            toe = shin - side * sg * 14 - up * reach * 0.30 + f * (44 + 14 * k)
            for a, b, thick in ((root, knee, 34), (knee, shin, 25), (shin, toe, 15)):
                for off in (0, math.pi / 2):
                    w.part = "leg"
                    w.rod([go(a + (b - a) * s) for s in np.linspace(0.04, 0.96, 12)], thick, thick * 0.62, 34, W.TEAMS[2], taper=lambda s: 1.1 - 0.35 * s)
                    break
    for k in range(9):                                                   # gills along the belly, soft tufts in the current that comes through
        for sg in (1, -1):
            z = -300 + 29 * k
            d = W.unit(side * sg + up * 0.35 * math.sin(k * 2))
            for q in range(2):
                pts = [bend(z) + d * (84 + 52 * s) + f * (-34 * s + 13 * q) + up * 12 * q * s for s in np.linspace(0, 1, 7)]
                w.part = "gill"
                w.rod([go(p) for p in pts], 7, 5, 18, W.TEAMS[0], taper=lambda s: 1.2 - 0.6 * s)


def bed(w, rng):
    """What it has not used yet: a scatter of stones, reed ends and shells on the bed below, still to be looked over."""
    laid = []
    for k in range(190):
        a = rng.uniform(0, math.tau)
        r = 860 * math.sqrt(rng.uniform(0.06, 1))
        h = -math.sqrt(max(0, 1035.0 ** 2 - r * r)) + rng.uniform(-10, 26)
        p = (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h
        n = W.unit(-p)
        x, y = W.tangent_pair(n)
        size = rng.uniform(40, 88)
        if len(laid) >= 60 or any(np.linalg.norm(p - o) < 1.12 * (size + b) for o, b in laid):
            continue
        laid.append((p, size))
        for i in range(4):                                               # a stone is a low mound of rings
            s = i / 4
            m = max(4, int(math.tau * size * math.cos(s * 1.4) / 34))
            for j in range(m):
                e = math.tau * (j + 0.5 * (i % 2)) / m
                d = x * math.cos(e) + y * math.sin(e)
                w.part = "pebble"
                w.plate(go(p + d * size * math.cos(s * 1.4) + n * size * 0.55 * math.sin(s * 1.4)), go(d * math.cos(s * 1.4) * 0.6 + n * (0.25 + math.sin(s * 1.4))), go(np.cross(n, d)),
                        (size * 0.40, 11, math.tau * size * math.cos(s * 1.4) / m * 0.88), W.TEAMS[0])
        if len(laid) % 3 == 0:
            w.sow(go(p + n * (size * 0.6 + 6)), go(n), (W.BED, W.WATER)[len(laid) // 3 % 2])


def stream(w):
    """The stream it all came out of: weed combed one way, and round stones rolling along the bottom."""
    e = setting.Empty(w, look(FRONT - 1.0, 760, 800), 420)
    way = lambda p: np.cross(UP, p) + UP * 230 * math.sin(p @ EX / 260)
    for k, L in enumerate(e.lines(15, way, 760, 105, 330)):
        setting.pondweed(w, L, W.TEAMS[0], W.TEAMS[0], W.TEAMS[2], 0.95, "weed")
    e.see()
    w.part = "cobble"
    for k, p in enumerate(e.places(26, 100, 240)):
        size = 40 + 26 * ((k * 0.618) % 1)
        x = W.unit(p)
        for d in W.fibonacci(int(size * size / 130)):
            q = d - x * (d @ x) * 0.42
            w.plate(p + q * size, W.unit(d + x * (d @ x) * 0.6), W.tangent_pair(d)[0], (size * 0.42, 11, size * 0.42), W.BLUE if k % 3 else W.TEAMS[1])


def build(w):
    rng = np.random.default_rng(SEED)
    house(w, rng)
    silk(w)
    owner(w)
    bed(w, rng)
    for k in range(16):
        u = 0.10 + 0.86 * k / 15
        t, x, y = ring(u)
        n = W.unit(x * math.cos(k * 1.9) + y * math.sin(k * 1.9))
        w.sow(go(spine(u) + n * (girth(u) + 48)), go(n), (W.LEDGE, W.CLIMB)[k % 2])
    stream(w)
    land.first(w, "eye", "jaw", "leg", "gill", "snail", "head", "shoulder", "belly", "silk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


def look(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


SHOTS = {
    "whole": eye(look(FRONT - 1.0, 760, 800), look(FRONT - 0.25, 300, 0), 110),
    "owner": eye(look(FRONT - 0.92, 830, 330), look(FRONT - 0.18, 760, 230), 88),
    "tube": eye(spine(0.52), spine(0.60), 108),
    "shells": eye(look(FRONT + SPAN * 0.32, 1130, 330), spine(0.42), 100),
    "back": eye(look(FRONT + SPAN + 0.45, 760, -330), spine(0.93), 96),
}
PARTS = {"nucleus": "Itsabottletop", "membrane": "Sunkencity", "cytoplasm": ("Playroom", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Space", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Iris", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crayfish", "Charge"), ("Mayfly", "Mass"), ("Platypus", "Space"), ("Backswimmer", "Time"))]
HIVES = []
