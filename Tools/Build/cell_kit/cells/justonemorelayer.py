"""An ice core: a long rod of ice in a tray, layer under layer, with a grey line for a volcano and bubbles of old air in it, and a thumb melting one end.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "justonemorelayer"
SEED = 2680
NAME = "It Has Been Snowing on This Since Before Anybody"
DESCRIPTION = "You go down with a hollow drill and you pull up a stick of it, and it is as long as a bus, and then you go down for the next one. It is all snow. Every winter is in there, one on top of the other, you can count them with your finger. That grey one is a mountain that went off. That one is the year there was no summer. Here is lead, that is the Romans. And all the way down there are bubbles, and the air in the bubbles is the air they had. You can hold it up to your ear. It crackles. That is somebody's breath from forty thousand years ago getting out."
ORIGIN = {
    "maker": "forty thousand winters, one on another",
    "today": "on a tray, in a shed, with everybody in gloves",
    "needs": "nobody to put it down near the kettle",
}
SUMMER, SMOKE, AIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AXIS = W.unit([0.88, 0.32, 0.10])
NEAR = W.unit(np.array([-0.10, 0.44, -0.89]))
NEAR = W.unit(NEAR - AXIS * (NEAR @ AXIS))
SIDE = np.cross(AXIS, NEAR)
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def core(w):
    """The stick of ice, with a long slice off the near side of it: a pale winter, and a thin dark summer, and a pale winter, and so on down."""
    h = -960.0
    m = 0
    while h < 960:
        thick = 58 - 20 * (h + 960) / 1920 + 10 * math.sin(m * 2.3)          # squashed thinner the farther down you go
        grey = m in (9, 24)
        dark = m % 2 == 1
        size = thick if not dark else 26
        r = 520 if abs(h) < 900 else 500
        n = 42
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            if abs((f + math.pi) % math.tau - math.pi) < 0.86:
                continue
            o = NEAR * math.cos(f) + SIDE * math.sin(f)
            c = AXIS * (h + size / 2) + o * r
            if np.linalg.norm(c) < 1120:
                w.part = "the mountain" if grey else "summers" if dark else "winters"
                w.plate(c, o, AXIS, (math.tau * r / n * 0.92, 34 if grey else 10 if dark else 18, size * 0.88), SMOKE if grey else SUMMER if dark else W.BLUE)
        h += size
        m += 1


def bubbles(w):
    """The air they had, in small rooms."""
    for i in range(84):
        h = -900 + 1800 * ((i * 0.7549) % 1)
        f = 1.0 + (math.tau - 2.0) * ((i * 0.5698) % 1)
        o = NEAR * math.cos(f) + SIDE * math.sin(f)
        c = AXIS * h + o * (610 + 40 * math.sin(i * 1.7))
        if 470 < np.linalg.norm(c) < 1110:
            ball(w, c, 19 + 12 * ((i * 0.4301) % 1), AIR, "bubbles", 8, 12)
    for i in range(7):                                                       # and some of it getting out
        c = NEAR * 660 + AXIS * (560 - 14 * i) + UP * 46 * i - SIDE * 30 * math.sin(i)
        ball(w, c, 17 + 5 * i, AIR, "somebody's breath", 8 + i, 11)


def drill(w):
    """The drill it came up in: a ring of teeth, and a thread going round the outside to take the chips away."""
    for i in range(12):
        f = math.tau * i / 12
        o = NEAR * math.cos(f) + SIDE * math.sin(f)
        c = -AXIS * 930 + o * 570
        if np.linalg.norm(c) < 1130:
            w.part = "teeth"
            w.plate(c, o, AXIS + np.cross(AXIS, o) * 0.5, (74, 34, 96), SMOKE if i % 3 else W.BLUE)
    pts = []
    for t in np.linspace(0, 1, 90):
        f = 1.0 + (math.tau * 2.6) * t
        o = NEAR * math.cos(f) + SIDE * math.sin(f)
        c = -AXIS * (860 - 620 * t) + o * 720
        ok = np.linalg.norm(c) < 1120 and abs((f + math.pi) % math.tau - math.pi) > 0.9
        if ok:
            pts.append(c)
        if (not ok or t == 1) and len(pts) > 1:
            w.part = "thread"
            w.rod(pts, 62, 13, 46, SMOKE, normal=AXIS)
            pts = []
        elif not ok:
            pts = []


def tray(w):
    """The tray, and a ruler along it, with the Romans marked."""
    down = -W.unit(NEAR * 0.35 - UP + AXIS * (UP @ AXIS))
    down = W.unit(-UP + AXIS * (UP @ AXIS))
    across = np.cross(AXIS, down)
    for j in range(-9, 10):
        for e in (-1, 1):
            c = AXIS * 100 * j + down * 610 + across * 230 * e
            if np.linalg.norm(c) < 1120:
                w.part = "tray"
                w.plate(c, down + across * 0.45 * e, AXIS, (150, 17, 92), W.BLUE)
        c = AXIS * 100 * j + down * 660 - across * 390 * (1 if across @ NEAR < 0 else -1)
        if np.linalg.norm(c) < 1120:
            w.part = "ruler"
            w.plate(c, NEAR, AXIS, (15 if j % 3 else 30, 13, 74), W.BLUE if j != 3 else AIR)


def snow(w):
    """It is still coming down, up where it came from."""
    for i in range(70):
        d = W.fibonacci(70)[i]
        if d[1] < 0.35:
            continue
        c = d * (780 + 300 * ((i * 0.7549) % 1))
        for k in range(3):
            f = math.pi * k / 3 + i
            a, b = W.tangent_pair(d)
            w.part = "snow"
            w.plate(c + d * 2 * k, d, a * math.cos(f) + b * math.sin(f), (8, 7, 46), W.BLUE if i % 3 else SUMMER)


def build(w):
    bubbles(w)
    drill(w)
    core(w)
    tray(w)
    snow(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody's breath", "teeth", "the mountain", "bubbles", "summers", "thread", "winters", "ruler", "tray", "snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-180, 480, -1040], [0, 0, 0], 114),
    "layers": eye([420, 520, -760], [260, 60, 60], 98),
    "drill": eye([-1060, 60, -480], [-420, -120, 0], 104),
    "below": eye([260, -900, -620], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Suds", "membrane": "Constellation", "cytoplasm": ("Snowflake", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 5), ("Hare", "Time", 3), ("Tern", "Space", 4), ("Firefly", "Charge", 3))]
HIVES = []
