"""The magnetosphere: the wind from the sun parting round an invisible field, squashed on one side and pulled into a long tail on the other, with a crown of light at each end where some of it gets in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theshieldisup"
SEED = 2673
NAME = "It Is All That Is Between You and It"
DESCRIPTION = "There is a wind out there and it never stops. It comes off the sun at a million miles an hour, and it would have the air off us, and the sea, in the end, as it did next door. You cannot see what stops it. It comes from a lot of iron slopping about, a long way under your shoes, and it stands out in front like a hand. The wind squashes up against it, and goes round, and pulls it out behind in a tail longer than from here to the moon. A little of it gets down the two holes at the ends. That is what the lights are. People come on coaches to see them, and stand with their backs to a war."
ORIGIN = {
    "maker": "a lot of iron, slopping about, a long way under your shoes",
    "today": "windy",
    "needs": "to go on slopping",
}
SHIELD, LIGHTS, WIND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
SUN = W.unit([0.90, 0.10, -0.42])                                            # where the wind comes from
POLE = W.unit(UP - SUN * (UP @ SUN) * 1.0 + SUN * 0.16)
SIDE = W.unit(np.cross(POLE, SUN))
SUN = np.cross(SIDE, POLE)


def at(x, y, z):
    return SUN * x + POLE * y + SIDE * z


def nose(rho):
    """The front of it: how far the shield stands out at this distance from the middle line."""
    return 800 - rho * rho / 1150


def field(w):
    """The shield: lines going out of one end of the world and in at the other, squashed flat on the windy side and pulled out into a tail on the other."""
    for m, L in enumerate((620, 760, 930, 1150, 1500)):
        for k in range(16):
            g = math.tau * (k + 0.5 * (m % 2)) / 16
            day = math.cos(g)
            pts = []
            for lam in np.linspace(-1.25, 1.25, 41):
                r = L * math.cos(lam) ** 2
                x, z, y = r * math.cos(lam) * math.cos(g), r * math.cos(lam) * math.sin(g), r * math.sin(lam)
                if x > 0:
                    x = x / (1 + (x / 1050) ** 2) ** 0.5
                    lim = nose(math.hypot(y, z)) - 30
                    x = min(x, lim) if lim > 0 else x
                else:
                    x, y, z = x * 1.55, y * 0.86, z * 0.78
                pts.append(at(x, y, z))
            run = []
            for p in pts + [None]:
                if p is not None and 452 < np.linalg.norm(p) < 1125:
                    run.append(p)
                    continue
                if len(run) > 2:
                    w.part = "tail" if day < -0.2 else "shield"
                    w.rod(run, 19 if m < 3 else 15, 12, 58, SHIELD if (k + m) % 4 else W.BLUE, normal=np.cross(run[-1] - run[0], run[len(run) // 2]) if np.linalg.norm(np.cross(run[-1] - run[0], run[len(run) // 2])) > 1 else SIDE)
                run = []


def wind(w):
    """The wind, that never stops: long streaks that come straight in and go round."""
    for i in range(96):
        f = i * W.GOLDEN
        b = 60 + 980 * math.sqrt((i + 0.5) / 96)
        pts, p = [], np.array([1130.0, b])
        for _ in range(46):
            x, rho = p
            gap = rho - math.sqrt(max(0, (850 - x) * 1150)) if x < 850 else 999
            push = 1.0 / (1 + (max(0, x - nose(rho)) / 130) ** 2)
            slope = 1150 / (2 * max(rho, 60))
            d = np.array([-1.0, 1.5 * push * min(1.6, 900 / max(rho, 200)) * (x > -500)])
            if x < nose(rho) + 70:
                t = np.array([-2 * rho / 1150, 1.0])
                d = t / np.linalg.norm(t)
            p = p + 58 * d / np.linalg.norm(d)
            q = at(p[0], p[1] * math.cos(f), p[1] * math.sin(f))
            if np.linalg.norm(q) > 1130:
                if pts:
                    break
                continue
            pts.append(q)
        for j in range(0, len(pts) - 1):
            if (j + i) % 4 == 3:
                continue
            d = pts[j + 1] - pts[j]
            w.part = "wind"
            w.plate((pts[j] + pts[j + 1]) / 2, W.unit((pts[j] + pts[j + 1]) / 2), d, (13, 10, 50), WIND if i % 5 else W.BLUE)


def lights(w):
    """The two holes at the ends, where a little of it gets down, and the lights that people come on coaches to see."""
    for s in (-1, 1):
        for m in range(3):
            r0 = 190 + 46 * m
            n = 30 + 6 * m
            for i in range(n):
                f = math.tau * i / n
                if math.sin(2 * f + m * 1.9 + s) < -0.72:
                    continue
                r = r0 + 22 * math.sin(4 * f + m)
                foot = at(r * math.cos(f) - 26, 0, r * math.sin(f))
                h = math.sqrt(462 ** 2 - min(462 ** 2 - 1, foot @ foot))
                tall = 74 + 46 * math.sin(5 * f + 2 * m) * math.cos(2 * f)
                o = at(math.cos(f), 0, math.sin(f))
                w.part = "lights"
                w.plate(foot * 1.08 + POLE * s * (h + 22 + tall / 2), o, POLE * s + o * 0.35, (math.tau * r / n * 0.70, 9, tall), LIGHTS if i % 6 else W.BLUE)
    for s in (-1, 1):                                                        # and what is coming down to light them
        for k in range(22):
            f = k * W.GOLDEN
            for j in range(4):
                h = 640 + 92 * j
                r = 60 + 0.10 * h + 34 * math.sin(k)
                q = at(r * math.cos(f + 0.3 * j) + 26 * j, s * h, r * math.sin(f + 0.3 * j))
                if np.linalg.norm(q) < 1120:
                    w.part = "coming down"
                    w.plate(q, at(math.cos(f), 0, math.sin(f)), POLE, (12, 11, 58), LIGHTS)


def build(w):
    lights(w)
    field(w)
    wind(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lights", "coming down", "shield", "tail", "wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-930, 170, -480], [-60, 0, 0], 110),
    "lights": eye([-300, 960, -560], [0, 330, 0], 98),
    "from the sun": eye([1060, 240, -500], [0, 0, 0], 106),
    "side": eye([-130, 260, -1130], [0, 0, 0], 114),
}
PARTS = {"nucleus": "Windings", "membrane": "Constellation", "cytoplasm": ("Dust", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 5), ("Firefly", "Charge", 5), ("Penguin", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
