"""A dock hidden in a sea cave: five submarines that are open from bow to propeller, sea mines on chains, anchors and brass helmets."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "subpen"
SEED = 229
NAME = "The Secret Dock"
DESCRIPTION = "A dock that is on no map, in a cave with its doors under the sea. Five submarines lie at anchor round the core, each open from its bow to its propeller, so you can fly the whole length inside. Sea mines ride on their chains, anchors hang from the roof, and somebody has left the diving helmets out."
ORIGIN = {
    "maker": "hidden: a crew found the cave, blasted the doors, and told nobody where they kept their boats",
    "today": "danger prisms already punish whoever brushes them; these ones are on chains, and wait",
    "needs": "a mine that drifts on its chain with the wake of whoever passes, and goes off once",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1104.0
AXIS = W.unit(np.array([0.12, 0.96, -0.24]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


BOAT = [(-330, 48), (-250, 74), (-140, 96), (190, 96), (270, 82), (322, 52)]


def boat(w, c, up, go, team):
    """A submarine you can fly through: a round hull open at both ends, a tower with its hatch open, fins, and a propeller with no hub."""
    side = np.cross(up, go)
    port = lambda p: any(np.linalg.norm(p - c - side * e * 96 - go * z - up * 8) < 30 for e in (-1, 1) for z in (-105, -15, 75, 165))
    hatch = lambda p: (p - c) @ up > 70 and abs((p - c) @ go - 30) < 46
    turned(w, c, go, BOAT, lambda t, f: W.BLUE if t > 0.95 or t < 0.05 else team, course=39, pane=43, skip=lambda p: port(p) or hatch(p))
    w.part = "rim"
    for e in (-1, 1):                                          # portholes, each with its rim
        for z in (-105, -15, 75, 165):
            w.ring(c + side * e * 102 + go * z + up * 8, side, 27, 14, 13, 8, W.BLUE, face="axis")
    w.part = "boat"
    for j in range(3):                                         # the tower, longer than it is wide, and open at the top
        h = 112 + 45 * j
        n = 12
        for b in range(n):
            f = math.tau * (b + 0.5) / n
            a, s = math.cos(f), math.sin(f)
            w.plate(c + up * h + go * (30 + a * 74) + side * s * 38, W.unit(go * a * 38 + side * s * 74), up, (31, 9, 41), W.BLUE if j == 2 else team)
    w.rod([c + up * 210 + go * 60, c + up * 330 + go * 60], 11, 11, 38, W.BLUE, normal=go, fill=0.96)      # the periscope looks round
    w.plate(c + up * 334 + go * 74, up, go, (17, 15, 40), W.BLUE)
    for e in (-1, 1):
        w.plate(c + side * e * 142 + go * 205, up, side, (62, 10, 80), team)                                # planes at the bow
        for a in (side, up):
            w.plate(c + a * e * 112 - go * 262, np.cross(a, go), a, (64, 10, 86), team)                     # and fins at the stern
    for b in range(5):                                         # the screw, turned round the way out
        f = math.tau * b / 5
        o = side * math.cos(f) + up * math.sin(f)
        q = np.cross(go, o)
        for j in range(2):
            w.plate(c - go * 352 + o * (84 + 48 * j), W.unit(go + q * 0.8), o, (46 + 12 * j, 10, 45), W.BLUE)
    w.ring(c - go * 352, go, 52, 15, 26, 12, W.BLUE)


def chain(w, a, b, link=52, dom=W.BLUE):
    """A chain from a to b: long links, each a quarter turn from the last."""
    go = W.unit(b - a)
    u, v = W.tangent_pair(go)
    n = max(1, int(np.linalg.norm(b - a) / link))
    for k in range(n):
        o = u if k % 2 else v
        c = a + (b - a) * (k + 0.5) / n
        for e in (-1, 1):
            w.plate(c + o * e * 12, np.cross(o, go), go, (8, 8, link * 0.98), dom)


def mine(w, d, r, team):
    """A sea mine: a ball of plates with horns all over it, on a chain from the bed."""
    c, R = d * r, 66
    turned(w, c - d * R, d, [(R - R * math.cos(t), max(9, R * math.sin(t))) for t in np.linspace(0.12, math.pi - 0.12, 14)], lambda t, f: team, course=31, pane=35)
    for o in W.fibonacci(16):
        w.add(c + o * (R + 23), W.frame(o, W.tangent_pair(o)[0]), (13, 13, 30), W.BLUE, W.DANGER)
    chain(w, d * 452, d * (r - R - 22))


def anchor(w, d, r, face, team):
    """An anchor hung by its ring from the roof. r is how far out its crown is."""
    side = np.cross(d, face)
    foot = d * r
    w.rod([foot, foot + d * 270], 30, 26, 54, team, normal=face, fill=0.94)
    w.ring(foot + d * 308, face, 34, 14, 14, 10, team)
    w.rod([foot + d * 238 - side * 98, foot + d * 238 + side * 98], 24, 21, 49, W.BLUE, normal=face, fill=0.94)
    for e in (-1, 1):
        P = [foot + side * e * math.sin(t) * 165 + d * (165 - 165 * math.cos(t) - 8) for t in np.linspace(0.10, 1.12, 24)]
        w.rod(P, 34, 27, 46, team, normal=face, fill=0.94)
        tip, last = P[-1], W.unit(P[-1] - P[-4])
        inward = np.cross(face, last) * -e
        for j in range(3):                                     # the fluke, broad then pointed
            w.plate(tip + last * (6 + 20 * j) + inward * 16, inward, last, (78 - 26 * j, 12, 19), team)
    if (r + 350) < WALL - 30:
        chain(w, foot + d * 344, d * (WALL - 6))


def lamp(w, d, team):
    """A dock lamp under its shade, on a rod from the roof."""
    turned(w, d * 905, d, [(0, 74), (52, 34), (66, 16)], lambda t, f: team, course=30, pane=38)
    w.add(d * 900, W.frame(d, W.tangent_pair(d)[0]), (30, 30, 34), W.BLUE, W.SHIELDED)
    w.rod([d * 980, d * (WALL - 6)], 10, 10, 58, W.BLUE, normal=W.tangent_pair(d)[0], fill=0.95)


def helmet(w, d, face, team):
    """A diver's helmet on the floor: fly in at the front window and look out at the sides."""
    side = np.cross(d, face)
    c, R = d * 580, 112
    port = lambda p: any((W.unit(p - c) @ o) > k for o, k in ((face, 0.80), (side, 0.90), (-side, 0.90), (d, 0.95)))
    turned(w, c - d * R, d, [(R - R * math.cos(t), R * math.sin(t)) for t in np.linspace(0.62, math.pi - 0.1, 14)], lambda t, f: team, course=33, pane=36, skip=port)
    w.part = "rim"
    w.ring(c + face * 82, face, 70, 24, 20, 12, W.BLUE)
    for e in (-1, 1):
        w.ring(c + side * e * 102, side, 48, 20, 17, 9, W.BLUE)
        w.plate(c + side * e * 108, side, d, (8, 8, 78), W.BLUE)
        w.plate(c + side * e * 108, side, face, (8, 8, 78), W.BLUE)
    w.part = "helmet"
    w.ring(c - d * 104, d, 92, 34, 14, 12, W.BLUE, face="out")
    w.ring(c - d * 122, d, 128, 62, 11, 14, team, face="axis")
    for b in range(8):                                         # the bolts that hold it to the suit
        f = math.tau * (b + 0.5) / 8
        w.add(c - d * 108 + (side * math.cos(f) + face * math.sin(f)) * 128, W.frame(d, face), (15, 15, 13), W.BLUE, W.SHIELDED)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


BOATS = [(at(0.05, 0.4), 0.5), (at(0.10, 2.5), 1.9), (at(-0.12, 4.5), 1.0), (at(1.35, 1.0), 0.2), (at(-1.30, 5.6), 1.2)]
BOATS = [(d, line(d, f)) for d, f in BOATS]
_hull = np.array([d * 800 + go * z for d, go in BOATS for z in np.linspace(-370, 340, 15)])
_hull = _hull / np.linalg.norm(_hull, axis=1)[:, None]
clear_of = lambda d, a: math.acos(float(np.clip((_hull @ d).max(), -1, 1))) > a
MOUTHS = [(d, 0.21) for d in choose(5, 0.95, lambda d: clear_of(d, 0.26))]
off = lambda d, a: all(angle(d, m) > r + a for m, r in MOUTHS)
ANCHORS = choose(9, 0.50, lambda d: clear_of(d, 0.32) and off(d, 0.10))
HELMETS = choose(7, 0.75, lambda d: True, 400)
MINES = choose(16, 0.40, lambda d: clear_of(d, 0.27) and all(angle(d, h) > 0.34 for h in HELMETS) and all(angle(d, a) > 0.24 for a in ANCHORS), 1200)

LAMPS = choose(22, 0.36, lambda d: clear_of(d, 0.20) and off(d, 0.09) and all(angle(d, a) > 0.24 for a in ANCHORS), 1500)


def build(w):
    w.part = "boat"
    for d, go in BOATS:
        boat(w, d * 800, d, go, GOLD)
    w.part = "anchor"
    for i, d in enumerate(ANCHORS):
        anchor(w, d, 690 + 30 * (i % 3), line(d, i * 1.7), JADE)
    w.part = "helmet"
    for i, d in enumerate(HELMETS):
        helmet(w, d, line(d, i * 2.3), JADE if i % 2 else GOLD)
    w.part = "mine"
    for i, d in enumerate(MINES):
        mine(w, d, 640 + 75 * (i % 4), RUBY)
    w.part = "lamp"
    for i, d in enumerate(LAMPS):
        lamp(w, d, W.TEAMS[i % 3])
    w.part = "mouth"
    for m, a in MOUTHS:                                        # doors on the sea, with a coloured lamp at every fourth stone
        n = int(math.tau * math.sin(a) * WALL / 58)
        for k in range(n):
            d = W.unit(m * math.cos(a) + line(m, math.tau * k / n) * math.sin(a))
            w.plate(d * (WALL - 6), d, d - m * math.cos(a), (51, 40, 70), RUBY if k % 4 == 0 else W.BLUE)
    w.part = "rock"
    rows = 46
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 92)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not off(d, 0.07):
                continue
            rough = 9 * math.sin(7 * d[0] + 3 * d[1]) + 8 * math.sin(9 * d[1] - 5 * d[2])
            w.plate(d * (WALL + 16 + rough), d, W.unit(np.cross(AXIS, d)), (66, 12, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE)
    w.part = "water"                                           # the water in the dock, in rings where the chains go down
    for d in W.fibonacci(900):
        near = min(MINES + HELMETS, key=lambda m: -(m @ d))
        a = angle(d, near)
        o = W.unit(near - d * (near @ d)) if a > 0.01 else W.tangent_pair(d)[0]
        w.plate(d * (434 + 5 * math.sin(a * 42)), W.unit(d + o * 0.12 * math.cos(a * 42)), o, (45, 7, 45), W.BLUE)
    taken = HELMETS + MINES
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in taken) > 0.16 and min(angle(d, f) for f in HELMETS) > 0.36]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 90)):
        w.sow(clear[j] * 443, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(260) if off(x, 0.1) and all(angle(x, p) > 0.14 for p in ANCHORS + LAMPS)][:44]:
        w.sow(d * (WALL - 22), -d, W.WATER)
    Q.first(w, "rim")                                        # windows before the plates they are set in
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_d, _go = BOATS[0]
_s = np.cross(_d, _go)
_a = ANCHORS[2]
_h = HELMETS[3]
SHOTS = {
    "whole": eye(at(0.75, 1.5) * 1070, at(0.0, 0.9) * 420, None, 96),
    "boat": eye(_d * 860 + _s * 300 + _go * 300, _d * 820 - _go * 40, _d, 88),
    "inside": eye(_d * 800 + _go * 300, _d * 800 - _go * 200, _d, 92),
    "anchor": eye(_a * 830 + line(_a, 2 * 1.7) * 390, _a * 850, _a, 80),
    "helmet": eye(_h * 640 + line(_h, 3 * 2.3) * 270 - line(_h, 3 * 2.3 + 1.57) * 130, _h * 590, _h, 78),
}
PARTS = {"nucleus": "Divingbell", "cytoplasm": ("Roost", "layers"), "sky": "Portholes"}
FLORA = [
    {"species": "TubeWorm", "element": "Charge", "count": 8, "cap": 11, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 11, "sites": W.LEDGE, "scale": 1.3},
    {"species": "GhostBells", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 1.2},
    {"species": "RootCurtain", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("CaveFish", "Time"), ("CaveFish", "Space"), ("Crayfish", "Mass"), ("Copepod", "Charge"), ("SeaSpider", "Space"))]
HIVES = []
