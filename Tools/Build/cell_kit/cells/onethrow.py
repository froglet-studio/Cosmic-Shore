"""How a fern sows: each spore case has a belt of thick cells over its crown, and as the belt dries it bends slowly backwards, tears the
case open and carries half of it over; then the water in it snaps, and it throws.

One throw is set round the core as a flip book, twelve moments of it on the equator, so a pilot who flies the ring sees it happen. Two
smaller rings toward the poles tell it again, each starting from another moment.
"""
import math

import numpy as np

import room
import world as W

KEY = "onethrow"
SEED = 479
NAME = "One Throw"
DESCRIPTION = "A fern throws its spores with a catapult thinner than a hair. Here is one throw as a flip book, wrapped round the core. Fly the ring and watch the belt crack open, bend right back, and let go."
ORIGIN = {
    "maker": "a living fern, which grows its spore cases on the underside of a leaf and lets the dry air cock them",
    "today": "the world lays the leaf and every moment of the throw",
    "needs": "a plant with a part that slowly bends and then snaps back, and offspring that fly from where it was pointing",
}
SPORE, CASE, BELT = W.TEAMS
Y = np.array([0.0, 1.0, 0.0])
LINKS = 22
#        bent back,  spores: in the case, on the lip, or how far thrown
MOMENTS = [(0.00, "in"), (0.05, "in"), (0.16, "in"), (0.30, "in"), (0.46, "in"), (0.62, "lip"), (0.80, "lip"), (1.00, "lip"),
           (0.55, 90), (0.10, 190), (0.02, 300), (0.12, None)]


def links(foot, up, back, R, bent):
    """The belt as a chain: (middle, way along, way in) of each link. Shut, it goes three quarters round; cocked, it bends the other way."""
    step = R * math.radians(262) / LINKS
    shut, open_ = math.radians(262) / LINKS, -math.radians(150) / LINKS
    e, p, out = math.radians(28), np.array(foot, float), []     # the angle its way along makes with up, leaning back at first
    for i in range(LINKS):
        k = shut if i < 4 else shut + (open_ - shut) * bent
        e -= k if i else 0.0
        go = up * math.cos(e) + back * math.sin(e)
        inn = up * math.sin(e) * 1.0 - back * math.cos(e)
        out.append((p + go * step / 2, go, inn, step))
        p = p + go * step
    return out


def spore(w, c, r):
    w.part = "spore"
    for n in W.fibonacci(16):
        w.plate(c + n * r, n, W.tangent_pair(n)[0], (r * 0.80, 5, r * 0.80), SPORE)
    for n in W.fibonacci(7):                                    # ridges, standing off it
        w.plate(c + n * r * 1.34, W.tangent_pair(n)[1], n, (r * 0.62, 4, r * 0.42), W.BLUE)


def case(w, d, back, H, R, moment):
    """One spore case on its stalk, at one moment of the throw. It opens toward -back; its flat sides face the way the ring runs."""
    bent, where = moment
    side = np.cross(d, back)
    foot = d * (H - R) + back * 0.42 * R
    chain = links(foot, d, back, R, bent)
    w.part = "belt"
    for i, (p, go, inn, step) in enumerate(chain):              # thick cells, each with a ridge between it and the next
        w.plate(p, inn, go, (0.36 * R, 0.09 * R, step * 0.62), BELT)
        w.plate(p + go * step * 0.5 - inn * 0.05 * R, go, side, (0.24 * R, 5, 0.52 * R), W.BLUE)
    w.part = "case"
    for i, (p, go, inn, step) in enumerate(chain):              # the thin walls each link carries, two courses a side
        for s in (-1, 1):
            for x, y, wide, lean in ((0.24, 0.33, 0.30, 0.55), (0.55, 0.43, 0.30, 0.15)):
                n = W.unit(side * s - inn * lean)
                w.plate(p + inn * x * R + side * s * y * R, n, np.cross(n, go), (step * (0.94 - x) * 1.02, 5, wide * R), CASE)
    c = d * H                                                   # the lip, which stays below when the crown lifts away
    for q in range(7):
        e = math.radians(262 + 28 - 180 + 6 + 13 * q)
        o = d * -math.cos(math.radians(100 + 11.5 * q)) * -1 - back * math.sin(math.radians(100 + 11.5 * q))
        go = np.cross(side, o)
        for s in (-1, 0, 1):
            n = W.unit(o + side * s * 0.75)
            w.plate(c + o * R * (1.0 if s == 0 else 0.90) + side * s * 0.33 * R, n, go, (0.30 * R, 5, 0.185 * R), CASE if s else W.BLUE)
    w.part = "stalk"
    a = 430.0
    n = max(2, round((H - R - a) / 42))
    for q in range(n):
        h = a + (H - R - 6 - a) * (q + 0.5) / n
        for i in range(4):
            f = math.tau * (i + 0.5 * (q % 2)) / 4
            o = back * math.cos(f) + side * math.sin(f)
            w.plate(d * h + o * 0.13 * R, o, d, (0.19 * R, 5, (H - R - a) / n * 0.90), W.BLUE)
    r = 0.19 * R
    if where == "in":
        for n in W.fibonacci(6):
            spore(w, c + n * 0.42 * R - d * 0.08 * R, r)
    elif where == "lip":                                        # carried up and over in the crown of the belt
        for i in (12, 15, 18, 21):
            p, go, inn, step = chain[i]
            spore(w, p + inn * 0.36 * R, r)
        for s in (-1, 1):
            spore(w, c - d * 0.5 * R + side * s * 0.2 * R, r)
    elif where:                                                 # let go: out and forward in a spray
        for i in range(8):
            f = i - 3.5
            way = W.unit(d * (0.62 + 0.10 * (i % 3)) - back * (1.0 - 0.06 * i) + side * f * 0.16)
            p = c + d * 0.7 * R + way * (where * (0.62 + 0.10 * ((i * 3) % 8)) + 0.4 * R)
            if np.linalg.norm(p) < 1130:
                spore(w, p, r)
    p, go, inn, step = chain[9]
    w.sow(p - inn * 0.10 * R, -inn, W.LEDGE)
    w.sow(d * (a + 60) + back * 0.18 * R, back, W.CLIMB)


def ring(w, lat, count, H, R, first, lean):
    for k in range(count):
        e = math.tau * k / count
        o = np.array([math.cos(e), 0.0, math.sin(e)])
        d = W.unit(o * math.cos(lat) + Y * math.sin(lat))
        north = W.unit(Y - d * (Y @ d))
        case(w, d, north * lean, H, R, MOMENTS[(first + round(k * len(MOMENTS) / count)) % len(MOMENTS)])


def leaf(w):
    """The underside of the leaf: cells that fit like a jigsaw, a midrib round the equator between two rows of side veins, and breathing pores."""
    rng = np.random.default_rng(SEED)
    for k, d in enumerate(W.fibonacci(900)):
        lat, lon = math.asin(d[1]), math.atan2(d[2], d[0])
        vein = abs(math.sin(8 * lon + 5 * abs(lat))) < 0.16 and abs(lat) < 1.25
        rib = abs(lat) < 0.055
        t = W.unit(np.cross(d, Y + 0.01))
        s = np.cross(t, d)
        w.part = "vein" if vein or rib else "leaf"
        f = 0.6 * math.sin(5 * lon + 9 * lat)
        w.plate(d * (447 if rib else 442 if vein else 432), d, t * math.cos(f) + s * math.sin(f), (30, 7, 36), W.BLUE if vein or rib or math.sin(6 * lon - 7 * lat) > 0.1 else SPORE)
    for k, d in enumerate(W.fibonacci(46)):
        if abs(d[1]) < 0.12:
            continue
        u, v = W.tangent_pair(d)
        w.part = "pore"
        for s in (-1, 1):                                       # two lips, bowed apart
            w.rod([d * 446 + u * s * 21 * math.sin(math.pi * t) + v * 74 * (t - 0.5) for t in np.linspace(0, 1, 7)], 14, 12, 15, BELT, normal=lambda q: q)
        w.sow(d * 444 + v * 46, d, (W.BED, W.WATER, W.BASKET)[k % 3])


def build(w):
    ring(w, 0.0, 12, 760, 138, 0, 1)
    ring(w, 0.90, 8, 730, 96, 4, 1)
    ring(w, -0.90, 8, 730, 96, 8, -1)
    leaf(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


def at(k, r, y=0.0):
    e = math.tau * k / 12
    return np.array([math.cos(e) * r, y, math.sin(e) * r])


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 26, "radius": 1130, "distance": 1.04, "centreOrigin": True, "fov": 74},
    "cocked": eye(at(5.45, 930, -250), at(7, 850, 60), 84, at(7, 1)),
    "thrown": eye(at(7.6, 930, -330), at(9.3, 820, -40), 90, at(9, 1)),
    "ring": eye(at(1.4, 890, -190), at(3.6, 770, 20), 92, at(2.6, 1)),
    "pole": eye([60, 1080, 40], [0, 600, 0], 98, [1, 0, 0]),
}
PARTS = {"nucleus": "Sauropods", "membrane": "Dinosaurs", "cytoplasm": ("Sprig", "streams"), "sky": "Scarecrows"}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.2},
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 1.6},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "GlowThreads", "element": "Charge", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VeilLantern", "element": "Mass", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Spore", "Mass"), ("Plume", "Space"), ("Wisp", "Charge"), ("Copepod", "Time"))]
HIVES = []
