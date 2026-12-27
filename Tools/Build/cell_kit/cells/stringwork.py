"""Every surface here is curved and nothing in it bends: it is strung from straight threads.

Eight hoops, large and small by turns, stand in a ring round the core. Straight threads run from each to the next, set round
by a third of a turn, one set leaning left and one right, so every stretch draws in to a waist and opens again: one closed
tunnel of eight throats. Over each pole stands a mast with six booms. Threads from mast to boom, and from boom to boom, make
sails whose edge is a curve that no thread follows. The same trick, small, lies on the ground as stitched stars.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "stringwork"
SEED = 41
NAME = "Stringwork"
DESCRIPTION = "Eight hoops strung with straight threads make one tunnel that closes on itself. Thread the narrow waists from hoop to hoop, then climb out and slip between the great sails over the poles."
ORIGIN = {
    "maker": "built by spinners that can only draw a thread tight, so every curve they make is the edge of many straight ones",
    "today": "the world lays it whole; weavers and silk moths live in it",
    "needs": "a builder that ties a thread between two standing things, so that a cut hoop goes slack and is strung again",
}
HOOPS, RING = 8, 775.0
TWIST = math.tau / 3
THREADS = 24
FOOT, HEAD, REACH, ASIDE = 446.0, 1120.0, 860.0, 120.0


def size(k):
    return 232.0 if k % 2 == 0 else 158.0


def station(k):
    """A hoop: its centre, the way through, and two directions in its plane."""
    a = (k % HOOPS) * math.tau / HOOPS
    out = np.array([math.cos(a), 0.0, math.sin(a)])
    return out * RING, np.array([-math.sin(a), 0.0, math.cos(a)]), out, np.array([0.0, 1.0, 0.0])


def on(k, a, r):
    c, _go, u, v = station(k)
    return c + (u * math.cos(a) + v * math.sin(a)) * r


def string(w, p, q, g, dom, bead=None, step=72):
    """A taut thread: prisms end to end on one straight line, a pale one now and then where it was spliced."""
    n = max(2, round(np.linalg.norm(q - p) / step))
    w.rod([p, q], g, g * 0.62, np.linalg.norm(q - p) / n, (lambda k, _n: W.BLUE if bead is not None and (k + bead) % 7 == 0 else dom),
          normal=W.unit(p + q), fill=0.93)


def tunnel(w):
    for k in range(HOOPS):
        c, go, _u, _v = station(k)
        r, own = size(k), W.TEAMS[k % 3]
        w.part = "hoop"
        w.ring(c, go, r + 10, 22, 10, 40 if k % 2 == 0 else 28, W.BLUE)
        w.ring(c, go, r + 27, 30, 5, 30 if k % 2 == 0 else 21, own, fill=0.72)
        for lean, part, inset, dom in ((1, "skin", 0, own), (-1, "inner", 16, W.TEAMS[(k + 1) % 3])):
            w.part = part
            for i in range(THREADS):
                a = (i + 0.25 * (1 - lean)) * math.tau / THREADS
                p = on(k, a, r - inset) + go * 13
                q = on(k + 1, a + lean * TWIST, size(k + 1) - inset) - station(k + 1)[1] * 13
                string(w, p, q, 6.4 if lean > 0 else 5.0, dom, bead=i if lean > 0 else None)
        for at, kind in ((math.pi / 2, W.CLIMB), (-math.pi / 2, W.WATER)):
            w.sow(on(k, at, r + 46), np.array([0.0, math.sin(at), 0.0]), kind)


def boom(pole, i, t):
    """A point on a boom. Booms pass beside the mast, not through it, and every other one stands higher: two sticks that never
    meet carry a saddle, whose threads never meet either, where a flat sail would be all crossings."""
    a = (i + (0.5 if pole < 0 else 0.0)) * math.tau / 6
    out, side = np.array([math.cos(a), 0.0, math.sin(a)]), np.array([-math.sin(a), 0.0, math.cos(a)])
    return out * REACH * t + side * ASIDE + np.array([0.0, pole * (FOOT + (130 + 110 * t if i % 2 else 0.0)), 0.0])


def crowns(w):
    for pole in (1, -1):
        up = np.array([0.0, float(pole), 0.0])
        w.part = "mast"
        w.rod([up * (FOOT - 12), up * (HEAD + 20)], 17, 17, 28, lambda k, _n: W.TEAMS[(k // 5) % 3] if k % 5 == 0 else W.BLUE, taper=lambda t: 1.3 - 0.6 * t)
        w.sow(up * (HEAD + 26), up, W.CLIMB)
        for i in range(6):
            w.part = "boom"
            w.rod([boom(pole, i, 0.03), boom(pole, i, 1.0)], 13, 13, 28, lambda k, _n, i=i: W.TEAMS[i % 3] if k % 6 == 0 else W.BLUE,
                  taper=lambda t: 1.2 - 0.5 * t)
            w.sow(boom(pole, i, 1.02), up, W.CLIMB if i % 2 else W.WATER)
            w.part = "web"
            m = 14
            for k in range(1, m):
                p, q = boom(pole, i, k / m), boom(pole, i + 1, 1 - k / m)
                g = W.unit(q - p) * 11
                string(w, p + g + up * 3, q - g + up * 3, 6.4, W.TEAMS[(i + (pole < 0)) % 3], bead=k)
            if i % 2 == 0:
                w.part = "sail"
                m = 19
                for k in range(1, m):
                    p, q = up * (FOOT + (HEAD - FOOT) * k / m), boom(pole, i, 1 - k / m)
                    g = W.unit(q - p) * 13
                    string(w, p + g, q - g, 7.0, W.TEAMS[(i // 2 + (pole < 0)) % 3], bead=k)


def star(w, d, wide, dom, arms, spin):
    """Curve stitching: in each corner threads run from far out on one arm to near in on the next."""
    u, v = W.tangent_pair(d)
    dirs = [u * math.cos(spin + k * math.tau / arms) + v * math.sin(spin + k * math.tau / arms) for k in range(arms)]
    c = d * (433 + wide * wide / 860)
    m = 5
    for k in range(arms):
        a, b = dirs[k], dirs[(k + 1) % arms]
        w.part = "arm"
        w.plate(c + a * wide * 0.5, d, a, (4.4, 3, wide * 0.96), W.BLUE)
        w.part = "stitch"
        for j in range(1, m + 1):
            p, q = c + a * wide * j / (m + 0.4), c + b * wide * (m + 1 - j) / (m + 0.4)
            w.plate((p + q) / 2 + d * (1.2 + 2.6 * j), d, q - p, (3.2, 1.8, np.linalg.norm(q - p) * 0.9), dom)


def ground(w, rng):
    room = D.Room(w)
    laid = []
    for n, d in enumerate(D.scatter(rng, 165, 0.17)):
        wide = float(rng.choice([26, 38, 56], p=[0.4, 0.35, 0.25]))
        if any(np.arccos(np.clip(d @ e, -1, 1)) * 432 < wide + s + 5 for e, s in laid) or not room.free(d * 440, wide * 0.72, 10):
            continue
        star(w, d, wide, W.TEAMS[len(laid) % 3], 4 + len(laid) % 3, rng.uniform(0, math.tau))
        laid.append((d, wide))
        if len(laid) % 5 == 0:
            w.sow(d * 428, d, W.BED)
    return laid


def bobbins(w, rng):
    """Throats of the tunnel in little, drifting: two small hoops and the threads between them."""
    room = D.Room(w)
    n = 0
    for _ in range(1500):
        p = W.unit(rng.normal(size=3)) * rng.uniform(540, 1090)
        r = rng.uniform(16, 34)
        if n == 34 or not room.free(p, r * 1.9 + 16):
            continue
        z = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(z)
        w.part = "bobbin"
        for i in range(9):
            a = i * math.tau / 9
            lo = p - z * r * 1.3 + (u * math.cos(a) + v * math.sin(a)) * r
            hi = p + z * r * 1.3 + (u * math.cos(a + 2.0) + v * math.sin(a + 2.0)) * r
            w.plate((lo + hi) / 2, W.unit((lo + hi) / 2 - p), hi - lo, (2.8, 1.8, np.linalg.norm(hi - lo)), W.TEAMS[n % 3])
        for m in (-1, 1):
            w.ring(p + z * m * (r * 1.3 + 3), z, r + 3, 5, 3, 9, W.BLUE)
        room.see()
        n += 1


def build(w):
    tunnel(w)
    crowns(w)
    rng = np.random.default_rng(SEED)
    ground(w, rng)
    bobbins(w, rng)


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 32, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 72},
    "through": {"pos": [800, 0, -60], "target": [560, 0, 540], "fov": 84},
    "beside": {"pos": [1090, 170, -330], "target": [600, 20, 330], "fov": 80},
    "crown": {"pos": [520, 960, 420], "target": [-60, 640, -60], "fov": 82},
    "under": {"pos": [420, 420, -160], "target": [-60, 700, 160], "fov": 86},
}
PARTS = {"nucleus": "Cello", "membrane": "Impossiblestairs", "cytoplasm": ("Haberdashery", "braid"), "sky": "Yarnballs"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.2},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.8},
    {"species": "StarMoss", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.6},
    {"species": "Saxifrage", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Time"), ("Weaver", "Space"), ("Silkmoth", "Time"), ("Wisp", "Time"), ("Dragonfly", "Charge"), ("Glasscud", "Mass"))]
HIVES = []
