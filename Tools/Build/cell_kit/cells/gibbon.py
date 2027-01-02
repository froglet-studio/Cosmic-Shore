"""A gibbon hanging from a branch by one hand, with the core in its feet and the other arm already on its way to the next one.

It can cross fifteen metres of nothing at a time. It has let go on purpose more often than you have done anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gibbon"
SEED = 733
NAME = "It Lets Go on Purpose"
DESCRIPTION = "A gibbon is on its way through the treetops with the core in its feet, hanging from a branch by four fingers. Its arms are longer than the rest of it. Fly up the arm from shoulder to hand, over the branch and along the other arm to where the next branch had better be. Then do what it does."
PARTS = {"nucleus": "Gorillatower", "membrane": "Walkingthedog", "cytoplasm": ("Swingby", "even"), "sky": "Untildark"}
ORIGIN = {
    "maker": "a living gibbon and a gap in the trees",
    "today": "a creature that moves pushes",
    "needs": "a swinger: a creature that goes from one spindle to the next by its hands, faster than anything that flies, and takes what it wants with its feet on the way past",
}
Y = W.unit(np.array([0.0, 0.99, 0.08]))
Z = W.unit(np.array([-0.10, 0.0, -0.99]) - Y * (np.array([-0.10, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
FACE, BARK, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def fluff(w, part, body, rows, pane, dom, sd, thick=16, long=1.5):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=1, out=0.12, long=long, thick=thick, seed=sd)


def hand(w, c, g, up, curl, m=1, size=1.0):
    """Four long fingers and a thumb. `g` the way they point, `up` the back of the hand, `curl` how far they close."""
    g = W.unit(g)
    up = W.unit(up - g * (up @ g))
    s_ = np.cross(up, g)
    w.part = "hand"
    ball(w, c, (s_, up, g), (56 * size, 28 * size, 66 * size), 34, (30 * size, 14, 32 * size), BARK)
    for j in range(5):
        a = (j - 1.5) * 0.17 if j < 4 else 0.95 * m
        d = W.unit(g * math.cos(a) + s_ * math.sin(a))
        L = 5 if j < 4 else 3
        p, t = c + d * 66 * size, 0.0
        for i in range(L):
            q = d * math.cos(t) - up * math.sin(t)
            w.plate(hold(p + q * 18 * size, 474, 1135), up * math.cos(t) + d * math.sin(t), q, (24 * size, 22 * size, 33 * size), BARK)
            p, t = p + q * 38 * size, t + curl
    return c


def gibbon(w):
    brown = lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else FUR
    c = at(-40, 610, 190)
    look = W.unit(Z * 0.90 - Y * 0.42 - X * 0.10)
    up = W.unit(Y + X * 0.16 - look * ((Y + X * 0.16) @ look))
    x = np.cross(up, look)
    for m in (-1, 1):
        e = c + x * m * 74 + up * 30 + look * 196
        w.part = "eye"
        w.plate(e + look * 30, look, up, (24, 14, 26), W.BLUE)
        w.ring(e + look * 18, look, 42, 32, 18, 11, FUR, face="axis")
        w.part = "nostril"
        w.plate(c + look * 246 - up * 48 + x * m * 20, look, up, (16, 14, 24), W.BLUE)
    w.part = "mouth"
    w.rod([c + look * (238 - 0.004 * t * t) - up * (98 - 0.0016 * t * t) + x * t for t in (-90, -54, -18, 18, 54, 90)], 18, 16, 34, FACE, normal=look)
    for q, d in enumerate(W.fibonacci(560)):
        if d[1] < -0.93 or d[2] < -0.85:
            continue
        r = math.hypot(d[0], (d[1] + 0.05) * 1.05)
        out = W.unit(x * d[0] / 236 + up * d[1] / 226 + look * d[2] / 214)
        kind = "face" if d[2] > 0 and r < 0.60 else "ruff" if d[2] > -0.1 and r < 0.90 else "crown"
        w.part = kind
        w.plate(c + (x * d[0] * 236 + up * d[1] * 226 + look * d[2] * 214) * (1.0 if kind == "face" else 1.07), out, W.unit(up - out * (up @ out) + x * 1e-3), (33, 18, 37), {"face": BARK, "ruff": FACE, "crown": FUR}[kind])
    torso = B.Body(B.path(B.bezier([at(60, 520, -190), at(20, 260, -600), at(-60, -160, -650), at(-60, -520, -500)], 30), 24), [(0, 210), (0.4, 300), (1, 200)], [(0, 130), (0.4, 170), (1, 140)], back=-Z)
    fluff(w, "torso", torso, 22, 54, brown, 5)
    # the arm it hangs by
    grip = at(770, 740, 60)
    a1 = B.Body(B.path(B.bezier([at(230, 440, -260), at(660, 180, -150), at(1010, 300, 30), grip - Y * 90 + X * 50], 40), 30), [(0, 104), (0.5, 66), (1, 44)], [(0, 104), (0.5, 66), (1, 44)], back=Z)
    fluff(w, "arm", a1, 23, 38, brown, 7)
    hand(w, grip - Y * 26 + Z * 60, Y, Z, 0.62, 1, 1.15)
    # and the one that is on its way
    a2 = B.Body(B.path([hold(p, 520, 1060) for p in B.bezier([at(-250, 420, -230), at(-760, 560, -60), at(-1010, 260, 200), at(-960, -160, 400)], 40)], 30), [(0, 104), (0.45, 68), (1, 44)], [(0, 104), (0.45, 68), (1, 44)], back=Z)
    fluff(w, "arm", a2, 28, 38, brown, 9)
    z = W.unit(a2.path(1.0) - a2.path(0.94))
    hand(w, a2.path(1.0) + z * 40, z, Z - X * 0.3, 0.16, -1, 1.15)
    for m in (-1, 1):                                                      # legs up, and the core in its feet
        leg = B.Body(B.path([hold(p, 560, 1060) for p in B.bezier([at(m * 150 - 50, -500, -480), at(m * 640 - 50, -780, -220), at(m * 780, -600, 240), at(m * 400, -400, 400)], 40)], 30), [(0, 142), (0.5, 88), (1, 50)], [(0, 142), (0.5, 88), (1, 50)], back=Z)
        fluff(w, "leg", leg, 21, 42, brown, 12 + m)
        c_, g = leg.path(1.0), W.unit(leg.path(1.0) - leg.path(0.94))
        hand(w, c_ + g * 30, g + Y * 0.4, c_, 0.20, m, 1.2)


def trees(w):
    b = tube(w, (at(-1010, 330, -240), at(-420, 960, -160), at(180, 1060, -40), at(640, 880, 40), at(1000, 480, 90)), [(0, 40), (0.6, 62), (1, 74)], [(0, 40), (0.6, 62), (1, 74)], 42, 40,
             lambda s, f, i, q: ("branch", W.BLUE if i % 11 == 5 else BARK), back=Z, lo=900, hi=1040)
    low = tube(w, (at(-900, -640, 120), at(-300, -960, 60), at(420, -960, -40), at(960, -480, -200)), [(0, 34), (1, 58)], [(0, 34), (1, 58)], 36, 38, lambda s, f, i, q: ("branch", W.BLUE if i % 11 == 5 else BARK), back=Z, lo=960, hi=1040)
    for body_, n, sgn in ((b, 21, 1), (low, 17, -1)):
        for k in range(n):
            s = 0.03 + 0.94 * k / (n - 1)
            p, z, u, v = body_.frame(s)
            o = -W.unit(p) * (0.7 if k % 2 else 0.2) + Z * (1 if k % 3 else -0.8)
            d = W.unit(o + z * 0.5 * (1 if k % 2 else -1))
            n_ = W.unit(np.cross(d, z) + Z * 0.2)
            n_ = W.unit(n_ - d * (n_ @ d))
            s_ = np.cross(d, n_)
            for i in range(6 if k % 2 or sgn > 0 else 0):                # one big leaf, folded down the middle
                t = (i + 0.5) / 6
                wd = 74 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.8
                for h in (-1, 1):
                    q = p + d * (body_.wide(s) + 26 + 232 * t) + s_ * h * (wd / 2 + 5) - n_ * 50 * t * t
                    if 500 < np.linalg.norm(q) < 1130:
                        w.part = "leaf"
                        w.plate(q, n_ + s_ * h * 0.4, d - n_ * 0.4 * t, (wd, 20, 35), FACE if (i + k) % 6 else W.BLUE)


def build(w):
    gibbon(w)
    trees(w)
    B.first(w, "eye", "nostril", "mouth", "face", "ruff", "hand", "crown", "arm", "leg", "torso", "branch", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1165).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
    "face": {"pos": at(-80, 520, 1060).tolist(), "target": at(-20, 600, 160).tolist(), "fov": 84},
    "arm": {"pos": at(-1000, 640, 520).tolist(), "target": at(0, 460, 0).tolist(), "fov": 104},
    "feet": {"pos": at(330, -640, 940).tolist(), "target": at(0, -300, 100).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anthurium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Toucan", "Time"), ("Moth", "Space"), ("Flittermouse", "Charge"))]
HIVES = []
