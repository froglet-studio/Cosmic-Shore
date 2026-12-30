"""You can shine a red one at it all week. You only need one of the violet ones, once.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "shoutingdoesnothelp"
SEED = 2773
NAME = "Shouting Does Not Help"
DESCRIPTION = "There is something in the metal that would come out if you asked it properly. They tried a big red light and nothing came out. So they tried a bigger one. They left it on all night. Then somebody tried a violet one, so faint that you could hardly see it, and out they came straight away. It made no sense to anybody. It is because light comes in lumps. A red lump is a small one, and it is no good throwing a thousand small ones at a coconut. It takes one big enough. He was a clerk in an office when he worked that out, and they gave him the prize for it, and not for the other thing that everybody knows him for. It is how the door knows to open."
SUBJECT = "The photoelectric effect, violet light knocking electrons out of a metal plate where red light cannot, photons, Einstein's quanta."
ORIGIN = {
    "maker": "a clerk in an office, in his own time",
    "today": "the big red one is still on, and still nothing",
    "needs": "one, but the right size",
}
OUT, VIOLET, RED = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def ground(x, z):
    """The top of the metal."""
    return np.array([float(x), -590.0 + 0.10 * x, float(z)]), W.unit([-0.10, 1.0, 0.0])


def metal(w):
    """The metal: a neat pile, three deep."""
    for lay in range(2):
        for i in range(-7, 8):
            for j in range(-6, 7):
                x, z = 128.0 * (i + 0.5 * (j % 2) + 0.33 * lay), 111.0 * (j + 0.6 * lay)
                if x * x + z * z > (900 - 60 * lay) ** 2:
                    continue
                p, n = ground(x, z)
                c = p - n * 104 * lay
                if not fits(c, 480, 1140):
                    continue
                for q in W.fibonacci(14 if lay == 0 else 10):
                    if q @ n < -0.35:
                        continue
                    w.part = "metal"
                    k = 46 if lay == 0 else 54
                    w.plate(c + q * 53, q, W.tangent_pair(q)[0], (k, 13, k), W.BLUE)
                if lay == 0 and (i * 7 + j * 3) % 3 == 0:                    # the ones who would come if they were asked
                    w.part = "out"
                    w.plate(p + n * 70, n, [1, 0, 0], (30, 18, 30), OUT)


def wave(w, a, b, side, high, turns, wide, thick, dom, part, step=26):
    """One lump of light: a wiggle, fat in the middle and gone at both ends."""
    u = W.unit(b - a)
    long = np.linalg.norm(b - a)
    s = W.unit(side - u * (side @ u))
    n = np.cross(u, s)
    k = int(max(long, 4.0 * high * turns * 1.1) / step)
    last = None
    for i in range(k + 1):
        t = i / k
        p = a + u * long * t + s * high * math.sin(math.tau * turns * t) * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8
        if last is not None and fits(p, 455, 1160) and fits(last, 455, 1160):
            w.part = part
            w.plate((p + last) / 2, np.cross(p - last, n), p - last, (wide, thick, np.linalg.norm(p - last) + 1), dom)
        last = p


def red(w):
    """The big red lamp, on all night, and all of it no use."""
    d = W.unit([-0.62, 0.74, -0.10])
    a, b = W.tangent_pair(d)
    for i in range(-2, 3):
        for j in range(-1, 2):
            if abs(i) + abs(j) > 2:
                continue
            o = np.array([-420.0, -590.0, 0.0]) + a * 0 + np.array([0.0, 0, 1]) * 186 * i + np.cross(d, [0, 0, 1.0]) * 178 * j
            top = o + d * 1240
            wave(w, top, o + d * 60, np.array([0, 0, 1.0]), 52, 2.6, 34, 15, RED, "red")
    c = np.array([-420.0, -590.0, 0.0]) + d * 1130
    c = W.unit(c) * 1090
    e = -W.unit(c)
    s, t = W.tangent_pair(e)
    for m in range(5):
        r = 70 + 48 * m
        n = int(math.tau * r / 50)
        for i in range(n):
            g = math.tau * i / n
            o = s * math.cos(g) + t * math.sin(g)
            p = c + o * r + e * (0.0016 * r * r)
            if fits(p, 460, 1168):
                w.part = "lamp"
                w.plate(p, W.unit(e - 0.0032 * r * o), np.cross(e, o), (46, 14, math.tau * r / n - 4), RED if m < 2 else W.BLUE)


def violet(w):
    """The violet ones, only a few of them, and who came out."""
    rng = np.random.default_rng(1905)
    for i, (x, z) in enumerate(((330, -430), (640, -170), (300, 330), (620, 260), (40, -640), (820, 60))):
        p, n = ground(x, z)
        d = W.unit(n + np.array([0.62, 0.1, 0.0]) + 0.10 * rng.normal(size=3))
        far = 560 + 60 * (i % 3)
        a = p + d * (150 + 70 * (i % 2))
        wave(w, a + d * far, a, np.array([0.3, 0.2, 1.0]), 46, 9, 26, 16, VIOLET, "violet", 21)
        for k in range(10):                                                  # the place where it hit
            g = math.tau * k / 10
            s, t = W.tangent_pair(n)
            o = s * math.cos(g) + t * math.sin(g)
            w.part = "violet"
            w.plate(p + n * 78 + o * 74, W.unit(n + 0.8 * o), o, (20, 12, 46), VIOLET)
        go_ = W.unit(n * 1.0 + np.array([-0.15, 0.0, 0.0]) + 0.25 * rng.normal(size=3))     # and out it comes
        far = 270 + 90 * (i % 3)
        c = p + n * 40 + go_ * far
        for q in W.fibonacci(26):
            w.part = "out"
            w.plate(c + q * 53, q, W.tangent_pair(q)[0], (31, 15, 31), OUT)
        s, t = W.tangent_pair(go_)
        for m in range(3):
            g = math.tau * m / 3
            o = s * math.cos(g) + t * math.sin(g)
            for k in range(int(far / 42) - 2):
                q = c - go_ * (72 + 40 * k) + o * (30 - 2 * k)
                if fits(q, 450, 1150):
                    w.part = "out"
                    w.plate(q, o, go_, (17, 11, 31), OUT)


def build(w):
    violet(w)
    red(w)
    metal(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "violet", "red", "lamp", "out", "metal")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 260, -1140], [0, -60, 0], 114),
    "violet": eye([820, 80, -760], [300, -360, 0], 96),
    "red": eye([-620, -20, -960], [-460, -200, 60], 96),
    "above": eye([200, 1050, -260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Planets", "cytoplasm": ("Redrag", "layers"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
