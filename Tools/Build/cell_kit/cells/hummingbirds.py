"""Four hummingbirds holding still in the air round one vine, every wingbeat drawn.

A wing is shown at five moments of its stroke, so each bird hangs between two great open fans. The air they throw down is
drawn too: hovering sheds a ring with every stroke, and the rings run down and away in pairs. The vine wraps the core and
opens a trumpet toward every bill.
"""
import math

import numpy as np

import bodies as B
import detail as D
import world as W

KEY = "hummingbirds"
SEED = 75
NAME = "Hummingbirds"
DESCRIPTION = "Four birds hang in the air, every beat of their wings still showing. Fly between the strokes of a wing, thread the rings of air below, and dive down a trumpet to the core."
PARTS = {"nucleus": "Croziers", "membrane": "Plumage", "cytoplasm": ("Butterfly", "even"),
         "sky": "Aurora"}
ORIGIN = {
    "maker": "four living birds, seen for the length of one wingbeat, and the vine they feed on",
    "today": "swifts and terns pass through (ECOSYSTEM 21); nothing in the sea can hold still in the air",
    "needs": "a bird that hovers at a flower, backs off, and leaves rings of air that push whatever crosses them",
}
SEATS = W.unit(np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1.0]]) @ np.array([[0.90, 0.30, -0.32], [-0.36, 0.92, -0.15], [0.25, 0.25, 0.94]]).T)
DEEP = 520.0                                                     # where a bill ends, inside its trumpet


class Bird:
    def __init__(self, i):
        self.i, self.t = i, i % 3
        d = self.d = SEATS[i]
        self.x, y = W.tangent_pair(d)
        turn = i * 1.7
        self.x, self.y = self.x * math.cos(turn) + y * math.sin(turn), -self.x * math.sin(turn) + y * math.cos(turn)
        self.tuck = (0.9, 0.35, 1.25, 0.6)[i]                    # how far the tail is swung under
        self.body = B.Body(self.line, [(0, 22), (0.10, 52), (0.20, 60), (0.30, 47), (0.42, 78), (0.58, 88), (0.78, 62), (0.92, 36), (1, 28)],
                           [(0, 22), (0.10, 54), (0.20, 62), (0.30, 52), (0.42, 90), (0.58, 98), (0.78, 62), (0.92, 32), (1, 20)], back=self.y)

    def line(self, s):
        """From the base of the bill, out along the seat, the tail swinging toward the belly."""
        return self.d * (692 + 330 * s) + self.y * (40 * math.sin(math.pi * s * 0.9) - 150 * self.tuck * max(0, s - 0.42) ** 1.6)


def bird(w, b):
    t, body = b.t, b.body
    w.part = "plumage"

    def coat(s, f, i, k):
        g = abs(f)
        if s < 0.30 and g > 1.35:                                # the throat: a bright bib of one colour
            return W.TEAMS[(t + 2) % 3]
        if 0.30 <= s < 0.38 and g > 1.2:
            return W.BLUE
        if g > 2.1:
            return W.BLUE if (i + k) % 3 == 0 else W.TEAMS[(t + 1) % 3]
        return W.TEAMS[t] if i % 6 else W.BLUE
    body.lay(w, 36, 28, coat, 5, first=0.01, last=0.99, stagger=0.5, fill=0.92)
    w.part = "bill"
    a, e = b.line(0), b.d * DEEP
    for m in (-1, 1):
        w.rod(B.bezier([a + b.y * 7 * m, (a + e) / 2 + b.y * (6 * m + 12), e + b.y * 3 * m], 12), 13, 8, 27, lambda k, n: W.BLUE if k % 3 == 2 else W.TEAMS[(t + 1) % 3], normal=b.y, taper=lambda s: 1 - 0.55 * s)
    for m in (-1, 1):
        w.part = "eye"
        p, o = body.at(0.13, m * 1.25, 6), body.out(0.13, m * 1.25)
        w.ring(p, o, 15, 7, 6, 8, W.BLUE, face="axis")
        w.add(p + o * 5, W.frame(o, b.d), (15, 15, 12), W.TEAMS[(t + 1) % 3])
        for k in range(5):                                       # the wing, five times through one stroke
            u = k / 4
            sweep = -1.02 + 2.04 * u
            wing(w, b, m, sweep, 0.10 + 0.34 * math.cos(math.pi * u), (t + k // 2) % 3, 1.0 if k in (0, 4) else 0.0)
        w.part = "tail"
        for k in range(5):
            a_ = m * (0.13 + 0.235 * k)
            c, z, o2, x = body.frame(0.97)
            v = W.unit(z * math.cos(a_) + x * math.sin(a_) - o2 * 0.12)
            L = 190 - 9 * k
            P = [c + v * L * q + o2 * 20 * math.sin(2 * q) for q in np.linspace(0.24, 1, 7)]
            P = [p for p in P if np.linalg.norm(p) < 1150]
            if len(P) > 2:
                w.rod(P, 34, 5, 27, lambda q, n, k=k: W.BLUE if q >= n - 2 else W.TEAMS[(t + k) % 3], normal=o2, taper=lambda q: 0.55 + 0.45 * q)


def wing(w, b, m, sweep, dip, team, whole):
    """One wing at one moment: a short arm and ten long feathers. Only the two ends of the stroke are drawn whole."""
    root = b.body.at(0.42, m * 0.95, 5)
    out_ = b.x * m if np.dot(b.body.frame(0.42)[3], b.x) > 0 else -b.x * m
    reach = W.unit(out_ * math.cos(sweep) + b.y * 0.0 - b.d * math.sin(sweep) + b.y * dip)
    back = W.unit(np.cross(reach, b.y))
    back = back if np.dot(back, b.d) > 0 else -back
    w.part = "wing"
    n = 9 if whole else 5
    for k in range(n):
        u = k / (n - 1)
        L = 415 * (1 - 0.50 * u ** 1.3)
        a = 0.04 + 0.66 * u
        s = root + reach * (60 + 34 * (1 - u)) + back * 17 * u
        v = W.unit(reach * math.cos(a) + back * math.sin(a))
        P = B.bezier([s, s + v * L * 0.55 + back * 9, s + v * L + back * 42], 14)
        P = np.array([p for p in P if 470 < np.linalg.norm(p) < 1150])
        if len(P) < 3:
            continue
        w.rod(P, 25 if whole else 12, 4, 31, lambda q, c, k=k: W.BLUE if k == 0 or q == c - 1 else W.TEAMS[(team + (q * 3 // c == 2)) % 3], normal=np.cross(v, back), taper=lambda q: 0.70 + 0.5 * math.sin(math.pi * q))
    if whole:
        w.rod([root, root + reach * 48 + b.y * 10, root + reach * 104], 26, 15, 26, W.TEAMS[(b.t) % 3], normal=b.y)


def wake(w, b):
    """Rings of air thrown down by the wings, a pair for every stroke, widening as they go."""
    w.part = "air"
    for m in (-1, 1):
        for k in range(4):
            c = b.d * (800 - 26 * k) + b.x * m * (250 + 52 * k) - b.y * (190 + 132 * k)
            r = 74 + 17 * k
            if np.linalg.norm(c) + r > 1130 or np.linalg.norm(c) - r < 470:
                continue
            axis = W.unit(-b.y + b.x * m * 0.35)
            u, v = W.tangent_pair(axis)
            n = 26
            for q in range(n):                                   # a ring that is itself turning, drawn as slanted strokes
                a = q * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                g = -u * math.sin(a) + v * math.cos(a)
                roll = a * 3
                w.plate(c + (o * (r + 11 * math.cos(roll)) + axis * 11 * math.sin(roll)), o * math.cos(roll) + axis * math.sin(roll), g + axis * 0.55, (8, 5, 27), W.BLUE if q % 6 == 5 else W.TEAMS[(b.t + k) % 3])
            if k == 1:
                w.sow(c, axis, W.WATER)


def trumpet(w, d, big, t, facing=None):
    """A flower: a long throat from the vine, five lobes rolled back, stamens standing out of it."""
    facing = d if facing is None else facing
    x, y = W.tangent_pair(facing)
    foot = d * 442
    w.part = "trumpet"
    n = 10
    for i in range(6 if big > 0.9 else 4):
        h = (i + 0.5) * 17 * big
        r = (15 + 0.0085 * (h / big) ** 1.85) * big
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            v = x * math.cos(a) + y * math.sin(a)
            w.plate(foot + facing * h + v * r, v - facing * 0.18 * i, facing + v * 0.12 * i, (math.tau * r / n * 0.86, 4, 15 * big), W.BLUE if k % 2 == 0 and i > 2 else W.TEAMS[t])
    top = foot + facing * (102 if big > 0.9 else 70) * big
    for k in range(5):
        a = k * math.tau / 5
        v = x * math.cos(a) + y * math.sin(a)
        g = np.cross(facing, v)
        for q in range(3):
            for h in (-0.5, 0.5):
                R = (47 + 23 * q) * big
                w.plate(top + v * R + g * h * (29 - 7 * q) * big + facing * (8 - 7 * q * q * 0.6) * big, facing + v * 0.35 * q, v - facing * 0.35 * q, ((26 - 6 * q) * big, 4, 20 * big), W.BLUE if q == 2 else W.TEAMS[(t + (q == 1)) % 3])
    for k in range(4 if big > 0.9 else 0):
        a = k * math.pi / 2 + 0.4
        v = x * math.cos(a) + y * math.sin(a)
        w.rod([foot + facing * 70 + v * 9, top + facing * 26 + v * 17, top + facing * 58 + v * 30], 4.5, 4.5, 21, W.TEAMS[(t + 1) % 3], normal=v)


def vine(w):
    """Two stems twined over the whole core, leaves in pairs, a tendril here and there, buds and flowers."""
    rng = np.random.default_rng(SEED)
    axis = W.unit(np.array([0.2, 1, 0.1]))
    e1, e2 = W.tangent_pair(axis)
    flowers = [(d, 1.35, i % 3) for i, d in enumerate(SEATS)]
    for d in D.scatter(rng, 26, 0.48):
        if min(np.linalg.norm(d - s) for s in SEATS) > 0.48:
            flowers.append((d, 0.80 + 0.25 * (len(flowers) % 3 == 0), len(flowers) % 3))
    for d, big, t in flowers:
        tilt = d if big > 1.2 else W.unit(d + 0.45 * W.tangent_pair(d)[t % 2])
        trumpet(w, d, big, t, tilt)
        if big < 1.2:
            w.sow(d * 440 + W.tangent_pair(d)[0] * 62, d, (W.CLIMB, W.BED)[t % 2])
    far = lambda p: min(np.linalg.norm(p / np.linalg.norm(p) - f[0]) for f in flowers)
    for m in (-1, 1):
        w.part = "stem"
        P = []
        for t in np.linspace(0.03, 0.97, 420):
            th, a = math.acos(1 - 2 * t), m * 7.5 * math.tau * t + 0.10 * math.sin(60 * t)
            P.append((axis * math.cos(th) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(th)) * (441 + 9 * math.sin(math.pi * 15 * t * 2 + (m > 0) * math.pi)))
        w.rod([p for p in P], 13, 10, 27, lambda k, n, m=m: W.BLUE if k % 5 == 4 else W.TEAMS[(k // 30 + (m > 0)) % 3], normal=lambda p: p)
        w.part = "leaf"
        for k in range(8, 412, 7):
            p = P[k]
            if far(p) < 0.13:
                continue
            d = W.unit(p)
            g = W.unit(P[k + 1] - P[k - 1])
            for h in (-1, 1):
                v = W.unit(np.cross(d, g) * h + g * 0.45)
                for q, wide in ((0, 17), (1, 25), (2, 15)):
                    w.plate(p + v * (22 + 20 * q) + d * (8 + 9 * math.sin(1.3 * q)), d - v * 0.25 * (q - 1), v - d * 0.25 * (q - 1), (wide, 4, 18), W.BLUE if q == 2 else W.TEAMS[(k // 56 + (h > 0)) % 3])
    w.part = "tendril"
    for i, d in enumerate(W.fibonacci(22)):
        if min(np.linalg.norm(d - s) for s in SEATS) < 0.3:
            continue
        x, y = W.tangent_pair(d)
        C = [d * (445 + 150 * t) + (x * math.cos(9 * math.tau * t * 0.45) + y * math.sin(9 * math.tau * t * 0.45)) * 23 * (1 - 0.55 * t) for t in np.linspace(0, 1, 60)]
        w.rod(C, 6, 5, 20, W.TEAMS[i % 3], normal=d)
        w.sow(d * 612, d, (W.BASKET, W.LEDGE)[i % 2])


def pollen(w):
    room = D.Room(w)
    w.part = "pollen"
    rng = np.random.default_rng(SEED + 3)
    f = D.wander(SEED + 4, 1.3)
    for k, line in enumerate(D.streams(f, 0.42, step=0.055, longest=34, seed=SEED)):
        for j, d in enumerate(line):
            p = W.unit(d) * (735 + 150 * math.sin(0.17 * j + k) + rng.normal(0, 16))
            if room.free(p, 15, 0):
                w.plate(p, rng.normal(size=3), d, (8, 8, 12), W.BLUE if j % 5 == 0 else W.TEAMS[k % 3])


def build(w):
    vine(w)
    for i in range(4):
        b = Bird(i)
        bird(w, b)
        wake(w, b)
    pollen(w)
    B.first(w, "eye", "tail")
    B.plots(w, W.BED, 12, ('leaf',), apart=95)
    B.plots(w, W.CLIMB, 6, ('leaf',), apart=95)
    a, b, c = W.TEAMS

    def bird_(at, _i):                                           # two gold birds and two purple ones, each at a flower of the other colour
        return (b, c)[int(np.argmax(SEATS @ at)) % 2]

    def flower(at, _i):
        return (c, b)[int(np.argmax(SEATS @ at)) % 2]
    D.paint(w, wing=bird_, plumage=bird_, tail=bird_, bill=a, air=bird_, trumpet=flower, stem=a, leaf=a, tendril=a)


_b = Bird(0)
SHOTS = {
    "whole": {"pos": (_b.d * 900 + _b.y * 1700 + _b.x * 700).tolist(), "target": [0, 0, 0], "fov": 62},
    "bird": {"pos": (_b.d * 850 + _b.x * 640 + _b.y * 360).tolist(), "target": (_b.d * 800).tolist(), "fov": 76},
    "sip": {"pos": (_b.d * 610 + _b.x * 210 + _b.y * 160).tolist(), "target": (_b.d * 600 - _b.x * 60).tolist(), "fov": 92},
    "rings": {"pos": (_b.d * 740 - _b.y * 700 + _b.x * 330).tolist(), "target": (_b.d * 800 + _b.x * 180).tolist(), "fov": 80},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Sundew", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Saxifrage", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Wisteria", "element": "Time", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Bee", "Charge"), ("Dragonfly", "Time"), ("Hummingbird", "Time"), ("Hummingbird", "Space"), ("Wisp", "Space"))]
HIVES = []
