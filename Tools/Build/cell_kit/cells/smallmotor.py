"""The smallest motor there is, and the core turns in the middle of it. It sits in the skin of a swimming thing: a drum below, a wide wheel over
the drum, eleven studs standing round the wheel to push it, and a shaft going up through a bearing to a bent hook. The hook swings a tail that
corkscrews away round the sky. The skin is two sheets of small round heads with their tails turned in to each other, and it is cut open on one side.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "smallmotor"
SEED = 1973
NAME = "The Smallest Motor"
DESCRIPTION = "A motor grown by a living thing, with the core for its hub. Come up through the drum, slip between the wheel and the studs that push it, rise through the bearing into the hook, then ride the corkscrew tail round the sky."
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Cartwheels", "cytoplasm": ("Filings", "streams"), "sky": "Leavingtown"}
ORIGIN = {
    "maker": "one swimming cell, which built the motor through its own skin, a ring at a time, to go where the food is",
    "today": "the world lays it at rest",
    "needs": "a structure that turns: rings that spin while light runs through the studs, and stop when the studs are cut",
}
ROTOR, STILL, SKIN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]      # what turns; what holds and pushes; the skin and what lives in it
AXIS = W.unit([0.30, 0.88, 0.36])
_X, _Y = W.tangent_pair(AXIS)
out = lambda a: _X * math.cos(a) + _Y * math.sin(a)
at = lambda r, a, h: out(a) * r + AXIS * h
CUT, HALF = 2.2, 0.95                                        # the skin is cut open here, so the whole machine shows from one side


def shut(a, more=0.0):
    """True where the skin and the mesh are whole."""
    return abs((a - CUT + math.pi) % math.tau - math.pi) > HALF + more


def drum(w):
    """The ring of the switch: thirty four slanting posts, a lobe on each foot and head, tied by three hoops."""
    n = 34
    w.part = "drum"
    for k in range(n):
        a = k * math.tau / n
        line = [at(470 + 26 * math.cos(math.pi * t), a + 0.26 * (t - 0.5), -790 + 400 * t) for t in np.linspace(0, 1, 13)]
        w.rod(line, 48, 13, 32, lambda i, m: W.BLUE if i in (3, 8) else ROTOR, normal=lambda p: p - AXIS * float(p @ AXIS))
        for t, s in ((0.0, 30), (1.0, 26)):
            c = line[-1 if t else 0]
            for d in W.fibonacci(9):
                w.plate(c + d * s, d, W.tangent_pair(d)[0], (24, 6, 24), ROTOR)
    for h, r in ((-700, 512), (-590, 492), (-480, 470)):
        w.rod([at(r, a, h) for a in np.linspace(0, math.tau, 80)], 12, 14, 38, W.BLUE, normal=lambda p: p - AXIS * float(p @ AXIS))


def wheel(w):
    """The wheel on the drum: two rims with twenty six curved vanes between them, open enough to fly through."""
    w.part = "wheel"
    for r, h, wide in ((452, -215, 40), (640, -260, 52)):
        w.rod([at(r, a, h) for a in np.linspace(0, math.tau, 110)], wide, 22, 37, lambda i, n: W.BLUE if i % 6 == 0 else ROTOR, normal=AXIS)
    for k in range(26):
        a = k * math.tau / 26
        line = [at(470 + 150 * t, a + 0.20 * t * t, -217 - 42 * t) for t in np.linspace(0, 1, 7)]
        w.rod(line, 34, 10, 26, ROTOR, normal=lambda p, a=a: AXIS * 0.75 + np.cross(AXIS, out(a)) * 0.65)
    w.part = "tooth"                                              # what the studs push on
    for k in range(39):
        a = k * math.tau / 39
        w.plate(at(684, a, -262), out(a), W.unit(np.cross(AXIS, out(a)) * 0.4 + AXIS), (17, 26, 58), W.BLUE if k % 3 == 0 else ROTOR)


def studs(w):
    """Eleven studs through the skin: a waisted bundle of five posts, a paw below on the wheel and a wide foot above in the wall."""
    for k in range(11):
        a = (k + 0.5) * math.tau / 11
        c = lambda h, a=a: at(772, a, h)
        x, y = out(a), np.cross(AXIS, out(a))
        w.part = "stud"
        for j in range(5):
            b = j * math.tau / 5
            line = []
            for t in np.linspace(0, 1, 18):
                r = 46 + 24 * math.cos(math.tau * t) + 22 * t
                q = b + 1.1 * t
                line.append(c(-300 + 560 * t) + (x * math.cos(q) + y * math.sin(q)) * r)
            w.rod(line, 34, 15, 30, lambda i, n: W.BLUE if i % 6 == 5 else STILL, normal=lambda p, m=line: p - m[9])
        w.part = "paw"
        for d in W.fibonacci(26):
            if d @ x > 0.75:
                continue
            w.plate(c(-330) - x * 10 + d * 56, d, W.tangent_pair(d)[0], (30, 8, 30), STILL)
        w.part = "light"                                          # the light that drives it, bead by bead through the middle
        for i in range(9):
            q = c(330 - 82 * i) + x * 7 * math.sin(2 * i)
            for d in W.fibonacci(6):
                w.plate(q + d * 9, d, W.tangent_pair(d)[0], (12, 5, 12), W.BLUE)
        w.sow(c(270) + AXIS * 60, AXIS, W.LEDGE)


def skin(w):
    """Two sheets of round heads, their paired tails hanging in between. There is room to fly in the middle of it."""
    rng = np.random.default_rng(SEED)
    rows = []
    r = 880
    while r <= 1120:
        n = int(math.tau * r / 74)
        rows += [(r + rng.uniform(-9, 9), (j + 0.5 * (len(rows) % 2) + rng.uniform(-0.12, 0.12)) * math.tau / n) for j in range(n)]
        r += 68
    # the ring of heads that closes round the studs
    rows += [(700, (j + 0.5) * math.tau / 33) for j in range(33) if j % 3 != 1]
    for i, (r, a) in enumerate(rows):
        if not shut(a, 0.10 * math.sin(r / 23)):
            continue
        for s in (-1, 1):
            h = s * (112 + 10 * math.sin(3 * a + s)) - 10
            p = at(r, a, h)
            x, y = out(a), np.cross(AXIS, out(a))
            dom = STILL if i % 23 == 0 else SKIN
            w.part = "head"
            w.plate(p, AXIS * s, x, (46, 12, 46), dom)
            w.plate(p + AXIS * s * 20, AXIS * s, W.unit(x + y), (24, 7, 24), W.BLUE)
            w.part = "tail"
            for m in (-1, 1):
                q = p - AXIS * s * 18 + y * m * 11
                bend = W.unit(-AXIS * s + (x * math.cos(5 * a + r) + y * math.sin(4 * a + i)) * 0.30)
                w.plate(q + bend * 27, y, bend, (6, 6, 50), SKIN)
        if i % 9 == 0:
            w.sow(at(r, a, 134), AXIS, (W.BED, W.CLIMB, W.BASKET)[i // 9 % 3])


def wall(w):
    """Over the skin, a loose mesh: strands running round, short ties between them, with holes to climb through."""
    w.part = "mesh"
    radii = (560, 680, 800, 920, 1035)
    for j, r in enumerate(radii):
        w.rod([at(r + 12 * math.sin(7 * a + j), a, 345 + 13 * math.cos(5 * a + 2 * j)) for a in np.linspace(CUT + HALF, CUT + math.tau - HALF, 110)], 15, 9, 48, lambda i, n: W.BLUE if i % 5 == 0 else SKIN, normal=AXIS)
        if j:
            n = int(math.tau * r / 118)
            for k in range(n):
                a = (k + 0.5 * (j % 2)) * math.tau / n
                if not shut(a, 0.03):
                    continue
                w.rod([at(radii[j - 1] + 12, a, 345), at((r + radii[j - 1]) / 2, a + 0.03, 356), at(r - 12, a + 0.02, 345)], 9, 7, 48, SKIN, normal=AXIS)


def bearing(w):
    """Two rings that hold the shaft and do not turn, then the shaft, the hook and the tail, which do."""
    for h, r, n in ((470, 262, 26), (590, 236, 24)):
        w.part = "bearing"
        for k in range(n):
            a = k * math.tau / n
            y = np.cross(AXIS, out(a))
            w.plate(at(r, a, h), out(a), AXIS, (math.tau * r / n * 0.86, 20, 78), W.BLUE if k % 4 == 0 else STILL)
            w.plate(at(r + 34, a, h + 30), AXIS, out(a), (math.tau * r / n * 0.80, 9, 56), STILL)
            if k % 2:
                w.plate(at(r + 74, a, h + 24), y, W.unit(out(a) - AXIS * 0.5), (12, 8, 40), W.BLUE)
    w.part = "shaft"
    e = out(0.4)
    path = B.bezier([AXIS * 455, AXIS * 720, AXIS * 900, AXIS * 900 + e * 170, AXIS * 760 + e * 420], 60)
    G.loft(w, path, [128 - 22 * t for t in np.linspace(0, 1, 60)], lambda i, k, m, n: W.BLUE if (i + k) % 11 == 0 else ROTOR, step=29, thick=9, count=15, ref=np.cross(AXIS, e),
           skip=lambda i, k, m, n: i % 4 == 2 and k % 5 < 2)
    end, go = path[-1], W.unit(path[-1] - path[-4])
    w.part = "collar"
    x, y = W.tangent_pair(go)
    for k in range(18):
        a = k * math.tau / 18
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(end + go * 14 + o * 118, go, o, (30, 24, 34), W.BLUE if k % 3 == 0 else ROTOR)
    tail = []
    for t in np.linspace(0, 1, 420):
        lat = 0.98 - 0.46 * t
        a = 0.55 + 1.62 * math.tau * t
        d = AXIS * math.sin(lat) + out(a) * math.cos(lat)
        up = W.unit(AXIS - d * float(AXIS @ d))
        swing = 76 * min(1.0, 5 * t)
        q = math.tau * 9 * t
        tail.append(d * (1010 + swing * math.cos(q)) + up * swing * math.sin(q))
    first = [end + go * 60 * t for t in (0.2, 0.6, 1.0)]
    path = G.smooth(np.array(first + tail[14::6]), 420)
    w.part = "tail of it"
    G.loft(w, path, [40 - 16 * t for t in np.linspace(0, 1, 420)], lambda i, k, m, n: W.BLUE if (i + k) % 7 == 0 else ROTOR, step=37, thick=8, count=6, ref=AXIS)


def inside(w):
    """Below the skin the cell goes on: a long thread looped through the dark, with two part makers strung along it."""
    rng = np.random.default_rng(SEED + 1)
    room = D.Room(w)
    w.part = "thread"
    pts = []
    for t in np.linspace(0, 1, 46):
        lat = -0.62 - 0.42 * math.sin(math.tau * 2.5 * t)
        a = math.tau * 2.0 * t
        d = AXIS * math.sin(lat) + out(a) * math.cos(lat)
        pts.append(d * (1010 + 95 * math.sin(math.tau * 6.3 * t)))
    path = G.smooth(np.array(pts), 460)
    up = [W.unit(p) for p in path]
    for s in (-1, 1):
        side = [np.cross(W.unit(path[min(i + 1, 459)] - path[max(i - 1, 0)]), up[i]) for i in range(460)]
        w.rod([path[i] + (side[i] * math.cos(i * 0.33) + up[i] * math.sin(i * 0.33)) * 20 * s for i in range(460)], 13, 9, 25, STILL if s < 0 else W.BLUE, normal=lambda p: p)
    w.part = "maker"
    for i in range(16, 455, 20):
        c = path[i] + side[i] * 6
        f = W.unit(path[i + 1] - path[i])
        for n, r, o in ((34, 47, up[i] * 36), (18, 31, -up[i] * 34)):
            for d in W.fibonacci(n):
                w.plate(c + o + d * r, d, W.tangent_pair(d)[0], (r * 0.56, 9, r * 0.56), SKIN if n == 34 else STILL)
        w.sow(c + up[i] * 88, up[i], W.WATER)
        room.see()


def build(w):
    drum(w)
    wheel(w)
    studs(w)
    skin(w)
    wall(w)
    bearing(w)
    inside(w)
    B.plots(w, W.LEDGE, 8, parts=("mesh",))


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(W.unit(out(CUT) + AXIS * 0.10) * 1168), "target": _n(AXIS * 40), "fov": 106},
    "drum": {"pos": _n(-AXIS * 1130 + out(1.0) * 170), "target": _n(-AXIS * 300), "fov": 90},
    "studs": {"pos": _n(at(840, 0.0, -170)), "target": _n(at(660, 1.0, -130)), "fov": 100},
    "tail": {"pos": _n(at(720, 3.2, 840)), "target": _n(at(60, 0.6, 640)), "fov": 96},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Mass"), ("Phage", "Time"), ("Spore", "Space"), ("Wisp", "Space"), ("Copepod", "Time"))]
HIVES = []
