"""A basilisk lizard running across the top of a pond on its back legs, and the core is what it is running over.

It can do this for about five yards. The far side is six.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "basilisk"
SEED = 1033
NAME = "Whatever You Do Do Not Stop"
DESCRIPTION = "A basilisk gets away from things by running over water. It slaps a foot down, pushes against the hole it has made, and is gone before the hole fills in. This only works if nobody stops to think about it. The core is the next step. Fly along behind through the rings it has left, under its feet, and up past its chin."
PARTS = {"nucleus": "Mummycase", "membrane": "Hurdles", "cytoplasm": ("Reedbed", "streams"), "sky": "Itsaideverytenminutes"}
ORIGIN = {
    "maker": "a living basilisk and the skin on still water",
    "today": "a creature either swims, walks or flies",
    "needs": "a run: a creature that can cross what would drown it, for as long as it keeps its speed up, and falls in the moment it slows",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, HIDE, CREST = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def leg(w, r, knee, ank, toe, wide, part="leg"):
    for a, b_, w0, w1 in ((r, knee, wide * 1.25, wide), (knee, ank, wide * 0.9, wide * 0.6)):
        n = max(4, int(np.linalg.norm(b_ - a) / 40))
        tube(w, (hold(a, 470, 1125), hold((a + b_) / 2, 470, 1125), hold(b_, 470, 1125)), [(0, w0), (1, w1)], [(0, w0), (1, w1)], n, 36, lambda s, f, i, q: (part, HIDE), back=Z, lo=470, hi=1130, thick=9)
    d = W.unit(toe)
    for i in range(5):                                                     # long toes, fringed
        a = (i - 2) * 0.30
        sd = W.unit(np.cross(d, Y if abs(d @ Y) < 0.8 else Z))
        v = W.unit(d * math.cos(a) + sd * math.sin(a))
        w.part = "toe"
        w.rod([hold(ank + v * L, 455, 1130) for L in (24, 60, 96, 132)], 34, 30, 34, CREST if i % 2 == 0 else W.BLUE, normal=np.cross(v, sd), taper=lambda t: 1.1 - 0.4 * t)


def lizard(w):
    P = [at(-1040, -30, 330), at(-1000, 420, 330), at(-640, 680, 300), at(-250, 660, 260), at(60, 710, 250), at(330, 850, 250)]
    b = tube(w, P, [(0, 12), (0.3, 30), (0.52, 62), (0.72, 108), (0.9, 94), (1, 66)], [(0, 14), (0.3, 36), (0.52, 72), (0.72, 116), (0.9, 98), (1, 66)], 36, 40,
             lambda s, f, i, q: ("belly", W.BLUE) if math.cos(f) < -0.66 else ("tail" if s < 0.5 else "hide", W.BLUE if i % 6 == 0 else HIDE), lo=560, hi=1125, thick=10)
    h = at(480, 825, 290)
    g = W.unit(at(0.93, -0.20, 0.30))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h - g * 20, (s_, o, g), (98, 102, 136), 120, (38, 16, 38), HIDE)
    for m, dn in ((1, 0.02), (-1, 0.40)):                                  # mouth open, out of breath
        w.part = "jaw"
        v = W.unit(g - o * dn)
        for x in (-1, 0, 1):
            w.rod([h + v * L + s_ * x * (48 - 0.10 * L) - o * (8 + 22 * (m < 0)) for L in (124, 162, 200, 238, 272)], 36, 30, 35, W.BLUE if m < 0 and x == 0 else HIDE, normal=o, taper=lambda t: 1.1 - 0.4 * t)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 98 + o * 34 + g * 34
        w.ring(e, s_ * m, 44, 26, 40, 10, CREST, face="axis")
        w.plate(e + s_ * m * 6, s_ * m, g, (38, 28, 38), W.BLUE)
    for i in range(6):                                                     # the crest on its head
        v = W.unit(o * 0.9 - g * (0.02 + 0.26 * i))
        L = 215 * math.sin(math.pi * (0.30 + 0.45 * i / 5))
        w.part = "crest"
        w.rod([hold(h + o * 30 - g * 20 + v * x, 500, 1135) for x in np.linspace(118, L + 26, 5)], 40, 42, 30, CREST if i % 3 else W.BLUE, normal=s_)
    for s0, s1, top in ((0.66, 0.90, 170), (0.36, 0.60, 130)):             # two sails down its back
        n = 15
        for i in range(n):
            s = s0 + (s1 - s0) * i / (n - 1)
            _c, z, o_, sd = b.frame(s)
            L = top * math.sin(math.pi * (0.10 + 0.80 * i / (n - 1))) ** 0.7
            m_ = max(2, int(L / 40))
            for j in range(m_):
                p = b.at(s, 0, 8) + W.unit(o_ - z * 0.3) * L * (j + 0.5) / m_
                if np.linalg.norm(p) < 1135:
                    w.part = "sail"
                    w.plate(p, sd, W.unit(o_ - z * 0.3), (30, 50, L / m_ * 0.86), W.BLUE if j == m_ - 1 else CREST)
    hip = b.path(0.66)
    leg(w, hip + Z * 90, at(-40, 420, 470), at(180, 250, 520), at(0.75, -0.35, 0.30), 62)          # pushing off the core
    leg(w, hip - Z * 60, at(-560, 380, 120), at(-700, 40, 160), at(-0.55, -0.80, 0.10), 58)          # coming off the last one
    sh = b.path(0.93)
    leg(w, sh + Z * 80, sh + at(40, -190, 170), sh + at(170, -300, 210), at(0.8, -0.35, 0.2), 38, "arm")
    leg(w, sh - Z * 70, sh + at(-60, -190, -110), sh + at(60, -260, -190), at(0.7, -0.5, -0.2), 38, "arm")


def pond(w):
    """Every step it has taken, each ring wider than the next, and the skin of the water below."""
    for i, (c, r, up) in enumerate(((at(-700, -130, 180), 96, 3), (at(-520, -560, -330), 130, 4), (at(-60, -760, -480), 150, 4), (at(470, -700, -330), 160, 4), (at(860, -330, 0), 130, 3))):
        ax = W.unit(c)
        a, b_ = W.tangent_pair(ax)
        for j in range(up):
            rr = r * (0.55 + 0.42 * j)
            n = max(9, int(math.tau * rr / 58))
            for q in range(n):
                f = math.tau * (q + 0.5 * (j % 2)) / n
                v = a * math.cos(f) + b_ * math.sin(f)
                p = c + v * rr
                if 500 < np.linalg.norm(p) < 1120:
                    w.part = "ring"
                    w.plate(p, W.unit(ax * -1 + v * 0.5), W.unit(np.cross(ax, v)), (38, 10, 48), WATER if (q + j) % 4 else W.BLUE)
        for q in range(9):                                                 # a crown of drops
            f = math.tau * q / 9 + i
            v = a * math.cos(f) + b_ * math.sin(f)
            w.part = "drop"
            for L in (60, 104, 140):
                p = c + v * (r * 0.35 + 0.55 * L) - ax * L
                if 480 < np.linalg.norm(p) < 1120:
                    w.plate(p, v, W.unit(v * 0.6 - ax), (26 - 0.1 * L, 16, 32), WATER)
    for q, d in enumerate(W.fibonacci(330)):
        if d @ Y > -0.50:
            continue
        w.part = "pond"
        w.plate(d * (1010 + 14 * math.sin(q)), -d, W.unit(np.cross(d, X)), (112, 10, 82), W.BLUE if q % 4 == 0 else WATER)


def build(w):
    lizard(w)
    pond(w)
    B.first(w, "eye", "jaw", "head", "crest", "toe", "arm", "leg", "sail", "hide", "belly", "tail", "drop", "ring", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 100, 1165).tolist(), "target": at(0, 100, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 620, 1000).tolist(), "target": at(260, 720, 260).tolist(), "fov": 96},
    "feet": {"pos": at(-120, -160, 1000).tolist(), "target": at(-120, 340, 200).tolist(), "fov": 104},
    "behind": {"pos": at(-820, 320, -560).tolist(), "target": at(0, 200, 100).tolist(), "fov": 108},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WaterStrider", "Time"), ("Heron", "Mass"), ("TreeFrog", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
