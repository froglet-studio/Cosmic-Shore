"""It has got a different one of him in every window.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "floorsofthelift"
SEED = 2936
NAME = "He Had to Be Let Down on a Rope"
DESCRIPTION = "There was going to be a tall building, but nobody would go up it. You had to walk. And there was a lift, but it was only for sacks, because sometimes the rope went. And when the rope went then that was that. So a man who made beds thought about it. And he got a spring, off a cart, and he put it on the top where the rope goes on. And when the rope is pulling then the spring is bent. And if it is not pulling then the spring goes straight, and it sticks out at the sides and it gets hold of the wall. That was all. And he wrote to people, and nobody bought one. So he went to the big fair, in the glass palace, and he had one built, right up to the ceiling, with no sides on, so that you could see. And he got in, with some barrels, in his tall hat. And they pulled him up to the top. And everybody was looking. And there was a man up there with an axe. And he said, cut it. And the man cut the rope. And all the ladies screamed. And it went down as much as this. And it stopped. And he took off his hat, and he said, all safe, gentlemen, all safe. He did it every hour. And after that you could have as many floors as you liked. It used to be that the poor people were at the top. And then it was all the other way up."
SUBJECT = "Elisha Otis safety elevator demonstration 1854, Crystal Palace New York, safety brake, axe cuts hoisting rope, skyscrapers"
ORIGIN = {
    "maker": "a man who made beds, and a spring off a cart",
    "today": "somebody has cut the rope, and he has come down as much as this",
    "needs": "you to clap, and then to go and live on the tenth floor",
}
PALACE, CROWD, LIFT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

AT = -590.0                                                                  # how near the lift is


def build(w):
    for s in (-1, 1):                                                        # two posts, with teeth in for the spring to catch on
        for m in range(-15, 17):
            p = np.array([s * 235.0, 50.0 * m, AT])
            if fits(p, 455, 1160):
                w.part = "post"
                w.plate(p, X * s, UP, (58, 26, 46), LIFT)
                if m % 1 == 0:
                    w.part = "tooth"
                    w.plate(p - X * s * 27, UP - X * s * 0.7, Z, (26, 13, 46), LIFT)
        for z in (-120, 120):
            T.limb(w, [np.array([s * 235.0, 760, AT]), np.array([s * 330.0, 0, AT + z * 0.8]), np.array([s * 430.0, -760, AT + z * 1.4])], 15, PALACE, 48)
    for i in range(-6, 7):
        p = np.array([40.0 * i, 812.0, AT])
        if fits(p, 455, 1165):
            w.part = "beam"
            w.plate(p, UP, X, (70, 34, 37), LIFT)
    floor = -90.0
    for i in range(-4, 5):                                                   # it has got no sides on, so that you can see
        for j in range(-3, 4):
            p = np.array([46.0 * i, floor, AT + 46.0 * j])
            if fits(p, 440, 1160):
                w.part = "lift"
                w.plate(p, UP, Z, (42, 20, 42), LIFT)
    for s in (-1, 1):
        for m in range(8):
            w.part = "lift"
            w.plate(np.array([s * 190.0, floor + 30 + 46.0 * m, AT]), X, UP, (30, 15, 42), LIFT)
    for i in range(-9, 10):                                                  # the spring. It has gone straight, and it has got hold
        x = 24.0 * i
        w.part = "spring"
        w.plate(np.array([x, floor + 400 + 26 * math.cos(x / 230 * 1.5), AT]), UP - X * 0.2 * math.sin(x / 150), X, (48, 17, 22), CROWD)
    for k in range(9):                                                       # the rope, that bit is still on the lift, and it is falling about
        p = np.array([26 * math.sin(k * 1.1), floor + 440 + 22.0 * k - 1.3 * k * k, AT - 10 * k])
        w.part = "rope"
        w.plate(p, Z, UP + X * 0.7 * math.cos(k * 1.1), (16, 14, 21), CROWD)
    for k in range(7):
        p = np.array([0.0, 660.0 + 22 * k, AT])
        w.part = "rope"
        w.plate(p, Z, UP, (16, 14, 20), CROWD)
    man(w, np.array([-20.0, floor + 14, AT - 60]), UP, -Z, PALACE, 1.25, ((0.35, 1.05), (0.25, 0.0)), hat=None, part="gentleman")
    for m in range(5):                                                       # he has taken his hat off to them
        for e in range(8):
            g = math.tau * e / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            r = 46 if m == 0 else 27
            p = np.array([-92.0, floor + 330 - 17 * m + (12 if m else 0), AT - 140]) + o * r
            w.part = "hat"
            w.plate(p, o if m else UP, UP if m else o, (r * 0.74, 10, 16 if m else 26), CROWD if m == 1 else PALACE)
    for i, x in enumerate((112.0, 142.0, -140.0)):                           # barrels
        for m in range(4):
            r = 34 + 7 * math.sin(math.pi * (m + 0.5) / 4)
            for e in range(9):
                g = math.tau * e / 9
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "barrel"
                w.plate(np.array([x, floor + 24 + 25 * m, AT + (40 if i % 2 else -70)]) + o * r, o, UP, (23, 11, 22), CROWD if m % 3 else PALACE)
    man(w, np.array([150.0, 640, AT]), UP, np.array([-1.0, 0, -0.35]), CROWD, 0.9, ((0.8, 0.5), (0.8, 0.7)), part="axe")
    for i in range(6):
        w.part = "axe"
        w.plate(np.array([84.0 - 13 * i, 752.0 - 9 * i, AT - 50]), Z, X * -1 - UP * 0.7, (12 if i < 5 else 64, 12, 17 if i < 5 else 30), PALACE)
    for tier in range(6):                                                    # everybody has come
        y = -690 + 235.0 * tier
        r = min(1010.0, math.sqrt(1120.0 ** 2 - y * y) - 20)
        n = int(4.5 * r / 62)
        for i in range(n):
            g = -2.25 + 4.5 * (i + 0.5) / n
            o = np.array([math.sin(g), 0, math.cos(g)])
            for k in range(2):
                p = o * (r - 58.0 * k) + UP * y
                if fits(p, 470, 1150):
                    w.part = "gallery"
                    w.plate(p, UP, o, (57, 6, 54), PALACE)
            p = o * (r - 100) + UP * (y + 36)
            if fits(p, 470, 1150):
                w.part = "gallery"
                w.plate(p, o, UP, (57, 6, 50), PALACE if i % 3 else W.BLUE)
            b = o * (r - 34) + UP * (y + 62)
            if i % 2 == 0 and fits(b, 480, 1120):
                w.part = "crowd"
                w.plate(b, -o, UP, (44, 34, 84), CROWD)
                for q in W.fibonacci(8):
                    w.plate(b + UP * 66 + q * 19, q, W.tangent_pair(q)[0], (22, 11, 22), CROWD if q @ o > -0.2 else W.BLUE)
    for k in range(15):                                                      # the ribs of the palace, and it is all glass in between
        g = -2.2 + 4.4 * k / 14
        for i in range(26):
            la = -0.85 + 2.1 * i / 25
            q = np.array([math.sin(g) * math.cos(la), math.sin(la), math.cos(g) * math.cos(la)])
            p = q * 1140
            if q[2] > -0.62:
                w.part = "rib"
                w.plate(p, q, np.cross(q, np.cross(UP, q)), (24, 8, 84), PALACE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "axe", "hat", "gentleman", "barrel", "rope", "spring", "lift", "tooth", "post", "beam", "crowd", "gallery", "rib")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1170], [0, 110, 0], 108),
    "spring": eye([-300, 420, -960], [60, 180, -590], 88),
    "crowd": eye([700, -120, -760], [-560, 60, 560], 104),
    "axe": eye([-420, 900, -820], [80, 620, -560], 88),
}
PARTS = {"nucleus": "Movealongplease", "membrane": "Cathedralworks", "cytoplasm": ("Coin", "even"), "sky": "Office"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Butterfly", "Time", 3), ("Glasscud", "Mass", 3), ("Silkmoth", "Charge", 2))]
HIVES = []
