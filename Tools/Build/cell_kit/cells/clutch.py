"""What insects leave on a leaf, near enough to walk among: every mother has her own kind of egg and each kind is a building.

Four ribbed domes stand like chapels, each with a rosette of breathing holes in its crown, and out of one of them a caterpillar has
eaten its way and is finishing the shell. Between them stand blocks of lidded barrels, some with the lid thrown back. All round is a
wood of beads on threads, set up there by a mother whose young would eat each other if they could reach.
"""
import math

import numpy as np

import room
import world as W

KEY = "clutch"
SEED = 487
NAME = "The Clutch"
DESCRIPTION = "The eggs that insects leave on a leaf, at the size of their owners. Spiral up a ribbed dome, drop into a barrel whose lid is off, and weave through a wood of beads on threads. Somebody has already hatched."
ORIGIN = {
    "maker": "three living mothers, each laying her own kind of egg and leaving",
    "today": "the world lays the eggs and the leaf; nothing in a cell hatches",
    "needs": "an egg as a lifeform: a shell that stands until what is inside is grown, then opens and leaves the shell for grazers",
}
DOME, BEAD, BARREL = W.TEAMS
FOUR = [W.unit(v) for v in ([1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1])]
TILT = W.frame([0.32, 0.90, 0.28], [0.88, -0.36, 0.30])
DOMES = [TILT @ d for d in FOUR]
BLOCKS = [-(TILT @ d) for d in FOUR]
HATCHED = 0


def dome(w, d, spin, hatched=False):
    """A ribbed egg: upright ribs that pair off as they near the crown, thin rungs between them, and a rosette on top."""
    a, b = W.tangent_pair(d)
    a, b = a * math.cos(spin) + b * math.sin(spin), b * math.cos(spin) - a * math.sin(spin)
    H, R, n, foot = 390.0, 172.0, 22, 440.0

    def at(e, t, out=0.0):
        r = R * (0.74 + 0.62 * t - 0.36 * t * t) * math.sqrt(max(0.0, 1 - max(0.0, (t - 0.42) / 0.60) ** 2)) + out
        return d * (foot + H * t) + (a * math.cos(e) + b * math.sin(e)) * r

    def eaten(e, t):                                            # the hole it came out of, with a ragged edge
        g = (e + math.pi) % math.tau - math.pi
        return hatched and (g / 0.95) ** 2 + ((t - 0.62) / 0.34) ** 2 < 1 + 0.16 * math.sin(7 * math.atan2(t - 0.62, g))
    m = 12
    for i in range(n):
        e = math.tau * i / n
        top = m if i % 2 == 0 else m - 3
        for q in range(top):
            t0, t1 = 0.94 * q / m, 0.94 * (q + 1) / m
            if eaten(e, (t0 + t1) / 2):
                continue
            p0, p1 = at(e, t0, 13), at(e, t1, 13)
            o = a * math.cos(e) + b * math.sin(e)
            w.part = "rib"
            w.plate((p0 + p1) / 2, np.cross(d, o), p1 - p0, (24, 7, np.linalg.norm(p1 - p0) * 0.94), W.BLUE if i % 2 else DOME)
        for q in range(m - 1):
            f, t = e + math.pi / n, 0.94 * (q + 0.5) / m
            if q >= m - 3 and i % 2 or eaten(f, t):
                continue
            wide = 1 if q < m - 3 else 2
            g = e + math.pi / n * wide
            o = a * math.cos(g) + b * math.sin(g)
            go = at(g, t + 0.03) - at(g, t - 0.03)
            r = np.linalg.norm(at(g, t) - d * (at(g, t) @ d))
            w.part = "shell"
            w.plate(at(g, t), np.cross(np.cross(d, o), go), go, (math.tau * r / n * wide * 0.78, 6, H * 0.94 / m * 0.80), DOME)
    w.part = "rosette"
    c = d * (foot + H * 0.965)
    for ringn, (r, k, lift) in enumerate(((20, 7, 10), (46, 11, 0))):
        for i in range(k):
            e = math.tau * (i + 0.5 * ringn) / k
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * r + d * lift, W.unit(d + o * 0.5), o, (15 + 5 * ringn, 6, 18 + 4 * ringn), BARREL)
    if not hatched:
        w.sow(at(0.3, 0.55, 24), W.unit(a * math.cos(0.3) + b * math.sin(0.3)), W.LEDGE)
        w.sow(at(3.4, 0.45, 24), W.unit(a * math.cos(3.4) + b * math.sin(3.4)), W.CLIMB)
        return
    w.part = "caterpillar"                                      # half out, head down, eating the edge of its own shell
    path = [at(0.0, 0.42, -70), at(0.0, 0.62, -20), at(0.05, 0.80, 95), at(0.25, 0.74, 175), at(0.55, 0.52, 190), at(0.85, 0.34, 130), at(1.05, 0.40, 62)]
    P = np.array(path)
    t = np.linspace(0, len(P) - 1, 21)
    line = np.array([through(P, x) for x in t])
    for q in range(len(line)):
        go = W.unit(line[min(q + 1, len(line) - 1)] - line[max(q - 1, 0)])
        u, v = W.tangent_pair(go)
        r = 33 + 4 * math.cos(math.pi * q) if q < 19 else 38
        for i in range(8):
            f = math.tau * i / 8
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(line[q] + o * r, o, go, (r * 0.74, 7, 25), BEAD if q < 19 else BARREL)
        if q in (6, 9, 12, 15):
            for s in (-1, 1):                                   # long hairs
                w.rod([line[q] + v * s * 32, line[q] + v * s * 66 + u * 26], 5, 5, 22, BEAD)


def through(P, x):
    i = int(min(x, len(P) - 2))
    f = x - i
    p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


def barrel(w, d, a, lid, k):
    """A shield bug's egg: a waisted keg with a ring of pegs round the lid, and two dark eyes and a hinge on the lid."""
    b = np.cross(d, a)
    R, H, foot = 66.0, 196.0, 440.0
    w.part = "barrel"
    for q in range(4):
        r = R * (0.90, 1.0, 1.0, 0.92)[q]
        n = 11
        for i in range(n):
            e = math.tau * (i + 0.5 * (q % 2)) / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (foot + H * (q + 0.5) / 4) + o * r, W.unit(o + d * (-0.25, -0.06, 0.06, 0.25)[q]), d,
                    (math.tau * r / n * 0.86, 7, H / 4 * 0.90), W.BLUE if q == 2 else BARREL)
    w.part = "peg"
    top = d * (foot + H + 4)
    for i in range(18):
        e = math.tau * i / 18
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(top + o * (R * 0.97) + d * 9, o, W.unit(d + o * 0.45), (6, 6, 26), W.BLUE)
    w.part = "lid"
    c, up, x = top + d * 2, d, a
    if lid == 1:                                                # thrown back on its hinge
        c, up, x = top + a * (R * 1.52) + d * 52, W.unit(-a * 0.96 + d * 0.30), d
    elif lid == 2:
        return
    y = np.cross(up, x)
    for r, n, h in ((44, 11, 4), (21, 6, 15)):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * r + up * h, W.unit(up + o * 0.38), o, (math.tau * r / n * 0.84, 6, 20), BARREL if r > 30 else W.BLUE)


def block(w, d, k):
    a, b = W.tangent_pair(d)
    spots = [(0, 0)] + [(math.cos(math.tau * i / 6 + 0.3 * k), math.sin(math.tau * i / 6 + 0.3 * k)) for i in range(6)]
    for i, (x, y) in enumerate(spots):
        n = W.unit(d + (a * x + b * y) * 0.345)
        t = a * math.cos(i + k) + b * math.sin(i + k)
        t = W.unit((a * x + b * y) + 0.01 * a) if i else a
        t = W.unit(t - n * (t @ n))
        barrel(w, n, t, 1 if (i + k) % 7 in (1, 4) else 2 if (i + k) % 7 == 6 else 0, k)
        if i in (2, 5):
            w.sow(n * 560 + t * 74, t, W.CLIMB)
    w.sow(d * 660, d, W.BASKET)


def beads(w):
    """Threads of set silk, each with one egg on its end, bending all one way in the draught."""
    draught = W.unit([0.7, 0.1, -0.7])
    put = 0
    for k, d in enumerate(W.fibonacci(176)):
        if max(d @ e for e in DOMES) > math.cos(0.50) or max(d @ e for e in BLOCKS) > math.cos(0.52):
            continue
        L = 250 + 210 * ((k * 0.618) % 1)
        lean = draught - d * (draught @ d)
        p = [d * (440 + L * t) + lean * 70 * t * t for t in np.linspace(0, 1, 9)]
        w.part = "thread"
        w.rod(p, 7, 7, 40, W.BLUE)
        go = W.unit(p[-1] - p[-2])
        u, v = W.tangent_pair(go)
        w.part = "bead"
        empty = k % 9 == 4
        for q, (h, r, tilt) in enumerate(((12, 19, -0.9), (37, 33, -0.3), (66, 36, 0.05), (95, 29, 0.45), (117, 15, 1.1))):
            if empty and q > 2:
                break
            n = 10 if r > 20 else 6
            for i in range(n):
                e = math.tau * (i + 0.5 * (q % 2)) / n
                o = u * math.cos(e) + v * math.sin(e)
                w.plate(p[-1] + go * h + o * r, W.unit(o + go * tilt), go, (math.tau * r / n * 0.86, 5, 25), BEAD if q != 2 or i % 5 else W.BLUE)
        put += 1
        if put % 6 == 0:
            w.sow(p[4] + u * 9, u, W.WATER)


def leaf(w):
    """The leaf: one midrib round it, side ribs that branch off it, and small cells between."""
    for k, d in enumerate(W.fibonacci(1000)):
        x, y, z = TILT.T @ d
        lat, lon = math.asin(np.clip(y, -1, 1)), math.atan2(z, x)
        rib = abs(lat) < 0.05
        side = abs(math.sin(7 * lon + 4.5 * abs(lat))) < 0.17 and abs(lat) < 1.3
        t = W.unit(np.cross(d, TILT[:, 1] + 0.001))
        w.part = "vein" if rib or side else "leaf"
        w.plate(d * (438 if rib or side else 428), d, t, (28, 7, 34), W.BLUE if rib or side else DOME if k % 3 else W.BLUE)
        if k % 41 == 0 and max(d @ e for e in DOMES + BLOCKS) < 0.86:
            w.sow(d * 434, d, W.BED)


def build(w):
    for k, d in enumerate(DOMES):
        dome(w, d, 0.4 + 1.3 * k, k == HATCHED)
    for k, d in enumerate(BLOCKS):
        block(w, d, k)
    beads(w)
    leaf(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_D = DOMES[HATCHED]
_A, _B = W.tangent_pair(_D)
_F = _A * math.cos(0.4) + _B * math.sin(0.4)
_G = np.cross(_D, _F)
_K = BLOCKS[1]
_S = W.tangent_pair(_K)[0]
SHOTS = {
    "whole": {"azimuth": 40, "elevation": 28, "radius": 1130, "distance": 1.0, "centreOrigin": True, "fov": 74},
    "hatched": eye(_D * 830 + _F * 420 + _G * 330, _D * 660 + _F * 90, 74, _D),
    "barrels": eye(_K * 960 + _S * 330, _K * 560, 80, _K),
    "wood": eye(W.unit(DOMES[1] + 0.86 * DOMES[2] + 0.13 * BLOCKS[0]) * 690, W.unit(DOMES[1] - 0.6 * DOMES[2]) * 760, 98, W.unit(DOMES[1] + DOMES[2])),
    "dome": eye(DOMES[2] * 900 + W.tangent_pair(DOMES[2])[1] * 400, DOMES[2] * 640, 82, DOMES[2]),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Beetlemarch", "cytoplasm": ("Longstare", "globes"), "sky": "Owlposts"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "VeilLantern", "element": "Charge", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Mass", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lacewing", "Time"), ("Ladybird", "Charge"), ("Plume", "Space"), ("Wisp", "Mass"), ("Spore", "Time"))]
HIVES = []
