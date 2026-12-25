"""A swimmer in the mud that is its own compass needle. Eight crystals of iron, grown to one size and strung in a line, and it cannot help lying along
the field.

The body is a long ribbed skin with the core for a bulge in its middle. The crystals stand in a row down the inside. The field they make is drawn round it:
lines leaving one end, bowing out to the wall and coming home to the other, with a dust of filings between them that all point the same way.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "duenorth"
SEED = 791
NAME = "Due North"
DESCRIPTION = "A swimmer that is its own compass needle. Thread the crystals in a row down the middle of it, then come out at one end and ride the field all the way round to the other."
ORIGIN = {
    "maker": "a drifter that eats iron and lays it down inside itself, one crystal after another, until it can feel which way is north",
    "today": "creatures steer by what they see near them; none has a direction of its own",
    "needs": "a pull along a line that a drifting thing turns to follow, so that loose prisms settle into lanes",
}
FIELD, SKIN, IRON = W.TEAMS
F = W.frame([0.16, 0.42, 0.89], [0.90, -0.43, 0.04])
POLE = 815.0


def go(p):
    return F @ np.asarray(p, float)


def girth(z):
    """The skin: a tube with a bulge round the core and a round end."""
    z = abs(z)
    end = max(0.0, 1 - max(0.0, (z - 880) / 200) ** 2) ** 0.5
    return (172 + 312 * math.exp(-(z / 330) ** 4)) * end


def skin(w):
    z = -1060.0
    k = 0
    while z < 1061:
        r = girth(z)
        slope = (girth(z + 4) - girth(z - 4)) / 8
        step = 46 / math.hypot(1, slope)
        if r > 40:
            m = 2 * round(math.tau * r / 92)
            for i in range(m):
                e = math.tau * (i + 0.5 * (k % 2)) / m
                o = np.array([math.cos(e), math.sin(e), 0])
                turn = (e / math.tau * 5 + z / 640) % 1                     # five long windows wind round it
                if turn < 0.56 and 460 < abs(z) < 1000 or abs(z) < 460 and turn < 0.52:
                    continue
                along = W.unit(np.array([o[0] * slope, o[1] * slope, 1]))
                w.part = "skin"
                w.plate(go(o * r + [0, 0, z]), go(np.cross(np.cross(along, o), along)), go(along), (math.tau * r / m * 0.92, 7, 44), W.BLUE if turn < 0.62 or turn > 0.95 else SKIN)
        z += step
        k += 1
    for s in (-1, 1):
        for z in (520, 640, 760, 880):
            r = girth(z) + 13
            m = 22
            w.part = "hoop"
            for i in range(m):
                e = math.tau * i / m
                o = np.array([math.cos(e), math.sin(e), 0])
                w.plate(go(o * r + [0, 0, s * z]), go(o), go(np.cross([0, 0, 1], o)), (17, 13, math.tau * r / m * 0.93), SKIN)
        for j in range(5):
            e = math.tau * (j + 0.65) / 5 + (0.9 if s > 0 else 0)
            o = np.array([math.cos(e), math.sin(e), 0])
            w.sow(go(o * (girth(700) + 10) + [0, 0, s * 700]), go(o), W.CLIMB if j % 2 else W.LEDGE)


def crystals(w):
    """Each is a cube with its corners cut off, a hollow one, open at the two ends the row runs through."""
    for s in (-1, 1):
        for n, z in enumerate((545, 690, 835, 965)):
            R = (72, 72, 66, 50)[n]
            c = np.array([0, 0, s * z])
            for q in range(4):
                e = math.tau * q / 4 + n * 0.12
                o, a = np.array([math.cos(e), math.sin(e), 0]), np.array([-math.sin(e), math.cos(e), 0])
                w.part = "crystal"
                for u in (-0.5, 0.5):
                    for v in (-0.5, 0.5):
                        w.plate(go(c + o * R + a * u * R * 0.62 + np.array([0, 0, v * R * 0.86])), go(o), go([0, 0, 1]), (R * 0.58, 17, R * 0.80), IRON)
                d = W.unit(o + a)
                w.plate(go(c + d * R * 1.22), go(d), go([0, 0, 1]), (R * 0.30, 9, R * 1.2), W.BLUE)
                for t in (-1, 1):
                    g = W.unit(o + np.array([0, 0, t]))
                    w.plate(go(c + g * R * 1.37), go(g), go(a), (R * 0.30, 9, R * 0.95), IRON)


def pull(p):
    a, b = p - np.array([0, 0, POLE]), p + np.array([0, 0, POLE])
    return a / np.linalg.norm(a) ** 3 - b / np.linalg.norm(b) ** 3


def line(at, az):
    """The line of force that crosses the middle `at` from the axis, both ways until it reaches the body."""
    half = []
    p = np.array([at, 0.0, 0.0])
    for _ in range(900):
        half.append(p.copy())
        g = W.unit(pull(p))
        p = p - g * 5 if g[2] < 0 else p + g * 5
        if math.hypot(p[0], p[1]) < girth(p[2]) + 34 or np.linalg.norm(p) > 1160:
            break
    half = np.array(half)
    whole = np.concatenate([half[:0:-1] * [1, 1, -1], half])
    c, s = math.cos(az), math.sin(az)
    return whole @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


OUTER = [line(1120, math.tau * k / 8) for k in range(8)]
INNER = [line(800, math.tau * (k + 0.5) / 8) for k in range(8)]


def field(w):
    for k, P in enumerate(OUTER + INNER):
        P = W.resample(P, 34)
        out = k < 8
        axis = np.cross([0, 0, 1], W.unit(P[len(P) // 2]))
        w.part = "line"
        for i in range(len(P) - 1):
            t = W.unit(P[i + 1] - P[i])
            n = np.cross(t, axis)
            c = (P[i] + P[i + 1]) / 2
            if out:                                              # two rails and, every so often, an arrow for the way it runs
                for m in (-1, 1):
                    w.plate(go(c + axis * m * 40), go(n), go(t), (24, 9, 32), FIELD)
                if i % 5 == 2:
                    for m in (-1, 1):
                        w.plate(go(c + axis * m * 14 + t * 4), go(n), go(W.unit(t * 0.75 - axis * m)), (12, 9, 34), W.BLUE)
            else:
                w.plate(go(c), go(n), go(t), (30, 9, 32), W.BLUE if i % 7 == 3 else FIELD)


def dust(w):
    w.part = "filing"
    n = 0
    for q, d in enumerate(W.fibonacci(1500)):
        p = d * (560 + 560 * ((q * 0.618034) % 1))
        if math.hypot(p[0], p[1]) < girth(p[2]) + 70:
            continue
        g = W.unit(pull(p))
        w.plate(go(p), go(np.cross(g, W.unit(np.cross(g, d)))), go(g), (7, 5, 38), W.BLUE if n % 3 else IRON)
        n += 1


def tails(w):
    """One corkscrew from each end, let go to trail between two lines of the field."""
    for s in (-1, 1):
        az = math.tau / 16 * 1 + (0 if s > 0 else math.pi)
        L = line(960, az)
        L = L if s > 0 else L[::-1]
        L = L[::-1]
        L = W.resample(L[: int(len(L) * 0.62)], 8)
        a = np.cross([0, 0, 1], [math.cos(az), math.sin(az), 0])
        pts = []
        for i, p in enumerate(L):
            t = W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)])
            n = np.cross(t, a)
            e = i * 0.21
            r = 46 * min(1, i / 20)
            pts.append(p + (a * math.cos(e) + n * math.sin(e)) * r)
        w.part = "tail"
        w.rod([go(p) for p in pts], 20, 14, 30, SKIN, taper=lambda u: 1.3 - 0.7 * u)


def build(w):
    skin(w)
    crystals(w)
    field(w)
    tails(w)
    dust(w)
    land.first(w, "crystal", "hoop", "skin", "line", "tail", "filing")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


_L = W.resample(OUTER[1], 34)
_r = W.unit(np.array([_L[len(_L) // 2][0], _L[len(_L) // 2][1], 0]))
SHOTS = {
    "whole": eye((260, -1130, 120), (0, 0, 0), 112),
    "chain": eye((16, 14, 1120), (0, 0, 500), 96, (1, 0, 0)),
    "ride": eye(_L[30] + _r * 34, _L[42], 96, _r),
    "north": eye((640, -330, 900), (0, 0, 640), 92),
    "belly": eye((380, 330, 480), (0, 0, 640), 100),
}
PARTS = {"nucleus": "Windings", "membrane": "Foam", "cytoplasm": ("Dust", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Mass"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Plume", "Time"), ("Isopod", "Charge"))]
HIVES = []
