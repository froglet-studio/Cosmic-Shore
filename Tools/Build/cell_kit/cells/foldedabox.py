"""A box folded out of one long thread of DNA by people who wanted to see if they could: six walls each woven of straight double strands lying side by side, two hundred short staples holding it in shape, the lid half open on its hinge with two locks on it, one of them undone, and the core inside for the medicine.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "foldedabox"
SEED = 2621
NAME = "It Fits, It Clicks, It Locks"
DESCRIPTION = "It is one thread, seven thousand letters long, borrowed from a germ. You put it in a tube with two hundred short bits that each know two places they would like to hold together, and you warm it up and let it cool while you go to lunch, and when you come back there are a hundred million boxes. Each has a lid. Each lid has two locks, and the key for them is something that only a sick cell has on its doorstep. So it goes round, shut, minding its own business. Then something says the right word to it, twice."
ORIGIN = {
    "maker": "one long thread, two hundred short ones, and somebody who went to lunch",
    "today": "one lock undone, and somebody at the other one",
    "needs": "a thread that can only hold hands with the right partner",
}
WEAVE, STAPLE, LOCK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
H = 492.0                                                                    # half the box
OPEN = 0.66                                                                  # how far the lid has come up


def turn(p):
    x, y, z = p
    c, s = math.cos(0.30), math.sin(0.30)
    x, z = x * c - z * s, x * s + z * c
    c, s = math.cos(0.36), math.sin(0.36)
    return np.array([x, y * c + z * s, -y * s + z * c])


def helix(w, a, b, out, dom, name, r=25.0, phase=0.0):
    """One double strand from a to b: two threads wound round each other, with a rung now and then."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = W.unit(b - a)
    side = np.cross(along, out)
    long = np.linalg.norm(b - a)
    n = int(long / 19)
    for e in (0, 1):
        pts = []
        for i in range(n + 1):
            f = phase + i * 19 / 29 + e * 2.5
            pts.append(turn(a + along * long * i / n + (out * math.cos(f) + side * math.sin(f)) * r))
        run = []
        for p in pts + [None]:
            if p is not None and 440 < np.linalg.norm(p) < 1140:
                run.append(p)
                continue
            if len(run) > 2:
                w.part = name
                w.rod(run, 17, 12, 34, dom)
            run = []


WALLS = [                                                                    # middle, the way the strands lie, the way they are stacked
    (np.array([0, -1, 0]), np.array([1, 0, 0]), np.array([0, 0, 1])),
    (np.array([0, 0, 1]), np.array([1, 0, 0]), np.array([0, 1, 0])),
    (np.array([1, 0, 0]), np.array([0, 0, 1]), np.array([0, 1, 0])),
    (np.array([-1, 0, 0]), np.array([0, 0, 1]), np.array([0, 1, 0])),
    (np.array([0, 0, -1]), np.array([1, 0, 0]), np.array([0, 1, 0])),
]


def wall(w, m, l, s, n, name, place=lambda p: p, skip=lambda j, u: False, dom=WEAVE):
    pitch = 2 * (H - 30) / n
    for j in range(n):
        v = -H + 30 + pitch * (j + 0.5)
        a, b = m * H + s * v - l * (H - 26), m * H + s * v + l * (H - 26)
        cuts = [u for u in np.linspace(0, 1, 9)]
        ok = [not skip(j, (cuts[i] + cuts[i + 1]) / 2) for i in range(8)]
        i = 0
        while i < 8:
            k = i
            while k < 8 and ok[k]:
                k += 1
            if k > i:
                p, q = place(a + (b - a) * cuts[i]), place(a + (b - a) * cuts[k])
                o = W.unit(place(m * (H + 1)) - place(m * H))
                helix(w, p, q, o, W.BLUE if j % 5 == 2 else dom, name, phase=j * 0.9 + cuts[i] * 38)
            i = k + 1
        if j < n - 1:                                                        # staples, holding this strand to the next
            for i in range(4):
                u = (i + 0.5 + 0.5 * (j % 2)) / 4.5
                if skip(j, u) or skip(j + 1, u):
                    continue
                p = a + (b - a) * u
                c = place(p + m * 40)
                d = place(p + m * 40 + s * pitch)
                if min(np.linalg.norm(c), np.linalg.norm(d)) > 440 and max(np.linalg.norm(c), np.linalg.norm(d)) < 1130:
                    w.part = "staples"
                    w.rod([turn(c), turn(d)], 25, 15, 60, W.BLUE, normal=turn(W.unit(place(m * (H + 1)) - place(m * H))))


def lid(p):
    """The lid turns about the top edge at the back."""
    d = p - np.array([0, H, H])
    c, s = math.cos(OPEN), math.sin(OPEN)
    return np.array([0, H, H]) + np.array([d[0], d[1] * c - d[2] * s, d[1] * s + d[2] * c]) * 0.98


def locks(w):
    for x, shut in ((-330, False), (330, True)):
        low = np.array([x, H - 40, -H - 40])                                 # on the box: a loop
        for i in range(12):
            f = math.tau * i / 12
            w.part = "locks"
            w.plate(turn(low + np.array([math.cos(f) * 58, math.sin(f) * 58, 0])), turn(np.array([math.cos(f), math.sin(f), 0])), turn(np.array([0, 0, 1.0])), (32, 17, 42), LOCK)
        if shut:                                                             # still holding: the long arm of the lid comes down to it
            top = lid(np.array([x, H, -H + 30]))
            pts = [top + (low + UP * 30 - top) * t + np.array([18 * math.sin(t * 16), 0, -60 * math.sin(math.pi * t) + 18 * math.cos(t * 16)]) for t in np.linspace(0.02, 1, 26)]
        else:                                                                # let go: it hangs off the lid in a curl
            top = lid(np.array([x, H, -H + 30]))
            pts = [top + np.array([40 * math.sin(t * 13) * t, -150 * t, -210 * t + 40 * math.cos(t * 13) * t]) for t in np.linspace(0.02, 1, 22)]
        pts = [turn(p) for p in pts]
        w.part = "locks"
        w.rod([p for p in pts if np.linalg.norm(p) < 1140], 30, 22, 34, LOCK)
        if not shut:                                                         # and the word that undid it, sitting in the loop
            for i, q in enumerate(W.fibonacci(18)):
                w.part = "word"
                w.plate(turn(low + np.array([0, 0, -58]) + q * 34), turn(q), turn(W.tangent_pair(q)[0]), (25, 11, 25), STAPLE if i % 3 else W.BLUE)


def build(w):
    for i, (m, l, s) in enumerate(WALLS):
        m, l, s = m.astype(float), l.astype(float), s.astype(float)
        if i == 4:                                                           # the near wall has a window in it, half woven
            wall(w, m, l, s, 11, "walls", skip=lambda j, u: j > 3 and abs(u - 0.5) < 0.16 + 0.055 * (j - 3))
        elif i == 3:
            wall(w, m, l, s, 11, "walls", skip=lambda j, u: (u - 0.5) ** 2 * 5 + ((j - 6) / 9) ** 2 * 2.2 < 0.16, dom=LOCK)
        else:
            wall(w, m, l, s, 11, "walls", dom=LOCK if i == 2 else WEAVE)
    wall(w, np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 11, "lid", place=lid, dom=STAPLE)
    for i in range(5):                                                       # staples that were left over
        c = [np.array([-880, 330, -520]), np.array([-760, 700, -420]), np.array([820, -480, -560]), np.array([-820, -500, -480]), np.array([640, 160, -860])][i]
        d = W.fibonacci(5)[i]
        w.part = "spare"
        w.rod([c + d * 90 * (t - 0.5) + W.tangent_pair(d)[0] * 26 * math.sin(t * 7) for t in np.linspace(0, 1, 9)], 20, 14, 24, STAPLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1120), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    locks(w)
    land.first(w, "locks", "word", "staples", "lid", "walls", "spare")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-70, 330, -1040], [10, 110, 0], 104),
    "lock": eye(turn(np.array([-560.0, 560, -900])), turn(np.array([-180.0, 520, -420])), 96),
    "lid": eye([40, 880, -700], [0, 300, 0], 100),
    "side": eye([-1130, 60, 160], [0, 40, 0], 102),
}
PARTS = {"nucleus": "Allthewayround", "membrane": "Livingcell", "cytoplasm": ("Infection", "layers"), "sky": "Harpists"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Raccoon", "Time", 3))]
HIVES = []
