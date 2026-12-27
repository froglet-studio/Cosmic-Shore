"""A drum kit in the middle of the last crash: the core in the big drum with both its skins gone, two cymbals bent into a wave by the hit, sticks in four places at once, and the small drums jumping on their stands.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nextdoorbangs"
SEED = 2467
NAME = "He Is Quite Good, Actually"
DESCRIPTION = "It goes in the spare room, because of the neighbours, who are on the other side of the wall of the spare room. The core is inside the big drum and it goes off every time a foot comes down. Fly straight through it. The skins are off, he took them off, he said it was a sound. Then go up and look along the edge of that cymbal, because it has just been hit and it is not flat any more. It is a wave. A cymbal is a sheet of metal that cannot make its mind up, all the way round, for about nine seconds. There is a stick there, and there, and there, and that is all the same stick. He is fourteen. He has been told seven o'clock. It is ten past. The bang on the wall came in exactly on the beat, and he has kept it in. He is quite good, actually."
ORIGIN = {
    "maker": "an uncle who does not live there",
    "today": "ten past seven on a school night",
    "needs": "five skins, two sheets of metal, two sticks, and a wall that joins in",
}
BRASS, SHELL, STAND = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def bar(w, pts, wide, thick, step, col):
    """A rod through whichever of the points are in the room."""
    pts = [p for p in np.asarray(pts, float) if ok(p)]
    if len(pts) > 1:
        w.rod(pts, wide, thick, step, col)


def drum(w, c, ax, r, deep, part, rows, skin):
    """A shell in sparkle, a hoop at each end, lugs, and a skin pushed in where it has just been hit."""
    ax = W.unit(ax)
    u, v = W.tangent_pair(ax)
    n = max(14, int(math.tau * r / 74))
    for i in range(rows):
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            d = u * math.cos(f) + v * math.sin(f)
            p = c + d * r + ax * deep * ((i + 0.5) / rows - 0.5)
            if ok(p):
                w.part = part
                w.plate(p, d, ax, (math.tau * r / n * 0.93, 13, deep / rows * 0.93), W.BLUE if (i * 5 + j * 3) % 11 == 0 else SHELL)
    for s in (-1, 1):
        for j in range(n):
            f = math.tau * j / n
            d = u * math.cos(f) + v * math.sin(f)
            p = c + d * (r + 14) + ax * s * (deep / 2 + 17)
            if ok(p):
                w.part = "hoop"
                w.plate(p, d, ax, (math.tau * (r + 14) / n * 0.94, 20, 26), BRASS)
    for j in range(8):
        f = math.tau * j / 8 + 0.2
        d = u * math.cos(f) + v * math.sin(f)
        w.part = "lug"
        bar(w, [c + d * (r + 34) + ax * t for t in np.linspace(-deep / 2, deep / 2, 4)], 20, 16, 54, W.BLUE)
    if skin:
        for i in range(int(r / 34)):
            rr = r - 22 - 34 * i
            m = max(5, int(math.tau * rr / 46))
            for j in range(m):
                f = math.tau * (j + 0.5 * (i % 2)) / m
                d = u * math.cos(f) + v * math.sin(f)
                dip = 26 * math.cos(rr / r * 7)
                p = c + d * rr + ax * (deep / 2 - 14 - dip)
                if ok(p):
                    w.part = "skin"
                    w.plate(p, ax - d * 0.5 * math.sin(rr / r * 7), d, (math.tau * rr / m * 0.92, 9, 31), W.BLUE if i != 2 else STAND)


def cymbal(w, c, ax, r, k, big, phase):
    """A sheet of brass with a bell in the middle, and a wave running round it: k humps, higher at the rim."""
    ax = W.unit(ax)
    u, v = W.tangent_pair(ax)
    rows = int(r / 46)

    def at(rr, f):
        q = rr / r
        return c + (u * math.cos(f) + v * math.sin(f)) * rr + ax * (big * q ** 2.4 * math.cos(k * f + phase) - 40 * q * q + 58 * max(0, 1 - (q / 0.24) ** 2))

    for i in range(rows):
        rr = r * (i + 0.6) / rows
        m = max(6, int(math.tau * rr / 60))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(rr, f)
            dr, df = at(rr + 4, f) - at(rr - 4, f), at(rr, f + 0.01) - at(rr, f - 0.01)
            if ok(p):
                w.part = "cymbal"
                w.plate(p, np.cross(df, dr), dr, (np.linalg.norm(df) / 0.02 * math.tau / m * 0.94, 9, r / rows * 0.94), W.BLUE if i in (0, rows - 1) or i % 4 == 2 and j % 2 else BRASS)
    for t in (1.10, 1.22, 1.36):                                             # and the wave goes on into the air
        for h in range(int(9 * t)):
            f0 = math.tau * h / int(9 * t)
            pts = [c + (u * math.cos(f) + v * math.sin(f)) * r * t + ax * big * math.cos(k * f + phase) * (2.05 - t) for f in np.linspace(f0, f0 + 0.42, 7)]
            w.part = "ring"
            bar(w, pts, 12, 8, 38, W.BLUE if h % 2 else STAND)


def stand(w, top, foot, spread):
    w.part = "stand"
    pts = [top + (foot - top) * t for t in np.linspace(0, 1, max(4, int(np.linalg.norm(top - foot) / 62)))]
    bar(w, pts, 24, 24, 58, STAND)
    for i in range(3):
        f = math.tau * i / 3 + 0.4
        e = X * math.cos(f) + Z * math.sin(f)
        a = foot + UP * 150
        bar(w, [a + (foot + e * spread - a) * t for t in np.linspace(0.08, 1, 5)], 19, 19, 52, STAND)


def stick(w, hand, tip0, tip1, n):
    """One stick, in n places on its way down."""
    for i in range(n):
        t = i / (n - 1)
        tip = tip0 + (tip1 - tip0) * t ** 1.6
        g = W.unit(tip - hand)
        w.part = "stick"
        w.rod([hand + g * q for q in np.linspace(-50, 380, 8)], 21, 17, 58, BRASS if i == n - 1 else W.BLUE)
        for d in W.fibonacci(6):
            w.plate(hand + g * 404 + d * 15, d, W.tangent_pair(d)[0], (17, 9, 17), BRASS if i == n - 1 else W.BLUE)


def kit(w):
    ax = W.unit(Z + X * 0.12)
    drum(w, np.zeros(3), ax, 560, 460, "bass", 6, False)
    for s in (-1, 1):                                                        # its two spurs, and the skin's torn edge
        w.part = "stand"
        bar(w, [X * 575 * s - UP * 90 + (X * 190 * s - UP * 640 + Z * 160) * t for t in np.linspace(0, 1, 10)], 32, 32, 66, STAND)
    drum(w, np.array([-270.0, 760, 60]), [0.10, 0.88, -0.46], 205, 230, "tom", 3, True)
    drum(w, np.array([230.0, 775, 60]), [-0.10, 0.88, -0.46], 180, 210, "tom", 3, True)
    drum(w, np.array([-640.0, -330, -640]), [0.05, 1, 0.08], 245, 400, "tom", 4, True)
    drum(w, np.array([600.0, 20, -640]), [-0.05, 1, 0.10], 215, 130, "snare", 2, True)
    for x in (-300, 260):
        w.part = "stand"
        w.rod([np.array([x * t, 585 + 100 * t, 40.0]) for t in (0.2, 0.5, 0.8, 1.0)], 34, 34, 50, STAND)
    cymbal(w, np.array([-800.0, 560, -160]), [0.42, 0.86, -0.2], 300, 3, 74, 0.6)
    cymbal(w, np.array([770.0, 600, -100]), [-0.36, 0.9, -0.16], 270, 2, 62, 2.2)
    stand(w, np.array([-800.0, 520, -160]), np.array([-800.0, -540, -160]), 190)
    stand(w, np.array([770.0, 560, -100]), np.array([800.0, -560, -100]), 180)
    for s, y in ((-1, 170), (1, 214)):                                       # the pair that opens and shuts
        cymbal(w, np.array([930.0, y, -480]), [0.05 * s, 1, 0], 165, 2, 12, s)
    stand(w, np.array([930.0, 150, -480]), np.array([905.0, -540, -470]), 130)


def hands(w):
    a, b = np.array([-390.0, 700, -640]), np.array([330.0, 470, -900])
    stick(w, a, np.array([-430.0, 1090, -330]), np.array([-740.0, 640, -330]), 5)
    stick(w, b, np.array([420.0, 860, -790]), np.array([590.0, 120, -690]), 4)
    for h, el in ((a, np.array([-170.0, 520, -960])), (b, np.array([110.0, 380, -1080]))):
        for i in range(4):
            w.part = "hand"
            g = W.unit(el - h)
            o, q = W.tangent_pair(g)
            for j in range(6):
                f = math.tau * j / 6
                d = o * math.cos(f) + q * math.sin(f)
                w.plate(h + g * (6 + 34 * i) + d * 40, d, g, (39, 13, 32), BRASS if i < 3 else W.BLUE)
        w.part = "sleeve"
        w.rod([h + (el - h) * t for t in np.linspace(0.44, 1, 6)], 84, 74, 56, STAND)
    w.part = "beater"                                                        # the pedal, and its beater on the way
    bar(w, [[0, -600, -520], [0, -470, -500], [0, -330, -480]], 24, 24, 60, STAND)
    for d in W.fibonacci(16):
        p = np.array([0.0, -290, -450]) + d * 46
        if ok(p):
            w.part = "beater"
            w.plate(p, d, W.tangent_pair(d)[0], (39, 11, 39), W.BLUE if d[2] > 0 else BRASS)


def rug(w):
    """The rug that stops it all from walking away, the wall behind, and the place where the bang comes through."""
    for i in range(-8, 9):
        for j in range(-6, 7):
            p = np.array([i * 118.0, -690 - 0.00012 * (i * 118) ** 2, j * 118.0 - 60])
            dia = (abs(i) + abs(j)) % 4
            if ok(p, 640):
                w.part = "rug"
                w.plate(p, UP, X, (110, 13, 110), W.BLUE if dia == 0 else SHELL if dia == 2 else STAND)
    c = np.array([560.0, 320, 860])
    for r in (90, 160, 235, 315):                                            # bang, bang
        m = int(math.tau * r / 62)
        n = W.unit(c)
        u, v = W.tangent_pair(n)
        for j in range(m):
            if (j + r // 80) % 4 == 0:
                continue
            f = math.tau * j / m
            d = u * math.cos(f) + v * math.sin(f)
            p = c + d * r
            if ok(p):
                w.part = "bang"
                w.plate(p, n + d * 0.4, d, (math.tau * r / m * 0.9, 14, 34), BRASS if r in (90, 235) else W.BLUE)


def build(w):
    kit(w)
    hands(w)
    rug(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stick", "hand", "sleeve", "cymbal", "beater", "bass", "tom", "snare", "hoop", "skin", "stand", "bang", "rug", "lug", "ring")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 560, -1010], [0, 60, 0], 112),
    "front": eye([-240, 260, 1090], [0, 60, 0], 114),
    "cymbal": eye([-1010, 480, 420], [-420, 420, -200], 104),
    "through": eye([140, -80, 900], [-60, 60, 0], 112),
}
PARTS = {"nucleus": "Marchingband", "membrane": "Lampions", "cytoplasm": ("Fireworks", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Gecko", "Time", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
