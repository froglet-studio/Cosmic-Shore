"""A zoetrope as big as a world: a galloping horse in twelve moments, drawn nose to tail on a strip bent round the core.

Nothing here moves. Fly along the ring at a steady speed and the horse does: each one you pass is a twelfth of a stride later than the
last. A bird beats its wings round the ring above, and a hare runs round the one below, the other way.
"""
import math

import numpy as np

import bodies as B
import room
import world as W

KEY = "zoetrope"
SEED = 271
NAME = "Twelve Moments"
DESCRIPTION = "One horse, one stride, twelve moments of it in a ring. Fly along beside them at a steady speed and the horse gallops. Above it a bird beats its wings, and below it a hare is running the other way."
PARTS = {"nucleus": "Zoetrope", "membrane": "Clockwork", "cytoplasm": ("Gallop", "disc"), "sky": "Merrygorounds"}
ORIGIN = {
    "maker": "a horse, a bird and a hare that crossed this cell once, each leaving itself behind twelve times in one stride",
    "today": "a trail remembers where a creature went",
    "needs": "a trail that remembers how: a creature that leaves its whole shape behind at every step, so that whoever flies the trail sees it move",
}
Y = W.unit(np.array([0.16, 0.97, 0.14]))
X, Z = W.tangent_pair(Y)
BIRD, HARE, HORSE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
N = 12


def smooth(t):
    return t * t * (3 - 2 * t)


def foot(p, reach, lift, duty):
    """Where a foot is, ahead and up, at phase p of the stride: on the ground going back, then folded up and swung forward."""
    p %= 1.0
    if p < duty:
        return reach * (1 - 2 * p / duty), 0.0
    t = (p - duty) / (1 - duty)
    return -reach + 2 * reach * smooth(t), lift * math.sin(math.pi * t) ** 0.8


def joint(a, b, l1, l2, bend):
    """The knee between a and b (points ahead, up). `bend` 1 puts it in front."""
    d = b - a
    L = min(np.linalg.norm(d), (l1 + l2) * 0.995)
    d = d / np.linalg.norm(d)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    n = np.array([-d[1], d[0]])
    if n[0] * bend < 0:
        n = -n
    return a + d * x + n * h, a + d * L


class Stage:
    """The strip of paper one moment is drawn on, bent to the ring: x ahead, y up from the ground, z out from the middle."""

    def __init__(self, height, far, lon, hand):
        self.lon, self.far, self.height, self.hand = lon, far, height, hand
        self.o = Y
        self.side = X * math.cos(lon) + Z * math.sin(lon)
        self.go = W.unit(np.cross(Y, self.side)) * hand
        self.turn = 1 if np.cross(Y, X) @ Z > 0 else -1

    def __call__(self, x, y, z=0.0):
        a = self.lon + self.turn * self.hand * x / self.far
        return (X * math.cos(a) + Z * math.sin(a)) * (self.far + z) + Y * (self.height + y)


def limb(w, st, a, knee, end, z, r, dom, hoof):
    """Thigh, shin and foot, each a bone of flat panes that taper."""
    for p, q, r0, r1, n in ((a, knee, r * 1.45, r * 0.85, 3), (knee, end, r * 0.80, r * 0.55, 3)):
        P = [st(*(p + (q - p) * t), z) for t in np.linspace(0.02, 0.96, n + 1)]
        w.rod(P, r * 2, r * 1.5, np.linalg.norm(q - p) / n, dom, normal=st.side, taper=lambda t, r0=r0, r1=r1: (r0 + (r1 - r0) * t) / r)
    f = st(end[0] + r * 0.5, end[1] + r * 0.4, z)
    w.plate(f, st.o, st.go, (r * 1.7, r * 1.1, r * 2.0), hoof)


def horse(w, i):
    t = i / N
    st = Stage(-196, 790, math.tau * t, 1)
    c = lambda a: math.cos(math.tau * (t - a))
    lift, pitch = 14 * c(0.80), 0.10 * c(0.18)                             # highest when all four feet are off the ground
    turn = lambda x, y: np.array([x * math.cos(pitch) - (y - 200) * math.sin(pitch), 200 + lift + x * math.sin(pitch) + (y - 200) * math.cos(pitch)])
    gather = c(0.78)                                                       # legs bunched under, and back rounded
    pts = [(-122, 214), (-92, 232), (-20, 206 + 10 * gather), (56, 204), (104, 214)]
    body = B.Body(B.path([st(*turn(*p)) for p in pts], 40), [(0, 26), (0.2, 50), (0.5, 46), (0.8, 50), (1, 32)], [(0, 34), (0.2, 56), (0.5, 50), (0.8, 60), (1, 44)], back=st.o)
    w.part = "body"
    body.lay(w, 9, 34, HORSE, thick=11, stagger=0.5, fill=0.9)
    nod = 16 * c(0.35)
    neck = B.Body(B.path([st(*turn(92, 232)), st(*turn(140, 276 - nod * 0.4)), st(*turn(182, 322 - nod))], 30), [(0, 26), (1, 17)], [(0, 46), (1, 26)], back=W.unit(st.o - st.go * 0.8))
    neck.lay(w, 5, 30, HORSE, thick=10, stagger=0.5, fill=0.9)
    w.part = "head"
    a, b = turn(176, 334 - nod), turn(262, 286 - nod)
    head = B.Body(B.path([st(*a), st(*((a + b) / 2 + np.array([2, 4]))), st(*b)], 30), [(0, 20), (0.4, 20), (1, 12)], [(0, 25), (0.4, 27), (1, 14)], back=st.o)
    head.lay(w, 5, 24, lambda s, f, r, k: W.BLUE if abs(f) < 0.5 else HORSE, thick=9, fill=0.9)
    for m in (-1, 1):
        w.rod([st(*(turn(172, 352 - nod) + np.array([-4 * q, 32 * q])), m * (11 + 3 * q)) for q in (0, 0.5, 1)], 13, 6, 16, HORSE, normal=st.go, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "mane"
    for k in range(8):                                                     # streaming, and thrown up as the neck comes down
        q = k / 7
        r = turn(100 + 74 * q, 278 + 76 * q - nod * q)
        w.rod([st(*(r + np.array([-L_, 10 + (0.30 + 0.25 * c(0.45 + 0.05 * k)) * L_ - 0.004 * L_ * L_]))) for L_ in (12, 32, 52, 72)], 9, 8, 20, W.BLUE, normal=st.side, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "tail"
    for k in range(3):
        r = turn(-128, 236)
        w.rod([st(*(r + np.array([-L_, 26 * math.sin(L_ / 46) + (0.22 * c(0.6) - 0.10 * k) * L_])), (k - 1) * (13 + L_ * 0.10)) for L_ in np.linspace(12, 118, 6)], 12, 11, 21, W.BLUE, normal=st.side, taper=lambda t: 0.7 + 0.9 * t * (1.5 - t))
    w.part = "leg"
    for z, hip, land, bend, l1, l2 in ((-26, (-92, 192), 0.00, -1, 104, 112), (26, (-92, 192), 0.10, -1, 104, 112), (-28, (84, 184), 0.34, 1, 92, 106), (28, (84, 184), 0.46, 1, 92, 106)):
        x, y = foot(t - land, 92, 88 if bend < 0 else 98, 0.27)
        a = turn(*hip)
        k, e = joint(a, np.array([hip[0] + x + (14 if bend > 0 else 4), 8 + y]), l1, l2, bend)
        limb(w, st, a, k, e, z, 17, HORSE, W.BLUE)


def bird(w, i):
    """A crane rowing upwind: wings straight on the way down, folded at the wrist on the way up."""
    t = i / N
    beat = math.tau * t
    st = Stage(625 - 26 * math.sin(beat), 610, math.tau * (t + 0.04), 1)
    w.part = "bird"
    body = B.Body(B.path([st(-86, 0), st(-20, -4), st(50, 6), st(84, 12)], 30), [(0, 10), (0.4, 27), (0.8, 21), (1, 11)], back=st.o)
    body.lay(w, 6, 25, BIRD, thick=9, stagger=0.5, fill=0.9)
    w.rod([st(84 + L_, 14 + 0.06 * L_) for L_ in np.linspace(2, 98, 5)], 15, 15, 24, BIRD, normal=st.o, taper=lambda t: 1 - 0.3 * t)
    w.rod([st(186 + L_, 20) for L_ in (0, 22, 44)], 12, 12, 20, W.BLUE, normal=st.o, taper=lambda t: 1.4 - 0.9 * t)
    for m in (-1, 1):
        w.rod([st(-88 - L_, 0 - 0.04 * L_, m * 7) for L_ in np.linspace(0, 92, 4)], 7, 7, 28, W.BLUE, normal=st.o)
        inner = 0.75 * math.sin(beat)                                      # angle of the arm, then of the hand, which comes late
        outer = inner + 0.75 * math.sin(beat - 1.2) + (0.35 if math.cos(beat) > 0 else 0)
        pull = 0.45 * max(0, math.cos(beat))                               # drawn in on the way up
        a = np.array([24.0, 14.0, m * 22])
        b = a + np.array([26 * (1 - pull), 104 * math.sin(inner), m * 104 * math.cos(inner) * (1 - 0.35 * pull)])
        c = b + np.array([-40 - 90 * pull, 150 * math.sin(outer), m * 150 * math.cos(outer) * (1 - 0.3 * pull)])
        P = B.bezier([a, b, b * 0.4 + c * 0.6, c], 12)
        for k in range(11):
            p, q = P[k], P[k + 1]
            along = W.unit(q - p)
            back = W.unit(np.array([-1.0, 0, 0]) + along * (along[0]))
            L = 70 + 26 * math.sin(math.pi * k / 11) if k < 8 else 92 - 14 * (k - 8)
            mid = (p + q) / 2
            world = lambda v: st.go * v[0] + st.o * v[1] + st.side * v[2]
            z, x = world(back), world(along)
            w.plate(st(*(mid + back * L * 0.5)), np.cross(z, x), z, (np.linalg.norm(q - p) * 0.84, 7, L), BIRD if k < 8 else W.BLUE)
            w.plate(st(*mid) - z * 8, np.cross(z, x), z, (np.linalg.norm(q - p) * 0.90, 12, 13), BIRD)


def hare(w, i):
    """Two long hind feet thrown past its own ears."""
    t = i / N
    st = Stage(-750, 660, math.tau * (t + 0.02), -1)
    c = lambda a: math.cos(math.tau * (t - a))
    hop = 44 * max(-0.2, c(0.45)) + 8
    gather = c(0.95)                                                       # 1 when folded in two, -1 at full stretch
    s = 1 - 0.20 * gather
    hump = 40 * gather
    at = lambda x, y: np.array([x * s, 96 + hop + y + hump * (1 - (x / 90) ** 2)])
    w.part = "hare"
    pts = [(-84, 0), (-56, 14), (0, 6), (52, 2), (86, 10)]
    body = B.Body(B.path([st(*at(*p)) for p in pts], 40), [(0, 22), (0.22, 41), (0.6, 33), (1, 21)], [(0, 24), (0.22, 47), (0.6, 36), (1, 24)], back=st.o)
    body.lay(w, 7, 28, HARE, thick=10, stagger=0.5, fill=0.9)
    h = at(112, 34)
    head = B.Body(B.path([st(*(h + (-26, 4))), st(*h), st(*(h + (36, -12)))], 20), [(0, 17), (0.4, 23), (1, 11)], back=st.o)
    head.lay(w, 4, 22, HARE, thick=9, fill=0.9)
    for m in (-1, 1):
        w.rod([st(*(h + np.array([-14 - L_ * 0.92, 22 + L_ * (0.34 - 0.18 * c(0.45))])), m * (9 + 0.10 * L_)) for L_ in np.linspace(0, 98, 5)], 19, 8, 25, W.BLUE, normal=st.o, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t) - 0.3 * t)
        w.plate(st(*(h + (10, 7)), m * 23), st.side * m, st.go, (12, 8, 12), W.BLUE)
        w.part = "hare leg"
        x, y = foot(t - 0.02 * m, 96, 60, 0.30)
        a = at(-60, -10)
        k, e = joint(a, np.array([-34 + x, 10 + y * 0.8 + hop * 0.6]), 66, 92, -1)
        limb(w, st, a, k, e, m * 28, 12, HARE, HARE)
        w.plate(st(e[0] + 26, e[1] + 6, m * 28), st.o, st.go, (18, 11, 44), W.BLUE)
        x, y = foot(t - 0.52 - 0.04 * m, 62, 40, 0.24)
        a = at(66, -16)
        k, e = joint(a, np.array([80 + x, 8 + y + hop * 0.6]), 50, 60, 1)
        limb(w, st, a, k, e, m * 17, 9, HARE, W.BLUE)
        w.part = "hare"
    w.plate(st(*at(-98, 22)), W.unit(st.o - st.go), st.o, (30, 16, 30), W.BLUE)


def track(w):
    """The ground each of them runs on, marked off in twelfths, and the two hoops of the drum outside."""
    for height, far, dom, wide in ((-216, 790, HORSE, 38), (-768, 660, HARE, 32)):
        w.part = "track"
        n = 96
        for k in range(n):
            st = Stage(height, far, (k + 0.5) / n * math.tau, 1)
            L = math.tau * far / n
            for z in (-1.5, 1.5) if k % 8 else (-1.5, -0.5, 0.5, 1.5):
                w.plate(st(0, 0, z * wide), st.o, st.go, (wide * 0.86, 10, L * 0.86), W.BLUE if k % 8 else dom)
    w.part = "drum"
    for height, dom in ((330, BIRD), (-420, HARE)):
        n = 84
        for k in range(n):
            st = Stage(height, 1020, (k + 0.5) / n * math.tau, 1)
            w.plate(st(0, 0), st.side, st.go, (52, 16, math.tau * 1020 / n * 0.90), dom if k % 7 else W.BLUE)
            if k % 14 == 0:
                w.sow(st(0, 40), Y, W.LEDGE)


def build(w):
    for i in range(N):
        horse(w, i)
        bird(w, i)
        hare(w, i)
    track(w)
    B.first(w, "head", "leg", "hare leg")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(900, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 1150 + Y * 60).tolist(), "target": (-Y * 40).tolist(), "fov": 96},
    "run": {"pos": (X * 1080 + Z * 260 - Y * 30).tolist(), "target": (X * 560 - Z * 560 - Y * 50).tolist(), "fov": 84},
    "above": {"pos": (Y * 1160 + X * 40).tolist(), "target": [0, 0, 0], "fov": 92},
    "hares": {"pos": (X * 980 - Y * 560).tolist(), "target": (X * 300 - Y * 640 - Z * 120).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Hare", "Space"), ("Crane", "Time"), ("Gazelle", "Mass"))]
HIVES = []
