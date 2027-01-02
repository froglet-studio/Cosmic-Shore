"""A bicycle race on a road that never ends: eight riderless machines, each tucked in behind the last.

One that rides close behind another works less than one alone, so the order keeps turning over and nobody leads for long. The road is one
closed ribbon that swings from side to side of the world, banked where it bends, and every machine leans with it.
"""
import math

import numpy as np

import land
import world as W

KEY = "peloton"
SEED = 811
NAME = "The Peloton"
DESCRIPTION = "Eight bicycles as tall as towers race round a road that never ends. Go through the wheels between the spokes, slip along under the crossbars, and take the bend with the pack."
ORIGIN = {
    "maker": "travellers that go in rows because the ones behind have it easier",
    "today": "a herd here keeps its shape but no place in it is better than another (ECOSYSTEM 41.3)",
    "needs": "shelter behind a neighbour, and a turn at the front",
}
G = W.frame([0.45, 0.35, 0.82], [0.85, 0.1, -0.5])
ROAD, HALF = 478.0, 168.0
R = 112.0                                                        # a wheel
BASE = 300.0                                                     # hub to hub


def way(t):
    """(up, ahead, to the left) on the road at the turn t. It swings three times across the middle of the world."""
    def p(s):
        z = 0.42 * math.sin(3 * s)
        return W.unit(G @ np.array([math.cos(s), math.sin(s), z]))
    d = p(t)
    f = W.unit(p(t + 0.004) - p(t - 0.004))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def bank(t):
    return 0.20 * math.sin(3 * t)


def deck(t, off, up=0.0):
    """A place on the road: off to the left of the middle and up from the deck, with the bank in it."""
    d, f, s = way(t)
    b = bank(t)
    side, high = s * math.cos(b) + d * math.sin(b), d * math.cos(b) - s * math.sin(b)
    c = d * (ROAD + abs(math.sin(b)) * HALF)
    # follow the ball sideways, or the edge of the road would stand off it
    return c + side * off + high * up - d * (off * off / (2 * ROAD)) * 0.9, f, side, high


def bike(w, t, off, team, trim, steer, phase):
    span = BASE / (ROAD + R)
    a, fa, _s, _u = deck(t - span / 2, off, R + 13)
    b, fb, _s, _u = deck(t + span / 2, off, R + 13)
    f = W.unit(b - a)
    _c, _f, _s, up = deck(t, off)
    up = W.unit(up - f * (up @ f))
    s = np.cross(up, f)
    fw = W.unit(f + s * steer)
    sw = np.cross(up, fw)
    for hub, ff, ss, ph in ((a, f, s, phase), (b, fw, sw, phase + 0.2)):
        w.part = "tyre"
        m = 26
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = ff * math.cos(e) + up * math.sin(e)
            w.plate(hub + o * R, o, np.cross(ss, o), (20, 13, 2 * R * math.tan(math.pi / m) * 0.93), trim if i % 13 else W.BLUE)
        w.part = "spoke"
        for i in range(10):
            e = math.tau * i / 10 + ph
            o = ff * math.cos(e) + up * math.sin(e)
            w.plate(hub + o * 61, ss, o, (7, 5, 74), W.BLUE)
        w.part = "hub"
        w.plate(hub, ss, up, (22, 18, 22), team)
    crank = a + f * BASE * 0.43 - up * 13
    seat = crank + up * 168 - f * 54
    lug = seat - (seat - crank) * 0.16
    head = b + up * 154 - f * 54
    low = b + up * 122 - f * 43
    w.part = "frame"
    for p, q, k in ((crank, lug, 20), (lug, head - up * 4, 20), (crank, low, 23)):
        g = W.unit(q - p)
        w.rod([p + g * 13, q - g * 11], k, 16, 42, team, normal=lambda _c: s)
    for g in (-1, 1):                                            # the stays and the fork pass either side of a wheel
        out = s * g * 18
        w.rod([crank + out - f * 14, a + out], 7, 8, 40, team, normal=lambda _c: s)
        w.rod([lug + s * g * 13 - f * 8, a + out + up * 11], 7, 8, 40, team, normal=lambda _c: s)
        w.rod([low + sw * g * 18 - up * 4, b + sw * g * 18], 8, 9, 40, trim, normal=lambda _c: sw)
    w.rod([low + up * 3, head + up * 26], 17, 17, 34, trim, normal=lambda _c: s)
    w.part = "bars"
    bar = head + up * 36 + fw * 16
    w.rod([bar - sw * 58, bar + sw * 58], 10, 10, 32, trim, normal=lambda _c: up)
    for g in (-1, 1):                                            # the drops
        q = bar + sw * g * 65
        w.rod(np.array([q, q + fw * 26 - up * 8, q + fw * 28 - up * 32, q + fw * 4 - up * 42]), 9, 9, 22, trim, normal=lambda _c: sw)
    w.part = "saddle"
    w.plate(seat + up * 17 + f * 6, up, f, (20, 11, 60), team)
    w.plate(seat + up * 17 - f * 40, up, f, (42, 11, 30), team)
    w.plate(seat + up * 3, s, up, (10, 10, 16), W.BLUE)
    w.part = "chain"
    x = s * -29
    for i in range(8):                                           # the ring of the chain set, its cranks, pedals, and the chain
        e = math.tau * (i + 0.5) / 8
        o = f * math.cos(e) + up * math.sin(e)
        w.plate(crank + x + o * 32, o, np.cross(s, o), (7, 7, 25), trim)
    for g, z in ((1, 30), (-1, 12)):
        w.rod([crank + x + up * g * 34, a + x + up * g * z * 0.7], 5, 5, 26, W.BLUE, normal=lambda _c: s)
    e = 2.3 * phase
    for g in (-1, 1):
        o = (f * math.cos(e) + up * math.sin(e)) * g
        c = crank - s * g * 42
        w.plate(c + o * 27, s, o, (10, 7, 52), W.BLUE)
        w.plate(c + o * 56 - s * g * 15, np.cross(s, o), s, (17, 8, 24), team)


def road(w):
    w.part = "road"
    n = 118
    lanes = 7
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        a, b = deck(t - math.pi / n, 0)[0], deck(t + math.pi / n, 0)[0]
        L = np.linalg.norm(b - a)
        for k in range(lanes):
            off = (k - (lanes - 1) / 2) * 2 * HALF / lanes
            c, f, side, high = deck(t, off)
            # a lane on the inside of a bend is shorter
            p, q = deck(t - math.pi / n, off)[0], deck(t + math.pi / n, off)[0]
            tilt = W.unit(high + side * off / ROAD * 0.9)
            line = k in (2, 4) and i % 2
            w.plate(c, tilt, q - p, (2 * HALF / lanes * 0.92, 8, np.linalg.norm(q - p) * 0.92), W.TEAMS[(i // 6) % 3] if k in (0, lanes - 1) else W.TEAMS[1] if line and k == 2 else W.BLUE)
        if i % 2 == 0:                                           # the barrier along each side
            for g in (-1, 1):
                c, f, side, high = deck(t, g * (HALF + 14))
                w.part = "fence"
                w.plate(c + high * 33, side, f, (9, 7, L * 1.8), W.TEAMS[(i // 12) % 3])
                w.plate(c + high * 14, side, high, (9, 7, 26), W.BLUE)
                w.part = "road"
                if i % 10 == 0:
                    e = W.unit(c + side * g * 46)
                    w.sow(e * 456, e, (W.BED, W.CLIMB, W.LEDGE)[(i // 10) % 3])


def gantry(w, t, k):
    """An arch over the road, a chequer on the first and a banner on the rest."""
    c, f, side, high = deck(t, 0)
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "gantry"
    foot = [deck(t, g * (HALF + 34))[0] - high * 24 for g in (-1, 1)]
    for p in foot:
        for g in (-1, 1):
            w.rod([p + f * g * 15, p + high * 350 + f * g * 15], 11, 11, 54, team, normal=lambda _c: f)
        for h in range(6):
            w.plate(p + high * (36 + 56 * h), high, f, (9, 8, 18), trim)
    a, b = foot[0] + high * 330, foot[1] + high * 330
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    rows, cols = 3, 18
    for i in range(cols):
        for j in range(rows):
            if k == 0 and (i + j) % 2:
                continue
            lift = 26 * math.sin(math.pi * (i + 0.5) / cols)
            w.plate(a + g * L * (i + 0.5) / cols + high * (lift + 23 * j - 24), f, g, (20, 7, L / cols * 0.9), W.BLUE if k and j == 1 else team if k else W.TEAMS[(i // 6) % 3])
    w.sow((a + b) / 2 + high * 74, high, W.BASKET)


def moor(w):
    """Open country beside the road, in low rows that follow it."""
    w.part = "field"
    ts = np.linspace(0, math.tau, 240, endpoint=False)
    line = np.array([way(t)[0] for t in ts])
    for p in W.fibonacci(620):
        near = math.acos(np.clip((line @ p).max(), -1, 1)) * ROAD
        if near < HALF + 34:
            continue
        i = int((line @ p).argmax())
        f = way(ts[i])[1]
        g = W.unit(f - p * (f @ p))
        w.plate(p * 451, p, g, (31, 6, 52), W.BLUE)
        if int(p[0] * 9000) % 13 == 0:
            w.sow(p * 457, p, W.WATER)


def build(w):
    road(w)
    for k in range(3):
        gantry(w, 0.35 + math.tau * k / 3, k)
    for i in range(8):
        t = 0.05 + (0.62, 1.30, 1.98, 2.78, 3.42, 4.12, 4.90, 5.62)[i]
        bike(w, t, (78, -70, 30, -90, 74, -30, 88, -74)[i], W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3], 0.10 * math.cos(3 * t), 0.7 * i)
    moor(w)
    land.first(w, "chain", "bars", "saddle", "frame", "hub", "spoke", "tyre", "gantry")


def by(t, off, up, t2, off2, up2, fov=92):
    p, _f, _s, high = deck(t, off, up)
    return {"pos": p.tolist(), "target": deck(t2, off2, up2)[0].tolist(), "fov": fov, "up": high.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "side": by(1.33, 420, 200, 1.35, -70, 130, 84),
    "pack": by(0.34, -40, 250, 1.1, 10, 120),
    "under": by(1.72, -40, 90, 2.4, 20, 120, 100),
    "arch": by(5.95, 30, 190, 6.65, 0, 190, 96),
}
PARTS = {"nucleus": "Velodrome", "membrane": "Middleoftheroad", "cytoplasm": ("Horology", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Hare", "Time", 5), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Silkmoth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
