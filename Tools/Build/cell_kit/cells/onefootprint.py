"""It is exactly as they left it, and it will be when there are no more mountains.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onefootprint"
SEED = 2705
NAME = "There Is No Wind There and Nobody to Walk on Them"
DESCRIPTION = "A boot, and a boot, and a boot, in dust as fine as flour. There is no rain there and there are no brooms. They will look as they do now when the mountains at home have been worn flat. There is a thin gold machine with its feet in dishes, and a flag with a wire along the top because there was nothing to fly it, and a mirror that somebody left for a laser to find, and two golf balls. The Earth is up there the size of a thumb, and he put up his thumb and it was gone."
SUBJECT = "The first footprints on the Moon, and the lander, flag and astronaut in the dust."
ORIGIN = {
    "maker": "two people, for two hours and a half",
    "today": "exactly as they left it",
    "needs": "no weather at all",
}
DUST, SKY, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
HOLES = ((-520, -430, 170), (560, -330, 120), (330, 520, 210), (-640, 330, 130), (-120, 760, 110), (40, -760, 74), (740, 160, 90))


def ground(x, z):
    """Dust as fine as flour, falling away all round, with holes in it."""
    y = -520 - (x * x + z * z) / 5200
    for a, b, r in HOLES:
        q = math.hypot(x - a, z - b) / r
        if q < 1.6:
            y += -0.42 * r * math.exp(-(q / 0.62) ** 4) + 0.20 * r * math.exp(-((q - 1.0) / 0.22) ** 2)
    return y


def up(x, z):
    return W.unit([ground(x - 9, z) - ground(x + 9, z), 18.0, ground(x, z - 9) - ground(x, z + 9)])


def floor(w):
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = 58.0 * i + 29 * (j % 2), 58.0 * j
            c = np.array([x, ground(x, z), z])
            if math.hypot(x, z) < 1000 and fits(c, 470, 1130):
                n = up(x, z)
                w.part = "dust"
                w.plate(c, n, [0, 0, 1], (50, 7, 50), W.BLUE if n[1] < 0.80 else DUST)
    for i in range(130):                                                     # stones
        f = i * W.GOLDEN
        r = 980 * math.sqrt(((i * 0.7549) % 1))
        x, z = r * math.cos(f), r * math.sin(f)
        s = 11 + 21 * ((i * 0.5698) % 1) ** 3
        c = np.array([x, ground(x, z) + s * 0.8 + 8, z])
        if fits(c):
            w.part = "stone"
            w.plate(c, W.fibonacci(130)[i], W.tangent_pair(W.fibonacci(130)[i])[0], (s, s, s * 1.4), W.BLUE)


def boots(w):
    """A boot, and a boot, and a boot: the sole of each in ridges."""
    path = [(-90 + 330 * math.sin(2.6 * t), -930 + 1240 * t) for t in np.linspace(0, 1, 22)]
    for k in range(1, len(path)):
        (x0, z0), (x1, z1) = path[k - 1], path[k]
        d = W.unit([x1 - x0, 0, z1 - z0])
        side = np.cross(UP, d) * (1 if k % 2 else -1)
        m = np.array([x1, 0, z1]) + side * 33
        for r in range(6):
            wide = (38, 46, 48, 40, 38, 42)[r]
            x, z = m[0] + d[0] * (40 - 16.0 * r), m[2] + d[2] * (40 - 16.0 * r)
            c = np.array([x, ground(x, z) + 15, z])
            if fits(c, 462):
                w.part = "boot"
                w.plate(c, up(x, z), side, (11, 24, wide), GOLD)


def machine(w):
    """The thin gold machine, with its feet in dishes. The top half went home."""
    x0, z0 = 440.0, -640.0
    c = np.array([x0, ground(x0, z0) + 170, z0])
    for m in range(3):
        for i in range(8):
            f = math.tau * i / 8 + math.pi / 8
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "machine"
            w.plate(c + o * 118 + UP * (46 * m - 46), o, UP, (86, 18, 40), GOLD if (i + m) % 3 else W.BLUE)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                w.part = "machine"
                w.plate(c + np.array([44.0 * i, 76, 44.0 * j]), UP, [1, 0, 0], (38, 11, 38), GOLD if (i + j) % 2 else W.BLUE)
    for i in range(4):
        f = math.tau * i / 4 + math.pi / 4
        o = np.array([math.cos(f), 0, math.sin(f)])
        x, z = x0 + o[0] * 250, z0 + o[2] * 250
        foot = np.array([x, ground(x, z) + 22, z])
        if not fits(foot, far=1140):
            foot = foot * 0.94
        for e in (-1, 1):
            w.part = "legs"
            w.rod([c + o * 122 + UP * 40 * e, foot + UP * 10], 12, 12, 44, GOLD)
        for k in range(8):
            g = math.tau * k / 8
            q = np.array([math.cos(g), 0, math.sin(g)])
            if fits(foot + q * 32, far=1165):
                w.part = "dish"
                w.plate(foot + q * 32, W.unit(UP - q * 0.5), np.cross(UP, q), (24, 9, 22), GOLD)
    for i in range(9):                                                       # and its ladder, that stops a long way short
        w.part = "ladder"
        w.plate(c + np.array([-128.0 - 8 * i, 30 - 21.0 * i, 0]), [-1, 0.3, 0], [0, 0, 1], (8, 8, 48), GOLD)


def flag(w):
    """A flag, with a wire along the top because there was nothing to fly it."""
    x0, z0 = -330.0, -610.0
    y = ground(x0, z0)
    w.part = "flag"
    for i in range(9):
        w.plate(np.array([x0, y + 20 + 40 * i, z0]), [0, 0, -1], UP, (11, 11, 37), W.BLUE)
    for i in range(6):
        for j in range(5):
            c = np.array([x0 + 24 + 34 * i, y + 340 - 31 * j, z0 + 13 * math.sin(1.5 * i)])
            w.part = "flag"
            w.plate(c, W.unit([-0.55 * math.cos(1.5 * i), 0, -1]), UP, (30, 8, 26), W.BLUE if i < 2 and j < 2 else GOLD if j % 2 else SKY)
    x, z = -600.0, 30.0                                                       # the mirror, for a laser to find
    c = np.array([x, ground(x, z) + 66, z])
    n = W.unit([0.10, 0.80, -0.55])
    p, q = W.tangent_pair(n)
    for i in range(-3, 4):
        for j in range(-3, 4):
            w.part = "mirror"
            w.plate(c + p * 25 * i + q * 25 * j, n, p, (20, 14, 20), SKY if (i + j) % 2 else W.BLUE)
    for k, (x, z) in enumerate(((180.0, 700.0), (-330.0, 610.0))):           # two golf balls
        ball(w, np.array([x, ground(x, z) + 34, z]), 21, W.BLUE, "golf ball", 12, 9)


def earth(w):
    """And the Earth, the size of a thumb."""
    c = np.array([-560.0, 620.0, 430.0])
    r = 136
    lit = W.unit([0.75, 0.30, -0.6])
    for i, d in enumerate(W.fibonacci(150)):
        if float(d @ lit) > -0.28:
            land_here = math.sin(3.0 * d[0] + 1.0) + math.sin(4.1 * d[1]) + math.sin(3.3 * d[2] + 2) > 0.75
            w.part = "Earth"
            w.plate(c + d * (r + 9 * land_here), d, W.tangent_pair(d)[0], (34, 19, 34), W.BLUE if land_here else SKY)
    for k in range(6):                                                       # weather, all of it over there
        for i in range(12):
            a = 0.20 * i + 1.1 * k
            b = -0.9 + 0.34 * k + 0.10 * math.sin(3 * a)
            d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if float(d @ lit) > -0.1:
                w.part = "weather"
                w.plate(c + d * (r + 31), d, np.cross(UP, d), (13, 8, 29), W.BLUE)
    for m in range(5):                                                       # the thin blue line round it is everybody's air
        rr = r + 52 + 27 * m
        p, q = W.tangent_pair(W.unit(c))
        n = int(math.tau * rr / 34)
        for i in range(n):
            f = math.tau * i / n
            o = p * math.cos(f) + q * math.sin(f)
            if fits(c + o * rr, 462, 1140) and (m == 0 or (i + m) % 3 == 0):
                w.part = "air"
                w.plate(c + o * rr, W.unit(c), np.cross(W.unit(c), o), (15, 13, 28), SKY)


def dark(w):
    """The hills, close, because there is no air to make them look far, and a sky that is black in the daytime."""
    for i in range(110):
        f = math.tau * i / 110
        if math.sin(f) < 0.10:
            continue                                                         # none on the side you come from
        h = 1 + int(3.2 + 2.4 * math.sin(3 * f) + 1.6 * math.sin(7 * f + 1))
        for j in range(max(1, h)):
            c = np.array([math.cos(f) * (1010 - 24 * j), -400 + 47.0 * j, math.sin(f) * (1010 - 24 * j)])
            if fits(c, far=1135):
                w.part = "hills"
                w.plate(c, W.unit([-math.cos(f), 0.7, -math.sin(f)]), [-math.sin(f), 0, math.cos(f)], (44, 17, 50), SKY if j < h - 1 else W.BLUE)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    machine(w)
    flag(w)
    earth(w)
    boots(w)
    floor(w)
    dark(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "machine", "ladder", "legs", "dish", "flag", "golf ball", "mirror", "boot", "Earth", "weather", "air", "stone", "dust", "hills")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 120, -1120], [40, -230, 0], 104),
    "machine": eye([20, -160, -1060], [360, -420, -520], 100),
    "above": eye([-200, 980, -520], [0, -200, 0], 110),
    "Earth": eye([330, -300, 420], [-420, 460, 320], 104),
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Hydrodam", "cytoplasm": ("Airlift", "layers"), "sky": "Rime"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tardigrade", "Mass", 3), ("Hare", "Time", 3), ("Moth", "Space", 3), ("Lantern", "Charge", 3))]
HIVES = []
