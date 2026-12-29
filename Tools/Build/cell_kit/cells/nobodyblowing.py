"""Four small sails in a glass, and nobody can blow on them, and round they go.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodyblowing"
SEED = 2753
NAME = "There Is No Wind in There and It Is Going Round"
DESCRIPTION = "It was in the optician's window. There is a glass ball with nearly nothing in it, and four little sails on a pin, black on one side and white on the other. The sun comes round the corner of the bank and they begin to turn. They have not got a motor. Everybody stops to look, and somebody always says that it is the light pushing. It is not. It is going the wrong way for that. It is the last bit of air in there. It gets warm by the black side, and it creeps round the edge to it from the cold side, and that is enough. When a cloud comes over it has a rest."
SUBJECT = "A Crookes radiometer, a light mill, four vanes black and white in a glass bulb turning in sunlight."
ORIGIN = {
    "maker": "a man who was trying to weigh something very carefully",
    "today": "it is in the optician's window, going round",
    "needs": "the sun to come round the corner of the bank",
}
GLASS, DARK, SUN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def sail(w, f):
    """One sail, stood on its corner: black on one side and white on the other."""
    o = np.array([math.cos(f), 0, math.sin(f)])
    t = np.cross(UP, o)                                                      # the way it is going
    n = 8
    e = 52.0
    c = o * 752
    for i in range(n):
        for j in range(n):
            a = (i - (n - 1) / 2) * e
            b = (j - (n - 1) / 2) * e
            p = c + W.unit(o + UP) * a + W.unit(UP - o) * b
            edge = i in (0, n - 1) or j in (0, n - 1)
            w.part = "white"
            w.plate(p + t * 15, t, W.unit(UP + o), (e - 4, 12, e - 4), W.BLUE)
            w.part = "dark"
            w.plate(p - t * 15, -t, W.unit(UP + o), (e - 4, 15, e - 4), DARK if not edge or (i + j) % 2 else W.BLUE)
    for k in range(3):                                                       # the arm of it, in to the pin
        w.part = "arm"
        w.plate(o * (452 + 17 * k), UP, o, (24, 24, 15), W.BLUE)
    creep = 9                                                                # and the air, creeping round the edge of it
    for s in range(-1, 2):
        base = c + UP * 190 * s + o * (250 - 70 * abs(s))
        for k in range(creep):
            g = math.pi * (k / (creep - 1) - 0.5)
            p = base + o * math.cos(g) * 58 - t * math.sin(g) * 96
            u = -o * math.sin(g) * 58 - t * math.cos(g) * 96
            if fits(p, 470, 1120):
                w.part = "air"
                w.plate(p, W.unit(o * math.cos(g) - t * math.sin(g)), u, (17, 9, 27), SUN)


def pin(w):
    """The pin that they turn on, and the cup on top of it."""
    for e in (-1, 1):
        for k in range(9):
            y = e * (450 + 42 * k)
            for a in range(4):
                g = math.tau * a / 4
                q = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "pin"
                w.plate(q * 14 + UP * y, q, UP, (24, 10, 38), DARK if k % 4 == 0 else W.BLUE)


def bulb(w):
    """The glass: only the ribs of it, and a bright patch where the window is in it."""
    R = 1122
    for m in range(8):
        f = math.tau * (m + 0.5) / 8
        for k in range(40):
            t = math.pi * (k + 0.5) / 40 * 0.90
            p = R * np.array([math.sin(t) * math.cos(f), math.cos(t), math.sin(t) * math.sin(f)])
            w.part = "glass"
            w.plate(p, W.unit(p), [math.cos(t) * math.cos(f), -math.sin(t), math.cos(t) * math.sin(f)], (26, 11, R * math.pi * 0.90 / 40 - 5), GLASS)
    for y in (560, 0, -560):
        r = math.sqrt(R * R - y * y)
        n = int(math.tau * r / 84)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "glass"
            w.plate(o * r + UP * y, W.unit(o * r + UP * y), np.cross(UP, o), (22, 11, math.tau * r / n - 5), GLASS)
    for i in range(4):
        for j in range(5):                                                   # four panes, bent
            a = -2.35 + 0.115 * i + (0.05 if i > 1 else 0)
            b = 0.42 + 0.115 * j + (0.05 if j > 2 else 0)
            p = (R - 28) * np.array([math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)])
            w.part = "window"
            w.plate(p, W.unit(p), UP, (112, 9, 112), W.BLUE)
    for m in range(4):
        r = 210 - 34 * m
        for i in range(18):
            f = math.tau * i / 18
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "stem"
            w.plate(o * r + UP * (-990 - 41 * m), W.unit(o - UP * 0.7), UP, (math.tau * r / 18 - 4, 13, 46), DARK if m % 2 else W.BLUE)


def sun(w):
    """The sun, coming in over the roof of the bank."""
    d = W.unit([1.0, -0.62, 0.75])
    a, b = W.tangent_pair(d)
    for i in range(7):
        for j in range(-1, 2):
            o = a * (i - 3) * 150 + b * j * 330 + b * 90 * (i % 2)
            for k in range(26):
                p = o + d * (-1080 + 84 * k)
                if not fits(p, 500, 1085):
                    continue
                az = math.atan2(p[2], p[0])
                off = min(abs((az - TURN - math.tau * m / 4 + math.pi) % math.tau - math.pi) for m in range(4))
                if off * math.hypot(p[0], p[2]) < 70 and abs(p[1]) < 300:
                    break
                w.part = "sun"
                w.plate(p, a, d, (19, 19, 66), SUN)


TURN = 0.42


def build(w):
    for m in range(4):
        sail(w, TURN + math.tau * m / 4)
    pin(w)
    sun(w)
    bulb(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dark", "white", "air", "pin", "arm", "sun", "window", "stem", "glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 260, -1090], [0, 0, 0], 114),
    "sail": eye([-240, 160, -1040], [-300, 0, -680], 100),
    "above": eye([300, 960, -420], [0, 0, 0], 108),
    "back": eye([-560, -160, 900], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Lookingatyou", "membrane": "Itisthatway", "cytoplasm": ("Regattaday", "layers"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
