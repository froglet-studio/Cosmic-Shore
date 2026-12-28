"""Six people who are not thinking about it.

Every throw has a number, which is how many beats until it is thrown again. Fives go higher than threes, and as the square. If the numbers come out even
nothing ever lands on anything else, and you can write the whole dance down as 5 3 1. The hands do not know any of this.
"""
import math

import numpy as np

import land
import world as W

KEY = "juggling"
SEED = 1307
NAME = "Seven in the Air"
DESCRIPTION = "Six giant jugglers, caught at one instant, with balls, rings and clubs hanging in the air along their arcs. Every curve is a true throw. Fly up through a fountain of seven, over the top with the highest ball, and down into a waiting hand."
ORIGIN = {
    "maker": "a troupe that keeps more young in the air than it has arms",
    "today": "things here hang still or fall (Rainy Day, The Drop)",
    "needs": "a fall that has been arranged beforehand",
}
H = W.frame([0.47, 0.58, 0.66], [0.9, -0.4, -0.3])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(6)]
#        the numbers, what is thrown, how high the highest goes
ACTS = [((7,), "ball", 385), ((5,), "club", 350), ((5, 3, 1), "ball", 350), ((4, 4, 1), "ring", 290), ((7,), "ring", 385), ((6, 4), "ball", 365)]
HOLD = 1.25                                                      # how long a hand keeps a thing, in beats
S = 2.25                                                         # how much larger than life


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 2.2 * k + 0.5
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(x, d)


def hand(i):
    """Where a hand throws from, which is inside, and where it catches, which is out to the side."""
    z = 1 if i % 2 else -1
    return z * 24.0 * S, z * 56.0 * S


def ball(w, c, r, hue, stripe, d):
    a, b = W.tangent_pair(d)
    w.part = "ball"
    for j, (q, n) in enumerate(((0.42, 5), (1.12, 8), (2.02, 8), (2.72, 5))):
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = d * math.cos(q) + (a * math.cos(e) + b * math.sin(e)) * math.sin(q)
            w.plate(c + o * r, o, np.cross(d, o), (r * 0.72, 5, math.tau * r * math.sin(q) / n * 0.84), hue if (i + j) % 4 else stripe)


def ring(w, c, r, face, hue, stripe):
    a, b = W.tangent_pair(face)
    w.part = "ring"
    for i in range(18):
        e = math.tau * i / 18
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, face, np.cross(face, o), (r * 0.30, 6, math.tau * r / 18 * 0.94), hue if i % 6 < 4 else stripe)


def club(w, c, u, hue, stripe):
    """Knob, handle, belly, and a flat top."""
    a, b = W.tangent_pair(u)
    w.part = "club"
    for h, r in ((-78, 11), (-54, 7), (-30, 8), (-5, 14), (21, 22), (46, 26), (70, 20)):
        n = 6 if r > 10 else 4
        for i in range(n):
            e = math.tau * i / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + u * h + o * r, o, u, (math.tan(math.pi / n) * 2 * r * 0.88, 5, 22.5), stripe if h in (-5, 70) else hue if h > -10 or h == -78 else W.BLUE)


def thrown(k):
    """Everything that is in the air or in a hand at beat nought: (what number, which hand, how far along, held?)."""
    s, kind, tall = ACTS[k]
    out, arcs = [], set()
    now = 0.37
    for b in range(-24, 1):
        n = s[b % len(s)]
        if n == 0:
            continue
        air = max(0.35, n - HOLD)
        t = now - b
        arcs.add((n, b % 2))
        if 0 <= t < air:
            out.append((n, b % 2, t / air, False))
        elif air <= t < n:
            out.append((n, (b + n) % 2, (t - air) / (n - air), True))
    return out, sorted(arcs)


def curve(k, n, side, f):
    """Across and up, for a throw of n from a side, a fraction f of the way."""
    s, kind, tall = ACTS[k]
    top = max(s) - HOLD
    x0 = hand(side)[0]
    x1 = hand(side + n)[1]
    up = tall * (max(0.35, n - HOLD) / top) ** 2
    return x0 + (x1 - x0) * f, 4 * up * f * (1 - f)


WAIST = 98.0 * S


def act(w, k):
    d, x, z = axes(k)
    s, kind, tall = ACTS[k]
    base = d * G0
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    front = z * 40 * S
    at = lambda u, v, q=0.0: base + x * u + d * v + z * q
    items, arcs = thrown(k)
    grips = {}
    for i, (n, side, f, held) in enumerate(items):
        hue = W.TEAMS[(k + i) % 3]
        stripe = W.BLUE if i % 2 else W.TEAMS[(k + i + 1) % 3]
        if held:                                                 # scooping, from the outside to the inside
            a, b = hand(side)[1], hand(side)[0]
            u = a + (b - a) * f
            v = -20 * S * math.sin(math.pi * f)
            grips[side] = (u, v)
        else:
            u, v = curve(k, n, side, f)
        c = at(u, WAIST + 26 + v) + front
        if kind == "ball":
            ball(w, c, 35, hue, stripe, W.unit(d + x * math.sin(i)))
        elif kind == "ring":
            ring(w, c, 52, W.unit(x + 0.25 * z), hue, stripe)
        else:
            spin = math.tau * f * (n // 2) + 0.6
            club(w, c, d * math.cos(spin) + z * math.sin(spin), hue, stripe)
    for n, side in arcs:                                         # the arc itself, in beats
        w.part = "arc"
        P = np.array([at(curve(k, n, side, f)[0], WAIST + 26 + curve(k, n, side, f)[1]) + front for f in np.linspace(0.03, 0.97, 80)])
        w.rod(P, 10, 6, 26, third if side else other, normal=z, fill=0.55)
    body(w, k, at, front, grips)


def limb(w, a, b, wide, hue, z):
    w.rod([a, b], wide, wide * 0.85, 30, hue, normal=z, fill=0.93)


def body(w, k, at, front, grips):
    """Feet apart, elbows in, and looking up."""
    d, x, z = axes(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    s = S
    w.part = "body"
    for g in (1, -1):
        hip, knee, foot = at(g * 13 * s, 78 * s), at(g * 20 * s, 42 * s, 7 * s), at(g * 23 * s, 7 * s)
        limb(w, hip, knee, 17 * s, third if g > 0 else W.BLUE, z)
        limb(w, knee, foot, 14 * s, W.BLUE if g > 0 else third, z)
        w.plate(at(g * 24 * s, 4 * s, 10 * s), d, z, (15 * s, 8 * s, 32 * s), other)
    for j in range(4):                                           # a striped jersey
        w.plate(at(0, (87 + 14.5 * j) * s), z, x, (13 * s, (22 + 2 * j) * s, (36 + 5 * j) * s), team if j % 2 == 0 else W.BLUE)
    head = at(0, 162 * s, 2 * s)
    up = W.unit(d - z * 0.45)
    face = np.cross(x, up)
    w.part = "head"
    ball2 = 15 * s
    for j, (q, n) in enumerate(((0.75, 6), (1.57, 8), (2.4, 6))):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            a, b = x, np.cross(up, x)
            o = up * math.cos(q) + (a * math.cos(e) + b * math.sin(e)) * math.sin(q)
            w.plate(head + o * ball2, o, np.cross(up, o), (ball2 * 0.72, 5, math.tau * ball2 * math.sin(q) / n * 0.85), W.BLUE)
    for j in range(3):                                           # a cap with a bobble
        w.plate(head + up * (19 + 8 * j) * s, up, x, ((26 - 7 * j) * s, 7 * s, (26 - 7 * j) * s), (team, other, team)[j])
    w.plate(at(0, 144 * s), d, x, (10 * s, 8 * s, 10 * s), W.BLUE)
    for side in (0, 1):
        g = 1 if side else -1
        u, v = grips.get(side, (hand(side)[1] * 0.85, -6 * s))
        palm = at(u, WAIST + 6 + v) + front
        shoulder, elbow = at(g * 31 * s, 134 * s), at(g * 41 * s, 99 * s, 6 * s)
        w.part = "arm"
        limb(w, shoulder, elbow, 12 * s, team, z)
        limb(w, elbow, palm - d * 6, 9 * s, W.BLUE, d)
        w.part = "hand"
        for i in range(5):
            e = math.pi * (0.1 + 0.2 * i)
            o = x * math.cos(e) + z * math.sin(e)
            w.plate(palm + o * 13 * s + d * 3, W.unit(d - o * 0.6), W.unit(o + d * 0.6), (6 * s, 4 * s, 13 * s), other)
        w.plate(palm - d * 2, d, x, (15 * s, 4 * s, 15 * s), other)


def passing(w):
    """Clubs that leave one ring of people altogether, and go over the shoulder of the world to the next."""
    pairs = []
    for k in range(6):
        for q in range(k):
            if SPOTS[k] @ SPOTS[q] > -0.2:
                pairs.append((q, k))
    for m, (q, k) in enumerate(pairs):
        a, b = SPOTS[q], SPOTS[k]
        ang = math.acos(max(-1, min(1, a @ b)))
        side = W.unit(np.cross(a, b)) * (1 if m % 2 else -1)
        T = np.linspace(0.20, 0.80, 46)
        P = np.array([(a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang) * (690 + 1250 * (t - 0.12) * (0.88 - t)) + side * 45 for t in T])
        w.part = "arc"
        w.rod(P, 10, 6, 26, W.TEAMS[m % 3], normal=side, fill=0.5)
        for j in range(3):
            i = 7 + 15 * j
            g = W.unit(P[i + 1] - P[i - 1])
            n = np.cross(side, g)
            e = 1.9 * j + m
            club(w, P[i] + n * 26, g * math.cos(e) + n * math.sin(e), W.TEAMS[(m + j) % 3], W.TEAMS[(m + j + 1) % 3])


def ground(w):
    """A round mat for each of them, sewn in wedges, on a floor of boards."""
    for i, d in enumerate(W.fibonacci(2150) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        if q < 232:
            continue
        w.part = "floor"
        star = math.sin(9 * math.atan2(d @ H[:, 2], d @ H[:, 0])) * math.sin(9 * (d @ H[:, 1])) > 0.55
        w.plate(d * (G0 - 14), d, W.unit(np.cross(H[:, 1], d)), (26, 5, 28), W.TEAMS[i % 3] if star else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])
    for k, s in enumerate(SPOTS):
        a, b = W.tangent_pair(s)
        for j in range(8):
            r = 15 + 28 * j
            m = 12 * max(1, round(math.tau * r / 28 / 12)) if j else 4
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                p = W.unit(s * math.cos(r / G0) + o * math.sin(r / G0))
                w.part = "mat"
                w.plate(p * (G0 - 9), p, W.unit(np.cross(s, o)), (25, 7, math.tau * r / m * 0.88), W.TEAMS[(k + 1) % 3] if j == 7 else W.TEAMS[k % 3] if int(12 * i / m) % 2 else W.BLUE)


def build(w):
    for k in range(6):
        act(w, k)
    passing(w)
    ground(w)
    land.first(w, "ball", "ring", "club", "head", "hand", "body", "arm", "arc", "mat", "floor")


def by(k, u, v, q, look=(0, 350, 60), fov=82):
    d, x, z = axes(k)
    f = lambda a, b, c: d * (G0 + b) + x * a + z * c
    return {"pos": f(u, v, q).tolist(), "target": f(*look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "seven": by(0, 60, 380, 560),
    "clubs": by(1, -160, 380, 540),
    "numbers": by(2, 230, 330, 500),
    "above": by(4, 60, 610, 230, (0, 200, 60)),
    "hands": by(5, 100, 330, 330, (0, 300, 60), 90),
}
PARTS = {"nucleus": "Orrery", "membrane": "Nineintheair", "cytoplasm": ("Ancientgames", "streams"), "sky": "Asagreed"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Time", 5), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
