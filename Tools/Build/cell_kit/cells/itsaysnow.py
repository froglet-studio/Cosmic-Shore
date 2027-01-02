"""The heart's own wiring, with the walls left out: a small round lump in one corner that says now, a net of threads spreading over the two upper rooms, one narrow bridge in the middle where the message has to wait, and then two great bundles that go down either side of the core and branch into hundreds of fine threads under the skin of the lower rooms; and one wave of it caught on its way down, like lights coming on along a street.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itsaysnow"
SEED = 2619
NAME = "Now, Now, Now"
DESCRIPTION = "It tells itself. The brain can ask it to hurry up, but nobody has to tell it to go. In one corner there is a lump about the size of a grain of rice, and it says now. The top rooms hear it first. Then it comes to the bridge, and there it is made to wait, a tenth of a second, so that the top has time to finish emptying before the bottom begins. Then down both sides at once, as fast as it can go, to the very bottom, and up again through the threads. Now. It has done that about once for every second that you have been alive, and it has not had a day off. Now."
ORIGIN = {
    "maker": "a tube that began to twitch on the twenty second day, before there was anything for it to pump",
    "today": "this one, now",
    "needs": "one small lump that cannot help it, and a very good set of wires",
}
UPPER, LOWER, NOW = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
NODE = W.unit([-0.62, 0.74, -0.30])                                          # the lump that says now
BRIDGE = W.unit([0.02, 0.52, -0.86])
TIP = W.unit([0.16, -0.97, -0.10])


def upper(d):
    """The skin of the two upper rooms: two round lobes with a dip between them."""
    return 640 + 230 * abs(d[0]) ** 0.7 + 60 * max(0, d[1])


def lower(d):
    """The skin of the two lower rooms: one long shape that comes to a point, wider on the left of the heart."""
    return 700 + 60 * max(0, d[0]) + 390 * max(0.0, d @ TIP - 0.35) ** 1.3


def across(a, b, t):
    f = math.acos(np.clip(a @ b, -1, 1))
    return (a * math.sin((1 - t) * f) + b * math.sin(t * f)) / math.sin(f)


def wire(w, pts, wide, when, dom, name):
    """One thread, in the colour of its room, but gold where the message is just now."""
    a = 0
    kind = [("now" if abs(t) < 0.5 else "gone" if t < 0 else name) for t in when]
    for i in range(1, len(pts) + 1):
        if i == len(pts) or kind[i] != kind[a]:
            piece = pts[a:min(i + 1, len(pts))]
            piece = [p for p in piece if 440 < np.linalg.norm(p) < 1140]
            if len(piece) > 1:
                hot = kind[a] == "now"
                w.part = "message" if hot else name
                w.rod(piece, wide * (1.75 if hot else 1), 14 if hot else 10, 42, NOW if hot else W.BLUE if kind[a] == "gone" and name == "bundles" else dom)
            a = i


def top(w, r):
    """The net of the upper rooms, spreading from the lump. The message went through here a moment ago and has reached the far edge."""
    for k in range(19):
        f = math.tau * k / 19
        a, b = W.tangent_pair(NODE)
        d = NODE
        go = a * math.cos(f) + b * math.sin(f)
        pts, when = [], []
        for i in range(34):
            step = 0.062
            go = W.unit(go - d * (go @ d) + 0.16 * math.sin(i * 0.8 + k * 1.7) * np.cross(d, go))
            d = W.unit(d + go * step)
            if d[1] < 0.10 + 0.05 * math.sin(k * 2.2):
                break
            pts.append(d * upper(d))
            when.append((i - 27) / 5.0)
            if i in (9, 17) and (k + i) % 2:                                 # a fork
                e, g = d, W.unit(go + 0.75 * np.cross(d, go) * (1 if k % 2 else -1))
                sub, sw = [d * upper(d)], [(i - 27) / 5.0]
                for j in range(12):
                    g = W.unit(g - e * (g @ e))
                    e = W.unit(e + g * step)
                    if e[1] < 0.12:
                        break
                    sub.append(e * upper(e))
                    sw.append((i + j - 27) / 5.0)
                wire(w, sub, 15, sw, UPPER, "upper threads")
        wire(w, pts, 21, when, UPPER, "upper threads")
    for i, q in enumerate(W.fibonacci(46)):                                  # the lump
        c = NODE * (upper(NODE) + 10)
        w.part = "lump"
        w.plate(c + q * 62, q, W.tangent_pair(q)[0], (31, 20, 31), NOW if i % 4 else W.BLUE)
    for t, side in ((0.0, -1), (0.0, 1), (0.0, 0)):                          # three quick roads from the lump to the bridge
        m = W.unit(NODE + BRIDGE + 0.55 * side * np.cross(NODE, BRIDGE))
        path = [across(NODE, m, s) for s in np.linspace(0.12, 1, 14)] + [across(m, BRIDGE, s) for s in np.linspace(0.07, 0.94, 14)]
        w.part = "roads"
        w.rod([d * (upper(d) * (1 - s) + 590 * s) for d, s in zip(path, np.linspace(0, 1, 28) ** 2)], 36, 15, 44, UPPER)


def bottom(w):
    c = BRIDGE * 575                                                         # the bridge, where it has to wait
    for i in range(9):
        t = i / 8
        p = BRIDGE * (590 - 40 * t) - UP * 150 * t
        for k in range(8):
            f = math.tau * k / 8
            a, b = W.tangent_pair(UP)
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "bridge"
            w.plate(p + o * (54 - 24 * math.sin(math.pi * t)), o, UP, (30, 14, 17), W.BLUE if i % 2 else NOW)
    start = BRIDGE * 550 - UP * 160
    for e in (-1, 1):
        fan = 5
        for s in range(fan):                                                 # the great bundle down one side, as strands that part on the way
            pts = []
            out = W.unit(np.array([e * (0.72 + 0.12 * s), -0.30, -0.62 + 0.27 * s]))
            for t in np.linspace(0, 1, 30):
                d = across(W.unit(start), out, min(1, t * 1.7)) if t < 0.588 else across(out, W.unit(TIP + 0.20 * e * np.array([1, 0, 0]) + np.array([0, 0, 0.10 * (s - 2)])), (t - 0.588) / 0.412)
                pts.append(d * (540 + 10 * s + 70 * t + 330 * max(0, t - 0.55) ** 1.2))
            wire(w, pts, 30, [(t - 0.93) * 9 for t in np.linspace(0, 1, 30)], LOWER, "bundles")
            forks = [(0.42, 0), (0.56, 1), (0.70, 0), (0.84, 1), (0.97, 0)]
            for n, (t, flip) in enumerate(forks):                            # and the fine threads, which turn back up under the skin
                p = pts[int(t * 29)]
                d = W.unit(p)
                goal = W.unit(np.array([e * (0.95 - 0.25 * abs(s - 2) * 0.5), 0.02 + 0.14 * math.sin(s * 2 + n), (s - 2) * 0.46 + 0.16 * (n - 2)]))
                line, when = [], []
                for i in range(24):
                    u = i / 23
                    q = across(d, goal, u)
                    side = np.cross(q, W.unit(goal - d))
                    q = W.unit(q + side * (0.10 * math.sin(u * 7 + n * 1.9 + s) + (0.16 if flip else -0.16) * math.sin(math.pi * u)))
                    line.append(q * (np.linalg.norm(p) * (1 - u) ** 2 + (lower(q) + 40) * (1 - (1 - u) ** 2)))
                    when.append((1 - t) * 3.4 + 0.9 + u * 6 - (2.6 if n == 4 else 0) - 0.4 * math.sin(s + n))
                wire(w, line, 16, when, LOWER, "threads")
                for j in (7, 12, 17):                                        # twigs
                    q, r = W.unit(line[j]), W.unit(line[j + 2])
                    g = W.unit(np.cross(q, r)) * (1 if (j + n) % 2 else -1)
                    tw = [line[j] + (g * 0.8 + W.unit(r - q) * 0.6) * h for h in (12, 55, 100, 140)]
                    wire(w, tw, 11, [when[j] + 0.3 * m for m in range(4)], LOWER, "twigs")


def build(w):
    top(w, 0)
    bottom(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lump", "bridge", "message", "roads", "bundles", "upper threads", "threads", "twigs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 130, -1165], [10, -60, 0], 100),
    "lump": eye(NODE * 1080 + np.array([-150, 0, -260]), NODE * 600, 94),
    "side": eye([1080, -160, -330], [0, -90, 0], 100),
    "tip": eye([-330, -1030, -330], [40, -500, 0], 100),
}
PARTS = {"nucleus": "Bendyourknees", "membrane": "Flats", "cytoplasm": ("Lovestruck", "streams"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Hare", "Time", 4), ("Koi", "Space", 3), ("Hippo", "Mass", 2))]
HIVES = []
