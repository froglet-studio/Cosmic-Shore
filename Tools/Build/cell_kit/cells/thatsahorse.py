"""The cave with the fire in it, the puppets in front of the fire, and the people who have only ever seen the wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, angle, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "thatsahorse"
SEED = 937
NAME = "That One's a Horse"
DESCRIPTION = "Four people have sat in this cave all their lives, looking at the wall. The core is a fire behind them, and in front of the fire somebody carries wooden things on sticks. The four have never turned round. They are extremely good at it by now, and they keep the score on the rock, and the one on the left has just got the horse. There used to be five. The fifth is at the top of the stairs with a hand over his eyes. He will come back down and tell them. It will not go well."
ORIGIN = {
    "maker": "worn by water, and then thought of by a man in Athens",
    "today": "every cell has a light in the middle and things in front of it; nobody has looked at what falls on the wall",
    "needs": "a wall that can hold a picture, and each picture straight behind the thing that makes it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL, STAGE = 1085.0, 655.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


HORSE = ("..X.............", ".XXX............", "XXXXX...........", "XX.XXXXXXXXXX...", "...XXXXXXXXXXXX.", "...XXXXXXXXXXX.X", "...XXXXXXXXXXX.X",
         "...XX.XX..XX.XX.", "...XX.XX..XX.XX.", "...X...X..X...X.", "..XX..XX.XX..XX.")
FISH = ("......XXX.......", "....XXXXXXX...X.", "..XXXXXXXXXX.XX.", ".XX.XXXXXXXXXXX.", "XXXXXXXXXXXXXXX.", ".XXXXXXXXXXX.XX.", "...XXXXXXXX...X.", ".....XXX........")
SHIP = (".......X........", ".......XX.......", ".......XXXX.....", "...X...XXXXX....", "..XX...XXXXXX...", ".XXX...XXXXXXX..", ".......X........", "XXXXXXXXXXXXXXXX", ".XXXXXXXXXXXXXX.", "..XXXXXXXXXXXX..")
CAT = ("....X...X.......", "....XX.XX.......", "....XXXXX.......", "....XXXXX.......", ".....XXX........", "....XXXXX.......", "....XXXXXX....X.", "....XXXXXXX...XX",
       "....XXXXXXX....X", "....XX.XXXX...XX", "....XX.XXXXXXXX.")
TREE = ("......XXXX......", "....XXXXXXXX....", "...XXXXXXXXXX...", "..XXXXXXXXXXXX..", "...XXXXXXXXXX...", ".....XXXXXX.....", ".......XX.......", ".......XX.......", ".......XX.......", "......XXXX......")
SHOW = [(HORSE, -1.16), (SHIP, -0.58), (CAT, 0.02), (FISH, 0.58), (TREE, 1.16)]
LIFT = 0.17                                                     # how high they fall on the wall
OUTSIDE = at(0.56, math.pi)                                     # the way out


def lit(la, lo):
    """How far the light of the fire gets."""
    return (lo / (1.60 + 0.04 * math.sin(23 * la))) ** 2 + ((la - 0.13) / (0.44 + 0.035 * math.sin(9 * lo) + 0.02 * math.sin(21 * lo))) ** 2 < 1


def shadows(w):
    """What there is."""
    px = 37.0
    dark = {}
    for rows, lo in SHOW:
        mid = int(round(lo * WALL / px))
        for a, row in enumerate(rows):
            for b, v in enumerate(row):
                if v == "X":
                    dark[int(round(LIFT * WALL / px)) + (len(rows) - 1) // 2 - a, mid - b + 8] = True
    for a in range(-10, 21):
        la = a * px / WALL
        for b in range(-50, 51):                                # each row is as wide as the middle one, so that a horse stays a horse
            lo = b * px / WALL
            if not lit(la, lo):
                continue
            d = at(la, lo)
            w.part = "shadow" if (a, b) in dark else "light"
            w.plate(d * WALL, d, UP - d * float(UP @ d), (px * math.cos(la) * 0.95, 11, px * 0.95), RUBY if (a, b) in dark else GOLD)


def puppets(w):
    """What there also is."""
    for n, (rows, lo) in enumerate(SHOW):
        d = at(LIFT * 0.55, lo)
        w.part = "puppet"
        mosaic(w, on_wall(d, STAGE, UP), rows, 13.5, {"X": JADE}, thick=15, fill=0.95)
        f = W.unit(at(0, lo))
        s = np.cross(UP, f)
        base = f * (STAGE - 26) - UP * 330
        w.part = "stick"
        w.rod([d * STAGE - UP * 76, f * (STAGE - 14) - UP * 170], 11, 11, 32, GOLD, normal=f, fill=0.95)
        w.part = "bearer"                                       # and who is under it
        p, f_, u, s_ = loose(base, UP, s if n % 2 else -s)
        turned(w, p(0, 0), u, [(0, 48), (40, 44), (104, 34)], lambda t, q: JADE if t < 0.8 else RUBY, course=26, pane=28, thick=11)
        ball(w, p(6, 136), 25, u, GOLD, 17, 10)
        for e in (-1, 1):
            limb(w, [p(2, 92, e * 34), p(8, 128, e * 44), f * (STAGE - 14) - UP * (176 - 18 * e) + s_ * 0], 9, GOLD, 22)


def parapet(w):
    """So that nobody should see the bearers, which nobody has."""
    w.part = "parapet"
    for y in range(4):
        for k in range(38):
            lo = -1.52 + 3.04 * (k + 0.5 * (y % 2) + 0.25) / 38
            d = at(0, lo)
            w.plate(d * 720 - UP * (330 - 44 * y), d, UP, (3.04 * 720 / 38 * 0.93, 22, 41), GOLD if y == 3 else W.BLUE)


def people(w):
    """Backs to it."""
    for n, lo in enumerate((-0.90, -0.42, 0.07, 0.95)):
        d = at(0, lo)
        c = d * 862 - UP * 452
        g = W.unit(at(LIFT, SHOW[0][1] if n < 2 else SHOW[2 if n == 2 else 4][1]) * WALL - c)
        b = Big(w, c, 1.42)
        p, f, u, s = loose(c, UP, g)
        w.part = "head"
        h = p(2, 128)
        ball(b, h, 34, u, GOLD, 19, 11)
        for k in range(7):                                      # hair, never cut
            a = -1.6 + 3.2 * k / 6
            o = -f * math.cos(a) + s * math.sin(a)
            b.rod([h + o * 40 + u * 22, h + o * 47 - u * 14, h + o * 45 - u * 44], 15, 11, 30, RUBY, normal=o, fill=0.94)
        w.part = "body"
        turned(b, p(-6, 4), u, [(0, 58), (40, 54), (92, 28)], lambda t, q: JADE, course=24, pane=28, thick=11)
        for e in (-1, 1):
            limb(b, [p(18, 14, e * 34), p(74, 44, e * 40), p(98, 2, e * 36)], 14, GOLD, 24)
        if n == 0:                                              # that one's a horse
            limb(b, [p(0, 84, 34), p(44, 104, 52), p(100, 128, 40)], 11, GOLD, 24)
            b.rod([p(104, 130, 39), p(132, 141, 35)], 9, 9, 28, GOLD, normal=u, fill=0.95)
        else:
            limb(b, [p(0, 84, 40), p(34, 56, 56), p(72, 56, 36)], 11, GOLD, 24)
        w.part = "chain"
        for k in range(5):
            q = p(-30 - 24 * k, 8 - 1.5 * k, 26)
            b.ring(q, s if k % 2 else u, 13, 9, 9, 6, RUBY, fill=0.92)
    c = at(0, 0.52) * 862 - UP * 452                            # and there used to be five
    p, f, u, s = loose(c, UP, at(0, 0.52))
    w.part = "chain"
    for k in range(9):
        w.ring(p(-50 + 26 * k, -2, 30 * math.sin(k)), s if k % 2 else u, 17, 11, 11, 6, RUBY, fill=0.92)
    w.ring(p(196, 26), u, 40, 17, 14, 11, RUBY, fill=0.80)


def scores(w):
    """They keep them up to date."""
    w.part = "score"
    for m, (lo, many) in enumerate(((-0.92, 14), (-0.30, 9), (0.30, 11), (0.90, 3))):
        place = on_wall(at(-0.42, lo), WALL - 6, UP)
        for k in range(many):
            x = -190 + 26 * k + 12 * (k // 5)
            c, n, v = place(x, 0)
            if k % 5 == 4:
                a, b = place(x - 112, -30)[0], place(x + 6, 32)[0]
                w.rod([a * 0.985, b * 0.985], 11, 11, 120, JADE, normal=n, fill=0.95)
            else:
                w.plate(c, n, v, (11, 13, 74), JADE)


def fire(w):
    """It has been looked after very well, by people who will not say who they work for."""
    for k in range(26):
        g = 2.39996 * k
        la = 1.42 - 1.02 * math.sqrt(k / 26)
        d = at(la, g)
        t = W.unit(np.cross(d, UP + X * 0.1))
        high = 250 - 5.5 * k
        pts = [d * 446 + UP * (high * x) + t * 26 * math.sin(3.4 * x + k) * x + d * 60 * x * (1 - x) for x in np.linspace(0, 1, 9)]
        for e, wide, team in ((0, 46, GOLD), (1, 26, RUBY)):
            w.part = "flame" if not e else "tongue"
            w.rod([q - d * 0 + t * 40 * e for q in pts[: 9 - 3 * e]], wide, 17, 34, team, normal=lambda q, d=d, t=t: W.unit(np.cross(t, UP)), taper=lambda x: 1.0 - 0.86 * x ** 1.5, fill=0.94)
    w.part = "log"
    for k in range(9):
        g = math.tau * k / 9 + 0.2
        d = at(0.26, g)
        s = W.unit(np.cross(UP, d))
        w.rod([d * 470 - s * 92 + UP * 24 * (k % 2), d * 470 + s * 92 + UP * 24 * ((k + 1) % 2)], 38, 38, 60, JADE, normal=d, fill=0.95)


def stairs(w):
    """Forty-one of them. He did not know there were such things as stairs."""
    w.part = "stair"
    for k in range(30):
        x = k / 29
        d = at(-0.62 + 0.98 * x, math.pi - 1.25 + 1.12 * x)
        r = 760 + 175 * x
        f = W.unit(np.cross(UP, d))
        w.plate(d * r, UP, f, (150 - 20 * x, 18, 44), GOLD if k % 2 else W.BLUE)
    w.part = "mouth"
    m = W.unit(OUTSIDE)
    for k in range(4):
        w.ring(m * (1000 + 44 * k), m, 215 + 13 * k, 40, 20, 26, (GOLD, W.BLUE, GOLD, JADE)[k], fill=0.93)
    p, f, u, s = loose(m * 985 - UP * 150, UP, m)
    b = Big(w, p(0, 0), 1.7)
    w.part = "head"
    ball(b, p(0, 122), 27, u, GOLD, 17, 10)
    w.part = "body"
    turned(b, p(0, 0), u, [(0, 40), (46, 38), (92, 24)], lambda t, q: JADE, course=22, pane=24, thick=10)
    limb(b, [p(4, 82, -26), p(26, 104, -46), p(40, 136, -18)], 9, GOLD, 20)
    limb(b, [p(0, 82, 28), p(6, 50, 42), p(4, 22, 40)], 9, GOLD, 20)


def rock(w):
    """Limestone. The front of it is flat, from being looked at."""
    w.part = "rock"
    mine = [at(LIFT, lo) for _r, lo in SHOW]
    rows = 42
    for a in range(rows):
        la = -1.45 + 2.9 * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * 1120 / 92)))
        for b in range(n):
            lo = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(la, lo)
            if angle(d, OUTSIDE) < 0.245 or lit(la, (lo + math.pi) % math.tau - math.pi):
                continue
            front = max(0.0, min(1.0, (d[0] - 0.05) * 3))
            rough = (34 * math.sin(3 * lo + 4 * la) + 26 * math.sin(7 * lo - 5 * la) + 14 * math.sin(13 * lo + 9 * la)) * (1 - front)
            r = 1124 + min(0.0, rough - 24)
            lean = d + (UP * math.sin(9 * la + 4 * lo) + np.cross(UP, d) * math.sin(6 * lo)) * 0.16 * (1 - front)
            w.plate(d * r, W.unit(lean), W.unit(np.cross(UP, d)), (2.9 / rows * 1120 * 0.90, 15, math.tau * math.cos(la) * 1120 / n * 0.91), W.BLUE)
    w.part = "drip"                                             # the rest of the cave, which nobody has mentioned to them
    for k in range(22):
        d = at(0.60 + 0.72 * ((k * 0.618) % 1), 2.39996 * k)
        if angle(d, OUTSIDE) < 0.42 or lit(d[1], math.atan2(d[2], d[0])):
            continue
        long = 130 + 190 * ((k * 0.377) % 1)
        turned(w, d * 1078, -UP, [(-20, 66), (long * 0.3, 40), (long, 7)], lambda t, q, k=k: (JADE, W.BLUE, RUBY)[k % 3], course=42, pane=38, thick=15)
    for k in range(9):                                          # and stands up to meet it
        d = at(-0.60 - 0.12 * (k % 3), math.pi + 0.30 * (k - 4) + 0.1)
        long = 210 + 150 * ((k * 0.618) % 1)
        turned(w, d * 1070, UP, [(-20, 92), (long * 0.35, 56), (long, 12)], lambda t, q, k=k: (JADE, W.BLUE, RUBY)[k % 3], course=46, pane=42, thick=15)


def ember(d):
    g = math.acos(np.clip(d[1], -1, 1))
    f = math.atan2(d[2], d[0])
    if g < 1.35 + 0.16 * math.sin(5 * f) + 0.1 * math.sin(9 * f):
        return GOLD if (math.sin(7 * f + 9 * g) + math.sin(11 * g - 3 * f)) > 0.2 else RUBY
    return None


def build(w):
    shadows(w)
    people(w)
    scores(w)
    puppets(w)
    stairs(w)
    parapet(w)
    fire(w)
    rock(w)
    w.part = "floor"
    floor(w, UP, FLOOR, ember)
    for n, d in enumerate(W.fibonacci(70)):
        if d[1] < -0.35:
            w.sow(d * (FLOOR + 1), d, (W.BED, W.CLIMB)[n % 2])
        elif d[0] < 0.1 and angle(d, OUTSIDE) > 0.4:
            w.sow(d * 1070, -d, (W.WATER, W.LEDGE)[n % 2])
    Q.first(w, "shadow", "light", "head", "puppet", "stick", "chain", "score", "body", "stair", "mouth", "tongue", "flame", "log")
    room.open_starts(w)


SHOTS = {
    "whole": eye(at(0.80, math.pi - 0.9) * 900, at(0.02, 0.0) * 800, UP, 104),
    "wall": eye(at(0.42, 0.28) * 620, at(0.0, -0.06) * 1080, UP, 108),
    "horse": eye(at(-0.20, -0.42) * 760, at(0.10, -1.10) * 1080, UP, 100),
    "bearers": eye(at(-0.42, 0.35) * 500, at(-0.18, 0.02) * 720, UP, 96),
    "out": eye(at(0.10, math.pi - 0.45) * 620, OUTSIDE * 1000, UP, 92),
    "fire": eye(at(0.42, 1.9) * 960, UP * 430, UP, 92),
}
PARTS = {"nucleus": "Shattered", "membrane": "Horseshoes", "cytoplasm": ("Cinders", "streams"), "sky": "Scenery"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Morel", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Charge"), ("Firefly", "Mass"), ("Silkmoth", "Space"), ("Harvestman", "Time"), ("Olm", "Charge"))]
HIVES = []
