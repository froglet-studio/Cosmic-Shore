"""A humpback at the top of its lunge, its mouth open round the core, with the ring of bubbles it blew still rising.

The narrow upper jaw arches over with a curtain of baleen down each side. The lower jaw is a pouch stretched along its
pleats, big enough to hold the core. The herring it was after are bursting out in front.
"""
import math

import numpy as np

import detail as D
import bodies as B
import world as W

KEY = "lunge"
SEED = 52
NAME = "The Lunge"
DESCRIPTION = "A great whale has come up under a shoal and closed its mouth round the core instead. Fly in with the fish, brush along the baleen, and get out at the corner of the jaw."
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Popped", "cytoplasm": ("Copepod", "clumps"), "sky": "Silentrunning"}
ORIGIN = {
    "maker": "one living whale, feeding: it blew a net of bubbles round a shoal and came up through the middle",
    "today": "a whale of the ladder grazes on what it touches; no creature herds its food or builds a trap for it",
    "needs": "a hunter that lays a ring of light prisms round its prey to hold them, then takes them all at once",
}
GO = W.unit(np.array([0.30, 0.80, 0.52]))                        # the way it is rising
TOP = W.unit(np.cross(GO, np.array([0.62, 0.10, -0.55])))
RIGHT = np.cross(GO, TOP)
PLEATS = 27


def place(s, f, r):
    """s from the front of the mouth (0) to the throat; f round it from the top of the head."""
    return (GO * math.cos(s) + (TOP * math.cos(f) + RIGHT * math.sin(f)) * math.sin(s)) * r


def low(s, x, out=0.0):
    """The pouch: x across it from one lip (-1) to the other (1)."""
    f = math.pi + x * (1.34 - 0.20 * math.cos(2 * s))
    r = 790 + 90 * math.sin(math.pi * min(1, s / 2.6)) * math.cos(x * 1.3)
    fold = math.cos(x * PLEATS * math.pi)
    return place(s, f, r + 15 * fold * math.sin(math.pi * min(1, max(0, (s - 0.55) / 2.0))) ** 0.5 + out)


def high(s, x, out=0.0):
    """The upper jaw: a narrow arch with a keel, wide at the back."""
    half = 0.20 + 0.34 * min(1, max(0, (s - 0.32) / 1.9)) ** 0.9
    f = x * half / max(0.35, math.sin(s)) ** 0.5
    return place(s, f, 868 + 46 * math.cos(x * math.pi / 2) + 34 * math.exp(-(x / 0.16) ** 2) + out)


def skin(w, at, s0, s1, rows, cols, dom, thick=5):
    for i in range(rows):
        for j in range(cols):
            s, x = s0 + (s1 - s0) * (i + 0.5) / rows, -1 + 2 * (j + 0.5) / cols
            d = dom(i, j, s, x)
            if d is None:
                continue
            a, b = at(s + (s1 - s0) / rows / 2, x) - at(s - (s1 - s0) / rows / 2, x), at(s, x + 1 / cols) - at(s, x - 1 / cols)
            w.plate(at(s, x), np.cross(a, b), a, (np.linalg.norm(b) * 0.86, thick, np.linalg.norm(a) * 0.88), d)


def jaws(w):
    w.part = "pleat"

    def pleat(i, j, s, x):
        if s > 2.45 and abs(x) < 0.5 and s < 2.9:                # the way down its throat
            return None
        k = j // 2
        return W.BLUE if j % 2 == 0 and k % 3 == 0 else W.TEAMS[(k // 3) % 3] if j % 2 else W.TEAMS[(k // 3 + 1) % 3] if s > 1.9 else W.TEAMS[(k // 3) % 3]
    skin(w, low, 0.60, 2.72, 38, 2 * PLEATS, pleat)
    w.part = "lip"
    for m in (-1, 1):
        w.rod([low(s, m * 1.02, 6) for s in np.linspace(0.56, 2.5, 80)], 46, 20, 40, lambda i, n, m=m: W.BLUE if i % 6 == 5 else W.TEAMS[(i // 6 + (m > 0)) % 3], normal=lambda p: p)
    w.rod([low(0.57, x, 4) for x in np.linspace(-1, 1, 50)], 46, 20, 40, lambda i, n: W.BLUE if i % 6 == 5 else W.TEAMS[(i // 6 + 2) % 3], normal=lambda p: p)
    w.part = "jaw"
    skin(w, high, 0.36, 2.74, 46, 13, lambda i, j, s, x: W.BLUE if j in (0, 6, 12) else W.TEAMS[(i // 5 + (j > 6)) % 3], 6)
    w.part = "cheek"                                             # where the jaws meet, behind the way out
    for m in (-1, 1):
        for i in range(13):
            for j in range(18):
                s, f = 2.12 + 0.62 * (i + 0.5) / 13, m * (0.66 + 1.12 * (j + 0.5) / 18)
                if i < 5 * math.sin(math.pi * (j + 0.5) / 18):   # the corner of the mouth curves in
                    continue
                c = place(s, f, 850 - 40 * math.sin(math.pi * (j + 0.5) / 18))
                e = place(s + 0.03, f, 1) - place(s - 0.03, f, 1)
                w.plate(c, c, e, (850 * math.sin(s) * 1.12 / 18 * 0.86, 5, 850 * 0.62 / 13 * 0.86), W.BLUE if (i + j) % 6 == 0 else W.TEAMS[(j // 6 + (m > 0)) % 3])
    w.part = "knob"                                              # the knobs a humpback wears, each with one stiff hair
    for k in range(39):
        s, x = 0.44 + 0.115 * (k // 3), (-0.62, 0.0, 0.62)[k % 3]
        p, n = high(s, x, 8), W.unit(high(s, x))
        t = W.tangent_pair(n)[0]
        for q in range(6):
            o = t * math.cos(q * math.tau / 6) + np.cross(n, t) * math.sin(q * math.tau / 6)
            w.plate(p + o * 15 + n * 5, o + n * 0.7, n - o * 0.7, (15, 4, 21), W.TEAMS[k % 3])
        w.plate(p + n * 32, t, n, (3.5, 3.5, 40), W.BLUE)
        if k % 5 == 0:
            w.sow(p + n * 20, n, W.LEDGE)
    for m in (-1, 1):                                            # the blowholes, and an eye at each corner of the mouth
        w.part = "blowhole"
        c = high(2.25, 0.16 * m, 26)
        for q in range(12):
            b = q * math.tau / 12
            n = W.unit(c)
            e = W.unit(high(2.15, 0.1 * m) - high(2.35, 0.1 * m))
            o = e * math.cos(b) * 1.7 + np.cross(n, e) * math.sin(b)
            w.plate(c + o * 25, n + o * 0.4, e * -math.sin(b) * 1.7 + np.cross(n, e) * math.cos(b), (14, 9, 18), W.BLUE)
        w.part = "eye"
        c = place(2.32, m * 1.24, 862)
        n = W.unit(c)
        x, y = W.tangent_pair(n)
        for j, (r, k) in enumerate(((16, 6), (32, 11), (50, 16), (70, 22), (92, 28))):
            for q in range(k):
                b = (q + 0.5 * (j % 2)) * math.tau / k
                o = x * math.cos(b) + y * math.sin(b)
                w.plate(c + o * r + n * (22 - r * r / 260), n + o * r / 130, x * -math.sin(b) + y * math.cos(b), (15, 5, math.tau * r / k * 0.84), W.BLUE if j in (0, 3) else W.TEAMS[(j + (m > 0)) % 3])


def baleen(w):
    w.part = "baleen"
    for m in (-1, 1):
        for k in range(84):                                      # plates hung edge to edge like pages, frayed at the inner side
            s = 0.52 + 1.92 * k / 83
            top = high(s, m * 0.90, -14)
            f0 = math.atan2(float(top @ RIGHT), float(top @ TOP))
            tall = 0.60 * math.sin(math.pi * (0.16 + 0.76 * k / 83)) ** 0.7
            line = [place(s + 0.03 * q, f0 + m * tall * q, 846 - 66 * q) for q in np.linspace(0, 1, 9)]
            along = W.unit(place(s + 0.05, f0, 800) - place(s - 0.05, f0, 800))
            w.rod(line, 34, 3.5, 38, W.TEAMS[(k // 7) % 3] if k % 7 else W.BLUE, normal=along, taper=lambda t: 1.2 - 0.7 * t)
            if k % 2:
                for q in (4, 6, 8):
                    w.plate(line[q] - W.unit(line[q]) * 22, along, -line[q] + (line[q] - line[q - 1]) * 6, (4, 3, 32), W.TEAMS[(k // 7 + 1) % 3])
            if k % 14 == 7:
                w.sow(line[8] - W.unit(line[8]) * 34, -W.unit(line[8]), W.WATER)


def herring(w):
    w.part = "herring"
    rng = np.random.default_rng(SEED)
    for k in range(520):                                         # a fountain of fish: out past the lips and over
        t = (k + 0.5) / 520
        f = k * W.GOLDEN
        s = (0.10 + 0.52 * ((k * 13) % 97) / 97)
        r = 520 + 560 * t + rng.normal() * 14
        p = place(s, f, r)
        if np.linalg.norm(p) > 1130:
            continue
        flow = W.unit(GO * (1.2 - 0.9 * t) + W.unit(p - GO * float(p @ GO)) * (0.3 + 1.2 * t) + np.cross(GO, W.unit(p)) * 0.45)
        side = W.unit(np.cross(flow, GO + rng.normal(size=3) * 0.25))
        tall = np.cross(side, flow)
        dom = W.TEAMS[int(f / math.tau * 3 + 6 * t) % 3]
        w.plate(p, side, flow, (15, 5, 32), dom)
        for m in (-1, 1):
            w.plate(p - flow * 21 + tall * m * 5, side, -flow + tall * m * 0.8, (5, 2.5, 15), W.BLUE if m > 0 else dom)


def bubble(w, c, r, k):
    """A bubble is drawn as its outline: three thin hoops and a glint."""
    x, y = W.tangent_pair(W.unit(c))
    n = W.unit(c)
    for i, ax in enumerate((n, x, y)):
        w.ring(c, ax, r + 2.2 * i, 5, 3, max(6, int(r / 3.6)), W.TEAMS[(k + (i == 2)) % 3] if i else W.BLUE)


def net(w):
    w.part = "bubble"
    for k in range(66):                                          # two and a half turns of a rising spiral, bigger as they near the top
        t = k / 65
        s = 2.62 - 1.95 * t
        f = k * 0.262 + 0.4
        bubble(w, place(s, f, 1068 + 22 * math.sin(k * 2.1)), 19 + 21 * t + 5 * math.sin(k * 1.7), k)
    w.part = "fizz"
    for k in range(260):
        t = k / 259
        p = place(2.66 - 2.0 * t, t * 17.2 + 0.4 + 0.10 * math.sin(k * 2.3), 1068 + 62 * math.sin(k * 1.1))
        w.add(p, W.frame(W.unit(p + GO * 90)), (8, 8, 8), W.TEAMS[k % 3] if k % 4 else W.BLUE)


def swirl(w):
    """Water caught in the mouth, turning on the core in long curls."""
    w.part = "swirl"
    for arm in range(9):
        for k in range(46):
            t = k / 45
            s = 0.18 + 2.5 * t
            f = arm * math.tau / 9 + 2.2 * math.sin(1.7 * t)
            a, b = place(s, f, 1), place(s + 0.05, arm * math.tau / 9 + 2.2 * math.sin(1.7 * (t + 0.02)), 1)
            for m in (-1, 1):
                q = W.unit(a + np.cross(a, W.unit(b - a)) * m * (0.012 + 0.035 * math.sin(math.pi * t)))
                w.plate(q * (426 + 8 * math.sin(math.pi * t)), q, b - a, (9, 4, 21), W.TEAMS[arm % 3] if m > 0 else W.BLUE if arm % 3 == 0 else W.TEAMS[(arm + 1) % 3])
    for k, d in enumerate(W.fibonacci(54)):
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def build(w):
    jaws(w)
    baleen(w)
    net(w)
    herring(w)
    swirl(w)
    a, b, c = W.TEAMS
    # its back is one colour and its pouch another, with a pale-throated stripe down the middle in the colour of the baleen
    pouch = lambda at, _i: c if math.cos(math.atan2(float(at @ RIGHT), float(at @ TOP)) - math.pi) > math.cos(0.33) else a
    D.paint(w, pleat=pouch, jaw=b, lip=b, cheek=b, knob=b, eye=c, baleen=c, herring=c, swirl=a)
    B.first(w, "blowhole")


SHOTS = {
    "whole": {"pos": (RIGHT * 1900 + GO * 900 + TOP * 250).tolist(), "target": [0.0, 0.0, 0.0], "fov": 54},
    "mouth": {"pos": (GO * 1500 + TOP * 260 - RIGHT * 260).tolist(), "target": (-TOP * 60).tolist(), "fov": 66},
    "baleen": {"pos": place(0.95, 0.95, 640).tolist(), "target": place(1.75, 0.75, 760).tolist(), "fov": 88},
    "pouch": {"pos": place(1.0, math.pi + 0.7, 600).tolist(), "target": place(1.9, math.pi + 0.1, 700).tolist(), "fov": 90},
}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.9},
    {"species": "GiantKelp", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 2.4},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Reed", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Heron", "Time"), ("Copepod", "Time"), ("Copepod", "Space"), ("Whale", "Mass"), ("Ray", "Charge"))]
HIVES = []
