"""The fair at night: four big wheels, four helter-skelters with a slide that winds down each, and bunting from top to top.

A wheel is two rims, spokes laced between them, and sixteen cabins that hang level whatever the wheel is doing. A helter-skelter is a
hollow tower in stripes with one long chute round it, wide enough to fly, that runs out in a curl on the ground.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "fairground"
SEED = 521
NAME = "Night at the Fair"
DESCRIPTION = "Four big wheels turn over a fair that goes right round the world. Fly between the rims past every cabin, ride a helter-skelter from the flag to the ground, and climb back up inside the tower."
ORIGIN = {
    "maker": "a colony that carries its young round and round to look at the view",
    "today": "a colony's members stay where they were laid (ECOSYSTEM 41.3.3)",
    "needs": "a hub that turns, and passengers that keep themselves upright",
}
D4 = [W.unit(v) for v in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]
F = W.frame([0.18, 0.92, 0.34], [0.96, -0.08, -0.26])
WHEELS = [F @ d for d in D4]
TOWERS = [-(F @ d) for d in D4]
HUB, RIM = 792.0, 262.0


def wframe(k):
    d = WHEELS[k]
    a, b = W.tangent_pair(d)
    e = 0.5 + 1.1 * k
    x = a * math.cos(e) + b * math.sin(e)                        # the wheel turns in the plane of d and x, about y
    return d, x, np.cross(d, x)


WHEEL, TOWER, SLIDE = W.TEAMS                                    # one colour to a kind of thing, so each ride is read at once


def wheel(w, k):
    d, x, y = wframe(k)
    A, B, C = WHEEL, WHEEL, WHEEL
    o = d * HUB
    turn = 0.13 * k

    def at(e, r, s=0.0):
        return o + (x * math.cos(e) + d * math.sin(e)) * r + y * s
    w.part = "rim"
    n = 32
    for s in (-1, 1):
        for r, wide, tm in ((RIM, 26, A), (RIM - 58, 13, W.BLUE)):
            for i in range(n):
                e = math.tau * (i + 0.5) / n + turn
                v = x * math.cos(e) + d * math.sin(e)
                w.plate(at(e, r, s * 46), y, np.cross(y, v), (wide, 9, 2 * r * math.tan(math.pi / n) * 0.95), tm)
        w.part = "lace"
        for i in range(n):                                       # a zigzag between the rims
            e0, e1 = math.tau * i / n + turn, math.tau * (i + 1) / n + turn
            p0, p1 = (at(e0, RIM - 13, s * 46), at(e1, RIM - 52, s * 46)) if i % 2 else (at(e0, RIM - 52, s * 46), at(e1, RIM - 13, s * 46))
            w.plate((p0 + p1) / 2, y, p1 - p0, (6, 6, np.linalg.norm(p1 - p0) * 0.86), C)
        w.part = "spoke"
        for i in range(16):
            e = math.tau * i / 16 + turn
            v = x * math.cos(e) + d * math.sin(e)
            for q in range(3):
                r0, r1 = 40 + (RIM - 104) * q / 3, 40 + (RIM - 104) * (q + 1) / 3
                w.plate(at(e, (r0 + r1) / 2, s * (30 + 14 * (q + 0.5) / 3)), y, v, (8, 7, (r1 - r0) * 0.94), W.BLUE if i % 2 else A)
        w.part = "rim"
    w.part = "hub"
    for q, (r, wide, tm) in enumerate(((36, 100, B), (22, 128, C))):
        m = 12 - 4 * q
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            v = x * math.cos(e) + d * math.sin(e)
            w.plate(at(e, r), v, y, (2 * r * math.tan(math.pi / m) * 0.92, 8, wide), tm)
    for i in range(16):                                          # cabins: a floor, sides, a roof, hung from a bar and always level
        e = math.tau * (i + 0.5) / 16 + turn
        p = at(e, RIM + 2)
        w.part = "bar"
        w.plate(p, d, y, (7, 7, 84), W.BLUE)
        w.part = "cabin"
        tm = TOWER
        c = p - d * 38
        up = d
        w.plate(c + up * 24, up, x, (56, 6, 60), tm)
        w.plate(c - up * 22, up, x, (46, 6, 50), tm)
        for s in (-1, 1):
            w.plate(c - up * 9 + x * s * 26, x, y, (22, 6, 46), tm)
            w.plate(c - up * 9 + y * s * 24, y, x, (22, 6, 44), W.BLUE)
            for t in (-1, 1):
                w.plate(c + up * 12 + x * s * 26 + y * t * 21, x, up, (6, 6, 18), W.BLUE)
    w.part = "stand"                                             # legs in an A on either side, down to the ground
    for s in (-1, 1):
        for t in (-1, 1):
            p0, p1 = o + y * s * 74, d * 466 + y * s * 108 + x * t * 168
            w.rod([p0 + x * t * 16, p1], 20, 14, 42, C)
        w.plate(o + y * s * 72, y, d, (54, 12, 54), B)
        for z in (0.40, 0.72):
            c = o + (d * 466 - o) * z + y * s * (74 + 34 * z)
            w.plate(c, y, x, (14, 9, 2 * (16 + 152 * z) * 0.93), B)
    w.sow(d * 460 + y * 190, d, W.BED)
    w.sow(d * 460 - y * 190, d, W.WATER)
    w.sow(o + y * 88 - d * 60, y, W.LEDGE)


def skelter(w, k):
    d = TOWERS[k]
    a, b = W.tangent_pair(d)
    A, B, C = TOWER, SLIDE, SLIDE
    z0, z1 = 456.0, 960.0

    def rad(z):
        return 92 - 38 * (z - z0) / (z1 - z0)
    w.part = "tower"
    rows, m = 13, 12
    for q in range(rows):
        z = z0 + (z1 - z0) * (q + 0.5) / rows
        for i in range(m):
            if (q == 0 and i % 6 == 0) or (i * 5 + q * 3) % 17 == 0:
                continue                                         # doors, and windows
            e = math.tau * (i + 0.5) / m
            v = a * math.cos(e) + b * math.sin(e)
            stripe = (i + q) % 4 < 2                             # a barber's pole
            w.plate(d * z + v * rad(z), W.unit(v + d * 0.07), d, (2 * rad(z) * math.tan(math.pi / m) * 0.94, 7, (z1 - z0) / rows * 0.94), A if stripe else W.BLUE)
    w.part = "roof"
    for q, (r0, h0, r1, h1, mm) in enumerate(((86, 18, 52, 62, 12), (52, 62, 14, 118, 8))):
        for i in range(mm):
            e = math.tau * (i + 0.5) / mm
            v = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = v * (r1 - r0) + d * (h1 - h0)
            w.plate(d * (z1 + (h0 + h1) / 2) + v * (r0 + r1) / 2, np.cross(t, go), go, ((r0 + r1) * math.tan(math.pi / mm) * 0.90, 7, np.linalg.norm(go) * 0.95), W.BLUE if i % 2 else C)
    w.part = "flag"
    w.rod([d * (z1 + 120), d * (z1 + 188)], 6, 6, 34, W.BLUE)
    for q in range(3):
        w.plate(d * (z1 + 172) + a * (14 + 18 * q), b, a, (28 - 8 * q, 5, 17), C)
    w.part = "slide"                                             # the chute: a floor and two rails, four turns and a curl
    turns, n = 3.6, 118
    pts = []
    for i in range(n + 1):
        f = i / n
        e = math.tau * turns * f + 0.6 * k
        z = z1 - 18 + (z0 + 14 - z1 + 18) * f
        r = rad(z) + 40 + 74 * max(0, (f - 0.86) / 0.14) ** 1.6
        pts.append(d * z + (a * math.cos(e) + b * math.sin(e)) * r)
    for i in range(n):
        c, t = (pts[i] + pts[i + 1]) / 2, pts[i + 1] - pts[i]
        L = np.linalg.norm(t)
        v = W.unit(c - d * (c @ d))
        up = W.unit(np.cross(v, t))
        up = up if up @ d > 0 else -up
        up = W.unit(up - v * 0.22)
        side = W.unit(np.cross(t, up))
        w.plate(c, up, t, (54, 6, L * 0.95), C)
        for s in (-1, 1):
            w.plate(c + side * s * 30 + up * 9, side, t, (22, 6, L * 0.95), B)
    w.sow(d * (z1 + 40) + a * 60, a, W.CLIMB)
    w.sow(d * 460 + b * 235, d, W.BED)
    w.sow(d * (z1 + 118), d, W.BASKET)


def bunting(w):
    """Strings of flags from each tower's top to the hubs of the wheels round it, sagging on the way."""
    room = detail.Room(w)
    for k, t in enumerate(TOWERS):
        for j, h in enumerate(WHEELS):
            if t @ h < 0:
                continue
            d, x, y = wframe(j)
            s = 1 if (t @ y) > 0 else -1
            p0, p1 = t * 1052, h * HUB + y * s * 82
            n = round(np.linalg.norm(p1 - p0) / 36)

            def on(f):
                q = p0 + (p1 - p0) * f
                r = (1 - f) * 1052 + f * np.linalg.norm(p1)
                return W.unit(q) * (r - 95 * math.sin(math.pi * f))
            for i in range(n):
                a, b = on(i / n), on((i + 1) / n)
                c, go = (a + b) / 2, b - a
                up = W.unit(c)
                side = W.unit(np.cross(go, up))
                if not room.free(c, 24, 3):
                    continue
                w.part = "string"
                w.plate(c, up, go, (4, 4, np.linalg.norm(go) * 0.95), W.BLUE)
                w.part = "bunting"
                tm = W.TEAMS[(i + k) % 3]
                g = W.unit(go)
                w.plate(c - up * 11, side, g, (15, 4, 25), tm)
                w.plate(c - up * 25, side, g, (11, 4, 13), tm)


def ground(w):
    """Duckboards laid in long curves between the rides, with stalls under striped awnings beside them."""
    room = detail.Room(w)
    S = np.array(WHEELS + TOWERS)
    w.part = "board"
    for k in range(8):
        for q in range(k + 1, 8):
            if not 0.2 < S[k] @ S[q] < 0.5:
                continue
            g = math.acos(S[k] @ S[q])
            side = W.unit(np.cross(S[k], S[q]))
            n = round(g * 455 / 24)
            for i in range(n):
                f = (i + 0.5) / n
                c = W.unit((S[k] * math.sin((1 - f) * g) + S[q] * math.sin(f * g)) / math.sin(g))
                if room.free(c * 453, 16, 1):
                    w.plate(c * 453, c, side, (19, 6, 74), W.BLUE if i % 2 else TOWER)
    room.see()
    n = 0
    for i, c in enumerate(W.fibonacci(130)):
        if n >= 26 or not room.free(c * 492, 50, 4):
            continue
        a, b = W.tangent_pair(c)
        A, B = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        w.part = "stall"
        for s in (-1, 1):
            for t in (-1, 1):
                w.plate(c * 483 + a * s * 31 + b * t * 24, a, c, (7, 7, 52), W.BLUE)
        w.plate(c * 473 + b * 24, b, a, (22, 6, 54), B)
        for j in range(4):
            for s in (-1, 1):
                w.plate(c * 519 + a * (j - 1.5) * 18 + b * s * 17, W.unit(c + b * s * 0.7), W.unit(b * s - c * 0.7), (16.5, 5, 38), A if j % 2 else B)
        n += 1
        room.see()


def fireworks(w):
    """Ten o'clock. The last night always ends the same way."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 360)
    for k, p in enumerate(e.places(24, 125, 300, low=700)):
        size = min(205, 1.05 * float(e.clear(p)[0]))
        w.part = "firework"
        setting.burst(w, p, size, W.TEAMS[k % 3], W.BLUE, 22 if size < 150 else 32)


def build(w):
    for k in range(4):
        wheel(w, k)
        skelter(w, k)
    bunting(w)
    fireworks(w)
    ground(w)


def shot(k, px, py, pz, tx, ty, tz, fov=86):
    d, x, y = wframe(k)
    q = lambda u, v, z: d * z + x * u + y * v
    return {"pos": q(px, py, pz).tolist(), "target": q(tx, ty, tz).tolist(), "fov": fov, "up": d.tolist()}


def tower_shot(k, out, z, tz, fov=80):
    d = TOWERS[k]
    a, _ = W.tangent_pair(d)
    return {"pos": (d * z + a * out).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "wheel": shot(0, 260, 560, 760, 0, 0, 780, 72),
    "between": shot(1, 226, 0, 760, 120, 0, 990, 100),
    "slide": tower_shot(2, 330, 800, 720),
    "tower": tower_shot(0, 460, 900, 760, 72),
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Onestickplease", "cytoplasm": ("Parade", "even"), "sky": "Howmuchisthebigone"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4), ("Hare", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
