"""The planets on brass arms, all driven from one handle, and only a little wrong.

Nobody could stand outside and look, so they built it small enough to stand outside of. Every arm turns once for one of its planet's years,
and the years are counted in teeth. Some of the years do not come out even, so once in a long while somebody has to open it up and put Saturn back.
"""
import math

import numpy as np

import land
import world as W

KEY = "orrery"
SEED = 1237
NAME = "Give or Take a Moon"
DESCRIPTION = "A clockwork model of eight planets as big as the thing it is a model of. Long brass arms swing out from towers of gears at both poles, each one carrying a world with its moons. Ride the rings, thread the teeth and land on whichever you like."
ORIGIN = {
    "maker": "a family of round things that have agreed on the time",
    "today": "rings here are bare tracks (Armillary, Seven Gyroscopes)",
    "needs": "wheels whose teeth count out a year, and an arm to hang a world on",
}
H = W.frame([0.24, 0.90, 0.36], [0.9, -0.2, 0.0])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
POLE = Y
G0 = 456.0
#        orbit, angle, size, upper gears?, lift off the middle
PLANETS = [
    (590, 0.5, 30, 1, 150, "pocked"), (640, 3.3, 40, 0, -130, "plain"), (715, 1.7, 44, 1, 90, "seas"), (760, 5.0, 38, 0, -60, "pocked"),
    (850, 2.6, 92, 1, 60, "banded"), (900, 4.25, 74, 0, -70, "ringed"), (950, 0.95, 56, 0, -190, "plain"), (990, 5.95, 54, 1, 210, "banded"),
]


def out(e):
    return X * math.cos(e) + Z * math.sin(e)


def where(k):
    R, e, r, top, lift, skin = PLANETS[k]
    return out(e) * math.sqrt(R * R - lift * lift) + POLE * lift


def hoop(w, c, axis, R, wide, thick, n, team, flat=False, fill=0.95):
    u, v = W.tangent_pair(axis)
    for i in range(n):
        e = math.tau * i / n
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(c + o * R, axis if flat else o, np.cross(axis, o), (wide, thick, math.tau * R / n * fill), team(i) if callable(team) else team)


def gear(w, c, axis, R, teeth, team, rim, spokes=5, thick=12, turn=0.0):
    """A wheel with real teeth: rim, spokes and hub, and one block to a tooth."""
    u, v = W.tangent_pair(axis)
    w.part = "tooth"
    for i in range(teeth):
        e = turn + math.tau * i / teeth
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(c + o * (R + 7), axis, o, (math.pi * R / teeth * 0.95, thick, 15), team)
    w.part = "wheel"
    n = max(12, int(math.tau * (R - 8) / 24))
    hoop(w, c, axis, R - 8, 13, thick, n, rim, flat=True)
    for i in range(spokes):
        e = turn + math.tau * i / spokes
        o = u * math.cos(e) + v * math.sin(e)
        w.rod([c + o * 22, c + o * (R - 17)], 9, thick * 0.6, 24, team, normal=axis, fill=0.95)
    hoop(w, c, axis, 15, 12, thick * 1.3, 8, rim, flat=True)


def globe(w, k):
    R, e, r, top, lift, skin = PLANETS[k]
    c = where(k)
    axis = W.unit(POLE + 0.35 * out(e + 1.3 * k))
    u, v = W.tangent_pair(axis)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    N = land.noise(SEED + k, 1.7)
    rows = max(5, int(math.pi * r / 21))
    w.part = "globe"
    for j in range(rows):                                        # courses round the axis, like the peel of an orange
        q = math.pi * (j + 0.5) / rows
        n = max(4, int(round(math.tau * r * math.sin(q) / 21)))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            d = axis * math.cos(q) + (u * math.cos(f) + v * math.sin(f)) * math.sin(q)
            if skin == "banded":
                hue = (team, W.BLUE, other)[j % 3]
            elif skin == "seas":
                hue = team if N(d) > 0.1 else W.BLUE
            elif skin == "pocked":
                hue = other if N(d * 1.0) > 0.75 else team
            else:
                hue = team
            h = -5 if skin == "pocked" and N(d) > 0.75 else 0
            w.plate(c + d * (r + h), d, np.cross(axis, d), (math.pi * r / rows * 0.86, 5, math.tau * r * math.sin(q) / n * 0.86), hue)
    w.part = "ring"
    if skin == "ringed":
        for i, (q, hue) in enumerate(((1.32, third), (1.60, W.BLUE), (1.92, third), (2.20, other))):
            hoop(w, c, axis, r * q, r * 0.20, 4, int(math.tau * r * q / 26), hue, flat=True)
    # moons, each on its own bent wire from a little wheel under the globe
    foot = c - POLE * (r + 24)
    moons = {"pocked": 1, "plain": 1, "seas": 2, "banded": 4, "ringed": 3}[skin]
    gear(w, foot, POLE, 15 + r * 0.22, 12 + 2 * (r // 20), third, W.BLUE, spokes=0, thick=8)
    for m in range(moons):
        f = 2.1 * m + k
        o = out(f)
        far = r * (1.45 if skin != "ringed" else 2.45) + 22 + 25 * m
        w.part = "wire"
        w.rod([foot + o * 26, foot + o * far * 0.92, foot + o * far + POLE * 12, foot + o * far + POLE * (r + 6)], 5, 5, 22, W.BLUE, normal=np.cross(o, POLE), fill=0.93)
        s = 9 + 3 * ((m + k) % 3)
        w.part = "moon"
        at = foot + o * far + POLE * (r + 12 + s)
        for d in W.fibonacci(14):
            w.plate(at + d * s, d, W.tangent_pair(d)[0], (s * 0.82, 4, s * 0.82), other if m % 2 else third)


def arm(w, k):
    """From its own wheel on the tower, out flat, round the shoulder of the world, and up under its planet."""
    R, e, r, top, lift, skin = PLANETS[k]
    z = 1 if top else -1
    order = sorted([q for q in range(8) if PLANETS[q][3] == top], key=lambda q: -PLANETS[q][0])
    rank = [q for q in order].index(k)                           # the widest swing sits highest up
    h = 800 - 78 * rank
    c = POLE * z * h
    team = W.TEAMS[(k + 1) % 3]
    teeth = (44, 36, 30, 24)[rank]
    gear(w, c, POLE, teeth * 3.4, teeth, team, W.BLUE, spokes=6, turn=e)
    # the train beside it: a small wheel that turns the big one, on a post of its own
    s = out(e + 2.2)
    small = 14
    gear(w, c + s * (teeth * 3.4 + small * 3.4 + 14), POLE, small * 3.4, small, W.TEAMS[(k + 2) % 3], W.BLUE, spokes=3, turn=0.2)
    p = where(k)
    foot = p - POLE * (r + 34)
    reach = np.linalg.norm(foot - POLE * (foot @ POLE))
    o = out(e)
    low = foot @ POLE
    P = [c + o * (teeth * 3.4 + 20)]
    bow = [(0.75, z * h), (1.0, z * h * 0.86 + low * 0.14), (1.09, z * h * 0.45 + low * 0.55), (1.0, low)] if top else \
          [(0.75, z * h), (1.0, z * h * 0.86 + low * 0.14), (1.0, low)]
    if top:                                                      # from above, the arm must go round outside the globe
        clear = (r * (2.3 if skin == "ringed" else 1.25) + 40)
        bow = [(0.80, z * h), ((reach + clear) / reach, low + (z * h - low) * 0.72), ((reach + clear) / reach, low + 40), (0.5 + 0.5 * (reach + clear) / reach, low - 4), (1.0, low - 6)]
    for f, y in bow:
        P.append(o * reach * f + POLE * y)
    Q = [np.array(P[0])]
    P = np.array(P)
    for i in range(1, len(P) - 1):                               # round every corner off
        a, b = (P[i - 1] + P[i]) / 2 if i > 1 else P[0], (P[i] + P[i + 1]) / 2 if i < len(P) - 2 else P[-1]
        for t in np.linspace(0, 1, 10)[1:]:
            Q.append(a * (1 - t) ** 2 + P[i] * 2 * t * (1 - t) + b * t * t)
    side = np.cross(POLE, o)
    w.part = "arm"
    for m in (1, -1):
        w.rod(np.array(Q) + side * m * 9, 14, 8, 28, team, normal=side, fill=0.95)
    w.part = "rung"
    L = W.resample(np.array(Q), 44)
    for q in range(1, len(L) - 1):
        g = W.unit(L[q + 1] - L[q - 1])
        w.plate(L[q], np.cross(g, side), side, (8, 6, 8), W.BLUE)


def orbits(w):
    """A hoop for every year, with a mark for every month."""
    for k, (R, e, r, top, lift, skin) in enumerate(PLANETS):
        c = POLE * lift
        q = math.sqrt(R * R - lift * lift)
        team = W.TEAMS[k % 3]
        w.part = "orbit"
        n = int(math.tau * q / 40)
        room = math.asin(min(0.9, (r * (2.35 if skin == "ringed" else 1.0) + 46) / q))
        for i in range(n):
            f = math.tau * i / n
            if abs((f - e + math.pi) % math.tau - math.pi) < room:
                continue
            o = out(f)
            w.plate(c + o * q, POLE, np.cross(POLE, o), (7, 7, 38), team)
            if i % max(1, n // 12) == 0:
                w.part = "mark"
                w.plate(c + o * (q + 14), POLE, o, (7, 5, 16), W.BLUE)
                w.part = "orbit"


def case(w):
    """The posts the towers of wheels turn on, and the face of the thing: months, days and a pointer."""
    for z in (1, -1):
        w.part = "post"
        for j in range(18):
            h = G0 + 12 + 24 * j
            for i in range(4):
                e = math.tau * (i + 0.5) / 4
                w.plate(POLE * z * h + out(e) * 7, out(e), POLE, (10, 5, 22), W.TEAMS[1 if z > 0 else 2] if j % 3 else W.BLUE)
        for m in range(8):                                       # a crown on the top
            e = math.tau * m / 8
            w.plate(POLE * z * 893 + out(e) * 16, W.unit(out(e) + POLE * z * 0.4), W.unit(POLE * z - 0.4 * out(e)), (11, 5, 27), W.TEAMS[0])
    lat = 13
    for j in range(2 * lat + 1):
        q = math.pi * (j + 0.5) / (2 * lat + 1)
        R = G0 * math.sin(q)
        n = max(6, int(math.tau * R / (54 if j % 2 else 27)))
        n = n - n % 12 if n > 24 else n
        for i in range(n):
            e = math.tau * i / n
            d = POLE * math.cos(q) + out(e) * math.sin(q)
            w.part = "face"
            wide = math.pi * G0 / (2 * lat + 1) * 0.90
            L = math.tau * R / n * 0.93
            month = int(12 * i / n) % 2
            hue = W.BLUE if j % 2 == 0 and i % 3 else W.TEAMS[(j // 2 + (month if j % 4 == 1 else 0)) % 3]
            w.plate(d * (G0 + (4 if j % 2 else 0)), d, np.cross(POLE, d), (wide, 6, L), hue)
            if (i + 5 * j) % 53 == 0:
                w.sow(d * (G0 + 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(8):
        globe(w, k)
        arm(w, k)
    case(w)
    orbits(w)
    land.first(w, "moon", "globe", "ring", "tooth", "wheel", "arm", "wire", "rung", "post", "orbit", "mark", "face")


def by(k, back, turn, up, fov=80):
    c = where(k)
    o = W.unit(out(PLANETS[k][1] + turn))
    return {"pos": (c + o * back + POLE * up).tolist(), "target": c.tolist(), "fov": fov, "up": POLE.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "banded": by(4, 330, 1.7, 90),
    "ringed": by(5, 340, -1.7, 130),
    "tower": {"pos": (POLE * 1010 + out(1.1) * 330).tolist(), "target": (POLE * 640 + out(1.1) * 60).tolist(), "fov": 84, "up": POLE.tolist()},
    "side": {"pos": (POLE * 700 + out(3.4) * 420).tolist(), "target": (POLE * 690).tolist(), "fov": 84, "up": POLE.tolist()},
    "small": by(2, 210, 2.0, 60),
}
PARTS = {"nucleus": "Armillary", "membrane": "Spacestation", "cytoplasm": ("Horology", "streams"), "sky": "Giantrise"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Ray", "Space", 4), ("Beetle", "Mass", 5))]
HIVES = []
