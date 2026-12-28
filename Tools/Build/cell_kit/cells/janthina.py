"""A violet snail hanging by its foot from a raft of its own bubbles, with the core for the biggest bubble of all.

It cannot swim. If it lets go of the raft that is the end of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "janthina"
SEED = 1184
NAME = "It Must Not Let Go"
DESCRIPTION = "It is a snail, and it lives in the middle of the ocean, and it cannot swim. Nobody seems to have mentioned this to it in time. So it has blown a lot of bubbles, wrapped each one up so that it cannot get out, and stuck them all together into a raft, and it hangs on underneath, upside down, and goes wherever the wind is going. It has never touched the bottom and it is very much hoping not to. Come up past the shell, along the foot, and in among the bubbles."
PARTS = {"nucleus": "Behindtheears", "membrane": "Starfish", "cytoplasm": ("Hatchery", "globes"), "sky": "Straightthrough"}
ORIGIN = {
    "maker": "a living violet snail far out at sea",
    "today": "a creature swims, or sinks, or walks along the bottom",
    "needs": "a creature that builds the thing that keeps it up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOAM, SHELL, FOOT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def raft(w):
    """Every bubble is a cage of hoops, and they are packed against the core and one another."""
    C = []
    for q in range(400):
        a = q * W.GOLDEN; h = 0.10 + 0.86 * ((q * 0.7549) % 1)
        d = at(math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))
        if d @ Z > 0.62 and h < 0.62:                                      # leave the window at the front
            continue
        R = 116 + 80 * ((q * 0.5698) % 1)
        c = d * (R + 500 + 240 * ((q * 0.3247) % 1))
        if np.linalg.norm(c) + R > 1112 or any(np.linalg.norm(c - e) < (R + r) * 0.98 for e, r in C):
            continue
        C.append((c, R))
    for j, (c, R) in enumerate(C):
        ax = W.unit(W.unit(c) + X * 0.4 * math.sin(j * 2.1) + Z * 0.4 * math.cos(j * 1.7))
        u = W.unit(np.cross(ax, at(0.3, 0.2, 0.9))); v = np.cross(ax, u)
        w.part = "bubble"
        for h in (-0.62, 0.0, 0.62):
            r = R * math.sqrt(1 - h * h); m = max(9, int(math.tau * r / 42))
            for k in range(m):
                a = k / m * math.tau; o = (u * math.cos(a) + v * math.sin(a)) * math.sqrt(1 - h * h) + ax * h
                w.plate(c + o * R, o, u * -math.sin(a) + v * math.cos(a), (22, 18, math.tau * r / m * 0.94), W.BLUE if h else FOAM)
        for k in range(4):
            a = k / 4 * math.tau + 0.4
            for h in (-0.33, 0.33, 0.88):
                o = (u * math.cos(a) + v * math.sin(a)) * math.sqrt(1 - h * h) + ax * h
                g = W.unit(ax - o * (ax @ o))
                w.part = "seam"
                w.plate(c + o * R, o, g, (18, 14, R * 0.42), FOAM)


def snail(w):
    # the shell hangs mouth up: one tube that gets wider, wound about a slanting line
    c = at(-90, -700, 370)
    ax = W.unit(at(-0.62, -0.50, 0.60)); u = W.unit(Y - ax * (Y @ ax)); v = np.cross(ax, u)
    n = 74
    for i in range(n):
        t = i / (n - 1)
        a = -t * 3.0 * math.tau
        R = 170 * (1 - t) ** 0.95 + 6; r = 146 * (1 - t) ** 0.95 + 12
        o = u * math.cos(a) + v * math.sin(a)
        p = c + o * R + ax * (210 * t ** 0.9 - 40)
        g = W.unit(u * math.sin(a) - v * math.cos(a))
        m = max(5, int(math.tau * r / 54))
        for q in range(m):
            b = q / m * math.tau
            e = o * math.cos(b) + ax * math.sin(b)
            if math.cos(b) < -0.55:
                continue
            w.part = "shell"
            w.plate(hold(p + e * r, 480, 1132), e, g, (math.tau * r / m * 0.9, 30, max(16, 3.0 * math.tau * (R + r * 0.5) / n * 0.92)), W.BLUE if i % 5 == 4 else SHELL)
    # foot, up to the raft and spread along it
    F = curve([at(130, -640, 330), at(380, -470, 330), at(590, -210, 330), at(640, 90, 300), at(560, 380, 250), at(380, 640, 180)], 540, 900, 32)
    m = len(F)
    path = B.path(F)
    for i in range(m):
        s = (i + 0.5) / m
        p = path(s); g = W.unit(path(min(1, s + .02)) - path(max(0, s - .02))); n_ = W.unit(p - g * (p @ g)); s_ = np.cross(g, n_)
        wd = float(np.interp(s, [0, 0.2, 0.5, 0.8, 1], [90, 110, 130, 110, 40]))
        for q in range(-2, 3):
            w.part = "foot"
            w.plate(p + s_ * q * wd * 0.42 - n_ * 5 * q * q, W.unit(n_ + s_ * q * 0.12), g, (wd * 0.38, 40, 29), W.BLUE if i % 6 == 5 else FOOT)
    # the head, a blunt snout, with two forked horns
    H = curve([at(-260, -590, 330), at(-450, -520, 360), at(-610, -390, 380), at(-690, -240, 380)], 520, 960, 30)
    k = [(0, 104), (0.5, 88), (1, 70)]
    skin(w, B.Body(B.path(H), k, k, back=Z), len(H), 44, 34, lambda s, f, i, q: ("head", W.BLUE if i % 5 == 4 else FOOT))
    g = W.unit(H[-1] - H[-3])
    for m_ in (-1, 1):
        d = W.unit(g * 0.5 + np.cross(g, Z) * m_ * 0.8 + Z * 0.3)
        w.part = "horn"
        w.rod([hold(H[-4] + d * (74 + 32 * j), 480, 1130) for j in range(5)], 26, 26, 30, lambda j, *_: W.BLUE if j == 3 else FOOT)
    w.part = "mouth"
    for q in range(9):
        a = q / 9 * math.tau; u_ = W.unit(np.cross(g, Z)); v_ = np.cross(g, u_)
        w.plate(hold(H[-1] + g * 22 + (u_ * math.cos(a) + v_ * math.sin(a)) * 36, 480, 1130), g, u_, (24, 26, 24), W.BLUE if q % 2 else FOOT)


def top(w):
    """The surface, seen from below: long bright lines."""
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y < 0.80:
            continue
        w.part = "surface"
        w.plate(d * (1140 + 6 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, Z)), (74, 14, 40), W.BLUE if math.sin(16 * (d @ Z) + 4 * (d @ X)) > 0.2 else FOAM)


def build(w):
    snail(w)
    raft(w)
    top(w)
    B.first(w, "mouth", "horn", "head", "foot", "shell", "bubble", "seam", "surface")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "shell": {"pos": at(-420, -880, 860).tolist(), "target": at(-60, -640, 200).tolist(), "fov": 108},
    "raft": {"pos": at(760, 520, 760).tolist(), "target": at(0, 260, 0).tolist(), "fov": 112},
    "below": {"pos": at(700, -780, -300).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantKelp", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Turtle", "Mass"), ("Glaucus", "Charge"), ("Flyingfish", "Time"), ("Mola", "Space"))]
HIVES = []
