"""Eight comets round one star, each with its two tails: one straight, and one that curves behind.

Every tail points away from the core, whichever way its comet is going. The straight one is thin blue threads; the other is broad sheets
that fall back along the way the comet came. Rings of ice mark the road each comet has already flown.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "comets"
SEED = 419
NAME = "Comets"
DESCRIPTION = "Comets the size of hills swing round one star with their tails streaming outward. Fly up a tail to the ice at its head, slip through the cracked heart, and leave along its road."
ORIGIN = {
    "maker": "anything that sheds a little of itself whenever it comes near the light, and is pushed about by what it sheds into",
    "today": "the core gives crystals and light but never pushes on anything (ECOSYSTEM 41.3.3)",
    "needs": "a wind out of the core, and bodies loose enough to lose some of themselves to it",
}


def heads():
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(8)):
        d = W.unit(d + rng.normal(size=3) * 0.08)
        go = W.unit(np.cross(d, rng.normal(size=3)))
        out.append((d, go, rng.uniform(640, 700) if k % 2 else rng.uniform(600, 640), rng.uniform(74, 86) if k % 3 else 104))
    return out


HEADS = heads()


def head(w, k, d, go, r, R):
    """A cracked shell of ice slabs, open fore and aft along the way it goes, with broken shells of glow round the side to the star."""
    rng = np.random.default_rng(SEED + k)
    c = d * r
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "ice"
    x = np.cross(d, go)
    P = W.fibonacci(60 if R < 90 else 84)
    for i, p in enumerate(P):
        o = d * p[0] + go * p[1] + x * p[2]
        if abs(p[1]) > 0.80:
            continue
        rr = R * (0.90 + 0.16 * math.sin(3.1 * p[0] + k) * math.cos(2.7 * p[2]) + 0.05 * rng.random())
        t = W.unit(np.cross(o, rng.normal(size=3)))
        s = R * 3.35 / math.sqrt(len(P))
        w.plate(c + o * rr, W.unit(o + 0.25 * rng.normal(size=3)), t, (s * 0.80, 13, s * 0.86), team if i % 4 else other)
    w.sow(c + d * (R * 1.12), d, W.LEDGE)
    w.sow(c + x * (R * 1.12), x, W.CLIMB)
    w.part = "bow"
    for j, (f, team2) in enumerate(((1.62, W.BLUE),)):
        for q in range(5):                               # hoops of the bow, thinner to the rear
            lat = 0.30 + 1.15 * q / 5
            m = max(6, round(math.tau * R * f * math.sin(lat) / 52))
            for s in range(m):
                g = math.tau * (s + 0.5 * (q % 2)) / m
                o = -d * math.cos(lat) + (go * math.cos(g) + x * math.sin(g)) * math.sin(lat)
                if np.linalg.norm(c + o * R * f) < 446:
                    continue
                w.plate(c + o * R * f, o, x * math.cos(g) - go * math.sin(g), (10, 5, 42), team2)


def tails(w, k, d, go, r, R):
    c = d * r
    x = np.cross(d, go)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    far = 1150 - r
    w.part = "ion"                                               # threads: straight out, twisting slowly round each other
    for i in range(6):
        g0 = math.tau * i / 6
        pts = []
        for q in range(16):
            f = q / 15
            g = g0 + 2.2 * f
            rad = R * (0.62 + 0.62 * f)
            pts.append(c + d * (R * 0.55 + (far - R * 0.55 - 14) * f) + go * (rad * math.cos(g) + 26 * f) + x * rad * math.sin(g))
        w.rod(np.array(pts), 9, 6, 58, W.BLUE if i % 3 else other)
    w.part = "dust"                                              # sheets: they lag, and spread
    back = 1.25 * far
    for sheet in (-1, 0, 1):
        for lane in range(7):
            y = lane - 3
            pts = []
            for q in range(15):
                f = q / 14
                p = c + d * (R * 0.7 + far * 0.94 * f ** 0.92) - go * (R * 0.75 + back * f ** 1.9 * 0.62 + sheet * 34 * f + 18 * sheet)
                p = p + x * y * (20 + 30 * f)
                if np.linalg.norm(p) > 1150:
                    break
                pts.append(p)
            if len(pts) > 3:
                w.rod(np.array(pts), 24 if sheet == 0 else 17, 6, 60, team if sheet <= 0 else other, normal=lambda q: go)
    f = 0.62
    p = c + d * (R * 0.7 + far * 0.94 * f) - go * (R * 0.75 + back * f ** 1.9 * 0.62)
    if np.linalg.norm(p) < 1120:
        w.sow(p, go, W.BASKET)


def roads(w):
    """The way each came: hoops of ice, wide apart, closing on the head, on an ellipse with the star at its focus."""
    room = detail.Room(w)
    for k, (d, go, r, R) in enumerate(HEADS):
        x = np.cross(d, go)
        w.part = "road"
        ecc = 0.32
        for j in range(1, 12):
            t = -0.42 - 0.20 * j
            rr = r * (1 + ecc) / (1 + ecc * math.cos(t))
            c = (d * math.cos(t) + go * math.sin(t)) * rr
            if rr > 1080 or not room.free(c, 50, 4):
                continue
            t2 = t + 0.02
            q = (d * math.cos(t2) + go * math.sin(t2)) * r * (1 + ecc) / (1 + ecc * math.cos(t2))
            way = W.unit(q - c)
            u, v = np.cross(way, x), x
            m = 9
            for s in range(m):
                g = math.tau * s / m + 0.2 * j
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(c + o * 50, W.unit(o + way * 0.5), v * math.cos(g) - u * math.sin(g), (14, 7, 30), W.TEAMS[k % 3] if j % 2 else W.BLUE)
            room.see()


def star(w):
    """The star's own ground: loops of light standing on it, foot to foot."""
    rng = np.random.default_rng(SEED + 99)
    w.part = "flare"
    for k, p in enumerate(W.fibonacci(44)):
        a = W.unit(np.cross(p, rng.normal(size=3)))
        b = np.cross(p, a)
        for s in range(3):
            h = 26 + 25 * s
            pts = []
            for q in range(11):
                g = math.pi * q / 10
                pts.append(W.unit(p * 446 + a * math.cos(g) * (30 + 14 * s) + b * (s - 1) * 13) * (446 + h * math.sin(g)))
            w.rod(np.array(pts), 9, 5, 27, W.TEAMS[k % 3] if s != 1 else W.BLUE)
        if k % 2:
            w.sow(W.unit(p + b * 0.12) * 452, W.unit(p + b * 0.12), (W.BED, W.WATER)[k % 4 == 1])


def shower(w):
    """The dust each one leaves behind it, met again every year: a shower of meteors, all out of one place in the sky."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 360)
    from_ = np.array([-1500.0, 1300.0, 500.0])
    for shot in SHOTS.values():                                              # not across a camera
        if "pos" in shot:
            p, q = np.array(shot["pos"]), np.array(shot["target"])
            e.more += [p + W.unit(q - p) * t for t in (0, 60, 130, 200)]
    for k, L in enumerate(e.lines(64, lambda p: p - from_, 520, 56, 165, 120)):
        w.part = "meteor"
        setting.meteor(w, L, 20 + 10 * (k % 3), W.TEAMS[1] if k % 3 else W.TEAMS[2], W.BLUE)


def build(w):
    for k, h in enumerate(HEADS):
        head(w, k, *h)
        tails(w, k, *h)
    star(w)
    roads(w)
    shower(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, dust=W.TEAMS[2], ice=W.TEAMS[0], road=W.TEAMS[1], flare=W.TEAMS[1], ion=W.TEAMS[1])


def by(k, a, b, c, ta, tb, tc, fov=86):
    d, go, r, _R = HEADS[k]
    x = np.cross(d, go)
    p = d * (r + a) + go * b + x * c
    return {"pos": p.tolist(), "target": (d * (r + ta) + go * tb + x * tc).tolist(), "fov": fov, "up": W.unit(go * 0.7 + d * 0.7).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "side": by(3, 170, 90, 420, 200, -80, 0),
    "head": by(0, -20, 260, 150, 30, 0, 0),
    "tail": by(6, 470, -60, 60, 0, 0, 0, 92),
    "dust": by(4, 330, -430, 170, 120, -40, 0, 90),
}
PARTS = {"nucleus": "Smallworld", "membrane": "Starbear", "cytoplasm": ("Meteors", "disc"), "sky": "Listeners"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 11, "sites": W.BED, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Swift", "Charge", 5), ("Glasscud", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
