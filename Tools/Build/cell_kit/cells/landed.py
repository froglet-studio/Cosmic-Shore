"""How you know that a fly has landed on you.

Under the skin there are onions, each no bigger than a grain of sand, and in the middle of each onion is the bare end of one nerve. The layers have water
between them. If something leans on you slowly the water moves aside, the layers settle, and nothing is said. If something arrives, they have no time to,
and the dent goes all the way in. So the nerve is told about landings and about leavings, and about nothing in between, and that is why you cannot feel
your own socks.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "landed"
SEED = 1087
NAME = "Something Landed"
DESCRIPTION = "How you know that a fly has landed on you. Under the skin are onions of thin wet layers, each round the bare end of one nerve, and this one has just been trodden on. The dent goes all the way in. Fly between the layers to the place where they are squeezed closest, and out along the nerve that is carrying the news."
ORIGIN = {
    "maker": "a skin, which has thousands of them, most in the fingertips",
    "today": "the layers are laid whole and the dent is held still",
    "needs": "a wall that gives when a ship leans on it, and passes the push to the wall behind",
}
WET, SKIN, NEWS = W.TEAMS
OPEN = 0.35                                                              # the way the cut side faces
LAYERS = [(470, 0.70), (588, 0.90), (712, 1.08), (842, 1.25), (978, 1.42)]


def at(az, lat, r):
    return np.array([math.cos(az) * math.cos(lat), math.sin(az) * math.cos(lat), math.sin(lat)]) * r


CUT = at(OPEN, 0.10, 1.0)
FOOT = at(OPEN + 1.75, 1.17, 1.0)


def depth(d, r):
    """How far out a layer lies in one direction: pressed in under the foot, and pushed out a little in a ring about it."""
    a = math.acos(np.clip(d @ FOOT, -1, 1))
    k = (r - 440) / 540
    return r * (1 - (0.05 + 0.25 * k) * math.exp(-(a / 0.40) ** 2) + 0.045 * k * math.exp(-((a - 0.82) / 0.26) ** 2))


def leaf(d, r):
    """Where a layer is and which way it faces."""
    x, y = W.tangent_pair(d)
    e = 0.02
    p = d * depth(d, r)
    a = W.unit(d + x * e)
    b = W.unit(d + y * e)
    n = np.cross(a * depth(a, r) - p, b * depth(b, r) - p)
    n = W.unit(n)
    return p, n if n @ d > 0 else -n


def build(w):
    rng = w.rng
    for j, (r, gape) in enumerate(LAYERS):
        size = 60 + 5 * j
        rows = int(math.pi * r / size)
        dom = NEWS if j == 0 else WET if j % 2 == 0 else SKIN
        x, y = W.tangent_pair(CUT)
        for i in range(rows):                                             # each layer in rings about the cut, so that its edge is clean
            th = math.pi * (i + 0.5) / rows
            if th < gape:
                continue
            k = max(int(math.tau * math.sin(th) * r / size), 5)
            for m in range(k):
                q = math.tau * (m + 0.5 * (i % 2)) / k
                o = x * math.cos(q) + y * math.sin(q)
                d = CUT * math.cos(th) + o * math.sin(th)
                if d[2] < -math.cos(0.20 + 0.02 * j):                      # where the nerve comes in
                    continue
                p, n = leaf(d, r)
                if (i * 5 + m * 3) % 17 == 0 and th > gape + 0.3:          # small holes, for the water
                    continue
                w.part = f"layer {j}"
                w.plate(p, n, W.unit(-CUT * math.sin(th) + o * math.cos(th)), (size * 0.93, 12 if j == 0 else 7, size * 0.93), dom)
        w.part = "edge"
        q = np.linspace(0, math.tau, 220)
        E = [W.unit(CUT * math.cos(gape) + (x * math.cos(a) + y * math.sin(a)) * math.sin(gape)) for a in q]
        w.rod(np.array([d * depth(d, r) for d in E]), 24, 34, 46, W.BLUE, fill=0.97)
        w.part = "pillar"                                                 # a few threads hold a layer off the next
        if j < len(LAYERS) - 1:
            for d in W.fibonacci(46 + 12 * j):
                if d @ CUT > math.cos(LAYERS[j + 1][1] + 0.12) or d[2] < -0.95 or d @ FOOT > 0.9:
                    continue
                lo, hi = depth(d, r) + 12, depth(d, LAYERS[j + 1][0]) - 12
                t = W.unit(np.cross(d, (0.3, 0.2, 1)))
                S = np.linspace(0, 1, 5)
                w.rod(np.array([d * (lo + (hi - lo) * s) + t * 16 * math.sin(math.pi * s) for s in S]), 11, 11, 40, W.BLUE, fill=0.95)
    # the nerve: in from below, wrapped as far as the first layer, and bare after that
    w.part = "nerve"
    P = [at(OPEN + 2.0, -1.28, 1150), at(OPEN + 2.0, -1.38, 1000), at(OPEN + 2.0, -1.50, 820), np.array([0, 0, -650.0]), np.array([0, 0, -500.0])]
    A = W.resample(np.array(P), 26)
    for g in range(4):
        h = math.tau * g / 4
        Q = []
        for i, c in enumerate(A):
            u = W.unit(A[min(i + 1, len(A) - 1)] - A[max(i - 1, 0)])
            a = W.unit(np.cross(u, (0, 1.0, 0.2)))
            b = np.cross(u, a)
            Q.append(c + (a * math.cos(h + 0.13 * i) + b * math.sin(h + 0.13 * i)) * 30)
        w.rod(np.array(Q), 25, 25, 48, NEWS, fill=0.96)
    w.part = "wrapping"
    for i in range(2, len(A) - 7):
        if i % 7 in (0, 6):                                               # it is wrapped in lengths, with bare places between, and the news jumps from one to the next
            continue
        u = W.unit(A[i + 1] - A[i - 1])
        a = W.unit(np.cross(u, (0, 1.0, 0.2)))
        b = np.cross(u, a)
        for m in range(12):
            q = math.tau * (m + 0.5 * (i % 2)) / 12
            if m in (2, 3, 4):
                continue
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(A[i] + o * 80, o, u, (38, 12, 24), SKIN)
    w.part = "ending"                                                     # and round the core it opens like the fingers of a hand
    for g in range(14):
        az = math.tau * g / 14
        top = 0.95 if g % 2 else 0.35
        S = np.linspace(0, 1, 40)
        Q = [at(az + 0.35 * s + 0.10 * math.sin(7 * s + g), -1.50 + (top + 1.50) * s, 446 + 4 * math.sin(9 * s)) for s in S]
        w.rod(np.array(Q), 21, 15, 44, NEWS, taper=lambda t: 1 - 0.55 * t, fill=0.96)
        e = Q[-1]
        n = W.unit(e)
        for m in range(5):
            o = W.tangent_pair(n)
            v = o[0] * math.cos(math.tau * m / 5) + o[1] * math.sin(math.tau * m / 5)
            w.plate(e + v * 15, n, v, (17, 17, 24), NEWS)
    # the foot: one joint after another, two claws, and two pads that hold on
    w.part = "foot"
    ground = depth(FOOT, 978)
    x, y = W.tangent_pair(FOOT)
    lean = W.unit(x + 0.3 * y)
    side = np.cross(FOOT, lean)
    for s in range(3):
        z0, z1 = ground + 92 + 88 * s, ground + 92 + 88 * s + 82
        for m in range(4):
            t = (m + 0.5) / 4
            c = FOOT * (z0 + (z1 - z0) * t) + lean * (26 * s + 24 * t)
            rr = (42 + 38 * t) * (1 + 0.12 * s)
            for i in range(12):
                q = math.tau * (i + 0.5 * (m % 2)) / 12
                o = lean * math.cos(q) + side * math.sin(q)
                w.plate(c + o * rr, W.unit(o - FOOT * 0.5), W.unit(FOOT + o * 0.4), (math.tau * rr / 12 * 0.92, 14, 21), W.BLUE if m == 3 else NEWS)
        for i in range(7):                                                # hairs
            q = math.tau * i / 7 + s
            o = lean * math.cos(q) + side * math.sin(q)
            b = FOOT * (z1 - 8) + lean * (26 * s + 24) + o * 90
            w.rod(np.array([b, b + o * 60 - FOOT * 30, b + o * 100 - FOOT * 84]), 12, 12, 34, NEWS, taper=lambda t: 1 - 0.6 * t, fill=0.95)
    for g in (-1, 1):
        w.part = "claw"
        S = np.linspace(0, 1, 14)
        base = FOOT * (ground + 104)
        Q = [base + (side * g * 0.9 + lean * 0.25) * 270 * math.sin(1.5 * s) + FOOT * (46 * math.sin(math.pi * min(s * 1.25, 1)) - 78 * s ** 2) for s in S]
        w.rod(np.array(Q), 42, 42, 30, NEWS, taper=lambda t: 1 - 0.75 * t, fill=0.96)
        w.part = "pad"
        for i in range(5):
            for m in range(6):
                u, v = (i + 0.5) / 5, (m + 0.5) / 6 - 0.5
                d = W.unit(FOOT * ground + side * g * (30 + 160 * u) + lean * (-60 + 250 * v * (1 - 0.3 * u)))
                w.plate(d * (depth(d, 978) + 32 + 10 * math.sin(3 * v)), d, side * g, (38, 14, 30), W.BLUE if i == 4 else NEWS)
    # the others: an onion is never alone, and here are three small ones that have felt nothing at all
    for g, (az, lat, big) in enumerate(((OPEN + 0.95, -0.62, 92), (OPEN - 0.85, -0.55, 82), (OPEN - 0.98, 0.52, 74))):
        c = at(az, lat, 1062)
        cut = W.unit(-c / 1062 + 1.1 * CUT)
        for j, rr in enumerate((big * 0.42, big * 0.72, big)):
            w.part = "small onion"
            for d in W.fibonacci(int(4 * math.pi * rr * rr / 620)):
                if d @ cut > math.cos(0.75 + 0.22 * j):
                    continue
                w.plate(c + d * rr, d, W.unit(np.cross(d, cut + 0.01)), (22, 9, 22), (NEWS, SKIN, WET)[j])
    k = 0
    for i in range(400):
        d = W.fibonacci(400)[(i * 97) % 400]
        j = 2 + i % 3
        if d @ CUT > math.cos(LAYERS[j][1] + 0.2) or d @ FOOT > 0.6 or d[2] < -0.85:
            continue
        p, n = leaf(d, LAYERS[j][0])
        w.sow(p + n * 10, n, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "edge", "nerve", "wrapping", "foot", "claw", "pad", "ending")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye(at(OPEN + 0.12, 0.34, 1165), (0, 0, 130), 106),
    "foot": eye(at(OPEN + 0.55, 0.92, 1165), FOOT * 780, 100),
    "between": eye(at(OPEN + 1.55, 0.05, 776), at(OPEN + 2.3, 0.75, 760), 104),
    "nerve": eye(at(OPEN + 0.35, -0.75, 1120), at(OPEN + 2.0, -1.45, 640), 100),
}
PARTS = {"nucleus": "Bud", "membrane": "Honeycomb", "cytoplasm": ("Drop", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Time"), ("Glasscud", "Space"), ("Isopod", "Mass"), ("Plume", "Charge"))]
HIVES = []
