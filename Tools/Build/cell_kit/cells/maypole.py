"""What the young trees do on the first of May when there is nobody in the wood.

At one end of the world they are dancing the ribbons on, over and under, and the plait has come half way down the pole. At the
other end they have gone round the other way and it is coming off again.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "maypole"
SEED = 1081
NAME = "Maypole"
DESCRIPTION = "On the first morning of May, when nobody is there to see, the young trees pull up their roots and dance. Each one has a ribbon. Half go one way round and half the other, over and under, and the pole wears the plait they make. Fly in under the ribbons and join on."
ORIGIN = {
    "maker": "living flora that keep a holiday",
    "today": "a flora never leaves the place it was sown",
    "needs": "a flora that walks one day in the year, and a shape made of the paths it took",
}
AX = W.unit(np.array([0.24, 0.90, 0.36]))
X, Y = W.tangent_pair(AX)
N = 9
TOP = 1118.0


def at(rho, a, z, end):
    return (X * math.cos(a) + Y * math.sin(a)) * rho + AX * z * end


def lay(w, pts, face, wide, step, dom, fill=0.93):
    """A ribbon: one flat run whose face is given at each point."""
    q = W.resample(pts, step)
    for a, b in zip(q[:-1], q[1:]):
        c = (a + b) / 2
        w.plate(c, face(c), b - a, (wide, 6, np.linalg.norm(b - a) * fill), dom)


def dancer(w, d, hand, turn, dom, skirt, crown, k):
    """A young tree on its toes: a bent stem, a skirt swung out by the turn, one arm up to the ribbon and one out."""
    o = W.unit(np.cross(AX, d)) * turn                          # the way it is going
    H = 330
    lean = o * 0.25
    foot = d * (T.FLOOR + 26)
    p = lambda t: foot + d * H * t + (lean - W.unit(o * 0.4 + d * 0) * 0.35 * math.sin(math.pi * t)) * H * 0.42 * t
    w.part = "stem"
    T.stem(w, [p(t) for t in np.linspace(0, 1, 12)], lambda t: 16 - 5 * t, 6, 30, dom, thick=7)
    for j in range(5):                                          # roots, the toes
        h = T.round_about(d, j * math.tau / 5 + k)
        w.rod([foot + h * (12 + 44 * t) + d * (12 - 30 * t * t) for t in (0, 0.5, 1)], 10, 8, 24, dom)
    ax = W.unit(p(0.55) - p(0.45))
    x, y = W.tangent_pair(ax)
    w.part = "skirt"                                            # three tiers of leaves, each wider, all swept one way
    for j in range(3):
        c = p(0.60 - 0.13 * j)
        R = 62 + 30 * j
        m = 7 + j
        for q in range(m):
            a = q * math.tau / m + 0.4 * j
            h = x * math.cos(a) + y * math.sin(a)
            s = np.cross(ax, h) * turn
            g = W.unit(h - ax * 0.45 - s * 0.55)
            T.leaf(w, c + h * 17, g, W.unit(ax + h * 0.4), R, 44 + 5 * j, skirt, fold=0.25, thick=5)
    w.part = "arm"
    s0 = p(0.80)
    w.rod([s0 + (hand - s0) * t + d * 22 * math.sin(math.pi * t) for t in np.linspace(0.06, 1, 6)], 11, 11, np.linalg.norm(hand - s0) / 6, dom)
    e = s0 - o * 92 + d * 40 - AX * 20
    w.rod([s0 + (e - s0) * t + d * 16 * math.sin(math.pi * t) for t in np.linspace(0.08, 1, 5)], 10, 10, 22, dom)
    for j in range(5):
        h = W.unit(-o + T.round_about(o, j * 1.26) * 0.8)
        T.leaf(w, e + h * 5, h, d, 34, 20, skirt, fold=0.3, thick=4)
    w.part = "crown"                                            # and a round head of leaves
    c = p(1.0) + d * 46
    for j in range(38):
        z = 1 - 2 * (j + 0.5) / 38
        a = j * W.GOLDEN
        n = W.unit(d * z + (T.round_about(d, a)) * math.sqrt(1 - z * z))
        g = W.unit(np.cross(n, o) + n * 0.2 + d * 0.5)
        w.plate(c + n * 50, n, g, (25, 7, 31), crown)


def build(w):
    a0, a1, a2 = W.TEAMS
    for end in (1, -1):
        w.part = "pole"
        T.stem(w, [AX * end * z for z in np.linspace(T.FLOOR + 5, TOP + 8, 30)], lambda t: 40 - 8 * t, 8, 42, a2 if end > 0 else a0, thick=9, stagger=0.5)
        w.part = "wreath"                                       # hung at the top, where the ribbons start
        for j in range(12):
            a = j * math.tau / 12
            c = at(74, a, TOP - 34, end)
            h = X * math.cos(a) + Y * math.sin(a)
            for q in range(3):
                g = W.unit(h * math.cos(q * 2.1) + AX * math.sin(q * 2.1) + np.cross(AX, h) * 0.7)
                T.leaf(w, c, g, W.unit(np.cross(g, np.cross(AX, h))), 40, 22, W.TEAMS[(j + q) % 3], fold=0.3, thick=5)
        low = 770 if end > 0 else 905                           # how far down the plait has come
        turns = (TOP - 60 - low) / 235
        for turn in (1, -1):
            for i in range(N):
                b0 = i * math.tau / N + (0.5 * math.tau / N if turn < 0 else 0)
                dom = W.TEAMS[i % 3]
                # over and under on the way down the pole
                pts = []
                for t in np.linspace(0, 1, 60):
                    z = TOP - 60 + (low - TOP + 60) * t
                    b = b0 + turn * turns * math.tau * t * 0.5
                    weave = 11 * math.cos(turns * N * math.pi * t + math.pi * i + (0 if turn > 0 else math.pi))
                    pts.append(at(66 + weave, b, z, end))
                b1 = b0 + turn * turns * math.pi
                w.part = "plait"
                lay(w, pts, lambda p: p - AX * (p @ AX), 24, 26, dom)
                # then out, on the breeze, to the hand that holds it
                far = 800 if turn > 0 else 700
                lift = 440 if turn > 0 else 560
                b2 = b1 + turn * 0.62
                hand = at(far, b2, lift, end)
                run = []
                for t in np.linspace(0.03, 1, 40):
                    rho = 70 + (far - 70) * t ** 1.15
                    z = low + (lift - low) * t + 46 * math.sin(math.pi * t)
                    run.append(at(rho, b1 + (b2 - b1) * t ** 0.8, z + 10 * math.sin(9 * t + i), end))
                w.part = "ribbon"
                lay(w, run, lambda p: AX * end + (p - AX * (p @ AX)) / 1400, 34, 36, dom, fill=0.95)
                w.part = "tail"                                 # what is left over, blowing behind
                o = np.cross(AX * end, W.unit(hand - AX * (hand @ AX))) * -turn * end
                lay(w, [hand + o * 150 * t + AX * end * (26 * math.sin(5 * t)) for t in np.linspace(0.08, 1, 12)], lambda p: AX * end, 30, 30, dom)
                d = W.unit(hand * 1.0 - AX * end * 60)
                dancer(w, d, hand, turn * end, T.after(dom), T.after(dom), dom, i)
    for i in range(26):
        a = i * W.GOLDEN
        d = W.unit(at(1.0, a, 0.34 * math.sin(i * 1.7), 1))
        w.sow(d * (T.FLOOR + 2), d, W.BED)


A0 = 0.62 + (1118 - 60 - 770) / 235 * math.pi
SHOTS = {
    "whole": {"pos": (AX * 560 + X * 960).tolist(), "target": (AX * 420 - X * 60).tolist(), "fov": 100},
    "pole": {"pos": (AX * 690 + Y * 330).tolist(), "target": (AX * 900).tolist(), "fov": 92},
    "dancer": {"pos": at(1010, A0 + 0.26, 330, 1).tolist(), "target": at(660, A0, 330, 1).tolist(), "fov": 88},
    "under": {"pos": at(470, 2.0, 430, 1).tolist(), "target": at(150, 2.0, 900, 1).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Maypole", "membrane": "PaperChains", "cytoplasm": ("Pirouette", "streams"), "sky": "Storyontopofstory"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Space"), ("Dragonfly", "Charge"), ("LeafInsect", "Mass"), ("Wisp", "Charge"), ("Beetle", "Space"))]
HIVES = []
