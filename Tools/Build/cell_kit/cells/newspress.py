"""Five presses, running, with tomorrow on them.

The paper is five miles long and comes off the reel at thirty miles an hour. It goes over one roller and under the next, so that each side is
printed in turn and it is never slack anywhere, and at the far end a knife and a fold turn it into something with a front page.
"""
import math

import numpy as np

import land
import world as W

KEY = "newspress"
SEED = 1297
NAME = "Hold the Front Page"
DESCRIPTION = "Five great presses run at full speed, with one endless sheet of paper racing over and under the rollers. Finished papers flap off the end and away round the world. Follow the sheet up from the reel and over the top, or slip between the drums."
ORIGIN = {
    "maker": "a line of rollers that hand one long skin from each to the next",
    "today": "belts here go once round two wheels (Clockwork)",
    "needs": "a sheet that is pulled tight round every drum it meets",
}
H = W.frame([0.72, 0.31, 0.62], [0.6, 0.5, -0.6])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(5)]
#          along, up, radius, which way the sheet goes round it
ROLLS = [(-190, 100, 68, 1), (-190, 232, 24, -1), (-98, 118, 34, 1), (-98, 214, 34, -1), (-98, 322, 34, 1), (-2, 262, 34, -1), (-2, 150, 34, 1),
         (92, 132, 34, -1), (92, 240, 34, 1), (92, 340, 34, -1), (172, 392, 20, 1), (222, 250, 22, 1)]
WIDE = 116.0
GLYPHS = {"E": "111100111100111", "T": "111010010010010", "A": "010101111101101", "O": "111101101101111", "I": "111010010010111", "N": "101111111111101",
          "S": "111100111001111", "H": "101101111101101", "R": "110101110101101", "D": "110101101101110", "L": "100100100100111", "U": "101101101101111"}


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.33 * k + 0.5
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def path():
    """The sheet's line through the rollers: straight from each to the next, and round every drum the way it turns."""
    tang = []
    for (x0, y0, r0, s0), (x1, y1, r1, s1) in zip(ROLLS, ROLLS[1:]):
        v = np.array([x1 - x0, y1 - y0], float)
        L = np.linalg.norm(v)
        g = v / L
        n = np.array([-g[1], g[0]])
        # leave the first on the side s0 and come to the second on the side s1
        c = (s0 * r0 - s1 * r1) / L
        c = max(-0.999, min(0.999, c))
        m = n * math.sqrt(1 - c * c) + g * c
        tang.append((np.array([x0, y0]) + m * s0 * r0, np.array([x1, y1]) + m * s1 * r1))
    P = [tang[0][0]]
    for i, (a, b) in enumerate(tang):
        P.append(b)
        if i + 1 < len(tang):
            x, y, r, s = ROLLS[i + 1]
            c = np.array([x, y])
            e0, e1 = (math.atan2(*(q - c)[::-1]) for q in (b, tang[i + 1][0]))
            turn = -s
            while (e1 - e0) * turn < 0:
                e1 += math.tau * turn
            if abs(e1 - e0) > math.pi * 1.7:
                e1 -= math.tau * turn
            for t in np.linspace(0, 1, 12)[1:]:
                e = e0 + (e1 - e0) * t
                P.append(c + r * np.array([math.cos(e), math.sin(e)]))
    return np.array(P)


PATH = path()


def press(w, k):
    d, x, y = axes(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    at = lambda u, v, q=0.0: d * (G0 + v) + x * u + y * q
    # the sheet, five columns wide: a headline, a picture and a good deal of small print
    P = W.resample(np.column_stack([PATH, 0 * PATH[:, 0]]), 23.0)[:, :2]
    cols = 5
    w.part = "sheet"
    for i in range(len(P) - 1):
        m = (P[i] + P[i + 1]) / 2
        g = P[i + 1] - P[i]
        L = np.linalg.norm(g)
        g3 = W.unit(x * g[0] + d * g[1])
        n3 = np.cross(g3, y)
        row = i % 9
        for c in range(cols):
            if row in (0, 1):
                hue = team
            elif row in (3, 4, 5) and c in (0, 1, 2):
                hue = other
            elif row in (4, 6, 8) and c >= 3:
                hue = third
            else:
                hue = W.BLUE
            w.plate(at(m[0], m[1], (c - (cols - 1) / 2) * WIDE / cols) + n3 * 2, n3, g3, (WIDE / cols * 0.90, 3.5, L * 0.92), hue)
    # drums, a little narrower than the sheet is far off, with a toothed wheel on one end
    for j, (u, v, r, s) in enumerate(ROLLS):
        w.part = "drum"
        reel = j == 0
        n = max(6, int(math.tau * r / 20))
        rr = r - 9
        for i in range(n):
            e = math.tau * i / n
            o = x * math.cos(e) + d * math.sin(e)
            for q in (-1, 0, 1):
                w.plate(at(u, v, q * WIDE / 3) + o * rr, o, y, (math.tau * rr / n * 0.86, 6, WIDE / 3 * 0.90), third if i % 3 == 0 and not reel else W.BLUE)
        w.part = "wheel"
        for z in (1, -1):
            if z > 0 and 1 < j < 10:
                m = max(8, int(math.tau * (r + 6) / 15))
                for i in range(m):
                    e = math.tau * i / m
                    o = x * math.cos(e) + d * math.sin(e)
                    w.plate(at(u, v, WIDE / 2 + 20) + o * r, y, o, (8, 9, 15), team if i % 2 else other)
                w.rod([at(u, v, WIDE / 2 + 6), at(u, v, WIDE / 2 + 34)], 11, 11, 14, W.BLUE, normal=d, fill=0.94)
            elif reel:
                for i in range(12):
                    e = math.tau * i / 12
                    o = x * math.cos(e) + d * math.sin(e)
                    w.plate(at(u, v, z * (WIDE / 2 + 9)) + o * 45, y, o, (20, 6, 38), other if i % 2 else team)
    # the frame: four uprights a side, tied across
    w.part = "frame"
    for z in (1, -1):
        q = z * (WIDE / 2 + 46)
        for u, top in ((-146, 290), (-50, 390), (44, 390), (134, 420)):
            w.rod([at(u, 0, q), at(u, top, q)], 17, 13, 27, W.BLUE, normal=y, fill=0.94)
        for (a, b) in (((-146, 286), (-50, 386)), ((-50, 386), (44, 386)), ((44, 386), (134, 416)), ((-146, 60), (134, 60))):
            w.rod([at(a[0] + 11, a[1], q), at(b[0] - 11, b[1], q)], 11, 11, 27, other, normal=y, fill=0.93)
    for u, v in ((-50, 398), (44, 398), (134, 428)):
        w.rod([at(u, v, -WIDE / 2 - 52), at(u, v, WIDE / 2 + 52)], 13, 11, 27, W.BLUE, normal=d, fill=0.93)
    # the folder, and a gangway for the man with the oil can
    w.part = "frame"
    for i in range(9):
        t = i / 8
        for z in (1, -1):
            w.plate(at(222 + 16 * t, 222 - 150 * t, z * (56 - 40 * t)), W.unit(y * z + x * 0.4), W.unit(-d + x * 0.1), (30, 5, 17), third if i % 2 else team)
    # finished papers, off the end and up
    a = W.unit(at(250, 60))
    go = W.unit(x - a * (x @ a))
    for i in range(24):
        q = 0.05 + 0.052 * i
        c = W.unit(a * math.cos(q) + go * math.sin(q) + y * 0.16 * math.sin(0.55 * i + k) * min(1, i / 5))
        h = 520 + 440 * (1 - math.exp(-i / 6.5)) + 30 * math.sin(1.1 * i)
        g = W.unit(go * math.cos(q) - a * math.sin(q))
        paper(w, c * h, W.unit(c + 0.9 * y * math.sin(1.3 * i) + 0.5 * g * math.cos(0.9 * i)), g, i, team, other)


def paper(w, c, n, g, i, team, other):
    """Two leaves on a fold, flapping."""
    g = W.unit(g - n * (g @ n))
    s = np.cross(n, g)
    f = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(1.7 * i))
    w.part = "paper"
    for z in (1, -1):
        u = W.unit(s * z + n * f)
        m = np.cross(g, u) * z
        for j, hue in enumerate((team, W.BLUE, W.BLUE, other if z > 0 else W.BLUE)):
            w.plate(c + u * 14.5 + g * (13.5 - 9.5 * j if j else 14.5), m, g, (25, 3, (8.5, 8.0, 8.0, 8.0)[j]), hue)


def type_(w):
    """Letters for the headline, back to front as they have to be, in the order they are most wanted."""
    F = W.fibonacci(24) @ H.T
    pick = [d for d in F if max(d @ s for s in SPOTS) < 0.80][:12]
    for i, (d, ch) in enumerate(zip(pick, "ETAOINSHRDLU")):
        a, b = W.tangent_pair(d)
        t = 2.1 * i
        c = d * (690 + 210 * ((i * 0.618) % 1.0))
        n = W.unit(a * math.cos(t) + b * math.sin(t) + 0.3 * d)
        v = W.unit(d - n * (d @ n))
        s = np.cross(v, n)
        hue = W.TEAMS[i % 3]
        w.part = "letter"
        for q, bit in enumerate(GLYPHS[ch]):
            if bit == "1":
                w.plate(c + n * 27 + s * (1 - q % 3) * 27 + v * (2 - q // 3) * 27, n, v, (25, 22, 25), hue)
        w.part = "body"
        for p in range(3):
            for q in range(4):
                w.plate(c + s * (p - 1) * 36 + v * (q - 1.5) * 39, n, v, (33, 22, 36), W.BLUE)
        for j in range(3):                                       # the nick, so a hand knows which way up it is
            w.plate(c - v * 82 + s * (j - 1) * 34, v, s, (15, 6, 30), W.TEAMS[(i + 1) % 3])


def ground(w):
    """Set type, wall to wall: lines of it, and leads between, and a rule under every ninth."""
    J = 49
    for j in range(J):
        q = math.pi * (j + 0.5) / J
        n = max(4, int(math.tau * G0 * math.sin(q) / 28))
        rng = np.random.default_rng(SEED + j)
        gap = 0
        for i in range(n):
            e = math.tau * i / n
            d = H @ np.array([math.sin(q) * math.cos(e), math.cos(q), math.sin(q) * math.sin(e)])
            gap -= 1
            if gap < 0:
                gap = int(rng.integers(2, 8))
            rule = j % 7 == 3
            w.part = "type"
            high = 0 if gap == 0 else 5
            head = j % 14 in (5, 6) and gap
            w.plate(d * (G0 - 8 + high), d, np.cross(d, H[:, 1]), (math.pi * G0 / J * (0.35 if rule else 0.84), 7 + high, math.tau * G0 * math.sin(q) / n * 0.88), W.TEAMS[(j // 14 + int(3 * i / n)) % 3] if rule or head else W.BLUE)
            if (i + 5 * j) % 53 == 0:
                w.sow(d * (G0 + 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(5):
        press(w, k)
    type_(w)
    ground(w)
    land.first(w, "sheet", "letter", "paper", "wheel", "frame", "drum", "body", "type")


def by(k, u, v, q, look=(0, 220, 0), fov=82):
    d, x, y = axes(k)
    f = lambda a, b, c: d * (G0 + b) + x * a + y * c
    return {"pos": f(u, v, q).tolist(), "target": f(*look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "press": by(0, -60, 260, -430),
    "reel": by(1, -400, 230, -160, (-150, 160, 0)),
    "sheet": by(2, 20, 470, -210, (0, 260, 0)),
    "papers": by(3, 520, 330, -200, (250, 200, 0), 86),
    "gears": by(4, 60, 230, 420),
}
PARTS = {"nucleus": "Meander", "membrane": "Thisoneisoverdue", "cytoplasm": ("Raceday", "streams"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Calla", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Swallow", "Space", 5))]
HIVES = []
