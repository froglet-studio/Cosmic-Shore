"""How does it know whether to keep it hot or to keep it cold.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "howdoesitknow"
SEED = 2754
NAME = "It Keeps It Hot and It Keeps It Cold and How Does It Know"
DESCRIPTION = "It is a bottle inside another bottle, and between them there is nothing. They have taken a good deal of trouble over the nothing. Warmth can go along a thing, and it can go round in the air, but it cannot get across where there is not anybody to pass it to. There is one way left, which is to shine, so they made it like a looking glass, and it goes back in. So the tea from this morning thinks that it is still this morning. It has a tartan coat on and a cup for a hat, and it has been to the seaside eleven times, and it has never seen the sea."
SUBJECT = "A vacuum flask, a silvered bottle inside another with nothing between them, keeping the tea hot on a picnic."
ORIGIN = {
    "maker": "a professor in London, who never got a penny for it",
    "today": "it has been to the seaside eleven times",
    "needs": "a blanket, and somebody to say that it is brightening up",
}
COAT, STRIPE, TEA = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far

TILT = 0.34
CS, SN = math.cos(TILT), math.sin(TILT)


def lie(p):
    """It is leaning, because of the sand."""
    return np.array([CS * p[0] - SN * p[1], SN * p[0] + CS * p[1], p[2]])


def tile(w, part, f, y, r, size, thick, dom, slope=0.0):
    o = np.array([math.cos(f), 0, math.sin(f)])
    w.part = part
    w.plate(lie(o * r + UP * y), lie(W.unit(o + UP * slope)), lie(W.unit(UP - o * slope)), (size[0], thick, size[1]), dom)


def open_(f, wide):
    """The side of it that has been taken away so that you can see."""
    return abs((f + math.pi / 2 + 0.10 + math.pi) % math.tau - math.pi) < wide


def shoulder(y, r):
    return r if y < 560 else r - (r - 250) * ((y - 560) / 330.0) ** 1.6


def coat(w):
    """Its tartan coat."""
    n = 66
    for j in range(-13, 10):
        y = 58.0 * j
        r = 758 if y < 560 else shoulder(y, 758)
        if y * y + r * r > 1130 ** 2:
            continue
        for i in range(n):
            f = math.tau * i / n
            if open_(f, 0.92):
                continue
            a, b = i % 11, (j + 13) % 11
            wide = a in (0, 1, 2) or b in (0, 1, 2)
            both = a in (0, 1, 2) and b in (0, 1, 2)
            line = a == 6 or b == 6
            tile(w, "coat", f, y, r, (math.tau * r / n - 4, 54), 11, TEA if line and not both else STRIPE if both else W.BLUE if wide else COAT)
    for y in (-800, 610):
        r = 772 if y < 0 else 740
        for i in range(80):
            f = math.tau * i / 80
            tile(w, "band", f, y, r, (math.tau * r / 80 - 3, 40), 22, W.BLUE)


def glass(w):
    """The two bottles, one inside the other, and the nothing. Where they are cut there is a bright edge."""
    for r, part, wide in ((640, "outer", 0.80), (505, "inner", 0.66)):
        n = int(math.tau * r / 58)
        for j in range(-12, 15):
            y = 58.0 * j
            low = -700 if r > 600 else -590
            if y < low:
                continue
            q = shoulder(y, r) if y > 560 else r
            slope = 0.0 if y < 580 else 0.75
            if y * y + q * q > 1140 ** 2:
                continue
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                if open_(f, wide):
                    continue
                edge = open_(f, wide + 0.11)
                tile(w, part, f, y, q, (math.tau * q / n - 5, 53), 9, STRIPE if edge else W.BLUE, slope)
        for m in range(1, 9):                                                # and the round bottoms of them
            t = math.pi / 2 * m / 9
            q = r * math.cos(t)
            y = (-700 if r > 600 else -590) - r * 0.36 * math.sin(t)
            k = max(6, int(math.tau * q / 62))
            for i in range(k):
                f = math.tau * i / k
                if not open_(f, 0.55 * (1 - m / 9)) and y * y + q * q > 445 ** 2:
                    tile(w, part, f, y, q, (math.tau * q / k - 5, r * 0.15), 9, W.BLUE if (i + m) % 5 else STRIPE, -math.tan(t) if m < 8 else -6)


def tea(w):
    """This morning's tea."""
    for m in range(8):
        r = 30 + 58.0 * m
        n = max(6, int(math.tau * r / 60))
        for i in range(n):
            f = math.tau * i / n
            tile(w, "tea", f, -478 + 7 * math.sin(3 * f + m), r, (math.tau * r / n - 5, 53), 15, TEA if (i + m) % 6 else W.BLUE, 40.0)
    for j in range(3):
        for i in range(48):
            f = math.tau * i / 48
            if open_(f, 0.60):
                tile(w, "tea", f, -520 - 46 * j, 470 - 12 * j, (math.tau * 470 / 48 - 4, 42), 13, TEA)
    for s in range(5):                                                       # steam
        for k in range(17):
            t = k / 17
            g = s * math.tau / 5 + 1.5 * t
            r = 455 - 60 * t
            p = np.array([math.cos(g) * r + 26 * math.sin(11 * t + s), -430 + 1000 * t, math.sin(g) * r])
            q = lie(p)
            if fits(q, 452, 1100) and not (np.hypot(p[0], p[2]) > 480):
                w.part = "steam"
                w.plate(q, W.unit([math.cos(g), 0, math.sin(g)]), lie(W.unit([0.4 * math.cos(11 * t + s), 1, 0])), (30 - 14 * t, 9, 54), TEA)


def cup(w):
    """The cup that is also the lid that is also the hat."""
    for j in range(5):
        r = 262 - 7 * j
        y = 880 + 48 * j
        for i in range(30):
            f = math.tau * i / 30
            if y * y + r * r < 1165 ** 2:
                tile(w, "cup", f, y, r, (math.tau * r / 30 - 4, 45), 15, STRIPE if j != 2 else W.BLUE)
    for m in range(4):
        r = 40 + 58 * m
        for i in range(max(6, int(math.tau * r / 56))):
            k = max(6, int(math.tau * r / 56))
            tile(w, "cup", math.tau * i / k, 1100, r, (math.tau * r / k - 4, 54), 13, STRIPE if m % 2 else W.BLUE, 40.0)
    for k in range(9):
        g = -1.25 + 2.5 * k / 8
        p = lie(np.array([265 + 88 * math.cos(g), 975 + 82 * math.sin(g), 0]))
        if fits(p, far=1160):
            w.part = "cup"
            w.plate(p, lie([math.cos(g), math.sin(g), 0]), lie([-math.sin(g), math.cos(g), 0]), (40, 15, 27), STRIPE)


def build(w):
    cup(w)
    tea(w)
    glass(w)
    coat(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tea", "steam", "cup", "band", "inner", "outer", "coat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, 160, -1165], [0, 40, 0], 114),
    "inside": eye([-200, 60, -860], [80, -260, 0], 104),
    "coat": eye([1050, 260, 300], [0, 40, 0], 108),
    "cup": eye([-760, 900, -300], [-250, 700, 0], 96),
}
PARTS = {"nucleus": "Iris", "membrane": "Bottles", "cytoplasm": ("Castaway", "layers"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
