"""The eye of a needle, with the core in it, and the end of a thread that has missed again: three twisted yarns coming undone at the tip.

Steel looks smooth and is not. The thread looks like one thing and is hundreds, and the ones at the outside have already gone round the wrong side.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lickit"
SEED = 1667
NAME = "It Went In That Time"
DESCRIPTION = "Hold it up to the light. Lick the end. Shut one eye. It is not one thread, that is the trouble, it is three, and each of those is a few hundred, and there is always one that goes round the outside and folds up and takes the rest with it. You have been doing this for ten minutes. Your grandmother could do it in the dark, while talking. The core is in the eye. Go along the thread with the twist, let it spread out round you at the end, and pick the hairs that are going the right way through."
ORIGIN = {
    "maker": "a needle factory in Redditch, and a button that came off",
    "today": "it has been licked",
    "needs": "a hole that only just fits, and something that will not stay together to go in it",
}
STEEL, YARN, STRAY = W.TEAMS
UP = W.unit([0.16, 1.0, 0.06])                                               # along the needle
FR = W.unit(np.array([0.10, 0.0, 1.0]) - UP * float(np.array([0.10, 0.0, 1.0]) @ UP))    # through the eye
S = np.cross(UP, FR)


def rim(t, grow=0.0):
    """The eye is a long hole with round ends: a point on its edge, and the way out of it."""
    r, half = 500.0 + grow, 300.0
    per = math.tau * r + 4 * half
    d = (t % 1.0) * per
    a = math.pi * r
    if d < 2 * half:
        return S * r + UP * (-half + d), S
    d -= 2 * half
    if d < a:
        f = d / r
        o = S * math.cos(f) + UP * math.sin(f)
        return UP * half + o * r, o
    d -= a
    if d < 2 * half:
        return -S * r + UP * (half - d), -S
    f = math.pi + (d - 2 * half) / r
    o = S * math.cos(f) + UP * math.sin(f)
    return -UP * half + o * r, o


def needle(w):
    """The steel round the eye, rounded over from front to back, with the drawing marks along it, and the start of the shank."""
    for ring, (grow, z, tilt) in enumerate(((0, -120, 0.0), (0, 0, 0.0), (0, 120, 0.0), (62, 196, 0.9), (150, 226, 1.45), (240, 196, 2.2), (62, -196, -0.9), (150, -226, -1.45), (240, -196, -2.2))):
        n = int((math.tau * (500 + grow) + 1200) / 88)
        for j in range(n):
            t = (j + 0.5 * (ring % 2)) / n
            p, o = rim(t, grow)
            g = W.unit(rim(t + 0.001, grow)[0] - p)
            p = p + FR * z
            if not 450 < np.linalg.norm(p) < 1125:
                continue
            nn = W.unit(-o * math.cos(tilt) + FR * math.sin(tilt))
            w.part = "steel"
            w.plate(p, nn, g, (92 if ring < 3 else 84, 9, 81), W.BLUE if ring in (1, 4, 7) else STEEL)


def twist(f, k, spread):
    """Where the thread is at f (0 far off, 1 at the eye) and how its three yarns lie."""
    c = FR * (1110 - 780 * f) + S * (330 * (1 - f) ** 1.5 - 30) + UP * (-250 * (1 - f) ** 1.4 + 20)
    a = 9.5 * f + math.tau * k / 3
    return c, a


def thread(w):
    """Three yarns wound round each other, each a bundle; past the tip they come apart, and only some go through."""
    rng = np.random.default_rng(SEED)
    for k in range(3):
        for h in range(9):
            b0 = math.tau * h / 9
            through = (h + 2 * k) % 3 != 0
            P = []
            for f in np.linspace(0.0, 1.0, 60):
                c, a = twist(f, k, 0)
                y = S * math.cos(a) + UP * math.sin(a)
                x = np.cross(FR, y)
                b = b0 + 13 * f
                open_ = 1 + 2.6 * max(0.0, f - 0.62) ** 1.3 / 0.38 ** 1.3
                P.append(c + (y * 66 + (y * math.cos(b) + x * math.sin(b)) * 44) * open_)
            end = P[-1]
            way = W.unit(end - FR * float(end @ FR))
            for t in np.linspace(0.03, 1.0, 30):
                if through:                                                  # in at the eye, round the core and out behind
                    r = 455 + 10 * math.sin(3 * t)
                    q = way * (np.linalg.norm(end - FR * float(end @ FR)) * (1 - min(1, 3 * t)) + r * min(1, 3 * t))
                    P.append(q + FR * (330 - 1150 * t) + S * 40 * math.sin(4 * t + h))
                else:                                                        # it has hit the steel and folded back
                    q = way * (260 + 760 * t ** 0.7)
                    P.append(q + FR * (330 + 160 * math.sin(math.pi * t) + 140 * t * t) + np.cross(FR, way) * 130 * math.sin(2.4 * t))
            L = W.resample(np.array(P), 58)
            for i in range(len(L) - 1):
                p = (L[i] + L[i + 1]) / 2
                if not 452 < np.linalg.norm(p) < 1130:
                    continue
                g = W.unit(L[i + 1] - L[i])
                q = W.unit(p - FR * float(p @ FR) + 1e-6)
                q = W.unit(q - g * float(q @ g))
                w.part = "yarn" if through else "stray"
                w.plate(p, q, g, (27, 15 if through else 24, 54), YARN if through else STRAY)


def fuzz(w):
    """Loose hairs all along it, and a few drops, since it has been licked."""
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, FR, 300)
    for k, c in enumerate(e.places(36, 70, 80, low=520)):
        d = W.unit(rng.normal(size=3))
        u = W.tangent_pair(d)[0]
        L = [c + d * 95 * t + u * 42 * math.sin(2.6 * t + k) for t in np.linspace(-1, 1, 16)]
        w.part = "hair"
        w.rod(L, 13, 10, 40, STRAY if k % 2 else W.BLUE)


def build(w):
    thread(w)
    needle(w)
    fuzz(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "yarn", "stray", "steel", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FR * 1130 - S * 420 + UP * 130, UP * 0, 112),
    "side": eye(S * 980 + FR * 640 + UP * 160, FR * 160, 108),
    "along": eye(FR * 1120 + S * 200 - UP * 330, UP * 0, 104),
    "behind": eye(-FR * 1080 - S * 260 + UP * 160, UP * 0, 110),
}
PARTS = {"nucleus": "Spinningwheel", "membrane": "Everyeye", "cytoplasm": ("Haberdashery", "streams"), "sky": "Allpoints"}
FLORA = [
    {"species": "Teasel", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Silkmoth", "Space", 3), ("StickInsect", "Time", 2), ("Camel", "Mass", 1), ("Scarab", "Charge", 4))]
HIVES = []
