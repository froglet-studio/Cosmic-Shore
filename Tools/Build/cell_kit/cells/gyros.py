"""Seven gyroscopes at full speed, each a wheel in three rings that can lean any way they like while the wheel does not.

The rings are free of one another, so when a stand tips, only the rings turn. The end of every axle draws a slow loop with small waves in it,
which is how a spinning thing answers a push: sideways, and in its own time.
"""
import math

import numpy as np

import land
import world as W

KEY = "gyros"
SEED = 797
NAME = "Seven Gyroscopes"
DESCRIPTION = "Seven great wheels spin inside three rings each, and nothing you do will tip them. Thread the rings as they lean, pass between the spokes, and ride the loops their axles draw."
ORIGIN = {
    "maker": "a body with one part that never forgets which way it was pointing",
    "today": "a creature here that is knocked about simply faces the new way (ECOSYSTEM 41.3)",
    "needs": "a sense of direction that is kept in the body",
}
H = W.frame([0.35, 0.25, 0.9], [0.8, 0.4, -0.3])
SITES = [W.unit(H @ d) for d in W.fibonacci(7)]
SIZE = [1.0, 0.86, 1.12, 0.94, 1.06, 0.9, 1.0]


def turned(v, axis, a):
    return v * math.cos(a) + np.cross(axis, v) * math.sin(a) + axis * (axis @ v) * (1 - math.cos(a))


def ring(w, c, n, r, wide, thick, team, trim, every=0):
    """A hoop whose axis is n, a flat band."""
    a, b = W.tangent_pair(n)
    m = max(12, round(math.tau * r / 40))
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, o, np.cross(n, o), (wide, thick, 2 * r * math.tan(math.pi / m) * 0.94), trim if every and i % every == 0 else team)


def gyro(w, k):
    d = SITES[k]
    s = SIZE[k]
    c = d * (756 + 18 * (k % 3))
    a, b = W.tangent_pair(d)
    e = 1.7 * k
    x = a * math.cos(e) + b * math.sin(e)
    y = np.cross(d, x)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    lean, tip = 0.25 + 0.21 * (k % 4), 0.5 + 0.37 * (k % 5)
    outer = y                                                    # the outer ring stands upright, held at top and bottom
    pin1 = d
    n2 = turned(x, pin1, lean)                                   # the middle one turns about the upright pins
    pin2 = W.unit(np.cross(pin1, n2))
    n3 = turned(pin1, pin2, tip)                                 # the inner one about the level pins, and it holds the axle
    axle = n3
    w.part = "gimbal"
    ring(w, c, outer, 186 * s, 26, 12, team, W.BLUE, 6)
    ring(w, c, n2, 156 * s, 22, 11, trim, W.BLUE, 5)
    side = W.unit(np.cross(axle, pin2))
    ring(w, c, side, 128 * s, 18, 10, team, W.BLUE, 5)
    w.part = "pin"
    for p, r0, r1, t in ((pin1, 172, 164, team), (pin2, 144, 137, trim)):
        for g in (-1, 1):
            w.plate(c + p * g * (r0 + r1) / 2 * s, p, W.tangent_pair(p)[0], (17, (r0 - r1) * s, 17), third)
    w.part = "rotor"                                             # a heavy rim, and spokes swept back by the speed
    R = 97 * s
    p, q = W.tangent_pair(axle)
    m = 20
    for i in range(m):
        f = math.tau * (i + 0.5) / m
        o = p * math.cos(f) + q * math.sin(f)
        L = 2 * R * math.tan(math.pi / m) * 0.94
        w.plate(c + o * R, o, np.cross(axle, o), (38 * s, 14, L), third)
        for g in (-1, 1):
            w.plate(c + o * (R - 15) + axle * g * 27 * s, axle, np.cross(axle, o), (18, 5, L * 0.74), W.BLUE if i % 5 else trim)
    for i in range(6):
        f = math.tau * i / 6
        pts = [c + (p * math.cos(f + 0.5 * (r / R) ** 2) + q * math.sin(f + 0.5 * (r / R) ** 2)) * r for r in np.linspace(19, R - 24, 4)]
        w.rod(np.array(pts), 15, 9, 30, W.BLUE, normal=lambda _c: axle)
    w.part = "axle"
    for g in (-1, 1):
        w.rod([c + axle * g * 15, c + axle * g * 117 * s], 14, 14, 36, trim)
    w.plate(c, axle, p, (26, 24, 26), team)
    w.part = "trace"                                             # what the axle's end has drawn: a slow loop with quick waves in it
    pts = []
    for f in np.linspace(0, math.tau * 0.86, 220):
        lift = 0.52 + 0.06 * math.sin(9 * f)
        o = a * math.cos(f + e) + b * math.sin(f + e)
        pts.append(c + (d * math.cos(lift) + o * math.sin(lift)) * 268 * s)
    w.rod(np.array(pts), 10, 6, 21, third, normal=lambda q: q - c, fill=0.8)
    w.part = "stand"                                             # a tower of four legs that lean together
    foot = c - d * (186 * s + 12)
    top = foot @ d
    for i in range(4):
        f = math.tau * (i + 0.5) / 4
        o = x * math.cos(f) + y * math.sin(f)
        legs = [W.unit(d * 440 + o * 118) * 459, d * (459 + 0.33 * (top - 459)) + o * 50, d * (top - 8) + o * 13]
        w.rod(np.array(legs), 13, 13, 40, team)
    for h, r in ((0.16, 88), (0.42, 47)):
        rr = 459 + h * (top - 459)
        for i in range(4):
            f = math.tau * i / 4
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(d * rr + o * r * 0.72, d, np.cross(d, o), (13, 9, r * 1.0), trim)
    w.sow(c + d * (186 * s + 26), d, W.BASKET)
    for i in range(3):
        f = math.tau * i / 3 + k
        g = W.unit(d * 440 + (a * math.cos(f) + b * math.sin(f)) * 178)
        w.sow(g * 462, g, (W.BED, W.CLIMB, W.LEDGE)[i])


def ground(w):
    """The ground is a chart: circles of latitude about the way every wheel points, and degrees marked along them."""
    w.part = "chart"
    pole = H[:, 2]
    rows = 31
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, 4 * round(math.tau * 451 * math.sin(t) / 56 / 4))
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            c = H @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            main = j == rows // 2 or i % (m // 4) == 0
            w.plate(c * 450, c, np.cross(pole, c), (40, 6, math.tau * 451 * math.sin(t) / m * 0.92), W.TEAMS[j % 3] if j % 10 == 5 else W.TEAMS[1] if main else W.BLUE)
            if (3 * i + 7 * j) % 47 == 0:
                w.sow(c * 456, c, W.WATER)


def build(w):
    for k in range(7):
        gyro(w, k)
    ground(w)
    land.first(w, "pin", "axle", "rotor", "gimbal", "trace")


def by(k, p, q, r, tr, fov=86):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "gyro": by(0, 330, 210, 800, 730, 80),
    "rings": by(2, 120, 150, 900, 770, 96),
    "stand": by(3, -260, 260, 540, 720, 92),
    "trace": by(4, 200, -250, 1060, 780, 88),
}
PARTS = {"nucleus": "Armillary", "membrane": "Nineintheair", "cytoplasm": ("Onewheel", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Blowball", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Jerboa", "Time", 5), ("Firefly", "Charge", 5), ("Hare", "Mass", 4))]
HIVES = []
