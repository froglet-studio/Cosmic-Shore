"""It is the plastic tip on the end of a shoelace, and a bit comes off every time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "abiteverytime"
SEED = 2686
NAME = "It Loses a Bit Off the End Every Time and Says It Is Fine"
DESCRIPTION = "The threads that say how to make you have caps on their ends that say nothing at all, the same six letters over and over, like the plastic tip on a shoelace. Every time a cell divides, the copying cannot quite reach the end, and a piece of the cap is left off. That is what the cap is for. Here are four pairs of the threads, tied in the middle, with long caps on the young ones and hardly any on the old. In one corner something is patiently putting the letters back on."
SUBJECT = "A telomere, the cap on the end of a chromosome, growing shorter every time the cell divides."
ORIGIN = {
    "maker": "a copying machine that needs somewhere to stand",
    "today": "forty one times copied, and it says it is fine",
    "needs": "an end that does not mind being lost",
}
THREAD, WORD, CAP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far

#        where, which way up, how big, how much cap is left (0 to 1)
PAIRS = (([-640, 40, -520], [0.18, 1, 0.10], 1.0, 1.0), ([690, 30, -400], [-0.22, 1, 0.12], 0.94, 0.62), ([120, -130, 800], [0.12, 1, 0.06], 1.0, 0.34), ([-60, -800, -120], [1, 0.05, 0.10], 0.86, 0.08))


def limb(w, c, along, out, s, cap):
    """One arm of a pair: a thread wound tight into a fat rope, and what is left of its cap."""
    a, b = W.tangent_pair(along)
    for j in range(7):
        t = (j + 0.6) / 7
        mid = c + along * (62 + 318 * t) * s + out * (34 + 64 * math.sin(t * 1.9)) * s
        rad = (40 + 24 * math.sin(math.pi * min(1, t * 1.15) * 0.75)) * s
        for i in range(10):
            f = math.tau * i / 10 + 0.31 * j
            o = a * math.cos(f) + b * math.sin(f)
            if fits(mid + o * rad):
                w.part = "thread"
                w.plate(mid + o * rad, o, W.unit(np.cross(along, o) + 0.28 * along), (32 * s, 15, math.tau * rad / 10 * 0.80), THREAD if (i + j) % 6 else W.BLUE)
    top = c + along * 388 * s + out * 98 * s
    rings = int(round(1 + 6 * cap))
    for j in range(rings):                                                   # the cap: the same six letters, over and over
        rad = (47 - 3.2 * j) * s
        for i in range(8):
            f = math.tau * i / 8 + 0.4 * j
            o = a * math.cos(f) + b * math.sin(f)
            q = top + along * (12 + 30 * j) * s + o * rad
            if fits(q):
                w.part = "cap"
                w.plate(q, o, along, (math.tau * rad / 8 * 0.78, 17, 23 * s), CAP if i % 4 else W.BLUE)
    return top + along * (30 * rings + 20) * s


def pairs(w):
    for k, (c, up, s, cap) in enumerate(PAIRS):
        c = np.array(c, float)
        up = W.unit(up)
        look = W.unit(c)
        side = W.unit(np.cross(up, look))
        for v in (-1, 1):
            for h in (-1, 1):
                along = W.unit(up * v + side * h * 0.46)
                end = limb(w, c, along, side * h * 0.3, s, cap)
                for i in range(5):                                           # the bits that have come off, not very far away yet
                    o = W.fibonacci(29)[(k * 7 + i * 5 + v + 2 * h) % 29]
                    q = end + along * (30 + 24 * i) + o * (30 + 13 * i)
                    if fits(q):
                        w.part = "bit"
                        w.plate(q, o, along, (17, 13, 22), CAP)
        for i in range(12):                                                  # tied in the middle
            f = math.tau * i / 12
            o = side * math.cos(f) + look * math.sin(f)
            if fits(c + o * 76 * s):
                w.part = "tie"
                w.plate(c + o * 76 * s, o, np.cross(up, o), (54 * s, 20, 32 * s), WORD)


def mender(w):
    """The one that is putting the letters back."""
    c = np.array([470.0, 720.0, -260.0])
    d = W.unit([0.86, -0.12, 0.50])
    p, q = W.tangent_pair(d)
    for i in range(6):                                                       # a hand that closes round the thread
        for j in range(6):
            t = j / 5
            f = math.tau * i / 6 + 0.5 * t
            o = p * math.cos(f) + q * math.sin(f)
            at = c + d * (-120 + 240 * t) + o * (74 + 58 * math.sin(math.pi * t))
            if fits(at):
                w.part = "mender"
                w.plate(at, o, d, (62, 24, 44), WORD if (i + j) % 5 else W.BLUE)
    for s in (0, 1):                                                         # the thread going through it, and its ladder of letters
        pts = []
        for x in np.linspace(-620, 380, 170):
            f = x / 74 + math.pi * s
            pts.append(c + d * x + (p * math.cos(f) + q * math.sin(f)) * 40 - UP * (x / 620) ** 2 * 130)
        w.part = "long thread"
        w.rod([x for x in pts if fits(x)], 21, 14, 34, WORD)
    for k, x in enumerate(np.arange(-600, 380, 37)):
        at = c + d * x - UP * (x / 620) ** 2 * 130
        if fits(at):
            w.part = "letters"
            w.plate(at, d, p * math.cos(x / 74) + q * math.sin(x / 74), (15, 15, 50), CAP if k % 6 > 2 else WORD)


def around(w):
    """The rest of what is in the room, loose and uncurled: thread that nobody has wound yet."""
    for k, d0 in enumerate(W.fibonacci(9)):
        p, q = W.tangent_pair(d0)
        pts = []
        for t in np.linspace(0, 1, 150):
            f = 4.4 * t + k
            pts.append(W.unit(d0 + (p * math.cos(f) + q * math.sin(f)) * (0.30 + 0.38 * t)) * (1010 + 84 * math.sin(9 * t + k)))
        w.part = "loose thread"
        w.rod(pts, 15, 10, 45, WORD)


def build(w):
    pairs(w)
    mender(w)
    around(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "letters", "cap", "tie", "mender", "long thread", "bit", "thread", "loose thread")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 120, -1140], [0, 0, 0], 114),
    "mending": eye([-60, 860, -720], [380, 420, -180], 98),
    "old one": eye([-760, 160, 700], [0, 0, 80], 106),
    "under": eye([480, -900, -420], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Chromosomes", "cytoplasm": ("Solution", "streams"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "TwinHelix", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Teasel", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Echidna", "Mass", 3), ("Centipede", "Time", 4), ("Rotifer", "Charge", 4), ("Eel", "Space", 3))]
HIVES = []
