"""Whichever way it goes there is somebody coming the other way who says good morning.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sixgoodmornings"
SEED = 2769
NAME = "Good Morning, Good Morning, Good Morning"
DESCRIPTION = "It is a very quick thing, an atom, about as fast as a bullet, and they would like to have a look at it. So they shine a light at it from the front, and one from the back, and from both sides, and from above and below. Each bit of light gives it a little push. If it goes to the left there is more light coming from the left, and it is like walking down a street where everybody knows you. You get slower. In the end it hardly moves. It is colder in there than it is anywhere between the stars. That is how you make the coldest thing there is, and you do it with a lamp."
SUBJECT = "Laser cooling, atoms slowed almost to a stop where six beams of light meet, optical molasses, a magneto-optical trap, ultracold atoms."
ORIGIN = {
    "maker": "six lamps, and three people who shared a prize",
    "today": "it is a ten-thousandth of a degree in there",
    "needs": "nobody to bang the table",
}
ONE, TWO, THREE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def beams(w):
    """The six of them, coming in along three lines, each one turning as it comes."""
    for ax, (d, dom) in enumerate((([1.0, 0.18, -0.30], ONE), ([-0.12, 1.0, -0.16], TWO), ([0.34, 0.14, 1.0], THREE))):
        d = W.unit(d)
        a, b = W.tangent_pair(d)
        for e in (-1, 1):
            for s in range(4):
                last = None
                for k in range(47):
                    t = k / 46
                    x = 1120 - 650 * t
                    r = 150 - 60 * t
                    g = math.tau * s / 4 + e * 5.2 * t
                    p = d * e * x + (a * math.cos(g) + b * math.sin(g)) * r
                    if last is not None and fits(p, 452, 1160) and fits(last, 452, 1160):
                        u = p - last
                        o = a * math.cos(g) + b * math.sin(g)
                        w.part = "beam"
                        w.plate((p + last) / 2, o, u, (52 - 20 * t, 12, np.linalg.norm(u) - 2), dom if (k // 3) % 4 else W.BLUE)
                    last = p
            for m in range(3):                                               # the window that it comes in by
                r = 176 + 21 * m
                n = int(math.tau * r / 40)
                for i in range(n):
                    g = math.tau * i / n
                    o = a * math.cos(g) + b * math.sin(g)
                    p = d * e * (1105 - 30 * m) + o * r
                    if fits(p, 452, 1172):
                        w.part = "window"
                        w.plate(p, W.unit(d * e + (m - 1) * o), np.cross(d, o), (30, 14, math.tau * r / n - 4), W.BLUE if m != 1 else dom)


def atoms(w):
    """The ones who were in a hurry. The nearer they get, the shorter the tail behind them, and the closest are only standing about."""
    rng = np.random.default_rng(97)
    lines = [W.unit(d) for d in ([1.0, 0.18, -0.30], [-0.12, 1.0, -0.16], [0.34, 0.14, 1.0])]
    put = []
    for _ in range(12000):
        d = W.unit(rng.normal(size=3))
        far = 505 + 560 * rng.random() ** 1.5
        p = d * far
        if any(np.linalg.norm(p - n * (p @ n)) < 225 for n in lines) or any(np.linalg.norm(p - q) < 176 + 0.10 * (far - 480) for q in put):
            continue
        put.append(p)
        slow = (far - 500) / 560
        r = 36
        dom = (ONE, TWO, THREE)[len(put) % 3] if False else (ONE if abs(d @ lines[0]) >= max(abs(d @ lines[1]), abs(d @ lines[2])) else TWO if abs(d @ lines[1]) >= abs(d @ lines[2]) else THREE)
        for q in W.fibonacci(14):
            w.part = "atom"
            w.plate(p + q * r, q, W.tangent_pair(q)[0], (29, 13, 29), dom if q @ d < 0.6 else W.BLUE)
        n = int(4.5 * slow)
        go_ = W.unit(-d + 0.7 * rng.normal(size=3) * slow)
        s = W.tangent_pair(go_)[0]
        for k in range(n):
            q = p - go_ * (62 + 40 * k) + s * 13 * math.sin(1.3 * k)
            if fits(q, 460, 1150):
                w.part = "tail"
                w.plate(q, s, go_, (18 - 2 * k, 9, 33), W.BLUE)


def coils(w):
    """Two hoops of wire, one above and one below, to say which way is the middle."""
    n = W.unit([-0.12, 1.0, -0.16])
    a, b = W.tangent_pair(n)
    for e in (-1, 1):
        for m in range(4):
            r = 560 + 34 * (m % 2)
            c = n * e * (760 + 38 * (m // 2))
            k = int(math.tau * r / 52)
            for i in range(k):
                g = math.tau * i / k
                o = a * math.cos(g) + b * math.sin(g)
                if fits(c + o * r, 470, 1160):
                    w.part = "coil"
                    w.plate(c + o * r, o, np.cross(n, o), (32, 26, math.tau * r / k - 3), TWO if (i // 4 + m) % 3 else W.BLUE)


def build(w):
    beams(w)
    atoms(w)
    coils(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "atom", "beam", "window", "coil", "tail")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([300, 300, -1080], [0, 0, 0], 114),
    "slow": eye([-560, 260, -760], [0, 60, 0], 100),
    "above": eye([360, 960, -480], [0, 0, 0], 108),
    "beam": eye([-1000, -260, 420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Shoptill", "membrane": "Teapots", "cytoplasm": ("Crackofdawn", "layers"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
