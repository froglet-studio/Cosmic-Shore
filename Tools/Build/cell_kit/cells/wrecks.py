"""Where ships end up: four hulls on one sea floor, from almost whole to ribs only, each lying the way it settled.

A hull is drawn from its own lines, frame by frame, then planks are taken away from the top down as the years would. Masts lean with the
ship and keep some of their yards. Anchors lie at the end of their chains, and the chains go on up to where the ships should be.
"""
import math

import numpy as np

import detail
import land
import setting
import world as W

KEY = "wrecks"
SEED = 383
NAME = "Ship Graveyard"
DESCRIPTION = "Four great ships lie on one sea floor. Fly in through a gun deck and out where the stern has gone, thread the bare ribs, and follow an anchor chain back up."
ORIGIN = {
    "maker": "ship worms the other way about: a colony that builds a hull round itself to drift in, and sinks when it has outgrown it",
    "today": "a colony's body falls apart into loose mass when its last member dies (ECOSYSTEM 41.3.3)",
    "needs": "a colony whose shell is left standing when it is gone",
}
#        where, heading, roll, length, how much is left of the planking, broken in two?
SHIPS = [((0.1, 1.0, 0.15), 0.3, 0.30, 600, 1.15, False), ((0.88, -0.35, 0.33), 1.5, -0.50, 560, 0.66, True), ((-0.75, -0.25, 0.62), 2.4, 0.16, 580, 0.0, False),
         ((-0.10, -0.42, -0.90), 0.8, 0.42, 590, 0.95, True)]


PAINT = (W.JADE, W.RUBY, W.GOLD, W.RUBY)                         # one colour to a ship, keel to masthead, so that a hull reads as one hull
SIZE = 1.36                                                      # a ship as a pilot sees it, against one as it was drawn


def frame_of(i):
    at, head, roll, long, left, broken = SHIPS[i]
    d = W.unit(np.array(at, float))
    u, v = W.tangent_pair(d)
    a = u * math.cos(head) + v * math.sin(head)
    return d, a, np.cross(d, a), roll, long, left, broken


def place(i, x, y, z):
    """From the ship's own measure (along, across, up from the keel) to the world, rolled over and lying along the ball."""
    d, a, b, roll, long, _left, broken = frame_of(i)
    x, y, z = x * SIZE, y * SIZE, z * SIZE
    long = long * SIZE
    y, z = y * math.cos(roll) - z * math.sin(roll), y * math.sin(roll) + z * math.cos(roll)
    z += abs(math.sin(roll)) * 34
    if broken and x < -long * 0.06:                              # the stern has gone off on its own, down and aside
        t = 0.20
        x0 = x + long * 0.06
        x, y = -long * 0.06 - 62 + x0 * math.cos(t) - y * math.sin(t), x0 * math.sin(t) + y * math.cos(t) + 24
        z += 0.10 * x0 * 0.4
    R = 700.0                                                    # lies on the ground, but a keel bends less than the ground does
    g = x / R
    c = d * (math.cos(g)) + a * math.sin(g)
    return c * (R + z) - d * (R - 468) + b * y


def half(t, v):
    """Half the ship's width at t (stern -1, bow 1) and height v (keel 0, rail 1), as part of the greatest."""
    fine = (1 - max(0.0, t) ** 2.6) ** 0.75 if t > 0 else 1 - 0.34 * abs(t) ** 2.2
    full = v ** (0.42 + 0.55 * abs(t) ** 2)
    return fine * full * (1 - 0.14 * max(0.0, v - 0.62) / 0.38)


def sheer(t):
    """How high the rail stands there: up at both ends, and a castle at the stern."""
    return 142 + 46 * t * t + (52 if t < -0.52 else 0) + (24 if t > 0.66 else 0)


def hull(w, i):
    d, a, b, roll, long, left, broken = frame_of(i)
    beam = long * 0.155
    n = 23
    ts = np.linspace(-0.97, 0.955, n)
    team = PAINT[i]
    rng = np.random.default_rng(SEED + i)

    def skin(t, v, s, out=0.0):
        return place(i, t * long / 2, s * (half(t, v) * beam + out), 8 + v * sheer(t))
    w.part = "keel"
    w.rod([place(i, t * long / 2, 0, 0) for t in np.linspace(-0.98, 0.72, 14)], 13, 16, 40, team)
    w.rod([place(i, long / 2 * x, 0, z) for x, z in ((0.72, 0), (0.88, 26), (0.97, 84), (1.02, 170), (1.12, 212), (1.30, 250))], 11, 12, 40, team)
    w.part = "rib"
    for k, t in enumerate(ts):
        if left and k % 2:
            continue
        for s in (-1, 1):
            tall = 1.0 if left else 0.72 + 0.28 * math.sin(k * 1.9 + s) ** 2
            w.rod([skin(t, v, s, -7) for v in np.linspace(0.04, tall, 7)], 10 if left < 0.1 else 7, 10 if left < 0.1 else 7, 32, W.BLUE if left else team)
    if left:
        w.part = "plank"
        rows = 8
        gone = land.noise(SEED + 9 * i, 5.0)
        for r in range(rows):
            v0, v1 = 0.06 + 0.94 * r / rows, 0.06 + 0.94 * (r + 1) / rows
            v = (v0 + v1) / 2
            for s in (-1, 1):
                for k in range(n - 1):
                    t = (ts[k] + ts[k + 1]) / 2
                    c, p0, p1 = skin(t, v, s), skin(ts[k], v, s), skin(ts[k + 1], v, s)
                    ragged = 0.16 * gone(W.unit(c)[None])[0] + 0.10 * math.sin(2.3 * k + s)
                    if v > left + ragged or (broken and abs(t + 0.06) < 0.09):    # planks go from the rail down
                        continue
                    if r in (3, 5) and k % 3 == 1 and abs(t) < 0.8:
                        continue                                 # a gun port
                    rise = skin(t, v1, s) - skin(t, v0, s)
                    w.plate(c, np.cross(p1 - p0, rise) * s, p1 - p0, (np.linalg.norm(rise) * 0.93, 6, np.linalg.norm(p1 - p0) * 0.96), W.BLUE if r == 6 else team)               # a pale wale under the rail
        w.part = "deck"
        for v, lo, hi in ((0.40, -0.85, 0.8), (0.95, -0.95, 0.9)):
            for k in range(n - 1):
                t = (ts[k] + ts[k + 1]) / 2
                if not lo < t < hi or (k * 5 + i) % 7 < (2 if left > 0.6 else 4) or (v > 0.9 and abs(t - 0.15) < 0.16):
                    continue
                p0, p1 = place(i, ts[k] * long / 2, 0, 8 + v * sheer(t)), place(i, ts[k + 1] * long / 2, 0, 8 + v * sheer(t))
                L, Rr = skin(t, v, -1), skin(t, v, 1)
                for q in (-1, 0, 1):
                    c = (L + Rr) / 2 + (Rr - L) * q * 0.30
                    w.plate(c, np.cross(p1 - p0, Rr - L), p1 - p0, (np.linalg.norm(Rr - L) * 0.27, 5, np.linalg.norm(p1 - p0) * 0.93), W.BLUE)
                w.sow((L + Rr) / 2, W.unit(np.cross(p1 - p0, Rr - L)), (W.CLIMB, W.LEDGE)[k % 2])
        w.part = "gun"
        for r in (3, 5):
            v = 0.06 + 0.94 * (r + 0.5) / rows
            for s in (-1, 1):
                for k in range(1, n - 1, 3):
                    t = (ts[k] + ts[k + 1]) / 2
                    if abs(t) < 0.8 and not (broken and abs(t + 0.06) < 0.12) and rng.random() < 0.35 + left:
                        w.rod([skin(t, v, s, -22), skin(t, v, s, 22)], 13, 13, 62, W.BLUE)
    w.part = "mast"
    for m, (t, tall) in enumerate(((-0.55, 240), (0.02, 330), (0.52, 260))):
        if (i + m) % 4 == 1:
            tall *= 0.32                                         # snapped
        w.rod([place(i, t * long / 2, 0, z) for z in np.linspace(12, 60 + tall, 9)], 13, 13, 52, team)
        if tall < 200:
            continue
        for q, (h, wide) in enumerate(((0.52, 96), (0.80, 66))):
            z = 60 + tall * h
            wide *= 1.1
            tip = 0.16 * math.sin(3 * i + m + q)
            w.rod([place(i, t * long / 2 + 10, y, z + y * tip) for y in np.linspace(-wide, wide, 5)], 8, 8, 46, W.BLUE)
            if (i + m + q) % 2:                                  # what is left of a sail
                for y in range(-2, 3):
                    drop = 62 * (1 - 0.35 * abs(y) / 2) * (0.55 + 0.45 * math.sin(2 * y + i) ** 2)
                    p0, p1 = place(i, t * long / 2 + 12, y * wide * 0.38, z - 7 + y * wide * 0.38 * tip), place(i, t * long / 2 + 24, y * wide * 0.38, z - 7 - drop)
                    along = place(i, t * long / 2 + 12, y * wide * 0.38 + 5, z) - place(i, t * long / 2 + 12, y * wide * 0.38, z)
                    w.plate((p0 + p1) / 2, np.cross(p1 - p0, along), p1 - p0, (wide * 0.35, 4, np.linalg.norm(p1 - p0)), W.BLUE)
        w.sow(place(i, t * long / 2, 20, 60 + tall), d, W.BASKET)


def chains(w):
    """Links you can fly through, each square to the last, from an anchor on the floor up to the light."""
    rng = np.random.default_rng(SEED + 50)
    D = np.array([frame_of(i)[0] for i in range(len(SHIPS))])
    done = []
    for _ in range(3000):
        if len(done) == 6:
            break
        d = W.unit(rng.normal(size=3))
        if (D @ d).max() > math.cos(0.80) or any(d @ e > math.cos(0.75) for e in done):
            continue
        done.append(d)
        i = len(done)
        u, v = W.tangent_pair(d)
        team = W.GOLD                                            # rust
        w.part = "chain"
        n = 9
        pts = [W.unit(d + (u * 0.42 * math.sin(1.4 * t) + v * 0.10 * math.sin(4 * t))) * (520 + 590 * t ** 1.25) for t in np.linspace(0, 1, n * 2 + 1)]
        for k in range(n):
            c = pts[2 * k + 1]
            go = W.unit(pts[2 * k + 2] - pts[2 * k])
            x = W.unit(np.cross(go, d if k % 2 else np.cross(go, d)))
            y = np.cross(go, x)
            for q in range(12):
                g = math.tau * (q + 0.5) / 12
                o = go * math.cos(g) * 44 + x * math.sin(g) * 27
                run = -go * math.sin(g) * 44 + x * math.cos(g) * 27
                w.plate(c + o, y, run, (13, 13, math.tau / 12 * np.linalg.norm(run) * 0.98), team)
        w.part = "anchor"
        root = pts[0]
        for s in (-1, 1):
            w.rod([d * 468 + u * s * r * math.sin(g) + d * 60 * (1 - math.cos(g)) for r, g in ((80, 0.0), (84, 0.5), (88, 1.0), (92, 1.4))], 15, 13, 36, W.GOLD)
            w.plate(d * 524 + u * s * 92, W.unit(u * s - d * 0.4), d, (32, 8, 34), W.GOLD)
        w.rod([d * 468, root], 14, 14, 50, W.GOLD)
        w.sow(d * 462 + v * 60, d, W.WATER)


def floor(w):
    """Sand in long ripples, drifted up along every hull, and cargo spilled where a side has gone."""
    V, _F = land.ball()
    warp = land.noise(SEED + 3, 2.6)(V) * 0.20 + land.noise(SEED + 4, 7.0)(V) * 0.05
    axis = W.unit(np.array([0.5, 0.3, -0.8]))
    phase = np.arccos(np.clip(V @ axis, -1, 1)) + warp
    w.part = "sand"
    for j in range(1, 27):
        for run in land.lines(phase - j * 0.112, 0.0):
            if land.span(run) < 0.2:
                continue
            C, G, L = land.even(run, max(3, round(land.span(run) * 446 / 47)))
            for k, (c, g, l) in enumerate(zip(C, G, L)):
                side = np.cross(c, g)
                w.plate(c * 446, W.unit(c + side * (0.35 if j % 2 else -0.35)), g, (31, 5, l * 446 * 0.93), W.JADE if j % 6 == 3 else W.BLUE)
                if (k * 5 + j) % 37 == 0:
                    w.sow(c * 454, c, W.BED if j % 2 else W.WATER)
    rng = np.random.default_rng(SEED + 5)
    room = detail.Room(w)
    laid = 0
    w.part = "cargo"
    for _ in range(3000):
        if laid == 34:
            break
        i = int(rng.integers(len(SHIPS)))
        d, a, b, *_ = frame_of(i)
        c = W.unit(d * 480 + a * rng.uniform(-300, 300) + b * rng.choice([-1, 1]) * rng.uniform(150, 270)) * 476
        if not room.free(c, 24, 4):
            continue
        up = W.unit(W.unit(c) + 0.35 * rng.normal(size=3))
        x, y = W.tangent_pair(up)
        for k in range(6):                                       # a barrel on its side, open at one end
            g = math.tau * k / 6
            o = up * math.cos(g) + x * math.sin(g)
            w.plate(c + o * 15, o, y, (16, 4, 36), W.TEAMS[laid % 3])
        w.plate(c + y * 17, y, x, (22, 4, 22), W.BLUE)
        room.see()
        laid += 1


def air(w):
    """What was shut inside them when they went down is still coming out."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 340)
    for k, L in enumerate(e.lines(30, lambda p: W.unit(p) + 0.5 * W.unit(np.cross(np.array([0.3, 0.9, 0.3]), p)) * (1 + math.sin(p[0] / 120)), 620, 88, 235)):
        if np.linalg.norm(L[0]) > np.linalg.norm(L[-1]):
            L = L[::-1]
        w.part = "bubble"
        setting.bubbles(w, L, 58, W.TEAMS[k % 2 * 2], W.BLUE)


def build(w):
    for i in range(len(SHIPS)):
        hull(w, i)
    chains(w)
    air(w)
    floor(w)


def by(i, x, y, z, tx, ty, tz, fov=86):
    return {"pos": place(i, x, y, z).tolist(), "target": place(i, tx, ty, tz).tolist(), "fov": fov, "up": frame_of(i)[0].tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "ship": by(0, 170, 250, 190, -20, 0, 80),
    "gundeck": by(0, -190, 0, 62, 200, 0, 70, 92),
    "ribs": by(2, 215, 0, 95, -100, 0, 60, 92),
    "broken": by(3, 60, -260, 150, -30, 0, 70),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Rigging", "cytoplasm": ("Boat", "streams"), "sky": "Trench"}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 11, "cap": 15, "sites": W.BED, "scale": 1.4},
    {"species": "Anemone", "element": "Charge", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.6},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koi", "Time", 5), ("Ray", "Mass", 4), ("Isopod", "Mass", 4), ("SeaSpider", "Space", 3), ("Cuttlefish", "Charge", 4), ("Glasscud", "Space", 3))]
HIVES = []
