"""There are sixty-two million people, and it has got as far as you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itgoesding"
SEED = 2900
NAME = "It Goes Ding and That Is You"
DESCRIPTION = "They count everybody, every ten years. And the last time that they did it, there were so many people that it took them eight years to add it up. So they had nearly got to the next one. And there was a man who had been on a train, and the guard punched his ticket. He punched it here if you had got light hair, and there if you had got a big nose, so that you could not give it to somebody else. And he thought, oh. So you are a card. There is a hole if you are a boy, and a hole for how old, and a hole if you can read. And a lady puts you in the machine and pulls the handle down, and there are a lot of pins on springs. And where there is a hole then a pin goes through it, and it gets its foot wet, and a clock goes round by one. And then it goes ding. And that is you done. She could do seven thousand people before she went home. And they had it all added up by the summer. And everybody was cross, because they had thought that there were a lot more of them than that. They said that the machine had left people out."
SUBJECT = "Hollerith tabulating machine, 1890 census, punched cards, Herman Hollerith, pin press, mercury cups, counter dials"
ORIGIN = {
    "maker": "a guard on a train who punched somebody's ticket for having a big nose",
    "today": "ding",
    "needs": "sixty-two million more goes",
}
CARD, DIAL, PIN = W.TEAMS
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


def card(w, c, n, along, k, seed, part="card", nx=12, ny=5):
    """Somebody. The holes are what they are like."""
    n, along = W.unit(n), W.unit(along)
    along = W.unit(along - n * (along @ n))
    up = np.cross(n, along)
    for i in range(nx):
        for j in range(ny):
            if i == 0 and j == ny - 1:
                continue                                                     # one corner is off, so that you can not put them in upside down
            if (i * 7 + j * 11 + seed * 5 + i * j * 3) % 13 == 0 and 0 < i < nx - 1:
                continue
            p = c + along * k * (i - (nx - 1) / 2) + up * k * (j - (ny - 1) / 2)
            if fits(p, 440, 1168):
                rim = i in (0, nx - 1) or j in (0, ny - 1)
                w.part = part
                w.plate(p, n, along, (k * 0.92, 10 if k > 30 else 8, k * 0.92), CARD if rim else W.BLUE)


def build(w):
    for i in range(10):                                                      # forty clocks, and they go round by one
        for j in range(4):
            az = -1.12 + 2.24 * (i + 0.5) / 10
            y = 590 - 215 * j
            c = np.array([math.sin(az) * 990, y, math.cos(az) * 990 - 60])
            c = c * min(1, 1090 / np.linalg.norm(c))
            n = W.unit(np.array([-c[0], 0, -c[2]]))
            a = np.cross(UP, n)
            for r, dom, m in ((88, DIAL, 18), (58, W.BLUE, 12), (26, W.BLUE, 6)):
                for k in range(m):
                    g = math.tau * k / m
                    o = a * math.cos(g) + UP * math.sin(g)
                    if fits(c + o * r, 460, 1172):
                        w.part = "dial"
                        w.plate(c + o * r, n, np.cross(n, o), (27 if r < 80 else 17, 13, math.tau * r / m * 0.9), dom)
            for long, g in ((78, 1.57 - (i * 2.1 + j * 1.3)), (50, 1.57 - (i * 0.7 + j * 2.9))):
                o = a * math.cos(g) + UP * math.sin(g)
                w.part = "clock hand"
                w.plate(c + n * 22 + o * long * 0.45, n, o, (11, 10, long), DIAL)
    for x in range(-9, 10):                                                  # the desk that it is all in
        for y in range(3):
            az = 0.125 * x
            p = np.array([math.sin(az) * 1000, -250.0 - 62 * y, math.cos(az) * 1000 - 60])
            p = p * min(1, 1110 / np.linalg.norm(p))
            if fits(p, 460, 1168):
                w.part = "desk"
                w.plate(p, [-p[0], 0, -p[2]], np.cross(UP, p), (57, 17, 112), DIAL if y == 0 else W.BLUE)
    c = np.array([0.0, -640.0, -250.0])                                      # and a lot of pins, on springs
    card(w, c + UP * -40, UP, X, 72.0, 3, "great card", 13, 6)
    for i in range(12):
        for j in range(5):
            p = c + X * 72 * (i - 5.5 + 0.0) + Z * 72 * (j - 2)
            through = (i * 7 + j * 11) % 4 == 0
            for m in range(3):
                q = p + UP * (68 + 33 * m - (38 if through else 0))
                if fits(q, 440, 1165):
                    w.part = "pin"
                    w.plate(q, X, UP, (15, 15, 29), PIN if through or m == 0 else W.BLUE)
    for i in range(-6, 7):
        for j in (-1, 1):
            p = c + X * 72 * i + Z * 205 * j + UP * 130
            if fits(p, 440, 1165):
                w.part = "press"
                w.plate(p, Z, X, (34, 24, 66), PIN if i % 3 == 0 else W.BLUE)
    for e in (-1, 1):
        for m in range(6):
            p = c + X * 505 * e + UP * (-60 + 40 * m) + Z * 60
            if fits(p, 440, 1165):
                w.part = "press"
                w.plate(p, X, UP, (54, 26, 37), PIN)
    h0, h1 = c + X * 500 + UP * 190, c + X * 690 + UP * 430 - Z * 120        # she pulls the handle down
    for m in range(6):
        p = h0 + (h1 - h0) * (m + 0.5) / 6
        w.part = "handle"
        w.plate(p, Z, h1 - h0, (27, 27, 48), PIN if m < 5 else CARD)
    for q in W.fibonacci(22):
        w.part = "knob"
        w.plate(h1 + UP * 34 + q * 40, q, W.tangent_pair(q)[0], (30, 11, 30), PIN)
    man(w, np.array([770.0, -640.0, -420.0]), UP, np.array([-0.9, 0, 0.3]), DIAL, 1.9, ((0.7, 0.9), (0.6, 0.2)), part="lady")
    for m in range(4):
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            r = (22 + 10 * m) * 1.9
            p = np.array([770.0, -640.0 + (76 - 17 * m) * 1.9, -420.0]) + o * r
            if fits(p, 440, 1170):
                w.part = "skirt"
                w.plate(p, o + UP * 0.5, UP - o * 0.5, (math.tau * r / 12 * 0.9, 9, 31), DIAL if m % 2 else W.BLUE)
    for m in range(5):                                                       # the bell
        r = (24, 54, 66, 72, 92)[m]
        k = max(6, round(math.tau * r / 32))
        for i in range(k):
            g = math.tau * i / k
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "bell"
            w.plate(np.array([0.0, 790.0 - 34 * m, -250.0]) + o * r, o + UP * (1.2 if m == 0 else 0.2), np.cross(UP, o), (32, 12, math.tau * r / k * 0.92), PIN if m in (0, 4) else W.BLUE)
    for k, r in enumerate((150, 200, 255)):
        for i in range(20):
            g = math.tau * i / 20
            if abs(math.sin(g)) < 0.75:
                o = np.array([math.cos(g), math.sin(g), 0])
                p = np.array([0.0, 730.0, -260.0]) + o * r
                if fits(p, 470, 1165):
                    w.part = "ding"
                    w.plate(p, o, np.cross(Z, o), (10, 13, r * 0.25), PIN)
    n = 26                                                                   # and there is everybody else, waiting
    for i in range(n):
        t = i / (n - 1)
        g = 3.5 + 4.6 * t
        r = 900 - 40 * math.sin(6 * t)
        p = np.array([math.sin(g) * r * 0.86, -470 + 960 * t + 40 * math.sin(9 * t), math.cos(g) * r * 0.86])
        if p[2] < 330 and not (abs(p[0]) < 170 and p[1] > 440):
            card(w, p, np.array([math.sin(g + 0.5), 0.35 * math.sin(3 * i), math.cos(g + 0.5)]), np.array([math.cos(g), 0.3, -math.sin(g)]), 27.0, i, "card", 8, 4)
    for i in range(300):
        g = i * W.GOLDEN
        r = 760 * math.sqrt((i + 0.5) / 300)
        p = np.array([r * math.sin(g), -850.0, r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "floor"
            w.plate(p, UP, [math.cos(g), 0, -math.sin(g)], (58, 10, 50), W.BLUE if i % 8 else CARD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knob", "handle", "bell", "clock hand", "lady", "skirt", "pin", "press", "dial", "great card", "card", "desk", "ding", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, -20, 0], 122),
    "pins": eye([-420, -380, -960], [0, -620, -200], 92),
    "dials": eye([-300, 260, -640], [260, 240, 900], 104),
    "lady": eye([420, -260, -1010], [720, -460, -400], 84),
}
PARTS = {"nucleus": "Doingthehall", "membrane": "Telegraph", "cytoplasm": ("Coin", "even"), "sky": "Pylons"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
