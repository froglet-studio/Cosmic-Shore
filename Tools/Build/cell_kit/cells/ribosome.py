"""A ribosome reading a message aloud, three letters at a time.

The tape comes in at one side and goes out at the other. In the slot between the two halves stand three carriers, each holding up one bead, and each will
fit only one three-letter word. When the word is right the bead is added to the chain, and the chain goes out through the roof and folds itself up into
whatever it was going to be. Everything alive is made this way, and has been since before there was anything else.
"""
import math

import numpy as np
from scipy.spatial import cKDTree

import land
import room
import setting
import world as W

KEY = "ribosome"
SEED = 1171
NAME = "Word for Word"
DESCRIPTION = "The oldest machine there is, reading. A tape of letters runs in through the slot between its two halves and out the other side, and three carriers stand in the slot, each holding up the one bead that answers to the next three letters. Fly the slot along the tape, climb the chain of beads up through the roof, and see what it has been making."
ORIGIN = {
    "maker": "a machine made of the same stuff as the message it reads, older than any creature that has one",
    "today": "a creature is laid from an authored file, all at once",
    "needs": "growth from instructions: a creature strung bead by bead that folds up by itself into its shape",
}
BIG, SMALL, BEAD = W.TEAMS
UP = W.unit([0.24, 0.93, -0.28])
T = W.unit(np.cross(UP, [0.80, 0.10, 0.60]))                                 # the way the tape runs where it is read
OUT = np.cross(T, UP)                                                        # the side the slot is open to
OUT = OUT if OUT @ np.array([0.4, 0.3, 0.8]) > 0 else -OUT
LENS = W.unit(OUT * 0.90 + UP * 0.42 + T * 0.18)


def pt(a, r, h=0.0):
    """Round the slot: a = 0 is the middle of the open side, and the tape runs toward +a."""
    return (OUT * math.cos(a) + T * math.sin(a)) * r + UP * h


def stems(rng, r, lo, hi, apart, seed, n=60, length=300):
    """Lines that wander over a ball of radius r between two heights and never come nearer to one another than `apart`."""
    lines, pts = [], []
    f = lambda p: np.cross(p, UP) * math.sin(p @ T / 130 + seed) + 1.1 * r * UP * math.cos(p @ OUT / 150 + p @ T / 190 + 2 * seed) + 0.5 * r * T * math.sin(p @ UP / 110)
    ok = lambda p, tree: lo < (p @ UP) < hi and (tree is None or tree.query(p)[0] > apart)
    for d in W.fibonacci(420):
        p = d * r
        tree = cKDTree(np.array(pts)) if pts else None
        if not ok(p, tree):
            continue
        arms = []
        for s in (-1, 1):
            q, arm = p, []
            for _ in range(int(length / 2 / 16)):
                v = f(q)
                v = W.unit(v - q * (v @ q) / (q @ q))
                q = W.unit(q + v * 16 * s) * r
                if not ok(q, tree):
                    break
                arm.append(q)
            arms.append(arm)
        L = arms[0][::-1] + [p] + arms[1]
        if len(L) < 8:
            continue
        lines.append(np.array(L))
        pts += L
        if len(lines) == n:
            break
    return lines


def ladder(w, L, wide, dom, rung=W.BLUE, twist=0.36, seed=0):
    """Two strands wound round each other with a rung at every step: what both halves are folded from."""
    L = W.resample(L, 27)
    A, B_ = [], []
    for i, p in enumerate(L):
        t = W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)])
        n = W.unit(p - t * (p @ t))
        s = np.cross(t, n)
        a = twist * i + seed
        o = n * math.cos(a) + s * math.sin(a)
        A.append(p + o * wide)
        B_.append(p - o * wide)
        if i % 2 == 0:
            w.plate(p, t, o, (16, 10, wide * 1.40), rung)
    for S in (A, B_):
        w.rod(np.array(S), 38, 13, 34, dom, normal=lambda q: W.unit(q), fill=0.92)


def halves(w):
    rng = np.random.default_rng(SEED)
    w.part = "great half"
    for r, lo, hi, apart, length in ((556, 150, 560, 104, 520), (712, 210, 720, 124, 560)):
        for k, L in enumerate(stems(rng, r, lo, hi, apart, r / 100, 46, length)):
            if any(np.linalg.norm(p - UP * (p @ UP)) < 92 for p in L):       # the way out through the roof
                continue
            ladder(w, L, 36 if r < 600 else 44, BIG, seed=k)
    w.part = "small half"
    for r, lo, hi, apart, length in ((556, -560, -140, 92, 460), (704, -640, -215, 112, 420)):
        for k, L in enumerate(stems(rng, r, lo, hi, apart, r / 70, 40, length)):
            ladder(w, L, 38, SMALL, seed=k)


def tape_line():
    P = []
    for a in np.linspace(-2.5, 2.5, 260):
        far = max(0, abs(a) - 1.15)
        P.append(pt(a, min(1130, 520 + 640 * far ** 1.5), -66 + 150 * math.sin(1.9 * far) * (1 if a > 0 else -1.4)))
    return W.resample(np.array(P), 44)


def tape(w):
    """The message: a pale edge to stand on, and a letter at every step, four kinds, leaning up toward whoever reads them."""
    L = tape_line()
    rng = np.random.default_rng(SEED + 1)
    w.part = "tape"
    for i in range(len(L) - 1):
        t = W.unit(L[i + 1] - L[i])
        m = (L[i] + L[i + 1]) / 2
        n = W.unit(m - t * (m @ t))
        s = np.cross(t, n)
        s = s if s @ UP > 0 else -s
        w.plate(m - s * 32, n, t, (22, 20, 42), W.BLUE)
        w.plate(m - s * 53, n, t, (12, 13, 42), W.BLUE)
        kind = int(rng.integers(0, 4))
        tall = (46, 66, 46, 66)[kind]
        w.part = "letter"
        w.plate(m - s * (18 - tall / 2), n, s, (28, 15, tall), (BEAD, BIG, SMALL, BEAD)[kind])
        if kind > 1:
            w.plate(m - s * (18 - tall - 9), n, t, (13, 15, 38), (BEAD, BIG, SMALL, BEAD)[kind])
        w.part = "tape"


def bead(w, c, R, dom, up):
    x, y = W.tangent_pair(up)
    for f in (up, x, y):
        for m in (-1, 1):
            w.plate(c + f * m * R * 0.82, f, x if f is not x else y, (R * 1.22, R * 0.34, R * 1.22), dom)


def carrier(w, foot, up, side, size, dom=BEAD, loaded=True):
    """A bent key: three teeth at the foot that feel for a word, a wound stem, an elbow, and an arm that holds one bead out."""
    n = np.cross(up, side)
    w.part = "carrier"
    for m in (-1, 0, 1):
        w.plate(foot + side * m * size * 0.13, n, up, (size * 0.09, size * 0.08, size * 0.20), W.BLUE)
    way = [foot + up * size * 0.16, foot + up * size * 0.52, foot + up * size * 0.92 + n * size * 0.05, foot + up * size * 1.12 + n * size * 0.24, foot + up * size * 1.16 + n * size * 0.66]
    L = W.resample(np.array(way), size * 0.115)
    for i, p in enumerate(L):
        t = W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)])
        o1 = W.unit(side - t * (side @ t))
        o2 = np.cross(t, o1)
        a = 0.62 * i
        o = o1 * math.cos(a) + o2 * math.sin(a)
        for m in (-1, 1):
            w.plate(p + o * m * size * 0.115, W.unit(o), t, (size * 0.13, size * 0.05, size * 0.125), dom)
        w.plate(p, t, o, (size * 0.06, size * 0.045, size * 0.15), W.BLUE)
    end = L[-1]
    if loaded:
        bead(w, end + n * size * 0.24, size * 0.15, dom, up)
    return end + n * size * 0.24


def chain(w):
    """Up out of the slot, through the roof, and then into its shape: a coil, a pleated sheet with arrow heads, and a loose end still looking."""
    P = [pt(0.0, 470, 150), pt(0.12, 462, 260)]
    for t in np.linspace(0, 1, 10):
        a = 0.2 + 0.9 * t
        P.append(W.unit(pt(a, 470 * math.cos(1.45 * t), 300 + 220 * t)) * (468 + 70 * t))
    P += [UP * h for h in (590, 650, 710, 770)]
    L = W.resample(np.array(P), 46)
    w.part = "chain"
    for i, p in enumerate(L):
        bead(w, p, 17, BEAD, W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]))
    folded(w)


def coil(w, P, R, turns):
    """A wound ribbon along P: the commonest shape there is."""
    P = W.resample(np.array(P), 9)
    Q, f = [], None
    for i, p in enumerate(P):
        t = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        f = W.unit(np.cross(t, UP + 0.3 * OUT)) if f is None else W.unit(f - t * (f @ t))
        a = math.tau * turns * i / len(P)
        Q.append(p + (f * math.cos(a) + np.cross(t, f) * math.sin(a)) * R)
    w.part = "coil"
    Q = np.array(Q)
    w.rod(Q, 56, 12, 36, BEAD, normal=lambda q: q - P[int(np.argmin(np.linalg.norm(Q - q, axis=1)))], fill=0.94)
    return Q[-1]


def folded(w):
    """What it is making: three coils and a pleated sheet, joined end to end by loose thread, hung over the roof like a hat."""
    on = lambda a, b, r: (UP * math.cos(a) + (OUT * math.cos(b) + T * math.sin(b)) * math.sin(a)) * r
    loose = lambda *P: w.rod(room_line(P), 20, 18, 36, W.BLUE, fill=0.93)
    a = coil(w, [on(0.02 + 0.50 * t, 0.4 + 0.5 * t, 850 + 170 * t) for t in np.linspace(0, 1, 30)], 60, 5.5)
    b0, b1 = [on(0.62 + 0.10 * math.sin(3 * t), 1.5 + 1.25 * t, 1000) for t in np.linspace(0, 1, 30)], [on(0.46 + 0.62 * t, 3.3 + 0.35 * t, 1000) for t in np.linspace(0, 1, 30)]
    w.part = "thread"
    loose(a, on(0.70, 1.2, 1060), b0[0])
    b = coil(w, b0, 62, 6.5)
    w.part = "thread"
    loose(b, on(0.48, 2.95, 1080), b1[0])
    c = coil(w, b1, 62, 5.5)
    rows = 13
    ends = []
    for k in range(6):                                                       # six strands side by side, each running back beside the last, with an arrow at its head
        w.part = "sheet"
        for i in range(rows):
            t = (i + 0.5) / rows
            t = t if k % 2 == 0 else 1 - t
            p = on(0.44 + 0.105 * k, -0.22 - 1.05 * t / math.sin(0.44 + 0.105 * k) ** 0.6, 1000 + 15 * (-1) ** i)
            q = on(0.44 + 0.105 * k, -0.23 - 1.05 * t / math.sin(0.44 + 0.105 * k) ** 0.6, 1000 + 15 * (-1) ** i)
            along = W.unit(q - p) * (1 if k % 2 == 0 else -1)
            wide = 56 if i < rows - 3 else (92, 62, 26)[i - rows + 3]
            w.plate(p, W.unit(W.unit(p) + along * 0.24 * (-1) ** i), along, (wide, 10, 62), BEAD)
            if i in (0, rows - 1):
                ends.append(p)
    w.part = "thread"
    loose(c, on(1.15, 4.4, 1050), on(1.12, 5.0, 1040), ends[-1])


def room_line(P):
    P = [np.asarray(p, float) for p in P]
    for _ in range(3):
        P = [P[0]] + [x for a, b in zip(P[:-1], P[1:]) for x in (0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b)] + [P[-1]]
    return np.array(P)


def followers(w):
    """The same line is being read by two more, further along it, each with a shorter chain."""
    L = tape_line()
    for i in (6, 17, len(L) - 8, len(L) - 19):
        c = L[i]
        t = W.unit(L[i + 1] - L[i - 1])
        n = W.unit(c - t * (c @ t))
        u = np.cross(t, n)
        u = u if u @ UP > 0 else -u
        n = np.cross(u, t)
        for part, dom, R, m, lo, hi, off in (("great half", BIG, 124, 74, 0.02, 0.93, 62), ("small half", SMALL, 98, 52, -1.0, -0.10, -44)):
            w.part = part
            for d in W.fibonacci(m):
                if not lo < d[2] < hi:
                    continue
                o = t * d[0] + n * d[1] + u * d[2]
                p = c + u * off + o * R
                r = np.linalg.norm(p)
                if r < 1150:
                    w.plate(p, o, W.tangent_pair(o)[0], (R * 0.34, 12, R * 0.34), dom)
        w.part = "chain"
        for k in range(7 if i < 20 else 4):
            q = c + u * (62 + 124 + 30 * k) + t * 26 * math.sin(1.1 * k) + n * 26 * math.cos(1.1 * k) - W.unit(c) * 14 * k
            bead(w, q, 14, BEAD, u)


def comers(w):
    """Carriers on their way, each with its bead, and one or two going home without."""
    e = setting.Empty(w, LENS, 400)
    for k, p in enumerate(e.places(40, 92, 230)):
        q = W.unit(p)
        a, b = W.tangent_pair(q)
        u = W.unit(a * math.cos(2.4 * k) + b * math.sin(2.4 * k) + 0.5 * q * math.sin(k))
        s = W.unit(np.cross(u, q + 0.3 * a))
        size = min(165, 1.10 * float(e.clear(p)[0]))
        carrier(w, p - u * size * 0.6, u, s, size, (BEAD, SMALL, BIG)[k % 3], k % 4 != 3)


def build(w):
    tape(w)
    for k, a in enumerate((-0.27, 0.0, 0.27)):
        foot = pt(a, 560, 6)
        out = W.unit(pt(a, 1))
        carrier(w, foot + out * 10, UP, W.unit(np.cross(UP, out)), 205, BEAD, True)
    chain(w)
    halves(w)
    followers(w)
    comers(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (470 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "carrier", "letter", "tape", "chain", "coil", "sheet", "thread")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(LENS * 1168, UP * 90, 100),
    "slot": eye(pt(-0.95, 690, 30), pt(0.25, 520, 40), 96),
    "made": eye(W.unit(UP * 0.62 + OUT * 0.75) * 1150, UP * 860, 92),
    "along": eye(pt(1.9, 860, 40), pt(1.0, 540, -30), 94),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Chromosomes", "cytoplasm": ("Scriptorium", "streams"), "sky": "Tenpaces"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Halimeda", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Space"), ("WeaverBird", "Time"), ("Ant", "Charge"), ("Phage", "Mass"))]
HIVES = []
