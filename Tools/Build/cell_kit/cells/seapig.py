"""A sea pig walking along the bottom of the sea with its dinner showing, and its dinner is the core.

It is a balloon with legs. It is as happy as it looks.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seapig"
SEED = 1090
NAME = "It Walked All the Way Here on Its Own"
DESCRIPTION = "It is a pink balloon full of water that lives in the dark at the very bottom, and it has feet. It has more feet than it needs. Two pairs of them have ended up on its back, and it holds them in the air. It walks about after whatever has fallen, and when it finds something nice you can see it going down. The core is something nice. Fly in at the side, once round, and out between the feet."
PARTS = {"nucleus": "Oilrig", "membrane": "Walkingtown", "cytoplasm": ("Slowlane", "even"), "sky": "Curlytails"}
ORIGIN = {
    "maker": "living sea pigs, on foot, all facing the same way",
    "today": "what falls to the bottom of a cell stays there",
    "needs": "a creature that walks along the bottom and clears up, so that nothing that falls is wasted",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, FEET, MUD = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AX = (690, 500, 510)                                                       # along, up, and across


def onskin(d, k=1.0):
    p = np.array([d[0] * AX[0], d[1] * AX[1], d[2] * AX[2]]) * k
    n = W.unit(np.array([d[0] / AX[0], d[1] / AX[1], d[2] / AX[2]]))
    return p, n


def axes(d):
    """The same, in the cell's own directions."""
    p, n = onskin(d)
    return X * p[0] + Y * p[1] + Z * p[2], X * n[0] + Y * n[1] + Z * n[2]


def balloon(w):
    N = 19
    for i in range(N):                                                     # hoops, from the front end to the back
        u = -0.95 + 1.90 * (i + 0.5) / N
        rr = math.sqrt(1 - u * u)
        m = max(8, int(math.tau * rr * 505 / 58))
        for j in range(m):
            f = (j + 0.5 * (i % 2)) / m * math.tau
            d = np.array([u, rr * math.cos(f), rr * math.sin(f)])
            window = d[2] > 0.30 and -0.62 < d[1] < 0.66 and abs(u) < 0.80
            if window and i % 3 != 1:
                continue
            p, n = axes(d)
            t = -Y * math.sin(f) + Z * math.cos(f)
            wart = (i * 7 + j * 3) % 23 == 0
            w.part = "window" if window else "skin"
            w.plate(p, n, t - n * (t @ n), (30 if window else 50, 13, 55), W.BLUE if window or wart else SKIN)
    for m in (-1, 1):                                                      # and a seam along each side
        L = [axes(W.unit(np.array([math.cos(a), 0.70, 0.72 * m])) * 1.03)[0] for a in np.linspace(0.5, math.pi - 0.5, 30)]
        w.part = "seam"
        w.rod(W.resample(np.array(L), 48), 26, 22, 44, FEET)


def tube(w, P, r0, r1, part, dom, foot=True):
    R = W.resample(np.array([hold(p, 470, 1125) for p in B.bezier(P, 30)]), 38)
    b = B.Body(B.path(R), [(0, r0), (0.7, (r0 + r1) / 2), (1, r1)], None)
    skin(w, b, max(5, len(R)), 32, 16, lambda s, f, i, q: (part, W.BLUE if i % 4 == 3 else dom))
    if foot:
        e = R[-1]
        z = W.unit(R[-1] - R[-2])
        w.part = "sole"
        ball(w, e + z * 6, (np.cross(z, W.unit(np.cross(z, X))), z, W.unit(np.cross(z, X))), (r1 + 26, 26, r1 + 26), 22, (28, 18, 28), dom)


def feet(w):
    for i in range(6):
        x = 470 - 188 * i
        for m in (-1, 1):
            d = W.unit(np.array([x / AX[0], -0.74, 0.52 * m]))
            p, n = axes(d)
            step = 60 * math.sin(i * 2.4 + (1.6 if m > 0 else 0))
            lift = 70 if (i + (m > 0)) % 3 == 0 else 0
            tube(w, [p - n * 6, p + n * 130, p + n * 170 - Y * 90 + X * step, at(p @ X + step * 1.5, -800 + lift, (p @ Z) + 150 * m)], 62, 44, "foot", FEET)
    for x, m, L, lean in ((330, 1, 420, 0.35), (330, -1, 420, 0.35), (-300, 1, 330, -0.5), (-300, -1, 330, -0.5)):   # the ones that got left on top
        d = W.unit(np.array([x / AX[0], 0.88, 0.34 * m]))
        p, n = axes(d)
        tube(w, [p - n * 6, p + n * L * 0.5 + X * lean * 60, p + n * L * 0.85 + X * lean * 260 + Z * m * 60, p + n * L * 0.95 + X * lean * 480 + Z * m * 130], 54, 20, "feeler", FEET, foot=False)


def mouth(w):
    """Ten small hands, for putting things in."""
    c, n = axes(W.unit(np.array([0.90, -0.42, 0.14])))
    u = W.unit(np.cross(n, Y))
    v = np.cross(n, u)
    w.part = "lip"
    w.ring(c + n * 22, n, 96, 36, 34, 36, W.BLUE, face="axis")
    for i in range(10):
        f = i / 10 * math.tau
        o = u * math.cos(f) + v * math.sin(f)
        P = [c + n * 20 + o * 110, c + n * 90 + o * 170, c + n * 170 + o * 170 - Y * 20]
        R = W.resample(np.array([hold(p, 500, 1120) for p in B.bezier(P, 20)]), 34)
        w.part = "hand"
        w.rod(R, 40, 28, 33, FEET, normal=o)
        g = W.unit(R[-1] - R[-2])
        for q in range(5):
            e = W.unit(g * 0.7 + (np.cross(o, g) * (q - 2) * 0.5))
            w.plate(hold(R[-1] + e * 38, 500, 1132), W.unit(np.cross(e, np.cross(o, g))), e, (17, 15, 42), W.BLUE if q % 2 else FEET)


def mud(w):
    st = 56
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, z = i * st, j * st + 28 * (i % 2)
            y = -868 + 20 * math.sin(x / 150 + z / 260) + 14 * math.sin(z / 90)
            r = math.sqrt(x * x + y * y + z * z)
            if r > 1125:
                continue
            print_ = any(abs(abs(z) - 480) < 60 and abs(((x + 60) % 188) - 94) < 42 for _ in (0,)) and x < -300
            p = at(x, y - (24 if print_ else 0), z)
            w.part = "mud"
            w.plate(p, W.unit(at(-0.10 * math.cos(x / 150 + z / 260), 1, -0.12 * math.cos(z / 90))), X, (47, 20, 48), W.BLUE if print_ or (i * 5 + j * 11) % 17 == 0 else MUD)


def rest(w):
    """The others, who also heard."""
    for x, y, z, g in ((-820, -470, 330, 0.9), (-650, -640, 620, 1.1), (330, -600, 700, 1.1), (840, -520, -230, 1.0), (-760, -560, -420, 1.0)):
        c = at(x, y, z)
        F = W.unit(at(1, 0, 0.12))
        S_ = np.cross(Y, F)
        w.part = "another"
        ball(w, c, (S_, Y, F), (66 * g, 62 * g, 98 * g), 70, (32 * g, 18, 32 * g), lambda q, d: W.BLUE if q % 11 == 0 else SKIN)
        for m in (-1, 1):
            for k in range(4):
                w.part = "another's foot"
                r = c + F * (66 - 44 * k) * g + S_ * m * 44 * g - Y * 50 * g
                w.rod([hold(r + (S_ * m * 0.5 - Y) * q * g, 480, 1130) for q in (0, 34, 68)], 24 * g, 24 * g, 32 * g, FEET, normal=F)
            w.part = "another's feeler"
            r = c + F * 40 * g + S_ * m * 26 * g + Y * 58 * g
            w.rod([hold(r + (Y + F * 0.6 + S_ * m * 0.3) * q * g, 480, 1130) for q in (0, 36, 72, 108)], 20 * g, 18 * g, 34 * g, FEET, normal=F, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    feet(w)
    mouth(w)
    balloon(w)
    rest(w)
    mud(w)
    B.first(w, "lip", "hand", "feeler", "sole", "foot", "seam", "window", "skin", "another", "another's foot", "another's feeler", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "mouth": {"pos": at(1060, -60, 420).tolist(), "target": at(300, -160, 60).tolist(), "fov": 110},
    "feet": {"pos": at(-560, -480, 880).tolist(), "target": at(0, -420, 0).tolist(), "fov": 110},
    "above": {"pos": at(-420, 940, 480).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Starfish", "Mass"), ("Anglerfish", "Charge"), ("Squid", "Time"), ("Stingray", "Space"))]
HIVES = []
