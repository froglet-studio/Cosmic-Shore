"""An orangutan sitting in the nest it has made for the night, with the core held in both arms like something small.

Its hair hangs from its arms in curtains. Its face is bare, and is turned down to what it is holding.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "orangutan"
SEED = 337
NAME = "Held"
DESCRIPTION = "An orangutan sits in its nest with the core in its arms. Fly between its face and the core, down through the long hair that hangs from its arms, and out over its knees."
PARTS = {"nucleus": "Gorillatower", "membrane": "Kingofthecity", "cytoplasm": ("Nightwatch", "streams"), "sky": "Murk"}
ORIGIN = {
    "maker": "a living orangutan, and the bed it makes again every evening",
    "today": "the core belongs to nobody and nobody looks after it",
    "needs": "a keeper: a creature that takes up a core that is being fought over and is slow to put it down",
}
Y = W.unit(np.array([0.05, 0.99, 0.08]))
Z = W.unit(np.array([-0.52, 0.0, 0.85]) - Y * (np.array([-0.52, 0.0, 0.85]) @ Y))      # the way it faces
X = np.cross(Y, Z)
HAIR, SKIN, LEAF = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


TORSO = B.Body(B.path(B.bezier([at(0, 560, -500), at(0, 330, -770), at(0, -120, -850), at(0, -560, -720), at(0, -790, -420)], 60)),
               [(0, 190), (0.2, 330), (0.5, 340), (0.8, 300), (1, 190)], [(0, 130), (0.2, 176), (0.5, 186), (0.8, 176), (1, 120)])


def hair(w, body, rows, pane, long, seed, part="hair", skip=None):
    w.part = part
    B.tufts(w, body, rows, pane, lambda s, f, i, k: W.BLUE if (3 * i + k) % 10 == 0 else HAIR, along=1, out=0.20, long=long, thick=8, seed=seed, skip=skip)


def hand(w, p, go, face, m, part="hand", L=190):
    """Four long fingers hooked over, and a small thumb."""
    go = W.unit(go)
    face = W.unit(face - go * (face @ go))
    s = np.cross(go, face)
    w.part = part
    for k in range(4):
        r0 = p + s * (k - 1.5) * 47
        far = L * (1 - 0.10 * abs(k - 1.4))
        P = [hold(r0 + W.unit(go + s * (k - 1.5) * 0.10) * q, 462) for q in np.linspace(6, far, 6)]
        w.rod(P, 39, 36, far / 5.4, SKIN, normal=W.unit, taper=lambda t: 1.06 - 0.28 * t)
    w.rod([hold(p - s * m * (70 + 0.55 * q) + go * 0.55 * q, 462) for q in np.linspace(4, 96, 4)], 32, 28, 30, SKIN, normal=W.unit, taper=lambda t: 1.0 - 0.25 * t)


def drape(w, body, m, a, b, n, seed):
    """The hair that hangs clear of an arm: straight down, uneven, longest at the elbow."""
    w.part = "drape"
    for k in range(n):
        s = a + (b - a) * k / (n - 1)
        for j in range(2):
            r0 = body.path(s) - Y * 92 + W.unit(body.path(s)) * (34 * j - 10)
            far = 150 + 190 * math.sin(math.pi * k / (n - 1)) + 50 * math.sin(k * 2.4 + 1.7 * j + seed)
            P = [hold(r0 - Y * q + X * m * 0.00035 * q * q, 470) for q in np.linspace(10, far, 6)]
            w.rod(P, 28, 9, 46, W.BLUE if (k + j) % 6 == 0 else HAIR, normal=W.unit, taper=lambda t: 1.1 - 0.75 * t)


def face(w):
    look = W.unit(at(0, -0.58, 0.82))
    up = W.unit(Y - look * (Y @ look))
    c = at(0, 730, -345)
    skull = B.Body(B.path([c - look * 190, c, c + look * 125], 20), [(0, 150), (0.45, 250), (1, 205)], [(0, 150), (0.45, 246), (1, 205)], back=up)
    front = c + look * 142

    def disc(x, y, z=0.0):
        return front + X * x + up * y + look * z
    for m in (-1, 1):
        w.part = "eye"
        p = disc(m * 58, 40, 34)
        o = W.unit(look + X * m * 0.12)
        w.plate(p + o * 16, o, up, (20, 12, 20), W.BLUE)
        w.ring(p + o * 7, o, 22, 16, 14, 9, LEAF, face="axis")
        w.part = "lid"
        for r in (43, 61):
            n = 14 if r < 50 else 18
            w.ring(p - o * (r - 43) * 0.3, o, r, 16, 13, n, W.BLUE if r == 43 else SKIN, face="axis")
        w.part = "ear"
        q = skull.at(0.42, m * 1.62, 10)
        w.ring(q + X * m * 12, W.unit(X * m + look * 0.5), 30, 17, 14, 9, SKIN, face="axis")
    w.part = "muzzle"                                                      # it stands well out, round, with a long upper lip
    hub = disc(0, -78, 40)
    for i, (r, z) in enumerate(((122, 0), (112, 32), (92, 60), (64, 82), (34, 96))):
        n = max(8, int(2 * math.pi * r / 25))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = X * math.cos(a) * 1.18 + up * math.sin(a) * 0.86
            lip = abs(math.sin(a) + 0.30) < 0.16 and i < 4 and math.sin(a) < 0
            w.plate(hub + d * r + look * z, W.unit(look * (0.35 + 0.18 * i) + d * (0.9 - 0.18 * i)), W.unit(-X * math.sin(a) + up * math.cos(a)), (25, 19, 2 * math.pi * r / n * 0.90), W.BLUE if lip else SKIN)
    w.part = "nostril"
    for m in (-1, 1):
        w.ring(disc(m * 21, 12, 124), W.unit(look + up * 0.5), 11, 10, 12, 6, W.BLUE, face="axis")
    w.part = "forehead"
    for i in range(3):
        y = 128 + 29 * i
        half = 168 - 7 * i * i * 0.9
        n = max(3, int(2 * half / 36))
        for k in range(n):
            x = ((k + 0.5) / n * 2 - 1) * half
            p = disc(x, y, 4 - 9 * i * i * 0.6 - x * x / 420)
            w.plate(p, W.unit(look + up * (0.18 + 0.16 * i) + X * x / 260), X, (26, 18, 2 * half / n * 0.88), SKIN)
    w.part = "fringe"
    for i in range(3):
        for k in range(15):
            q = (k - 7 + 0.5 * (i % 2)) / 7
            r0 = disc(q * 176, 190 + 26 * i - 66 * q * q, 2 - 34 * i - 60 * q * q)
            g = W.unit(up * (0.62 - 0.16 * i) + X * q * 0.75 - look * (0.45 + 0.2 * i) - up * 0.5 * q * q)
            w.rod([r0 + g * L - up * 0.0016 * L * L for L in np.linspace(4, 104, 4)], 25, 10, 34, W.BLUE if (k + i) % 6 == 0 else HAIR, normal=look, taper=lambda t: 1.1 - 0.55 * t)
    w.part = "cheek"
    for m in (-1, 1):
        for i in range(6):
            for k in range(2):
                x = m * (142 + 34 * k)
                y = 92 - 34 * i
                w.plate(disc(x, y, -20 - 26 * k), W.unit(look + X * m * (0.5 + 0.3 * k)), up, (30, 18, 30), SKIN)
    w.part = "brow"
    for k in range(11):
        q = (k - 5) / 5
        w.plate(disc(q * 130, 106 - 26 * q * q, 48 - 40 * q * q), W.unit(look + up * 0.5 + X * q * 0.5), X, (30, 18, 24), SKIN)
    hair(w, skull, 9, 32, 1.7, 3, part="crown", skip=lambda s, f, i, k: s > 0.80 and abs(f) > 0.6 or s > 0.92)
    w.part = "beard"
    for k in range(13):
        q = (k - 6) / 6
        r0 = disc(q * 150, -112 - 42 * (1 - q * q), 6 - 30 * abs(q))
        w.rod([hold(r0 - up * L - look * 0.25 * L + X * q * 0.2 * L, 470) for L in np.linspace(6, 120 - 40 * abs(q), 5)], 23, 9, 26, W.BLUE if k % 4 == 0 else HAIR, normal=look, taper=lambda t: 1.1 - 0.6 * t)


def ape(w):
    face(w)
    for m in (-1, 1):
        # the arms come right round and the hands meet underneath, one over the other
        lift = 46 if m > 0 else -70
        P = [at(m * 250, 440, -600), at(m * 640, 330, -420), at(m * 830, -60, -40), at(m * 620, -330, 400), at(m * 250, -330 + lift, 560)]
        arm = B.Body(B.path(np.array([hold(p, 600) for p in B.bezier(P, 70)])), [(0, 150), (0.35, 118), (0.6, 96), (1, 62)])
        end = arm.path(1.0)
        hand(w, end, at(-m, -0.02, 0.32), W.unit(end), m)
        hair(w, arm, 25, 32, 1.7, 10 + m)
        drape(w, arm, m, 0.16, 0.86, 17, m)
        # legs drawn up, knees out, feet holding the edge of the nest
        L = [at(m * 210, -740, -400), at(m * 560, -640, -120), at(m * 690, -440, 330), at(m * 600, -760, 480), at(m * 330, -880, 440)]
        leg = B.Body(B.path(np.array([hold(p, 650, 1020) for p in B.bezier(L, 70)])), [(0, 170), (0.4, 128), (0.7, 88), (1, 60)])
        end = leg.path(1.0)
        hand(w, end, at(-m * 0.55, -0.10, 0.85), W.unit(end), m, part="foot", L=170)
        hair(w, leg, 18, 34, 1.6, 20 + m)
    hair(w, TORSO, 19, 46, 1.55, 1, part="back")
    for s in (0.3, 0.6):
        w.sow(TORSO.at(s, 0, 14), TORSO.out(s, 0), W.LEDGE)


def nest(w):
    """Branches bent in from all round and tucked under one another, with the leaves left on."""
    rm = D.Room(w)
    c = -Y
    u, v = W.tangent_pair(c)
    n = 0
    for lay in range(3):
        for k in range(34):
            q0 = 2 * math.pi * (k + 0.33 * lay) / 34
            turn = (1 if lay % 2 else -1) * (0.75 + 0.1 * lay)
            P = []
            for t in np.linspace(0, 1, 13):
                a = 1.36 - 0.98 * t + 0.05 * math.sin(3 * q0 + lay)
                q = q0 + turn * t
                d = c * math.cos(a) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a)
                P.append(W.unit(d) * (1128 - 27 * lay - 44 * math.sin(math.pi * t) * (lay / 2)))
            run = []
            for p in P + [None]:
                if p is not None and rm.free(p, 24, 3):
                    run.append(p)
                    continue
                if len(run) > 3:
                    w.part = "branch"
                    w.rod(run, 27, 19, 64, W.BLUE if k % 6 == 0 else LEAF, normal=W.unit, taper=lambda t: 1.15 - 0.5 * t)
                    if lay == 2 and k % 2 == 0:
                        w.part = "leaf"
                        for j in range(1, len(run) - 1, 2):
                            g = W.unit(run[j + 1] - run[j - 1])
                            o = W.unit(run[j])
                            s = np.cross(g, o)
                            for m in (-1, 1):
                                z = W.unit(g * 0.6 + s * m - o * 0.55)
                                for e, wd in ((40, 27), (76, 34), (111, 19)):
                                    w.plate(run[j] - o * 16 + z * e, W.unit(np.cross(z, g)), z, (wd, 9, 31), LEAF)
                    if n % 14 == 0:
                        w.sow(run[2] * 0.97, -W.unit(run[2]), W.CLIMB)
                    n += 1
                run = []


def supper(w):
    """Figs, brought back to bed. Each is a ball of gores with its eye open at one end."""
    rm = D.Room(w)
    w.part = "fig"
    n = 0
    for i, d in enumerate(W.fibonacci(420)):
        h = d @ Y
        size = 78 + 16 * math.sin(i * 1.7)
        c = d * 955
        if not -0.52 < h < -0.02 or d @ Z > 0.80 or (i * 7) % 5 > 2 or not rm.free(c, size + 2, 12):
            continue
        g = W.unit(-d + Y * 0.8 + X * 0.6 * math.sin(i))
        for r in range(6):
            t = math.pi * (r + 1) / 7.2
            m = max(6, int(2 * math.pi * size * math.sin(t) / 38))
            u, v = W.tangent_pair(g)
            for k in range(m):
                a = 2 * math.pi * (k + 0.5 * (r % 2)) / m
                o = g * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t)
                z = -u * math.sin(a) + v * math.cos(a)
                w.plate(c + o * size, o, z, (size * 0.40, 22, 2 * math.pi * size * math.sin(t) / m * 0.86), W.BLUE if r == 0 else SKIN)
        rm.see()
        n += 1
        if n >= 20:
            break


def build(w):
    ape(w)
    nest(w)
    supper(w)
    B.first(w, "eye", "nostril", "muzzle", "lid", "forehead", "cheek", "fringe", "hand", "foot", "brow", "ear", "beard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(330, 190, 1090).tolist(), "target": at(0, 60, -120).tolist(), "fov": 100},
    "face": {"pos": at(110, 470, 420).tolist(), "target": at(0, 660, -200).tolist(), "fov": 88},
    "side": {"pos": at(1080, 280, 130).tolist(), "target": at(0, 0, -120).tolist(), "fov": 100},
    "under": {"pos": at(-420, -120, 1000).tolist(), "target": at(0, -220, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Rafflesia", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JugVine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Draco", "Mass"), ("SugarGlider", "Time"), ("LeafInsect", "Space"), ("Butterfly", "Charge"))]
HIVES = []
