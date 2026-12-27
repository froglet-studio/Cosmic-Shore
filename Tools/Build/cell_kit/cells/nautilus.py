"""One great empty shell with the core in its navel, cut open along one side so its rooms show, and six small ammonites.

The tube widens nearly five-fold from its heart to its mouth, and each wall between two rooms has a round door where the animal's
own thread ran. Two rooms in three have lost their roof on the same side, as a shell sawn through to see the rooms has.
The shell is pale and its flames carry the colours, wide on the back and gone at the navel, as a real one's are. It lies on a
bed of scallops, and the air it still holds leaves its rooms in strings of bubbles.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import Seat

KEY = "nautilus"
SEED = 73
NAME = "Nautilus"
DESCRIPTION = "One great shell winds round the core with its rooms laid open. Fly in at the mouth and through door after door as the rooms close in, or skim the bed of scallops below it."
ORIGIN = {
    "maker": "a fallen giant (Garrett, 2026-12-23): a shelled swimmer whose crystals were all taken, its shell left standing",
    "today": "a joust leaves a giant's whole body standing (ECOSYSTEM 26.11), and there is a Big nautilus to hunt",
    "needs": "a nautilus of this size: the Big one has at most ten crystals",
}
TURNS = 0.97                                     # a hair short of a whorl, so the mouth opens right beside the heart
SMALL = 62.0                                     # the tube's radius at the heart
GROWTH = math.log(5.0) / math.tau                # five times wider each turn: stout all the way round, never a thread
SHORE = 434.0
ROOMS = 18
TILT = W.unit(np.array([0.30, 1.0, 0.18]))
TX, TZ = W.tangent_pair(TILT)


def radius(a):
    return SMALL * math.exp(GROWTH * a)


def inner(a):
    """The coil's inside edge: along the core's shore, all the way round."""
    return SHORE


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
        around = int(min(48, 7 + 0.19 * radius(room * end / ROOMS))) // 2 * 2
        da = 0.86 * math.tau * radius(a) / around / R
        frac = a / end * ROOMS - room
        dom = colour[room]
        for i in range(around):
            q = (i + 0.5) * math.tau / around
            if opened(room) and math.sin(q) > 0.30 and 0.12 < frac < 0.90:
                continue                                       # the lost roof
            back = math.cos(q)                                  # 1 on the back, -1 at the navel
            wave = (a * 3.8 + 0.16 * math.sin(3 * q + a) + 0.30 * abs(math.sin(q))) % 1
            flame = wave < 0.44 + 0.34 * back and back > -0.78
            p, n = tube(a, q), tube(a, q, 1.02) - tube(a, q)
            along = tube(a + 0.01, q) - tube(a - 0.01, q)
            wide = np.linalg.norm(tube(a, q + math.pi / around) - tube(a, q - math.pi / around))
            w.plate(p, n, along, (wide * 0.84, 2.6, np.linalg.norm(tube(a + da / 2, q) - tube(a - da / 2, q)) * 0.86),
                    W.TEAMS[int(a * 3.8 + 0.16 * math.sin(3 * q + a) + 0.30 * abs(math.sin(q))) % 3] if flame else W.BLUE)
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


def thread(w):
    """What is left of the animal's own thread: a beaded cord hung from door to door, broken in places."""
    w.part = "thread"
    end = TURNS * math.tau
    n = 170
    for k in range(n):
        if k % 23 > 15:
            continue
        a, b = (0.4 + (k + x) / n * (end - 0.5) for x in (0.1, 0.8))
        p, q = (centre(x)[0] - centre(x)[1] * radius(x) * (0.10 + 0.05 * math.sin(k * 0.8)) for x in (a, b))
        g = 2.4 + 0.02 * radius(a)
        w.plate((p + q) / 2, centre(a)[1], q - p, (g * 1.6, g, np.linalg.norm(q - p)), W.TEAMS[k // 23 % 3])


def ammonite(w, d, dom, spin):
    s = Seat(d * 800, W.unit(np.cross(d, W.tangent_pair(d)[0] * math.cos(spin) + W.tangent_pair(d)[1] * math.sin(spin))), spin)
    w.part = "ammonite"
    for k in range(62):
        a = k * 0.205
        R = 13 * math.exp(0.150 * a)
        r = R * 0.29
        c = s.polar(R, a)
        along = W.unit(s.polar(R * 1.03, a + 0.2) - c)
        n = 5 if k > 34 else 4
        for i in range(n):
            q = i * math.tau / n
            o = W.unit(c - s.o) * math.cos(q) + s.z * math.sin(q)
            w.plate(c + o * r, o, along, (r * math.tau / n * 0.72, 2.2, R * 0.205 * 0.80), dom if k % 5 else W.BLUE)
    e = s.polar(13 * math.exp(0.150 * 62 * 0.205) * 1.34, 62 * 0.205 - 0.9)
    w.sow(e, W.unit(e - s.o), W.CLIMB)
    w.sow(s.o + s.z * 26, s.z, W.CLIMB)
    w.sow(s.o - s.z * 26, -s.z, W.CLIMB)


def scallops(w, rng):
    """The bed: scallops lying open on the core, each a fan of ribs with a scalloped edge, of every size."""
    room = D.Room(w)
    for n, d in enumerate(D.scatter(rng, 88, 0.19)):
        r = rng.uniform(24, 58)
        if not room.free(d * 436, 0.8 * r):
            continue
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        x, y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        dom = W.TEAMS[n % 3]
        ribs = 9 if r > 40 else 7
        at = lambda s, q: W.unit(d * 432 + (x * math.sin(q) + y * math.cos(q)) * r * s - y * r * 0.4) * (424 + 0.34 * r * math.sin(math.pi * min(1, s * 0.92)) + 5)
        w.part = "scallop"
        for k in range(ribs):
            q = (k - (ribs - 1) / 2) * 2.15 / (ribs - 1)
            for j in range(3):
                lo, hi = at(0.16 + 0.28 * j, q), at(0.42 + 0.28 * j, q)
                mid = (lo + hi) / 2
                w.plate(mid, W.unit(mid), hi - lo, (r * (0.30 + 0.28 * j) * 2.15 / ribs * 0.86, 2.4, np.linalg.norm(hi - lo) * 0.86), W.BLUE if (j + k) % 3 == 1 else dom)
        w.part = "scallop hinge"
        w.plate(at(0.02, 0), d, x, (r * 0.16, 3, r * 0.62), W.BLUE)
        if n % 4 == 0:
            w.sow(W.unit(d * 430 - y * r * 0.9) * 426, d, W.LEDGE)


def turrets(w, rng):
    """Turret shells standing in the bed with their points up, off the great shell's plane: towers to weave between."""
    room = D.Room(w)
    n = 0
    for d in D.scatter(rng, 60, 0.30, ok=lambda d: abs(d @ TILT) > 0.42):
        H = rng.uniform(130, 330)
        if not all(room.free(d * (430 + H * t), 30 + 46 * (1 - t)) for t in (0.15, 0.5, 1.0)):
            continue
        axis = W.unit(d + 0.30 * W.tangent_pair(d)[0] * math.sin(n * 2.4) + 0.30 * W.tangent_pair(d)[1] * math.cos(n * 1.9))
        s = Seat(d * 432, axis, n)
        whorls = 5 + int(H / 48)
        foot = 0.17 * H + 8
        w.part = "turret"
        a, t = 0.0, 0.0
        while t < 0.97:
            r = foot * (1 - t) ** 1.15 + 3
            band = H / whorls * (1 - 0.72 * t)                       # whorls get shorter to the point
            step = min(0.9, 15 / r)
            z = lambda x: H * (1 - (1 - x) ** 1.45)
            t2 = t + step / math.tau / whorls
            p, q = s.polar(r + foot * 0.10, a, z(t) + 8), s.polar(r + foot * 0.10 * (1 - t2), a + step, z(min(1, t2)) + 8)
            out = W.unit((p + q) / 2 - s.p(0, 0, (z(t) + z(min(1, t2))) / 2 + 8))
            w.plate((p + q) / 2, W.unit(out + axis * 0.35), q - p, (band * 0.80, 2.6, np.linalg.norm(q - p) * 0.86), W.TEAMS[n % 3] if int(a * 1.6) % 3 else W.BLUE)
            a, t = a + step, t2
        w.sow(s.p(0, 0, H + 22), axis, W.CLIMB)
        room.see()
        n += 1
        if n == 16:
            break


def bubbles(w, rng):
    """Air from the opened rooms, in strings that widen as they rise; a bubble is two crossed rings of panes."""
    room = D.Room(w)
    w.part = "bubble"
    for i in range(17):
        a = rng.uniform(0.25, 1.0) * TURNS * math.tau
        c, out, R = centre(a)
        way = W.unit(TILT * (1 if i % 5 else -1) + out * rng.uniform(-0.5, 0.7))
        p = c + way * radius(a) * 1.35
        for k in range(int(rng.integers(5, 10))):
            g = 5 + 1.7 * k * rng.uniform(0.7, 1.2)
            p = p + W.unit(way + 0.35 * rng.normal(size=3)) * (34 + 2.2 * g)
            if not (460 < np.linalg.norm(p) < 1140 and room.free(p, g + 8)):
                continue
            ax = W.unit(rng.normal(size=3))
            for b in (ax, W.tangent_pair(ax)[0]) if g > 10 else (ax,):
                w.ring(p, b, g if b is ax else g * 0.72, 3.2 if g < 12 else 4.6, 1.6, 6 if g < 12 else 8, W.TEAMS[i % 3] if k % 3 == 0 else W.BLUE)


def build(w):
    shell(w)
    thread(w)
    n = 0
    for sign in (1, -1):                                    # three above the shell and three below, clear of its plane
        for k in range(3):
            a = k * math.tau / 3 + (0.5 if sign > 0 else 1.5)
            d = W.unit(TILT * sign * 0.95 + (TX * math.cos(a) + TZ * math.sin(a)) * 0.72)
            ammonite(w, d, W.TEAMS[n % 3], n * 1.3)
            n += 1
    rng = np.random.default_rng(SEED)
    turrets(w, rng)
    scallops(w, rng)
    bubbles(w, rng)
    pearl, other, flame = W.TEAMS                           # rust flames on a pale shell, pearl rooms inside it, and its smaller cousins in one colour
    D.paint(w, shell=flame, thread=flame, wall=pearl, bubble=pearl, mouth=other, ammonite=other, turret=other, scallop=other)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 42, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 62},
    "mouth": {"pos": [261, 229, -824], "target": [590, -110, -374], "fov": 70},
    "rooms": {"pos": [603, -119, -343], "target": [605, -208, 149], "fov": 84},
    "roof": {"pos": [149, 193, 760], "target": [-194, -40, 546], "fov": 74},
    "bed": {"pos": [150, 760, 260], "target": [-420, 330, -260], "fov": 80},
}
PARTS = {"nucleus": "Snailhouse", "membrane": "Nestingdolls", "cytoplasm": ("Seabed", "streams"), "sky": "Slowcoaches"}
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
