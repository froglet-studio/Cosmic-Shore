"""The inside of a letter box, an hour before it is emptied."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, local, rim, turned

KEY = "lastcollection"
SEED = 359
NAME = "Last Collection"
DESCRIPTION = "The inside of a letter box, an hour before it is emptied. Everything anybody had to say today is still in the air. Fly under the flap of an envelope, through a parcel that has lost its ends, and past a postcard that says the weather is lovely. The way out is the way in, which is a slot."
ORIGIN = {
    "maker": "filled by a whole town, one hand at a time",
    "today": "nothing in a cell is ever on its way to anybody; everything here is",
    "needs": "a thing a pilot carries across a cell for somebody else, and is thanked for",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.36, 0.84, 0.40]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


INK = {"C": JADE, "V": RUBY, "G": GOLD, "b": W.BLUE}
CARDS = (                                                      # postcards: C cyan, V violet, G orange, b pale
    ("GG...V...", "G...VVV..", "...VVVVV.", "..VVVVVVV", "CCCCCCCCC", "CCCbCCbCC"),
    ("...G.....", "..GVG....", ".G.V.G...", "...V.....", "GGGVGGGGG", "CCCCCCCCC"),
    ("V..V..V..", "VVVVVVV..", ".VVVVV...", ".VGVGV.CC", ".VVGVV.CC", "GGGGGGGGG"),
    (".CC...CC.", "CCCC.CCCC", "CCCCCCCCC", ".CCCCCCC.", "...CCC...", "....C...."))


def turn(n, go):
    n = W.unit(n)
    go = W.unit(go - n * float(go @ n))
    return n, go, np.cross(n, go)


def letter(w, c, n, go, team, shut):
    """An envelope, with the V of its flap drawn across its back. An open one has its flap standing up."""
    n, up, s = turn(n, go)
    w.part = "letter"
    for a in range(7):
        for b in range(5):
            w.plate(c + s * (a - 3) * 40 + up * (b - 2) * 38, n, up, (37, 10, 35), GOLD if a >= 5 and b == 4 else team)
    for e in (1, -1):                                          # the lines on the front, and the V on the back
        w.part = "address" if e > 0 else "fold"
        for k in range(2):
            pts = [(-96, 22 - 46 * k), (44 - 40 * k, 22 - 46 * k)] if e > 0 else [((2 * k - 1) * 128, 84), ((2 * k - 1) * 12, -14)]
            w.rod([c + n * e * 15 + s * x + up * y for x, y in pts], 13, 8, 38, W.BLUE if e > 0 else GOLD, normal=n, fill=0.95)
    if shut:
        w.part = "seal"
        w.add(c - n * 20 - up * 40, W.frame(n, up), (38, 38, 13), GOLD)
    else:
        w.part = "flap"
        for b in range(3):
            k = 6 - 2 * b
            for a in range(k):
                w.plate(c + up * (119 + 36 * b) + s * (a - (k - 1) / 2) * 41, n, up, (37, 9, 33), team)
        for e in (-1, 1):
            w.rod([c - n * 14 + up * 100 + s * e * 126, c - n * 14 + up * 206 + s * e * 10], 13, 8, 38, GOLD, normal=n, fill=0.95)


def card(w, c, n, go, k):
    """A picture postcard in a pale frame. Its sky is not there."""
    n, up, s = turn(n, go)
    w.part = "card"
    for b, row in enumerate(CARDS[k % len(CARDS)]):
        for a, ink in enumerate(row):
            if ink != ".":
                w.plate(c + s * (a - 4) * 37 + up * (2.5 - b) * 37, n, up, (35, 10, 35), INK[ink])
    for e in (-1, 1):
        w.rod([c + s * e * 182 - up * 104, c + s * e * 182 + up * 104], 16, 16, 42, GOLD, normal=n, fill=0.95)
        w.rod([c + up * e * 126 - s * 188, c + up * e * 126 + s * 188], 16, 16, 44, GOLD, normal=n, fill=0.95)


def parcel(w, d, face, i):
    """A parcel tied with string, open at two ends, with a smaller one on the top."""
    side = np.cross(d, face)
    for S, y, colour, tie, turn_ in ((1.0, 0, GOLD, RUBY, 0.0), (0.62, 1, (JADE, RUBY)[i % 2], GOLD, 0.6)):
        f = W.unit(face * math.cos(turn_) + side * math.sin(turn_))
        s = np.cross(d, f)
        h = 190 * S
        c = d * (FLOOR + 6 + (h / 2 if y == 0 else 190 + 22 + h / 2))
        w.part = "parcel"
        box(w, c, d, s, f, (h, 260 * S, 200 * S), colour, cut=((2, 1), (2, -1)))
        w.part = "tie"
        for e in (-1, 1):
            w.rod([c + d * e * (h / 2 + 8) - s * 130 * S, c + d * e * (h / 2 + 8) + s * 130 * S], 24, 9, 44, tie, normal=d, fill=0.95)
            w.rod([c + s * e * (130 * S + 8) - d * h * 0.46, c + s * e * (130 * S + 8) + d * h * 0.46], 24, 9, 44, tie, normal=s, fill=0.95)
        if y:
            top = c + d * (h / 2 + 16)
            for e in (-1, 1):
                w.rod([top + s * e * 12, top + s * e * 48 + d * 44, top + s * e * 88 + d * 34, top + s * e * 62 + d * 4], 24, 9, 28, tie, normal=f, fill=0.95)


def scroll(w, c, go, team):
    """A poster in a cardboard tube, half pulled out."""
    go = W.unit(go)
    w.part = "scroll"
    turned(w, c - go * 200, go, [(0, 66), (250, 66)], lambda t, f: team if 0.12 < t < 0.88 else GOLD, course=42, pane=40)
    turned(w, c + go * 20, go, [(0, 44), (200, 44)], lambda t, f: W.BLUE if int(t * 5) % 2 else RUBY, course=40, pane=40, thick=9)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
OPENINGS = [(d, line(d, 1.3 * i)) for i, d in enumerate(choose(5, 1.05, lambda d: True, 300))]


def hole(x, y, more=0.0):
    """The slot, with rounded ends."""
    return math.hypot(max(0.0, abs(x) - 0.25), y) < 0.088 + more


def cut(d, more=0.0):
    """Is a direction in one of the openings, or within `more` of one?"""
    return any((q := local(d, m, go)) and hole(*q, more) for m, go in OPENINGS)


PARCELS = choose(7, 0.86, lambda d: True, 700)
LETTERS = choose(17, 0.44, lambda d: rest(d, 0.30, [m for m, _ in OPENINGS]), 1300)
POSTCARDS = choose(8, 0.62, lambda d: rest(d, 0.42, LETTERS) and rest(d, 0.40, PARCELS), 1900)
TUBES = choose(6, 0.70, lambda d: rest(d, 0.40, LETTERS) and rest(d, 0.44, POSTCARDS), 2500)


def build(w):
    for i, d in enumerate(PARCELS):
        parcel(w, d, line(d, 5.6 if i == 6 else i * 1.4), i)
    for i, d in enumerate(LETTERS):                            # falling, each a little further over than the last
        a = line(d, i * 1.9)
        letter(w, d * (900 - 45 * (i % 3)), a + d * 0.5 * (i % 3 - 1), W.unit(d + np.cross(d, a) * 0.35 * (i % 5 - 2)), (JADE, RUBY, JADE)[i % 3], i % 2)
    for i, d in enumerate(POSTCARDS):
        card(w, d * 850, line(d, i * 1.5) + d * 0.2, d, i)
    for i, d in enumerate(TUBES):
        scroll(w, d * 880, line(d, i * 1.2) + d * 0.35, (JADE, RUBY)[i % 2])
    w.part = "slot"
    for m, go in OPENINGS:
        w.rod(np.array(rim(m, go, hole)) * (WALL - 26), 27, 32, 42, GOLD, normal=lambda p: p, closed=True, fill=0.94)
    w.part = "iron"
    rows = 28
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, PARCELS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


O = max(OPENINGS, key=lambda o: min(angle(o[0], x) for x in PARCELS + LETTERS + TUBES + POSTCARDS))
SHOTS = {
    "whole": front(PARCELS[6], 5.24, 780, 560, 700, 0),
    "parcel": front(PARCELS[1], 1.6, 720, 440, 640, 0),
    "letter": front(LETTERS[0], 0.0, 890, 420, 890, 0),
    "back": front(LETTERS[2], 0.2, 820, 420, 820, 0),
    "card": front(POSTCARDS[1], 4.71, 850, 400, 850, 0),
    "slot": eye(O[0] * 560, O[0] * 1100, O[1], 90),
}
PARTS = {"nucleus": "Jackinthebox", "cytoplasm": ("Tenpastten", "clumps"), "sky": "Harbour"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Draco", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
