"""It went off on its own, down the street.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "molassescoming"
SEED = 2934
NAME = "It Was the Pudding That Did It"
DESCRIPTION = "It was a tank, and it was as high as five houses, and it was full of treacle. It leaked. The children used to go with a cup. And somebody told the man that it leaked, so he had it painted brown, and then you could not see. And it was January, and there was one warm day, and everybody was out having their dinner in the sun. And there was a noise like a train. And it all came out. It was a wave, of treacle, and it was as high as two people, and it went faster than you can run. You would not think so. It picked up a lorry. It picked up the firemen's house, with the firemen in, and they had been playing cards. It bent the railway in the sky. And when it stopped it got cold, and then it was thick, and nobody could get out of it, not horses or anybody. The sailors came and pulled. There were twenty one people who never did get home. It took them months to wash it off, they used the sea. And everybody trod it all over the town, it was on the trams and on the telephones, and everywhere you sat down you stuck. And the men said that somebody must have put a bomb. And the judge said no, it was you. And that is why somebody has got to do the sums first, and sign them. And they do say that on a hot day you can still smell it."
SUBJECT = "Great Molasses Flood, Boston 1919, Purity Distilling Company tank collapse, North End, wave of molasses, elevated railway"
ORIGIN = {
    "maker": "a tank that leaked, and a man who had it painted brown",
    "today": "it is a warm day for January, and there has been a noise like a train",
    "needs": "you to go up something, and not along",
}
TOWN, SKYRAIL, PUDDING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def wave(u, v):
    """u goes across the street, v goes from the back of it to the lip. It stands up behind everything and it comes over the top."""
    x = 760 * u
    run = 1 - 0.13 * u * u + 0.05 * math.sin(5 * u + 1)
    g = -1.15 + 3.55 * v
    r = 880 - 150 * v * v
    return np.array([x * (1 - 0.18 * v), r * math.sin(g) * run * 0.93, r * math.cos(g) * run])


def build(w):
    for i in range(30):
        for j in range(40):
            u, v = -1 + 2 * (i + 0.5 * (j % 2)) / 29.5, (j + 0.5) / 40
            p = wave(u, v)
            du, dv = wave(u + 0.01, v) - wave(u - 0.01, v), wave(u, v + 0.01) - wave(u, v - 0.01)
            n = W.unit(np.cross(du, dv))
            thick = 0.16 * math.sin(9 * u + 3 * v)
            if fits(p, 470, 1150):
                w.part = "wave"
                w.plate(p, n + W.unit(du) * thick, dv, (50, 13, 62), W.BLUE if j == 39 or (i * 7 + j * 3) % 41 == 0 else PUDDING)
    for i in range(23):                                                      # it hangs off the front of itself, in strings
        u = -0.92 + 1.84 * i / 22
        a = wave(u, 1.0)
        long = 60 + 210 * abs(math.sin(i * 1.9))
        for k in range(int(long / 32)):
            p = a - UP * (22 + 32 * k)
            r = 13 + (12 if k == int(long / 32) - 1 else 0)
            if fits(p, 455, 1150):
                for e in range(4):
                    g = math.tau * e / 4
                    o = np.array([math.cos(g), 0, math.sin(g)])
                    w.part = "string"
                    w.plate(p + o * r, o, UP, (r * 1.35, 9, 29), PUDDING)
    for i in range(-14, 15):                                                 # the street, and it has got to here already
        for j in range(-16, 8):
            p = np.array([58.0 * i, -700 + 12 * math.sin(i * 0.8 + j * 0.5), 58.0 * j])
            if fits(p, 470, 1150):
                front = -330 + 150 * math.sin(i * 0.7) + 60 * math.sin(i * 1.9)
                w.part = "street"
                w.plate(p, UP + 0.12 * X * math.sin(i + j), Z, (53, 14, 53), PUDDING if p[2] > front else W.BLUE if (i + j) % 5 == 0 else TOWN)
    for k, (x, z, f, lean) in enumerate(((-770, -420, 5, 0.0), (-800, -170, 4, 0.10), (-800, 90, 5, 0.24), (770, -420, 4, 0.0), (800, -170, 5, -0.12), (800, 90, 4, -0.26))):
        up = W.unit(UP + X * lean * -1)
        s = 1 if x < 0 else -1
        for m in range(f * 2):                                               # houses. The far ones have begun to go
            for j in range(4):
                c = np.array([x, -660, z]) + up * (31 + 62.0 * m) + Z * (-93 + 62.0 * j)
                window = m % 2 and j in (1, 2)
                q = c + X * s * 90
                if fits(q, 460, 1150):
                    w.part = "house"
                    w.plate(q, X * s, up, (56, 14, 56) if not window else (30, 12, 40), SKYRAIL if window else TOWN)
                if j < 3 and fits(c + X * s * (60 * j - 60) - Z * (120 - 93 - 62.0 * j + 62.0 * j), 460, 1150):
                    w.plate(np.array([x, -660, z]) + up * (31 + 62.0 * m) + X * s * (60.0 * j - 62) - Z * 124, Z, up, (54, 14, 56), TOWN)
        for i in range(-2, 3):
            for e in (-1, 1):
                p = np.array([x, -660, z]) + up * (62.0 * f * 2 + 28) + Z * 56 * i + X * 50 * e
                if fits(p, 460, 1150):
                    w.part = "roof"
                    w.plate(p, up + X * e * 0.8, Z, (90, 14, 51), SKYRAIL)
    for i in range(33):                                                      # the railway in the sky, and it is bent
        t = -1 + 2 * i / 32
        dip = 190 * math.exp(-((t - 0.12) / 0.2) ** 2)
        c = np.array([720 * t, -130 - dip, -640 - 40 * math.cos(3 * t) - dip * 0.5])
        for z in (-46, 46):
            p = c + Z * z
            if fits(p, 455, 1150):
                w.part = "rail"
                w.plate(p, UP, X - UP * (0.0 if dip < 20 else (t - 0.12) * -4.5), (18, 24, 43), SKYRAIL)
        if fits(c, 455, 1150):
            w.part = "rail"
            w.plate(c - UP * 20, UP, Z, (22, 12, 132), SKYRAIL)
        if i % 6 == 1 and dip < 60:
            for z in (-46, 46):
                T.limb(w, [c + Z * z - UP * 34, c + Z * z - UP * 290, c + Z * z * 1.3 - UP * 545], 15, SKYRAIL, 46)
    beast(w, np.array([-240.0, -690, -780]), UP, np.array([-0.6, 0, -0.8]), SKYRAIL, 1.25, legs=96, neck=(54, 84), ears=26, nose=54, part="horse")
    c = np.array([330.0, -600, -560])                                        # a lorry, going along on its own
    ax, up = W.unit(np.array([-0.5, 0.30, -0.8])), W.unit(np.array([0.2, 0.93, 0.25]))
    s = W.unit(np.cross(up, ax))
    up = np.cross(ax, s)
    for i in range(-3, 4):
        for e in (-1, 1):
            for m in range(3 if i > 0 else 2):
                w.part = "lorry"
                w.plate(c + ax * 46 * i + s * 74 * e + up * 44 * m, s * e, ax, (40, 13, 42), TOWN)
        for j in (-1, 0, 1):
            w.part = "lorry"
            w.plate(c + ax * 46 * i + s * 48 * j + up * (118 if i > 0 else 74), up, ax, (44, 13, 42), TOWN)
    for i in (-2, 2):
        for e in (-1, 1):
            for k in range(8):
                g = math.tau * k / 8
                o = ax * math.cos(g) + up * math.sin(g)
                w.part = "wheel"
                w.plate(c + ax * 46 * i + s * 96 * e - up * 34 + o * 36, o, s, (26, 13, 26), SKYRAIL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "horse", "wheel", "lorry", "rail", "string", "wave", "roof", "house", "street")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -160, -1165], [0, 90, 0], 118),
    "street": eye([-420, -560, -1020], [120, -260, 200], 104),
    "lip": eye([640, 260, -900], [-200, 420, -200], 100),
    "behind": eye([-620, 780, 560], [120, -200, -200], 104),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Suits", "cytoplasm": ("Spoon", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Time", 3), ("Ant", "Mass", 3), ("Beetle", "Charge", 2), ("Hummingbird", "Space", 3))]
HIVES = []
