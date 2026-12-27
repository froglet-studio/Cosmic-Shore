"""Neon signs after closing time, and the wet street under them.

A sign is one line of light bent into a thing, held off its frame by small posts. It is drawn twice here, as it is in any wet street: once in
the air and once lying down, broken up, where the ground gives it back.
"""
import math

import numpy as np

import land
import world as W

KEY = "neon"
SEED = 1069
NAME = "Open All Night"
DESCRIPTION = "Twelve neon signs burn over a wet street with nobody in it. Fly through the glass of a cocktail, round the coils of a cactus and down an arrow of running lights, with every sign lying broken in the puddles underneath."
ORIGIN = {
    "maker": "deep-water lure-makers that write with light",
    "today": "lights here sit on the creature that makes them (Firefly, ECOSYSTEM 16)",
    "needs": "a line of light that keeps its shape with no body in it",
}
H = W.frame([0.35, 0.58, 0.74], [0.9, 0.0, -0.4])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(12)]


def arc(x, y, r, a0, a1, n=14, sx=1.0):
    return [(x + r * sx * math.cos(e), y + r * math.sin(e)) for e in np.linspace(math.radians(a0), math.radians(a1), n)]


def star(x, y, r, n=5, inner=0.42, turn=90):
    p = []
    for i in range(2 * n + 1):
        e = math.radians(turn) + math.pi * i / n
        q = r if i % 2 == 0 else r * inner
        p.append((x + q * math.cos(e), y + q * math.sin(e)))
    return p


# every sign: lines of (x, y) from -1 to 1 with the team that burns in each (3 is the pale one)
SIGNS = {
    "glass": [([(-.85, .72), (.85, .72), (0, -.12), (-.85, .72)], 0), ([(0, -.12), (0, -.85)], 0), ([(-.45, -.85), (.45, -.85)], 0), ([(-.60, .47), (.60, .47)], 1),
              (arc(.18, .56, .13, 0, 360), 2), ([(-.10, .22), (.66, 1.05)], 3)],
    "cactus": [([(-.17, -.9), (-.17, .62)] + arc(0, .62, .17, 180, 0, 10) + [(.17, -.9)], 1), ([(-.17, -.25), (-.42, -.25)] + arc(-.42, -.02, .23, 270, 180, 8) + [(-.65, .32)] + arc(-.53, .32, .12, 180, 0, 8) + [(-.41, .02), (-.17, .02)], 1),
               ([(.17, -.45), (.45, -.45)] + arc(.45, -.2, .25, 270, 360, 8) + [(.70, .12)] + arc(.58, .12, .12, 0, 180, 8) + [(.46, -.17), (.17, -.17)], 1), ([(-.8, -.92), (.8, -.92)], 2), (arc(0, .98, .12, 0, 360), 0)],
    "cup": [([(-.55, .15), (-.48, -.55)] + arc(0, -.55, .48, 180, 360, 12, 1.0)[2:-2] + [(.48, -.55), (.55, .15), (-.55, .15)], 2), (arc(.62, -.18, .24, 105, -105, 12), 2), ([(-.8, -.97), (.8, -.97)], 3)]
           + [([(x + .07 * math.sin(6 * t), .32 + .62 * t) for t in np.linspace(0, 1, 16)], 1) for x in (-.28, 0, .28)],
    "moon": [(arc(-.05, 0, .9, 62, 298, 40) + arc(.33, 0, .80, 250, 110, 30) + arc(-.05, 0, .9, 62, 63, 2), 0), (star(.55, .28, .30), 1), (star(.42, -.42, .17), 2)],
    "palm": [([(-.05 + .22 * t * t, -.95 + 1.35 * t) for t in np.linspace(0, 1, 16)], 0), ([(.08 + .22 * t * t, -.95 + 1.35 * t) for t in np.linspace(0, 1, 16)], 0)]
            + [([(.2 + x * t, .42 + h * t - 1.05 * t * t * abs(x) - .12 * t) for t in np.linspace(0, 1, 12)], 1) for x, h in ((-1.0, .75), (-.75, 1.15), (-.28, 1.0), (.34, 1.0), (.68, 1.1), (.78, .65))] + [(arc(-.2, -.95, .75, 0, 180, 16, 1.0)[:1] + [(-.9, -.95)], 2)],
    "guitar": [(arc(0, -.55, .44, 55, -235, 26) + arc(0, .02, .30, 205, 145, 8) + [(-.10, .22), (-.10, .85), (.10, .85), (.10, .22)] + arc(0, .02, .30, 35, -25, 8) + arc(0, -.55, .44, 55, 54, 2), 2), (arc(0, -.36, .14, 0, 360), 1),
               ([(-.16, .85), (-.13, 1.08), (.13, 1.08), (.16, .85)], 0), ([(0, .85), (0, -.72)], 3)],
    "bolt": [([(.25, 1.0), (-.50, -.05), (-.02, -.05), (-.28, -1.0), (.55, .20), (.08, .20), (.25, 1.0)], 0), (arc(0, 0, 1.08, 20, 160, 26), 2), (arc(0, 0, 1.08, 200, 340, 26), 2)],
    "fish": [([(-.9 + 1.35 * t, .46 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)] + [(.88, .40), (.76, 0), (.88, -.40)] + [(-.9 + 1.35 * t, -.46 * math.sin(math.pi * t)) for t in np.linspace(1, 0, 20)], 1), (arc(-.52, .10, .09, 0, 360, 10), 3),
             (arc(-.55, 0, .40, 60, -60, 12), 2), (arc(-.28, 0, .36, 55, -55, 12), 2), (arc(-.02, 0, .28, 55, -55, 12), 2)] + [(arc(-1.02 - .06 * i, .30 + .24 * i, .06 + .025 * i, 0, 360, 10), 3) for i in range(3)],
    "cone": [([(-.36, .0), (0, -1.0), (.36, .0), (-.36, .0)], 0), ([(-.24, -.30), (.06, .0)], 0), ([(-.12, -.66), (.24, -.33)], 0), ([(.24, -.30), (-.06, .0)], 0), ([(.12, -.66), (-.24, -.33)], 0), (arc(0, .08, .42, -8, 188, 24), 2), (arc(0, .52, .31, -12, 192, 20), 1), (arc(0, .93, .11, 0, 360), 2)],
    "heart": [([(0.95 * math.sin(t) ** 3, 0.06 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, math.tau, 50)], 2), ([(-1.2, -.32), (-.45, .0)], 0), ([(.36, .32), (1.15, .66)], 0), ([(.86, .72), (1.15, .66), (1.02, .40)], 0), ([(-1.2, -.32), (-1.24, -.08)], 0), ([(-1.2, -.32), (-1.02, -.48)], 0)],
    "crown": [([(-.8, -.55), (-.95, .40), (-.45, -.02), (0, .72), (.45, -.02), (.95, .40), (.8, -.55), (-.8, -.55)], 0), ([(-.76, -.78), (.76, -.78)], 0), (arc(-.95, .54, .11, 0, 360, 10), 2), (arc(0, .87, .12, 0, 360, 10), 2), (arc(.95, .54, .11, 0, 360, 10), 2), (star(0, -.30, .16, 4, .45), 1)],
    "arrow": [([(-.35, .95), (.35, .95), (.35, -.10), (.80, -.10), (0, -.98), (-.80, -.10), (-.35, -.10), (-.35, .95)], 2)],
}
ORDER = ("glass", "cactus", "arrow", "moon", "guitar", "fish", "palm", "bolt", "cup", "heart", "cone", "crown")
SIZE = {"fish": 184, "bolt": 182, "arrow": 200, "heart": 174, "moon": 186}


def frame(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k + 0.3
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x), SIZE.get(ORDER[k], 196.0)


def sign(w, k):
    d, x, z, s = frame(k)
    c = d * (800 + 45 * math.sin(2.3 * k))
    for line, burn in SIGNS[ORDER[k]]:
        P = np.array([c + x * u * s + d * v * s for u, v in line])
        team = W.BLUE if burn == 3 else W.TEAMS[(burn + k) % 3]
        long = land.span(P)
        w.part = "tube"
        step = 24 if long > 300 else 15
        for off in (13, -13):                                    # the same line on both faces of the sign
            w.rod(P + z * off, 13, 11, step, team, normal=lambda q: z, fill=0.93)
        Q = W.resample(P, 47)
        w.part = "clip"
        for q in Q[1:-1:2]:
            w.plate(q, d, z, (6, 6, 13), W.BLUE)
    if ORDER[k] == "arrow":                                      # running lights inside it
        for i in range(9):
            for off in (1, -1):
                w.part = "bulb"
                w.plate(c + d * s * (0.78 - 0.155 * i) + z * 10 * off, z, d, (24 if i % 3 else 34, 9, 15), W.TEAMS[(i // 1 + k) % 3])
    # the ring of bulbs round it, the box behind, and the pole it stands on
    R = s * 1.38
    w.part = "bulb"
    for i in range(44):
        e = math.tau * i / 44
        o = x * math.cos(e) + d * math.sin(e)
        w.plate(c + o * R, o, z, (16, 9, 28), W.TEAMS[(i // 2 + k) % 3] if i % 2 else W.BLUE)
    w.part = "hoop"
    w.rod([c + (x * math.cos(e) + d * math.sin(e)) * (R - 22) for e in np.linspace(0, math.tau, 90)], 8, 26, 34, W.BLUE, normal=lambda q: q - c, fill=0.93)
    foot = np.linalg.norm(c) - R - 10
    w.part = "pole"
    for q in (-1, 1):
        w.rod([d * foot + x * q * 9, d * (G0 - 12) + x * q * 21], 8, 10, 36, W.BLUE, normal=z, fill=0.94)
    for i, h in enumerate(np.arange(G0 + 20, foot - 10, 34)):
        w.plate(d * h, z, x + d * (0.7 if i % 2 else -0.7), (6, 5, 25), W.TEAMS[k % 3])
    w.sow(d * (G0 + 8) + z * 52, d, (W.CLIMB, W.BED, W.WATER)[k % 3])


def given_back(w, k):
    """The sign lying in the street: longer than it stood, and cut across by the wind on the water."""
    d, x, z, s = frame(k)
    for line, burn in SIGNS[ORDER[k]]:
        P = np.array([(u * s * 1.05, (v + 1.2) * s * 0.72 + 40) for u, v in line])
        long = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        n = max(2, int(long / 26))
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for i in range(n):
            q = (i + 0.5) / n * long
            u, v = np.interp(q, t, P[:, 0]), np.interp(q, t, P[:, 1])
            u += 7 * math.sin(v * 0.17)
            m = W.unit(d * G0 + x * u + z * v)
            w.part = "wet"
            w.plate(m * (G0 + 5), m, x, (17, 6, 27), W.BLUE if burn == 3 else W.TEAMS[(burn + k) % 3])


def street(w):
    """Setts in fans, and the middle of the road."""
    for j in range(46):
        la = math.pi * ((j + 0.5) / 46 - 0.5)
        n = max(4, round(math.tau * math.cos(la) * G0 / 33))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            y = la + 0.012 * math.cos(8 * e)
            p = H @ np.array([math.cos(y) * math.cos(e), math.cos(y) * math.sin(e), math.sin(y)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            w.part = "sett"
            w.plate(p * (G0 - 8), p, t, (26, 6, 29), W.BLUE)
            if (i * 7 + j * 3) % 67 == 0:
                w.sow(p * G0, p, (W.BED, W.WATER)[(i + j) % 2])


def wires(w):
    """Cables slung from sign to sign with small lamps on them."""
    done = 0
    for i in range(12):
        near = sorted((j for j in range(12) if j != i), key=lambda j: -(SPOTS[i] @ SPOTS[j]))[:3]
        for j in near:
            if j < i:
                continue
            p, q = SPOTS[i], SPOTS[j]
            om = math.acos(p @ q)
            pts = []
            for t in np.linspace(0.06, 0.94, 60):
                u = (p * math.sin((1 - t) * om) + q * math.sin(t * om)) / math.sin(om)
                pts.append(u * (610 - 62 * math.sin(math.pi * t) + 14 * math.sin(done)))
            pts = np.array(pts)
            w.part = "wire"
            w.rod(pts, 4, 4, 34, W.BLUE, normal=lambda c: c, fill=0.94)
            Q = W.resample(pts, 58)
            for m, c in enumerate(Q[1:-1]):
                u = W.unit(c)
                a, b = W.tangent_pair(u)
                w.part = "lamp"
                for z in range(3):
                    e = math.tau * z / 3
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(c - u * 14 + o * 6, o, u, (9, 4, 15), W.TEAMS[(m + done) % 3])
            done += 1


def build(w):
    for k in range(12):
        sign(w, k)
        given_back(w, k)
    wires(w)
    street(w)
    land.first(w, "tube", "bulb", "wet", "lamp", "hoop", "pole", "clip", "wire")


def by(k, side, out, up, fov=78):
    d, x, z, s = frame(k)
    c = d * (800 + 45 * math.sin(2.3 * k))
    return {"pos": (c + x * side + z * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "glass": by(0, 60, 470, 20),
    "cactus": by(1, -110, 460, -10),
    "guitar": by(4, 100, 460, 30),
    "fish": by(5, 110, 460, 40),
    "street": {"pos": (SPOTS[1] * 800 + frame(1)[2] * 520 + frame(1)[1] * 90).tolist(), "target": (SPOTS[1] * 430 + frame(1)[2] * 170).tolist(), "fov": 84, "up": SPOTS[1].tolist()},
}
PARTS = {"nucleus": "Armillary", "membrane": "Gaslights", "cytoplasm": ("Jelly", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 9), ("Firefly", "Charge", 7), ("Beetle", "Mass", 5), ("Hummingbird", "Space", 3))]
HIVES = []
