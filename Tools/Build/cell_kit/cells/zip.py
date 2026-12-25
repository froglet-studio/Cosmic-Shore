"""A coat for the whole world, with its zip half undone: teeth locked behind the slider, and the cloth falling open ahead of it.

A zip is two rows of the same tooth, set half a step apart. The slider bends them together on one side of itself and lets them go on the
other. The cloth is woven plaid, a stripe one way crossing a stripe the other, so the eye can follow how it folds.
"""
import math

import numpy as np

import land
import world as W

KEY = "zip"
SEED = 653
NAME = "Undone"
DESCRIPTION = "The world is wearing a plaid coat with the zip half down. Race the locked teeth to the slider, burst through the open side, and fly the warm dark between the coat and the core."
ORIGIN = {
    "maker": "two edges that each grew half of the same join, and something that runs along it",
    "today": "no creature closes a wound or a door (ECOSYSTEM 41.3)",
    "needs": "a runner that opens and closes what others have built",
}
G = W.frame([0.25, 0.35, 0.90], [0.9, -0.4, -0.1])            # columns: the zip starts at x, runs through y, and z is the side
COAT = 800.0
START, SLIDE, END = -0.35, 2.55, 5.55                            # angles along the zip: hem, slider, collar


def gape(t):
    """Half the opening, in radians, at an angle along the zip."""
    if t <= SLIDE:
        return 0.0
    f = min(1.0, (t - SLIDE) / (END - SLIDE))
    return 0.62 * math.sin(math.pi * 0.62 * f) ** 1.15


def cloth(t, x):
    """A place on the coat: t along the zip, x radians off to one side, measured from the edge of the cloth."""
    s = 1 if x >= 0 else -1
    g = gape(t)
    b = s * g + x * (1 - 0.30 * g)
    curl = 150 * g * math.exp(-abs(x) / 0.16)                    # the free edge folds back outward
    r = COAT + curl + 16 * math.sin(5 * t + 2.2 * x) * min(1, abs(x) * 3)
    d = G @ np.array([math.cos(b) * math.cos(t), math.cos(b) * math.sin(t), math.sin(b)])
    return d * r


def tile(w, t, x, dt, dx, thick, team, fill=0.92):
    p = cloth(t, x)
    along = cloth(t + dt / 2, x) - cloth(t - dt / 2, x)
    e = 1e-3 if abs(x) < dx / 2 else dx / 2
    over = cloth(t, x + math.copysign(e, x)) - cloth(t, x - math.copysign(min(e, abs(x) * 0.98), x))
    n = np.cross(along, over)
    n = n * math.copysign(1.0, n @ p)
    w.plate(p, n, along, (np.linalg.norm(over) * (dx / (e + min(e, abs(x) * 0.98))) * fill, thick, np.linalg.norm(along) * fill), team)
    return p, W.unit(n), W.unit(along)


def coat(w):
    w.part = "cloth"
    rows, dx = 17, 0.072
    for s in (-1, 1):
        for j in range(rows):
            x = s * (0.075 + dx * (j + 0.5))
            if abs(x) > 1.32:
                break
            m = max(20, round((END - START) * COAT * math.cos(min(1.3, abs(x))) / 58))
            dt = (END - START) / m
            for i in range(m):
                t = START + dt * (i + 0.5)
                lane = int((t - START) * 7.0)                    # plaid: a stripe along crossing a stripe over
                wide, high = lane % 4 == 1, j % 5 == 2
                team = W.TEAMS[2] if wide and high else W.TEAMS[1] if wide or high else W.TEAMS[0] if (lane + j) % 2 else W.BLUE
                if (lane % 4 == 3 and j % 5 == 4):
                    continue                                     # a dropped stitch, to look in by
                p, n, _a = tile(w, t, x, dt, dx, 6, team)
                if (7 * i + 5 * j) % 71 == 0:
                    w.sow(p + n * 6, n, (W.LEDGE, W.BASKET)[j % 2])
                if (5 * i + 3 * j) % 67 == 0:
                    w.sow(p - n * 6, -n, W.WATER)


def teeth(w):
    n = round((END - START) * COAT / 34)
    dt = (END - START) / n
    for s in (-1, 1):
        for i in range(n):
            t = START + dt * (i + (0.5 if s > 0 else 0.0) + 0.25)
            if abs(t - SLIDE) < 0.075:
                continue
            open_ = gape(t) > 0.012
            w.part = "tape"
            tile(w, t, s * 0.0605, dt, 0.024, 9, W.BLUE)
            w.part = "tooth"
            p = cloth(t, s * (0.016 if open_ else 0.0125))
            q = cloth(t, s * 0.06)
            along = W.unit(cloth(t + 0.01, s * 0.03) - cloth(t - 0.01, s * 0.03))
            up = W.unit(np.cross(along, q - p))
            up = up * math.copysign(1.0, up @ p)
            reach = W.unit(q - p)
            w.plate(p + reach * 8, up, reach, (13, 26, 38), W.TEAMS[2])
            w.plate(p - reach * 17, up, reach, (14, 34, 9), W.TEAMS[2])         # its head


def slider(w):
    p = cloth(SLIDE, 1e-4)
    d = W.unit(p)
    along = W.unit(cloth(SLIDE + 0.01, 1e-4) - cloth(SLIDE - 0.01, 1e-4))
    x = np.cross(d, along)
    w.part = "slider"
    for lift, team in ((40, W.TEAMS[1]), (-40, W.TEAMS[1])):
        for q in range(4):                                       # two plates, waisted at the closed end
            f = (q + 0.5) / 4
            half = 34 + 46 * f
            for s in (-1, 1):
                w.plate(p + d * lift + along * (150 * f - 75) + x * s * half * 0.52, d, along, (half * 0.98, 12, 35), team)
    for s in (-1, 1):
        w.plate(p + along * 58 + x * s * 12, W.unit(x * s - along * 0.4), along, (60, 8, 30), W.TEAMS[1])          # the wedge that parts the teeth
    # the pull: a loop on the slider's back, and a long tag on it
    for s in (-1, 1):
        w.plate(p + d * 66 + x * s * 20 - along * 10, x, d, (16, 10, 36), W.TEAMS[1])
    w.plate(p + d * 91 - along * 10, d, x, (16, 12, 52), W.TEAMS[1])
    way = W.unit(-along + 0.55 * d)
    n = np.cross(x, way)
    c = p + d * 100 - along * 22
    for q in range(7):
        for s in (-1, 1):
            w.plate(c + way * (18 + 30 * q) + x * s * 26, n, way, (18, 11, 28), W.TEAMS[0])
    for f in (0, 210):
        w.plate(c + way * f, n, x, (18, 11, 68), W.TEAMS[0])
    w.sow(c + way * 232, way, W.BASKET)


def buttons(w):
    """A row down each side of the coat, sewn on with a cross of thread, and a pocket below."""
    for s in (-1, 1):
        for k in range(6):
            t, x = START + 0.55 + 0.92 * k, s * 0.62
            p = cloth(t, x)
            u = W.unit(cloth(t + 0.01, x) - cloth(t - 0.01, x))
            n = W.unit(np.cross(u, cloth(t, x + 0.01) - p))
            n = n * math.copysign(1.0, n @ p)
            v = np.cross(n, u)
            c = p + n * 24
            w.part = "button"
            for R, m, z, wide in ((66, 14, 5, 20), (43, 9, 0, 22)):
                for i in range(m):
                    o = u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m)
                    w.plate(c + o * R + n * z, n, np.cross(n, o), (wide, 12, 2 * R * math.tan(math.pi / m) * 0.82), W.TEAMS[2 if R > 50 else 1])
            for q in (-1, 1):
                w.plate(c + n * (2 + 8 * (q > 0)), n, u + v * q, (9, 6, 46), W.BLUE)


def lining(w):
    """Under the coat the core has its own quilting: long seams from hem to collar with a puff between each two."""
    w.part = "quilt"
    H = np.stack([G[:, 0], G[:, 1], G[:, 2]], 1)
    rows = 21
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        m = max(5, round(math.tau * 460 * math.sin(b) / 60))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            d = H @ np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            go = W.unit(np.cross(H[:, 2], d))
            over = np.cross(d, go)
            if (i + j) % 3 == 2:
                continue
            w.plate(d * 458, W.unit(d + 0.25 * (1 if j % 2 else -1) * over), go, (46, 6, math.tau * 460 * math.sin(b) / m * 0.90), W.BLUE if (i + j) % 3 else W.TEAMS[j % 3])
            if (3 * i + 5 * j) % 29 == 0:
                w.sow(d * 465, d, (W.BED, W.CLIMB)[j % 2])


def build(w):
    slider(w)
    teeth(w)
    coat(w)
    buttons(w)
    lining(w)
    land.first(w, "slider", "tooth", "button")


def eye(t, b, r, t2, b2, r2, fov=86):
    at = lambda t, b, r: G @ np.array([math.cos(b) * math.cos(t), math.cos(b) * math.sin(t), math.sin(b)]) * r
    p = at(t, b, r)
    return {"pos": p.tolist(), "target": at(t2, b2, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "slider": eye(SLIDE - 0.42, 0.16, 1010, SLIDE, 0.0, 830),
    "locked": eye(1.2, 0.05, 880, 1.8, 0.0, 800),
    "open": eye(SLIDE + 0.75, 0.0, 1060, SLIDE + 0.25, 0.0, 760, 92),
    "inside": eye(1.5, -0.3, 620, 2.6, 0.05, 700, 96),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Feather", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Blowball", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 6), ("Beetle", "Mass", 5), ("Firefly", "Charge", 6), ("Hare", "Time", 4), ("Ram", "Mass", 3), ("Swallow", "Time", 4))]
HIVES = []
