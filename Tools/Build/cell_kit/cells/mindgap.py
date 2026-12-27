"""The place where one nerve stops and the next begins. They never touch: a thought has to jump.

Two bowls face each other across the core with a thin slot between them, open all the way round. The upper one is the end of a nerve,
full of hollow bubbles; along its floor some have burst through and are pouring grains into the slot. The lower one is the next nerve,
and its face is set with five-sided gates that open when a grain lands. Posts stand across the slot and hold the two faces apart.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mindgap"
SEED = 739
NAME = "Mind the Gap"
DESCRIPTION = "Two nerves that never touch, and the thin slot a thought has to jump. Race round the slot between the posts, climb through a burst bubble into the room above, or drop through a gate into the one below."
ORIGIN = {
    "maker": "two nerve cells of something enormous, which grew towards each other and stopped just short",
    "today": "The Horsefly and Nerves show nerves whole; nothing in the game passes a grain from one body to another",
    "needs": "bubbles that burst through when a vessel flies past, and gates that open for whichever team's grains reach them",
}
SENDS, HEARS, GRAIN = W.TEAMS
F = W.frame([0.24, 0.93, 0.28], [0.90, -0.30, 0.31])
SLOT = 92.0                                                      # half the height of the slot
WIDE = 930.0
BURST = [(1.9 * i, (610, 800, 690, 860)[i % 4]) for i in range(13)]       # where a bubble has opened: turn, distance out
GATE = 27


def at(r, a, z):
    return F @ np.array([r * math.cos(a), r * math.sin(a), z])


def middle(r, a):
    """The slot is not flat: it rides up and down twice in a turn, more the further out."""
    return 105 * math.sin(2 * a) * (r / WIDE) ** 2


def face(r, a, s):
    """Height of the upper face (s = 1) or the lower one: a slot, opening into a dome where the core sits."""
    dome = math.sqrt(max(0.0, 548 ** 2 - r * r))
    return middle(r, a) + s * math.hypot(SLOT, dome)


def bare(p, places, reach):
    return all(np.linalg.norm(p - q) > reach for q in places)


def sheet(w, s, dom, holes):
    """One face, ring on ring, turned a little each time like bricks in a dome."""
    w.part = "upper face" if s > 0 else "lower face"
    r, k = 95.0, 0
    while r < WIDE + 20:
        slope = abs(face(r + 4, 0.0, s) - face(r - 4, 0.0, s)) / 8
        step = 56 / math.hypot(1, slope)
        n = max(6, round(math.tau * r / 60))
        for j in range(n):
            a = math.tau * (j + 0.5 * (k % 2)) / n
            p = at(r, a, face(r, a, s))
            if not bare(p, holes, 74):
                continue
            out = at(r + 3, a, face(r + 3, a, s)) - at(r - 3, a, face(r - 3, a, s))
            round_ = at(r, a + 0.004, face(r, a + 0.004, s)) - at(r, a - 0.004, face(r, a - 0.004, s))
            w.plate(p, np.cross(out, round_), out, (math.tau * r / n * 0.90, 6, 50), dom)
        r += max(17.0, step)
        k += 1


UPPER = [(948, 104), (1002, 190), (1006, 290), (950, 420), (850, 545), (715, 670), (560, 780), (410, 875), (285, 955), (200, 1030), (168, 1130)]
LOWER = [(948, -104), (985, -165), (960, -250), (860, -345), (720, -420), (580, -490), (465, -580), (400, -690), (385, -810), (410, -930), (455, -1040)]


def skin(w, s, dom, windows):
    """The outside of a bowl: hoops and panels, with tall windows left out so the inside shows."""
    P = W.resample(np.array([(r, 0.0, z) for r, z in (UPPER if s > 0 else LOWER)]), 62)
    for i in range(len(P) - 1):
        (r0, _, z0), (r1, _, z1) = P[i], P[i + 1]
        r, z = (r0 + r1) / 2, (z0 + z1) / 2
        n = max(12, round(math.tau * r / 64))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            lift = middle(WIDE, a) * max(0.0, 1 - i / 6)
            turn = (a * windows / math.tau + 0.05 * i) % 1
            open_ = 1 < i < len(P) - 3 and turn < 0.56
            if open_ and i % 3 != 2:
                continue
            go = at(r1, a, z1) - at(r0, a, z0)
            n_ = np.cross(at(1, a + math.pi / 2, 0), go)
            w.part = "hoop" if open_ else "skin"
            w.plate(at(r, a, z + lift), n_, go, (math.tau * r / n * 0.91, 7, np.linalg.norm(go) * (0.34 if open_ else 0.90)), W.BLUE if open_ else dom)


def bubble(w, c, r, mouth=None):
    """A hollow ball of plates. With a mouth, the plates round it are left off and a pale lip put there."""
    n = round(12.6 * r * r / 1250)
    for g in W.fibonacci(n):
        g = F @ g
        if mouth is not None and g @ mouth > 0.52:
            continue
        w.plate(c + g * r, g, np.cross(g, F[:, 2] + 0.01 * F[:, 0]), (30, 9, 32), GRAIN)
    if mouth is not None:
        w.ring(c + mouth * r * 0.62, mouth, r * 0.84, 24, 7, 12, W.BLUE)


def bubbles(w):
    rng = np.random.default_rng(SEED)
    w.part = "burst"
    for a, r in BURST:
        up = -W.unit(at(0, 0, 1))
        bubble(w, at(r, a, face(r, a, 1) + 50), 82, up)
    w.part = "bubble"
    kept = [(at(r, a, face(r, a, 1) + 50), 82) for a, r in BURST]
    for _ in range(9000):
        if len(kept) >= 13 + 52:
            break
        size = float(rng.uniform(46, 78))
        z, r, a = rng.uniform(240, 930), rng.uniform(0, 860), rng.uniform(0, math.tau)
        c = at(r, a, z)
        roof = float(np.interp(z, [q[1] for q in UPPER], [q[0] for q in UPPER]))
        if r > roof - size - 50 or z < face(r, a, 1) + size + 34 or np.linalg.norm(c) < 560 + size:
            continue
        if any(np.linalg.norm(c - q) < size + m + 52 for q, m in kept):
            continue
        bubble(w, c, size)
        kept.append((c, size))
        if len(kept) % 3 == 0:
            g = W.unit(c)
            w.sow(c + g * (size + 7), g, W.BASKET)


def gates():
    """Places on the lower face for the gates, evenly out from the core."""
    out = []
    for i in range(GATE):
        r = math.sqrt(590 ** 2 + (880 ** 2 - 590 ** 2) * (i + 0.5) / GATE)
        out.append((r, i * 2.39996))
    return out


def gate(w, r, a, k):
    """Five tall leaves round a hole, standing through the face, leaning open at the top."""
    c = at(r, a, face(r, a, -1))
    up = F[:, 2]
    x, y = F[:, 0], F[:, 1]
    w.part = "gate"
    for i in range(5):
        e = math.tau * i / 5 + k
        o = x * math.cos(e) + y * math.sin(e)
        side = np.cross(up, o)
        w.plate(c + o * 52 + up * 10, o - up * 0.22, up + o * 0.22, (45, 9, 88), HEARS)
        w.plate(c + o * 40 - up * 62, o + up * 0.16, up - o * 0.16, (34, 8, 50), HEARS)
        w.plate(c + o * 70 + up * 60, o - up * 0.9, side, (15, 8, 40), W.BLUE)


def grains(w):
    """Spilling out of every burst bubble and spreading as they cross."""
    rng = np.random.default_rng(SEED + 2)
    w.part = "grain"
    for a, r in BURST:
        for k in range(26):
            q = (k + 0.5) / 26
            b, f = rng.uniform(0, math.tau), (22 + 105 * q) * math.sqrt(rng.uniform(0.1, 1))
            x, y = r * math.cos(a) + f * math.cos(b), r * math.sin(a) + f * math.sin(b)
            rr, aa = math.hypot(x, y), math.atan2(y, x)
            if rr < 560:
                continue
            z = face(rr, aa, 1) * (1 - q) + face(rr, aa, -1) * q
            p = at(rr, aa, z * 0.86 + middle(rr, aa) * 0.14)
            g = W.unit(rng.normal(size=3))
            u, _ = W.tangent_pair(g)
            w.plate(p, g, u, (20, 13, 20), GRAIN)


def posts(w):
    """What holds the two faces apart: a strand from each side, hooked together in the middle."""
    w.part = "post"
    for i in range(44):
        a = math.tau * i / 44
        r = 905 if i % 2 else 780
        if any(np.linalg.norm(at(r, a, 0) - at(q, b, 0)) < 118 for b, q in BURST) or any(np.linalg.norm(at(r, a, 0) - at(q, b, 0)) < 100 for q, b in gates()):
            continue
        for s, dom in ((1, SENDS), (-1, HEARS)):
            pts = [at(r + 13 * math.sin(q * 4) * s, a + 0.014 * s * math.cos(q * 4), face(r, a, s) * (1 - q) + face(r, a, -s) * q) for q in np.linspace(0.05, 0.60, 7)]
            w.rod(pts, 14, 12, 30, dom)
        w.part = "post"


def stacks(w):
    """Below, in the nerve that listens: flat sacs one under another, each a dish with its middle open."""
    w.part = "sac"
    for k, (z, r0, r1) in enumerate(((-455, 330, 540), (-560, 250, 420), (-660, 170, 345), (-760, 150, 325), (-860, 150, 320))):
        for r in np.arange(r0 + 28, r1, 56):
            if math.hypot(r, z) < 545:
                continue
            n = round(math.tau * r / 66)
            for j in range(n):
                a = math.tau * (j + 0.5 * (int(r) % 2)) / n
                if (a / math.tau * 3 + 0.21 * k) % 1 < 0.24:      # a way down through each one, a turn on from the last
                    continue
                o = at(1, a, 0)
                w.plate(at(r, a, z + 22 * math.sin(3 * a + k)), F[:, 2] + o * 0.24, o, (math.tau * r / n * 0.90, 8, 50), HEARS if k % 2 == 0 else W.BLUE)
                if j % 9 == 4:
                    w.sow(at(r, a, z + 12 + 22 * math.sin(3 * a + k)), F[:, 2], (W.WATER, W.BED)[k % 2])


def rails(w):
    """Three rails wound down the neck of the nerve that speaks, for hauling bubbles in."""
    w.part = "rail"
    for i in range(3):
        pts = [at(118 + 300 * q ** 2.2, math.tau * i / 3 + 3.4 * q, 1120 - 470 * q) for q in np.linspace(0, 1, 34)]
        w.rod(pts, 18, 12, 40, SENDS)
        w.sow(pts[-1], F[:, 2], W.CLIMB)


def beds(w):
    for i in range(40):
        a, r = i * 2.39996, 575 + 330 * math.sqrt((i + 0.5) / 40)
        for s in (-1, 1):
            p = at(r, a, face(r, a, s) + s * 5)
            if bare(p, [at(q, b, face(q, b, s)) for b, q in BURST] + [at(q, b, face(q, b, s)) for q, b in gates()], 125):
                w.sow(p, F[:, 2] * s, W.LEDGE if i % 2 else W.CLIMB)


def build(w):
    posts(w)
    sheet(w, 1, SENDS, [at(r, a, face(r, a, 1)) for a, r in BURST])
    sheet(w, -1, HEARS, [at(r, a, face(r, a, -1)) for r, a in gates()])
    for k, (r, a) in enumerate(gates()):
        gate(w, r, a, k)
    bubbles(w)
    grains(w)
    skin(w, 1, SENDS, 7)
    skin(w, -1, HEARS, 6)
    stacks(w)
    rails(w)
    beds(w)
    land.first(w, "gate", "burst", "post")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return dict(s, up=(F[:, 2] if up is None else up).round(3).tolist())


SHOTS = {
    "whole": eye(at(1165, 0.75, 120), at(0, 0, 40), 100),
    "slot": eye(at(850, 0.2, middle(850, 0.2)), at(800, 1.0, middle(800, 1.0)), 96),
    "bubbles": eye(at(660, 1.3, 400), at(330, 3.4, 640), 98),
    "gates": eye(at(600, 3.5, middle(600, 3.5) + 40), at(760, 4.1, middle(760, 4.1) - 95), 96),
    "below": eye(at(60, 0.4, -980), at(120, 2.0, -500), 98, F[:, 0]),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Headoffice", "cytoplasm": ("Spore", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Spore", "Mass"), ("Glasscud", "Time"), ("Isopod", "Mass"), ("Wisp", "Space"))]
HIVES = []
