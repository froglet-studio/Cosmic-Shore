"""You can press it as many times as you like, and it will never say so.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "anythingbutitself"
SEED = 2794
NAME = "Anything but Itself"
DESCRIPTION = "You press the P and a lamp comes on, and it is an M. Press the P again and it is a G. The electricity goes in at one side and through all the wheels, in at one letter and out at another, and at the end there is a wheel that sends it straight back through all of them by a different road. And one of the wheels has gone round by a notch by then, so it is no good writing it down. There are more ways to set it up than there are grains of sand. They were very proud of it. There is only one thing that it can't do. You can press the P all day, and you will never, ever get a P. It does not sound like much. But there was a man in one place who sent the weather every morning, and he always began it the same way, and some people in a hut had noticed."
SUBJECT = "The Enigma machine, rotors, reflector, plugboard, lampboard, cipher, Bletchley Park codebreaking, a letter never encrypted as itself, weather report crib."
ORIGIN = {
    "maker": "a man who sold it as completely safe",
    "today": "the weather, at six o'clock, beginning the way it always begins",
    "needs": "one person who cannot stop saying the same thing",
}
WHEEL, GOING, COMING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AX = W.unit([0.60, 0.12, -0.79])                # the shaft that the wheels are on
P = W.unit(UP - AX * (UP @ AX))
Q = np.cross(AX, P)
N = 26
PLACES = (-370.0, -125.0, 125.0, 370.0)         # the wheel that sends it back, and three that turn


def rim(k, r, x, notch=0.0):
    g = math.tau * (k + notch) / N
    return AX * x + (P * math.cos(g) + Q * math.sin(g)) * r


def wheels(w):
    """Three wheels with the alphabet on them, and one that does not turn."""
    for n, x in enumerate(PLACES):
        for k in range(N):
            for half in (0, 1):
                g = math.tau * (k + 0.5 * half + 0.21 * n) / N
                o = P * math.cos(g) + Q * math.sin(g)
                s = Q * math.cos(g) - P * math.sin(g)
                for e in (-1, 1):                                            # the two faces, and a thumb-wheel edge
                    p = AX * (x + 52 * e) + o * 690
                    if fits(p, 455, 1165):
                        w.part = "wheel"
                        w.plate(p, AX * e, s, (34, 5, math.tau * 690 / N / 2 - 4), WHEEL if n else COMING)
                        w.plate(AX * (x + 52 * e) + o * 520, AX * e, s, (24, 13, math.tau * 520 / N / 2 - 4), W.BLUE)
                p = AX * x + o * (742 if half else 726)
                if fits(p, 455, 1165):
                    w.part = "edge"
                    w.plate(p, o, AX, (math.tau * 740 / N / 2 - 5, 24 if half else 5, 88), W.BLUE if half else WHEEL if n else COMING)
            if n and k % 2 == 0:                                             # spokes
                for m in range(3):
                    p = rim(k, 553 + 46 * m, x + 52, 0.21 * n)
                    if fits(p, 455, 1165):
                        w.part = "spoke"
                        w.plate(p, AX, rim(k, 1, 0, 0.21 * n), (13, 12, 42), W.BLUE)


def road(w, pts, dom, part, wide=24):
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(np.linalg.norm(b - a) / 46))
        d = W.unit(b - a)
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            if fits(p, 455, 1165):
                w.part = part
                w.plate(p, W.unit(p - AX * (p @ AX) + 0.01 * UP), d, (wide, wide, np.linalg.norm(b - a) / n - 2), dom)


def wiring(w):
    """In at one letter and out at another. It goes all the way through, and is sent back by a different road."""
    ins = (3, 9, 5, 14)
    go = [rim(ins[0], 610, 560)]
    for n, x in enumerate((370.0, 125.0, -125.0)):
        go += [rim(ins[n], 610, x + 72), rim(ins[n], 610, x + 30), *[rim(ins[n] + (ins[n + 1] - ins[n]) * t, 610, x + 30 - 60 * t) for t in (0.25, 0.5, 0.75)], rim(ins[n + 1], 610, x - 30), rim(ins[n + 1], 610, x - 72)]
    go += [rim(14, 610, -300)]
    road(w, go, GOING, "road")
    back = (21, 17, 24, 19)
    road(w, [rim(14 + 7 * t, 800, -370) for t in np.linspace(0, 1, 9)], COMING, "road", 30)
    road(w, [rim(14, 610, -300), rim(14, 800, -370)], GOING, "road")
    ret = [rim(21, 800, -370), rim(21, 610, -300)]
    for n, x in enumerate((-125.0, 125.0, 370.0)):
        ret += [rim(back[n], 610, x - 72), rim(back[n], 610, x - 30), *[rim(back[n] + (back[n + 1] - back[n]) * t, 610, x - 30 + 60 * t) for t in (0.25, 0.5, 0.75)], rim(back[n + 1], 610, x + 30), rim(back[n + 1], 610, x + 72)]
    ret += [rim(back[3], 610, 560)]
    road(w, ret, COMING, "road")
    rng = np.random.default_rng(26)                                          # and all the ones it did not use
    for x in PLACES[1:]:
        for k, j in enumerate(rng.permutation(N)):
            step = (j - k + 13) % 26 - 13
            if abs(step) < 7 and k % 2:
                road(w, [rim(k + step * t, 645, x + 34 - 68 * t) for t in np.linspace(0, 1, 5)], W.BLUE, "wire", 9)


def disc(w, c, n, r, dom, part, ring_=None):
    a, b = W.tangent_pair(n)
    for m, (rr, k) in enumerate(((r * 0.33, 6), (r * 0.80, 13))):
        for i in range(k):
            g = math.tau * i / k
            o = a * math.cos(g) + b * math.sin(g)
            if fits(c + o * rr, 440, 1165):
                w.part = part
                w.plate(c + o * rr, n, np.cross(n, o), (r * 0.44, 7, math.tau * rr / k - 2), dom if m == 0 or ring_ is None else ring_)


def keys(w):
    """The letters that you press, down in front, and the letters that light up, above."""
    lit, pressed = (0, 5), (1, 8)
    for row, count in enumerate((9, 8, 9)):
        for i in range(count):
            g = (i - (count - 1) / 2) * 0.150
            for board in (0, 1):
                r = 1010
                lat = (-0.50 - 0.150 * row) if board == 0 else (0.86 - 0.150 * row)
                d = np.array([math.sin(g) * math.cos(lat), math.sin(lat), -math.cos(g) * math.cos(lat)])
                if board == 1 and lat < 0.5:
                    pass
                down = board == 0 and (row, i) == pressed
                p = d * (r - 46 * down)
                on = board == 1 and (row, i) == lit
                disc(w, p, d, 56, GOING if down else COMING if on else W.BLUE, "key", GOING if down else COMING if on else WHEEL)
                if board == 0:
                    for k in range(3):
                        w.part = "stem"
                        w.plate(p - d * (34 + 33 * k), W.tangent_pair(d)[0], d, (13, 13, 30), W.BLUE)
                if on:
                    for k in range(12):
                        a, b = W.tangent_pair(d)
                        o = a * math.cos(math.tau * k / 12) + b * math.sin(math.tau * k / 12)
                        w.part = "glow"
                        w.plate(p + o * 88, d, o, (9, 11, 34), COMING)


def build(w):
    wiring(w)
    keys(w)
    wheels(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "road", "glow", "key", "stem", "wheel", "edge", "spoke", "wire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 10, 0], 118),
    "through": eye([1080, 200, -260], [0, 0, 0], 108),
    "back": eye([-960, 320, 520], [0, 0, 0], 110),
    "above": eye([160, 1110, 260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Shoptill", "membrane": "Factory", "cytoplasm": ("Snowflake", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
