"""An ocean sunfish lying on its side in the sun, with the core in its middle, and five small fish going over it for lice.

There is no more of it than this. People always look for the rest.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sunfish"
SEED = 1078
NAME = "That Is All There Is of It"
DESCRIPTION = "It looks like the front half of something. There is a face, and a fin up, and a fin down, and then a frill, where whoever was making it was called away. It is two tons of fish and has nearly no tail. It lies on its side at the top of the sea to get warm, and small fish come and clean it. Fly out along the tall fin, down past the face, and look into the mouth it can never quite shut."
PARTS = {"nucleus": "Anglerfish", "membrane": "Breach", "cytoplasm": ("Sunnyspell", "even"), "sky": "Flukes"}
ORIGIN = {
    "maker": "a living sunfish, and the jellies that it is made out of",
    "today": "a creature has a front and a back",
    "needs": "a creature that comes to be looked after: it lies still on purpose, and lets smaller ones take what they want off its skin",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, FRILL, FIN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    r2 = x * x + y * y
    n = W.unit(at(-0.00124 * x, -0.00124 * y, 1.0))
    return at(x, y, -600 + 0.00062 * r2) + n * up, n


# the outline: degrees (0 is the tail end, which is on the left of the picture), and how far out the edge is
EDGE = [(-180, 1030), (-165, 1000), (-150, 940), (-130, 860), (-110, 800), (-90, 770), (-60, 760), (-40, 750), (-20, 760), (0, 770), (20, 760), (40, 750), (60, 760), (90, 770), (110, 800), (130, 860), (150, 950), (165, 1015), (180, 1030)]


def edge(a):
    k = np.array(EDGE, float)
    return float(np.interp((a + 180) % 360 - 180, k[:, 0], k[:, 1]))


def swell(r, top):
    """It is as thick as a boat in the middle and thin at the edge."""
    return 120 * math.sqrt(max(0.0, 1 - (r / (top + 30)) ** 2))


def flank(w):
    for row in range(21):
        r = 70 + 48 * row
        n = max(8, int(math.tau * r / 54))
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * 360
            top = edge(a)
            if r > top - 8:
                continue
            x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            if math.hypot(x + 800, y - 190) < 104:
                continue
            up = swell(r, top)
            p, nn = on(x, y, up)
            if not 470 < np.linalg.norm(p) < 1130:
                continue
            q, _ = on(x * 1.03, y * 1.03, swell(r * 1.03, top))
            w.part = "belly" if r < 500 else "flank"
            # blotches, as on the real one
            pale = math.sin(x * 0.011 + 1.3) + math.sin(y * 0.013 + 0.7 * math.sin(x * 0.008)) > 1.05
            w.plate(p, W.unit(np.cross(W.unit(q - p), np.cross(nn, q - p))), W.unit(q - p), (math.tau * r / n * 0.89, 8, 43), W.BLUE if pale else SKIN)


def frill(w):
    """Where the tail would be."""
    for i in range(25):
        a = -47 + 94 * i / 24
        wave = 1 + 0.10 * math.cos(math.radians(a) * 14)
        for j in range(5):
            r = edge(a) + 20 + 43 * j
            if r > (edge(a) + 190) * wave:
                continue
            x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
            p, nn = on(x, y, 26 * math.sin(a * 0.5 + j * 0.7))
            if np.linalg.norm(p) > 1132:
                continue
            q, _ = on(x * 1.03, y * 1.03, 26 * math.sin(a * 0.5 + j * 0.7))
            w.part = "frill"
            w.plate(p, nn, W.unit(q - p), (math.radians(94 / 24) * r * 0.86, 24, 38), W.BLUE if j == 4 else FRILL)


def fins(w):
    for m in (-1, 1):
        for j in range(11):                                                # tall, stiff, and swept back
            t = j / 10
            y = m * (742 + 32 * j)
            mid, half = 170 + 150 * t, 250 * (1 - 0.70 * t)
            n = max(2, int(2 * half / 48))
            for i in range(n):
                x = mid - half + 2 * half * (i + 0.5) / n
                p, nn = on(x, y, 10)
                if not 480 < np.linalg.norm(p) < 1135:
                    continue
                q, _ = on(x + 8, y + m * 24, 10)
                w.part = "fin"
                w.plate(p, nn, W.unit(q - p), (2 * half / n * 0.88, 20, 32), W.BLUE if i == 0 and j % 2 else FIN)
    for j in range(5):                                                     # and a small round one on the side, that does the steering
        for i in range(5 if j < 3 else 3):
            u = (i - (2 if j < 3 else 1)) * 44
            x, y = -470 + 0 * j + 44 * j, 60 + u + 10 * j
            p, nn = on(x - 130, y - 10, 190 + 22 * j)
            w.part = "paddle"
            if 470 < np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(nn - X * 0.5), X, (40, 18, 40), FIN)


def face(w):
    p, nn = on(-800, 190, 96)
    w.part = "eye"
    for r, dom, k in ((96, FRILL, 0), (62, FIN, 14), (24, W.BLUE, 24)):
        w.ring(p + nn * k, nn, r, 27 if r > 20 else 16, 30 if r > 20 else 18, 26, dom, face="axis")
    m0, n0 = on(-1015, -30, 30)                                            # an o, for ever
    d = W.unit(on(-1040, -30, 40)[0] - on(-980, -30, 40)[0])
    w.part = "mouth"
    for k, (r, dom) in enumerate(((78, FRILL), (62, FRILL))):
        w.ring(m0 + d * (-10 + 30 * k), d, r, 34, 36, 26, dom, face="axis")
    for i in range(6):
        f = i / 6 * math.tau
        w.part = "tooth"
        u = nn * math.cos(f) + np.cross(d, nn) * math.sin(f)
        w.plate(m0 + d * 20 + u * 42, u, d, (30, 14, 40), W.BLUE)
    for j in range(4):                                                     # one gill, a slit
        a, n1 = on(-655 - 8 * abs(j - 1.5) ** 2, 60 + 44 * (j - 1), 132)
        w.part = "gill"
        w.plate(a, n1, Y, (16, 26, 38), FRILL)


def cleaners(w):
    for i, (x, y, u, s) in enumerate(((-560, 520, 210, 1.3), (600, 400, 210, 1.4), (300, -640, 210, 1.2), (-640, -480, 220, 1.35), (760, -300, 190, 1.2))):
        p, nn = on(x, y, u)
        t = 1.3 * i
        e = W.unit(X * math.cos(t) + Y * math.sin(t) - nn * 0.55)
        o = W.unit(nn - e * (nn @ e))
        s_ = np.cross(o, e)
        w.part = "cleaner"
        ball(w, hold(p, 500, 1080), (s_, o, e), (26 * s, 44 * s, 82 * s), 40, (24, 15, 28), lambda q, d: W.BLUE if abs(d[1]) < 0.3 else FIN)
        for m in (-1, 1):
            w.plate(hold(p - e * 108 * s + o * m * 24, 470, 1130), s_, W.unit(-e + o * m * 0.7), (26, 12, 48), FIN)


def build(w):
    face(w)
    fins(w)
    cleaners(w)
    frill(w)
    flank(w)
    B.first(w, "eye", "mouth", "tooth", "gill", "cleaner", "paddle", "fin", "frill", "flank", "belly")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-700, 200, 860).tolist(), "target": at(-620, 60, -100).tolist(), "fov": 108},
    "fin": {"pos": at(760, 780, 420).tolist(), "target": at(150, 500, -200).tolist(), "fov": 110},
    "mouth": {"pos": at(-1070, -260, 420).tolist(), "target": at(-600, 0, -200).tolist(), "fov": 110},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mola", "Space"), ("Nettle", "Charge"), ("Angelfish", "Time"), ("Gull", "Mass"))]
HIVES = []
