"""One great empty shell with the core in its navel, cut open along one side so its rooms show, and six small ammonites.

The tube widens tenfold from its heart to its mouth, and each wall between two rooms has a round door where the animal's
own thread ran. Two rooms in three have lost their roof on the same side, as a shell sawn through to see the rooms has.
"""
import math

import numpy as np

import world as W
from lineup import Seat, surface

KEY = "nautilus"
SEED = 73
NAME = "Nautilus"
DESCRIPTION = "One great shell winds round the core with its rooms laid open. Fly in at the mouth and through door after door as the rooms close in."
ORIGIN = {
    "maker": "a fallen giant (Garrett, 2026-12-23): a shelled swimmer whose crystals were all taken, its shell left standing",
    "today": "a joust leaves a giant's whole body standing (ECOSYSTEM 26.11), and there is a Big nautilus to hunt",
    "needs": "a nautilus of this size: the Big one has at most ten crystals",
}
TURNS = 1.30
SMALL = 28.0                                     # the tube's radius at the heart
GROWTH = math.log(5.8) / math.tau                # 5.8 times wider each turn
SHORE = 434.0
ROOMS = 18
TILT = W.unit(np.array([0.30, 1.0, 0.18]))
TX, TZ = W.tangent_pair(TILT)


def radius(a):
    return SMALL * math.exp(GROWTH * a)


def inner(a):
    """The coil's inside edge: along the core's shore for a turn, then resting just off the turn before."""
    if a > math.tau:
        return inner(a - math.tau) + 2 * radius(a - math.tau) + 14
    t = min(1, max(0, a / math.tau * 2 - 1))
    return SHORE + (2 * SMALL + 14) * t * t * (3 - 2 * t)


def centre(a):
    out = TX * math.cos(a) + TZ * math.sin(a)
    return out * (inner(a) + radius(a)), out, inner(a) + radius(a)


def tube(a, q, k=1.0):
    c, out, _R = centre(a)
    r = radius(a) * k
    return c + out * r * math.cos(q) + TILT * 1.16 * r * math.sin(q)


def opened(room):
    return room > 3 and room % 3 != 0


def room_colours():
    """Rooms from the largest down, each to the team that has least shell so far and is not next door."""
    area = []
    for r in range(ROOMS):
        a = (r + 0.5) * TURNS * math.tau / ROOMS
        area.append(centre(a)[2] * radius(a) * (0.63 if opened(r) else 1.0))
    dom, have = [0] * ROOMS, {t: 0.0 for t in W.TEAMS}
    for r in range(ROOMS - 1, -1, -1):
        dom[r] = min((t for t in W.TEAMS if r == ROOMS - 1 or t != dom[r + 1]), key=lambda t: have[t])
        have[dom[r]] += area[r]
    return dom


def shell(w):
    colour = room_colours()
    end = TURNS * math.tau
    w.part = "shell"
    a = 0.0
    while a < end:
        _c, _o, R = centre(a)
        room = int(a / end * ROOMS)
        around = int(15 * (radius(room * end / ROOMS) / SMALL) ** 0.5) // 2 * 2
        da = 0.86 * math.tau * radius(a) / around / R
        frac = a / end * ROOMS - room
        dom = colour[room]
        for i in range(around):
            q = (i + 0.5) * math.tau / around
            if opened(room) and math.sin(q) > 0.30 and 0.12 < frac < 0.90:
                continue                                       # the lost roof
            flame = frac < 0.16 + 0.30 * max(0, math.cos(q)) * (0.6 + 0.4 * math.sin(i * 2.4))
            p, n = tube(a, q), tube(a, q, 1.02) - tube(a, q)
            along = tube(a + 0.01, q) - tube(a - 0.01, q)
            wide = np.linalg.norm(tube(a, q + math.pi / around) - tube(a, q - math.pi / around))
            w.plate(p, n, along, (wide * 0.84, 2.6, np.linalg.norm(tube(a + da / 2, q) - tube(a - da / 2, q)) * 0.86),
                    W.BLUE if flame else dom)
        a += da
    w.part = "wall"
    for room in range(1, ROOMS):
        a = room * end / ROOMS
        c, out, R = centre(a)
        along = W.unit(centre(a + 0.01)[0] - centre(a - 0.01)[0])
        for ring, (k, share) in enumerate(((0.80, 0.24), (0.55, 0.20))):
            n = (18 - ring * 6) * (1 if radius(a) < 110 else 2)
            for i in range(n):
                q = (i + 0.5 * ring) * math.tau / n
                r = np.linalg.norm(tube(a, q) - c)
                bow = along * -0.22 * r * (1 - k * k)
                p = tube(a, q, k) + bow
                rad = W.unit(tube(a, q) - c)
                w.plate(p, W.unit(along + rad * 0.35 * k), np.cross(along, rad), (r * share, 2.2, r * k * math.tau / n * 0.80),
                        next(t for t in W.TEAMS if t not in colour[room - 1:room + 1]))
        # the door's rim, a line of small neutral prisms
        rr = 0.40 * radius(a)
        w.ring(c - along * 0.18 * rr / 0.40, along, rr, 4, 4, max(10, int(rr / 3.2)), W.BLUE)
        # ground: on the shell's outside, on the room's floor, and hanging in the roof
        mid = a - 0.5 * end / ROOMS
        for q, k, kind in ((0.0, 1.05, W.BED), (0.9, 1.05, W.BED), (-0.9, 1.05, W.BED), (-1.57, 1.05, W.WATER), (2.6, 0.92, W.BASKET)):
            p = tube(mid, q, k)
            up = W.unit(tube(mid, q) - centre(mid)[0]) * (1 if k > 1 else -1)
            w.sow(p, up, kind)
    # the mouth: a flared lip
    w.part = "mouth"
    a = end
    along = W.unit(centre(a)[0] - centre(a - 0.02)[0])
    for g in range(4):
        n = 60
        for i in range(n):
            q = (i + 0.5) * math.tau / n
            k = 1.0 + 0.02 * (g + 1) ** 1.5
            p = tube(a, q, k) + along * (15 + g * 13)
            r = np.linalg.norm(tube(a, q, k) - centre(a)[0])
            w.plate(p, W.unit(tube(a, q) - centre(a)[0] - along * 9 * g), along, (r * math.tau / n * 0.78, 2.6, 11),
                    W.BLUE if g == 3 else W.TEAMS[(i // 4) % 3])


def ammonite(w, d, dom, spin):
    s = Seat(d * 800, W.unit(np.cross(d, W.tangent_pair(d)[0] * math.cos(spin) + W.tangent_pair(d)[1] * math.sin(spin))), spin)
    w.part = "ammonite"
    for k in range(62):
        a = k * 0.205
        R = 13 * math.exp(0.150 * a)
        r = R * 0.29
        c = s.polar(R, a)
        along = W.unit(s.polar(R * 1.03, a + 0.2) - c)
        n = 6 if k > 24 else 4
        for i in range(n):
            q = i * math.tau / n
            o = W.unit(c - s.o) * math.cos(q) + s.z * math.sin(q)
            w.plate(c + o * r, o, along, (r * math.tau / n * 0.72, 2.2, R * 0.205 * 0.80), dom if k % 5 else W.BLUE)
    e = s.polar(13 * math.exp(0.150 * 62 * 0.205) * 1.34, 62 * 0.205 - 0.9)
    w.sow(e, W.unit(e - s.o), W.CLIMB)
    w.sow(s.o + s.z * 26, s.z, W.CLIMB)
    w.sow(s.o - s.z * 26, -s.z, W.CLIMB)


def build(w):
    shell(w)
    n = 0
    for sign in (1, -1):                                    # three above the shell and three below, clear of its plane
        for k in range(3):
            a = k * math.tau / 3 + (0.5 if sign > 0 else 1.5)
            d = W.unit(TILT * sign * 0.95 + (TX * math.cos(a) + TZ * math.sin(a)) * 0.72)
            ammonite(w, d, W.TEAMS[n % 3], n * 1.3)
            n += 1


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 38, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "mouth": {"pos": [330, 330, -1330], "target": [240, 40, -850], "fov": 62},
    "rooms": {"pos": [900, 640, 500], "target": [480, -20, 330], "fov": 72},
    "side": {"pos": [1500, 260, 300], "target": [300, 60, 60], "fov": 56},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 14, "cap": 22, "sites": W.BED, "scale": 1.2},
    {"species": "Saxifrage", "element": "Space", "count": 14, "cap": 22, "sites": W.BED, "scale": 1.8},
    {"species": "Lantern", "element": "Mass", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.5},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.7},
    {"species": "Reed", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.45},
    {"species": "VeilLantern", "element": "Charge", "count": 14, "cap": 20, "sites": W.BASKET, "scale": 3.0},
    {"species": "Frond", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ammon", "Time"), ("Ammon", "Space"), ("Copepod", "Time"), ("Salp", "Time"), ("Glasscud", "Charge"), ("Lantern", "Mass"),
    ("Ray", "Space"))]
HIVES = []
