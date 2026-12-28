"""It is one ring of dust round a star that has only just been lit, and there are tracks being worn in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stilldust"
SEED = 2683
NAME = "It Is All Still Dust and Somebody Has Started Sweeping"
DESCRIPTION = "A star has just been lit, and what was left over is going round it in a wide flat disc of dust and grit. In four places something has started to clump, and each clump has swept its own lane clean all the way round, so the disc is grooved like a record. The clumps have small discs of their own. What the star could not swallow it is throwing out of the top and the bottom in two long knotted jets. In a hundred million years one of these lanes will have somebody in it asking how it all began."
SUBJECT = "Planets forming in a disc of dust round a young star, a protoplanetary disc with gaps and rings."
ORIGIN = {
    "maker": "a cloud that got too heavy in the middle",
    "today": "the first million years, and nobody has been told what to be",
    "needs": "a star, a lot of dirt, and no hurry",
}
DUST, JET, WORLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.24, 0.86, -0.46])
A, B = W.tangent_pair(AXIS)
LANES = ((598, 0.9), (742, 3.0), (884, 5.05), (1016, 1.75))                  # how far out, and where on the lane the sweeper is


def on(r, f, y=0.0):
    return (A * math.cos(f) + B * math.sin(f)) * r + AXIS * y


def disc(w):
    """The dust, in rings, with a lane worn clean wherever something is going round."""
    r = 478
    k = 0
    while r < 1112:
        lane, at = min(LANES, key=lambda l: abs(r - l[0]))
        gap = abs(r - lane)
        if gap > 24:
            n = int(math.tau * r / (40 if gap < 52 else 47))
            for i in range(n):
                f = math.tau * i / n + 0.37 * k
                near = abs((f - at + math.pi) % math.tau - math.pi)
                push = 30 * math.exp(-(near / 0.30) ** 2) * (1 if r > lane else -1)      # the edge of the lane bows out round it
                if gap > 52 and (i * 7 + k * 5) % 9 < 2:
                    continue
                q = on(r + push, f, 9 * math.sin(3 * f + r / 90))
                out = W.unit(on(1, f))
                w.part = "edge of a lane" if gap < 52 else "dust"
                w.plate(q, AXIS, np.cross(AXIS, out), (20, 13 if gap < 52 else 9, 32 if gap < 52 else 35), W.BLUE if gap < 52 and i % 3 == 0 else DUST)
        r += 26
        k += 1


def sweepers(w):
    """The four that are doing the sweeping, each with a small disc of its own and a wake in front and behind."""
    for j, (r, f) in enumerate(LANES):
        c = on(r, f)
        s = (34, 46, 62, 50)[j]
        ball(w, c, s, WORLD, "sweeper", 16 if s > 45 else 12, 15, 5)
        tip = W.unit(AXIS + 0.35 * A * (-1) ** j)
        p, q = W.tangent_pair(tip)
        for m in range(2 if j else 1):
            rr = s + 42 + 30 * m
            n = int(math.tau * rr / 34)
            for i in range(n):
                g = math.tau * i / n
                o = p * math.cos(g) + q * math.sin(g)
                w.part = "its own disc"
                w.plate(c + o * rr, tip, np.cross(tip, o), (18, 14, 27), WORLD)
        for side in (-1, 1):                                                 # one arm of the wake trails out and one leads in
            for i in range(1, 15):
                g = f - side * 0.075 * i
                x = on(r + side * (34 + 7.5 * i), g, 38 + 2 * i)
                if fits(x):
                    w.part = "wake"
                    w.plate(x, AXIS, on(1, g + math.pi / 2), (24, 17, 52), WORLD)


def jets(w):
    """What it could not swallow, thrown out of the top and the bottom, in knots."""
    for s in (-1, 1):
        for strand in range(3):
            pts = []
            for t in np.linspace(0, 1, 90):
                g = math.tau * (strand / 3 + 2.1 * t)
                pts.append(AXIS * s * (478 + 620 * t) + (A * math.cos(g) + B * math.sin(g)) * (26 + 74 * t + 34 * math.sin(t * 13) ** 2))
            w.part = "jet"
            w.rod([q for q in pts if fits(q)], 30, 17, 46, JET)
        for k, h in enumerate((560, 700, 840, 980, 1085)):                   # the knots, where a fast bit caught up with a slow one
            n = 9 + 3 * k
            rad = 74 + 27 * k
            for i in range(n):
                g = math.tau * i / n + k
                o = A * math.cos(g) + B * math.sin(g)
                q = AXIS * s * (h - 0.10 * rad) + o * rad
                if fits(q):
                    w.part = "knot"
                    w.plate(q, W.unit(o * 0.6 + AXIS * s), np.cross(AXIS, o), (56, 14, math.tau * rad / n * 0.72), JET if i % 4 else W.BLUE)
    for i, d in enumerate(W.fibonacci(420)):                                 # and the cloud it all came out of, nearly used up
        if 0.28 < abs(float(d @ AXIS)) < 0.86:
            w.part = "cloud"
            w.plate(d * (930 + 150 * math.sin(i * 2.4)), d, np.cross(AXIS, d), (12 + 6 * (i % 3), 10, 58), JET)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    disc(w)
    sweepers(w)
    jets(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sweeper", "its own disc", "wake", "jet", "knot", "edge of a lane", "dust", "cloud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 640, -960], [0, 0, 0], 112),
    "low": eye([-1090, 60, -240], [0, 0, 0], 108),
    "lane": eye([-300, 620, 560], [260, 0, 160], 100),
    "under": eye([300, -860, -560], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Youmissedabit", "membrane": "Observatory", "cytoplasm": ("Tether", "rings"), "sky": "Listeners"}
FLORA = [
    {"species": "Aurora", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Dahlia", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Comet", "Time", 4), ("Diadem", "Mass", 3), ("Mayfly", "Charge", 5), ("Albatross", "Space", 3))]
HIVES = []
