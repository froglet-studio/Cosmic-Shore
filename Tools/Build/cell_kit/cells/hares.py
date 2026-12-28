"""Two hares on their hind legs, boxing over the core at the top of a field of young wheat.

They are the same animal drawn twice, in the two colours that are against each other: one leans in and lands it, one leans back.
Three more have stopped at the edge of the field to see how it comes out.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hares"
SEED = 359
NAME = "Mad in March"
DESCRIPTION = "Two hares are up on their hind legs, boxing over the core. Fly between their raised paws while the fur comes off, up one pair of long ears and down the other, and low along the rows of new wheat."
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Itiscoming", "cytoplasm": ("Lawn", "clumps"), "sky": "Hewastoldawallaby"}
ORIGIN = {
    "maker": "two living hares, on the first warm morning of the year",
    "today": "creatures of two teams meet and one eats the other, or they pass",
    "needs": "a bout: two of a kind and a size that rise up, trade blows over a core and part, with fur lost and nobody eaten",
}
Y = W.unit(np.array([-0.05, 0.99, 0.07]))
Z = W.unit(np.array([0.30, 0.0, 0.95]) - Y * (np.array([0.30, 0.0, 0.95]) @ Y))        # toward the open side
X = np.cross(Y, Z)
ONE, OTHER, FIELD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def ear(w, P, face, wide, dom):
    """A long leaf of an ear, two halves folded along the middle, dark at the tip."""
    walk = W.resample(B.bezier(P, 60), 42)
    n = len(walk) - 1
    for i in range(n):
        t = (i + 0.5) / n
        g = W.unit(walk[i + 1] - walk[i])
        o = W.unit(face - g * (face @ g))
        s = np.cross(g, o)
        wd = wide * (0.50 + 0.62 * math.sin(math.pi * min(1.0, 0.10 + 0.84 * t)))
        for q in (-1, 1):
            w.plate((walk[i] + walk[i + 1]) / 2 + s * q * wd * 0.27 + o * 9, W.unit(o - s * q * 0.55), g, (wd * 0.52, 14, 37), W.BLUE if t > 0.80 else dom)


def paw(w, p, go, up, dom, size=1.0):
    go = W.unit(go)
    up = W.unit(up - go * (up @ go))
    s = np.cross(go, up)
    for k in range(4):
        q = (k - 1.5) * 31 * size
        w.rod([hold(p + s * q + go * L * size - up * 0.0016 * L * L) for L in (0, 33, 66, 96)], 28 * size, 40 * size, 30 * size, W.BLUE if k in (1, 2) else dom, normal=up, taper=lambda t: 1.08 - 0.32 * t)


def boxer(w, m, dom, lean):
    """One of the two. `m` is its side of the core, `lean` is 1 for the one landing the blow and 0 for the one taking it."""
    a = lambda x, y, z=0.0: at(m * x, y, z)
    lo = lambda P: np.array([hold(p, 560) for p in P])

    def fur(part, body, rows, pane, long=1.5, along=1, out=0.2, seed=1):
        w.part = part
        B.tufts(w, body, rows, pane, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 10 == 0 else dom, along=along, out=out, long=long, thick=11, seed=seed)
    trunk = B.Body(B.path(lo(B.bezier([a(400, -830), a(700, -800), a(800, -380), a(780 - 30 * lean, -60), a(740 - 30 * lean, 250)], 60))),
                   [(0, 110), (0.22, 196), (0.5, 142), (0.78, 146), (1, 88)], [(0, 100), (0.22, 176), (0.5, 132), (0.78, 146), (1, 88)])
    look = W.unit(a(-1, -0.10 - 0.16 * lean if lean else 0.16))
    up = W.unit(Y - look * (Y @ look))
    c = a(730 - 34 * lean, 405)
    skull = B.Body(B.path([c - look * 135, c, c + look * 190], 20), [(0, 92), (0.4, 140), (1, 66)], [(0, 100), (0.4, 150), (1, 78)], back=up)
    for q in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.46, q * 1.18, 8), skull.out(0.46, q * 1.18)
        w.plate(p + o * 12, o, up, (36, 14, 36), W.BLUE)
        w.ring(p + o * 5, o, 41, 22, 15, 11, FIELD, face="axis")
        w.part = "ear"
        r0 = skull.at(0.12, q * 0.62, 6)
        if lean:                                                           # up, and bent a little by the swing
            P = [r0, r0 + up * 170 + a(50, 0, q * 40), a(760, 760, q * 120), a(560, 960, q * 165)]
        else:                                                              # laid back out of harm's way
            P = [r0, r0 + up * 90 + a(90, 20, q * 50), a(990, 560, q * 150), a(1070, 190, q * 190)]
        ear(w, np.array([hold(p, 480, 1080) for p in P]), Z * q * 0.8 - a(1, 0) * (0.6 if lean else 0.0) + (Y if not lean else 0) * 0.6, 150, dom)
        w.part = "cheek"
        for i in range(3):
            for k in range(3):
                p = skull.at(0.72 + 0.09 * i, q * (1.0 + 0.42 * k), 12)
                w.plate(p, skull.out(0.72 + 0.09 * i, q * (1.0 + 0.42 * k)), look, (30, 13, 27), dom)
        w.part = "whisker"
        for k in range(3):
            r1 = skull.at(0.92, q * (1.1 + 0.3 * k), 14)
            g = W.unit(Z * q + look * 0.25 + up * (0.35 - 0.35 * k))
            w.rod([r1 + g * L - up * 0.0011 * L * L for L in np.linspace(12, 190, 5)], 9, 9, 40, W.BLUE, normal=up)
    w.part = "nose"
    tip = c + look * 202
    for q in (-1, 1):
        w.plate(tip + Z * q * 19 + up * 18, W.unit(look + Z * q * 0.4 + up * 0.3), up, (32, 18, 26), W.BLUE)
    w.part = "tooth"
    for q in (-1, 1):
        w.plate(tip + Z * q * 11 - up * 34 - look * 8, look, up, (17, 12, 44), W.BLUE)
    fur("head", skull, 9, 29, long=1.4, along=-1, out=0.14)
    fur("pelt", trunk, 25, 36, long=1.6, along=-1, out=0.18, seed=3)
    # the arms: one thrown over the top of the core, one held back
    if lean:
        arms = ((-1, [a(690, 60, -110), a(600, 520, -290), a(380, 690, -190), a(100, 700, -40)], a(-1, 0.05, 0.1)),
                (1, [a(720, -40, 110), a(640, -240, 290), a(480, -130, 390), a(410, 60, 350)], a(-0.45, 0.88, -0.1)))
    else:
        arms = ((1, [a(750, -40, 110), a(680, -180, 310), a(540, -20, 420), a(450, 150, 360)], a(-0.3, 0.95, -0.1)),
                (-1, [a(730, 60, -110), a(660, 520, -290), a(440, 690, -230), a(180, 700, -90)], a(-1, 0.15, 0.1)))
    for q, P, go in arms:
        arm = B.Body(B.path(lo(B.bezier(P, 40))), [(0, 92), (0.4, 62), (1, 48)])
        fur("arm", arm, 14, 29, long=1.5, seed=7 + q)
        w.part = "paw"
        paw(w, arm.path(1.0), go, arm.path(1.0), dom, 1.12)
    for q in (-1, 1):
        zz = q * (165 if (q > 0) == bool(lean) else 215)
        thigh = B.Body(B.path(np.array([hold(p, 640, 1010) for p in B.bezier([a(720, -560, q * 130), a(520, -560, zz + q * 60), a(560, -800, zz + q * 50), a(740, -760, zz)], 40)])), [(0, 120), (0.4, 142), (0.8, 84), (1, 54)])
        fur("thigh", thigh, 13, 34, long=1.5, seed=11 + q)
        w.part = "foot"                                                    # the long hind foot, flat on the field
        for k in range(4):
            r0 = (k - 1.5) * 33
            w.rod([hold(a(730 - L, -1000, zz + r0), 560, 1088) for L in np.linspace(0, 400, 11)], 30, 46, 36, W.BLUE if k in (1, 2) else dom, normal=W.unit, taper=lambda t: 1.0 - 0.10 * t)
    w.part = "scut"
    p = a(880, -560)
    for k, d in enumerate(W.fibonacci(26)):
        if d @ W.unit(at(m * 1, 0.1, 0)) > 0.15 and np.linalg.norm(p + d * 78) < 1140:
            w.rod([p + d * L for L in (22, 58)], 30, 24, 32, W.BLUE, normal=np.cross(d, Y))
    w.sow(trunk.at(0.5, 0, 16), trunk.out(0.5, 0), W.CLIMB)


def onlooker(w, d, size, dom):
    """A hare sitting up at the edge of the field: an egg of a body, a head, and two ears."""
    y = W.unit(Y * 0.94 - d * 0.34)
    z = W.unit(-d - y * (-d @ y))
    x = np.cross(y, z)
    o = d * 985 - y * 120
    p = lambda a, b, c: o + (x * a + y * b + z * c) * size
    k = size
    f = lambda s, g, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else dom
    trunk = B.Body(B.path(B.bezier([p(0, 60, -200), p(0, 260, -230), p(0, 440, -40), p(0, 560, 40)], 30)), [(0, 130 * k), (0.35, 190 * k), (0.8, 124 * k), (1, 84 * k)], back=-z)
    c = p(0, 660, 90)
    g = W.unit(z - y * 0.1)
    skull = B.Body(B.path([c - g * 95 * k, c, c + g * 135 * k], 20), [(0, 72 * k), (0.4, 108 * k), (1, 56 * k)], back=y)
    for m in (-1, 1):
        w.part = "small eye"
        q, n = skull.at(0.48, m * 1.1, 6), skull.out(0.48, m * 1.1)
        w.ring(q + n * 3, n, 20 * k + 4, 15, 10, 7, W.BLUE, face="axis")
        w.part = "small ear"
        r0 = skull.at(0.15, m * 0.6, 4)
        ear(w, np.array([r0, r0 + y * 170 * k + x * m * 20 * k, r0 + y * 330 * k + x * m * 60 * k - z * 30 * k, r0 + y * 460 * k + x * m * 70 * k]), z, 130 * k, dom)
        w.part = "small leg"
        fore = B.Body(B.path(B.bezier([p(m * 80, 470, 60), p(m * 95, 300, 140), p(m * 80, 60, 150)], 20)), [(0, 66 * k), (1, 34 * k)])
        B.tufts(w, fore, 8, 24, f, along=1, long=1.5, thick=8)
        haunch = B.Body(B.path(B.bezier([p(m * 130, 240, -200), p(m * 200, 260, -40), p(m * 170, 60, 60)], 20)), [(0, 100 * k), (0.5, 116 * k), (1, 46 * k)])
        B.tufts(w, haunch, 6, 28, f, along=1, long=1.5, thick=8)
    w.part = "small hare"
    B.tufts(w, skull, 6, 24, f, along=-1, long=1.4, thick=8)
    B.tufts(w, trunk, 11, 30, f, along=-1, long=1.6, thick=8)


def wheat(w):
    """The field: drilled in rows, each plant five blades that have only just started to bend."""
    rm = D.Room(w)
    c = -Y
    n = 0
    for i in range(-8, 9):
        for k in range(-9, 10):
            a, b = k * 0.125 + 0.02 * math.sin(5 * i), i * 0.148
            d = W.unit(c + X * math.tan(max(-1.25, min(1.25, a))) + Z * math.tan(max(-1.25, min(1.25, b))))
            if d @ c < 0.40:
                continue
            root = d * 1134
            tall = 128 + 30 * math.sin(i * 2.3 + k * 1.7)
            if not rm.free(root - d * 40, 34, 3):
                continue
            w.part = "wheat"
            for q in range(4):
                t = 2 * math.pi * (q + 0.37 * (i + k)) / 4
                s = W.unit(X * math.cos(t) + Z * math.sin(t) - d * ((X * math.cos(t) + Z * math.sin(t)) @ d))
                P = [root - d * L + s * (10 + 0.0030 * L * L) for L in np.linspace(4, tall * (1 - 0.12 * q), 5)]
                if all(rm.free(p, 10, 3) for p in P[1:]):
                    w.rod(P, 34, 15, tall / 4.6, W.BLUE if (i + 3 * k + q) % 13 == 0 else FIELD, normal=s, taper=lambda t: 1.15 - 0.75 * t)
            if n % 34 == 0:
                w.sow(root - d * 14, -d, W.CLIMB)
            n += 1


def flying(w):
    """What comes off: tufts of both, thrown out in a spray from where the paws met."""
    rm = D.Room(w)
    w.part = "tuft"
    hub = at(0, 760, 0)
    for k, d in enumerate(W.fibonacci(110)):
        r = 120 + 230 * ((k * 0.618) % 1)
        p = hub + (d - Y * 0.10) * np.array([1.0, 1.0, 1.0]) * r
        if not (480 < np.linalg.norm(p) < 1130) or not rm.free(p, 30, 8):
            continue
        g = W.unit(d + np.cross(d, Y) * 0.8)
        s = W.unit(np.cross(g, d + Y * 0.3))
        for q in (-1, 0, 1):
            w.plate(p + s * q * 13, np.cross(g, s), W.unit(g + s * q * 0.35), (10, 9, 46 - 8 * abs(q)), ONE if k % 2 else OTHER)
        rm.see()


def build(w):
    boxer(w, 1, ONE, 1)
    boxer(w, -1, OTHER, 0)
    for (x, y, z), size, dom in (((-0.42, -0.12, -0.90), 0.50, ONE), ((0.10, -0.20, -0.97), 0.42, OTHER), ((0.52, -0.08, -0.85), 0.46, ONE)):
        onlooker(w, W.unit(at(x, y, z)), size, dom)
    wheat(w)
    flying(w)
    B.first(w, "eye", "nose", "tooth", "ear", "paw", "foot", "cheek", "whisker", "small eye", "small ear", "head", "arm")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1110).tolist(), "target": at(0, 20, 0).tolist(), "fov": 104},
    "blow": {"pos": at(-40, 620, 640).tolist(), "target": at(120, 520, 0).tolist(), "fov": 100},
    "head": {"pos": at(330, 330, 760).tolist(), "target": at(640, 360, 0).tolist(), "fov": 84},
    "field": {"pos": at(-240, -560, 780).tolist(), "target": at(120, -60, -100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Space"), ("Grasshopper", "Charge"), ("Kestrel", "Time"), ("Bee", "Mass"))]
HIVES = []
