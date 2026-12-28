"""A killer cell: one of the body's own soldiers pressed up against a cell that has gone wrong, passing small parcels across the place where they touch, while the bad one comes out in blisters.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thekiss"
SEED = 2671
NAME = "It Only Has to Touch You Once"
DESCRIPTION = "They look alike. They are both yours. One of them goes round all day asking to see everybody's card, and nearly everybody has got a card, and it says thank you and goes on. This one's card is wrong. So it leans on it. It puts its whole face against it and it moves everything it has got over to that side, and it hands across a few small parcels, very politely, and then it lets go and goes to find the next one. It does not hurt itself. The other one stands there a moment. Then it begins to come up in blisters, and it packs its own things into bags."
ORIGIN = {
    "maker": "a school that fails nearly everybody",
    "today": "the second in which it hands them over",
    "needs": "a card, and it is the wrong card",
}
ME, WRONG, PARCEL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AXIS = W.unit([0.93, 0.12, -0.10])                                           # from the one to the other
NEAR = W.unit([-0.06, 0.24, -0.97])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def killer(w):
    """The one that is asking: it has flattened its whole face against the other, and thrown up a frill all round the place."""
    c = -AXIS * 700
    a, b = W.tangent_pair(AXIS)
    for i, q in enumerate(W.fibonacci(260)):
        x = q @ AXIS
        if q @ NEAR > 0.62 and x > -0.6:
            continue
        r = 395 + 14 * math.sin(9 * q[1] + 3 * q[2])
        p = c + q * r
        if x > 0.55:
            continue
        if 450 < np.linalg.norm(p) < 1115:
            w.part = "killer"
            w.plate(p, q, W.tangent_pair(q)[0], (72, 7, 72), ME if i % 6 else W.BLUE)
    for m in range(3):                                                       # the frill
        n = 34
        for i in range(n):
            f = math.tau * i / n
            o = a * math.cos(f) + b * math.sin(f)
            if o @ NEAR > 0.80:
                continue
            r = 440 + 52 * m + 26 * math.sin(5 * f + m)
            p = -AXIS * (250 - 66 * m) + o * r
            if 455 < np.linalg.norm(p) < 1120:
                w.part = "frill"
                w.plate(p, o - AXIS * 0.8, AXIS + o * 0.8, (math.tau * r / n * 0.86, 10, 62), ME)


def rails(w):
    """Inside it: everything it has got, being run along rails over to that side."""
    hub = -AXIS * 560 + UP * 40
    a, b = W.tangent_pair(AXIS)
    w.part = "hub"
    for q in W.fibonacci(12):
        w.plate(hub + q * 34, q, W.tangent_pair(q)[0], (32, 13, 32), W.BLUE)
    for i in range(14):
        f = i * W.GOLDEN
        o = a * math.cos(f) + b * math.sin(f)
        pts = [hub + o * (46 + 230 * math.sin(t * math.pi * 0.62)) - AXIS * (330 * t) for t in np.linspace(0, 1, 9)]
        pts = [p for p in pts if 455 < np.linalg.norm(p)]
        if len(pts) > 1:
            w.part = "rails"
            w.rod(pts, 10, 10, 36, W.BLUE)
            for k in (2, 5):
                if k < len(pts):
                    ball(w, pts[k] + o * 30, 28, PARCEL, "parcels", 8, 17)


def handing(w):
    """The place where they touch: a ring of hands holding on, and in the middle of the ring the parcels going over."""
    a, b = W.tangent_pair(AXIS)
    for m, (r, n) in enumerate(((478, 26), (545, 30))):
        for i in range(n):
            f = math.tau * i / n
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "hands"
            w.plate(o * r - AXIS * 26, o, AXIS, (54, 17, 92), ME if i % 2 else WRONG)
    for i in range(16):
        f = i * W.GOLDEN
        o = a * math.cos(f) + b * math.sin(f)
        t = (i * 0.7549) % 1
        if o @ NEAR < -0.2:
            continue
        p = o * (470 + 60 * math.sin(math.pi * t)) + AXIS * (-190 + 400 * t)
        ball(w, p * (max(1, 500 / np.linalg.norm(p))), 40, PARCEL, "parcels", 12, 20)


def wrong(w):
    """The one that has the wrong card, coming up in blisters."""
    c = AXIS * 700
    for i, q in enumerate(W.fibonacci(240)):
        x = q @ AXIS
        if x < -0.55 or (q @ NEAR > 0.70 and x < 0.4) or (i * 7) % 13 == 0:
            continue
        p = c + q * (385 + 18 * math.sin(6 * q[2] + 5 * q[1]))
        if 450 < np.linalg.norm(p) < 1115:
            w.part = "wrong"
            w.plate(p, q + W.tangent_pair(q)[0] * 0.25 * math.sin(i), W.tangent_pair(q)[0], (70, 13, 70), WRONG if i % 6 else W.BLUE)
    for i, q in enumerate(W.fibonacci(30)):
        if q @ AXIS < -0.2:
            continue
        s = 44 + 46 * ((i * 0.7549) % 1)
        p = c + q * (400 + s * 0.7)
        if np.linalg.norm(p) + s < 1140:
            ball(w, p, s, WRONG, "blisters", int(8 + s / 5), 12, 5)
    for i in range(9):                                                       # its things, already in bags
        d = W.fibonacci(9)[i]
        p = c + d * 190
        if np.linalg.norm(p) > 540:
            w.part = "bags"
            w.plate(p, d, W.tangent_pair(d)[0], (76, 60, 84), W.BLUE)
    for m, q in enumerate((UP + NEAR * 0.5, UP * 0.6 + NEAR * 1.0, NEAR + AXIS * 0.4, NEAR - UP * 0.5)):                 # the card
        q = W.unit(q)
        p = c + q * 470
        w.part = "cards"
        w.plate(p, NEAR, UP + AXIS * 0.2 * (m - 1), (64, 13, 92), PARCEL if m == 1 else W.BLUE)


def others(w):
    """Everybody else, who had the right one."""
    for i, (x, y, z) in enumerate(((-120, 960, 180), (300, 850, 390), (-520, 710, 430), (60, -930, 120), (-400, -810, 310), (440, -770, 350), (-30, 660, 800), (80, -480, 850))):
        ball(w, [x, y, z], 108 + 14 * math.sin(i * 2), ME if i % 3 == 0 else W.BLUE, "others", 38, 15)


def build(w):
    handing(w)
    rails(w)
    killer(w)
    wrong(w)
    others(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "parcels", "cards", "hands", "hub", "blisters", "rails", "frill", "bags", "killer", "wrong", "others")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 260, -1130], [0, 0, 0], 116),
    "handing over": eye([120, 520, -860], [0, 60, 0], 98),
    "blisters": eye([960, 160, -760], [420, 40, 0], 104),
    "behind": eye([-420, -560, 940], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Phagehunt", "membrane": "Bloodstream", "cytoplasm": ("Solution", "clumps"), "sky": "Laboratory"}
FLORA = [
    {"species": "Coccolith", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Micrasterias", "element": "Mass", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Crab", "Mass", 3), ("Moth", "Space", 3), ("Firefly", "Charge", 4))]
HIVES = []
