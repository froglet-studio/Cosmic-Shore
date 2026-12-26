"""They do not marry and they do not meet for long, and what they do is pass each other notes.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "passiton"
SEED = 2711
NAME = "Here, You Had Better Have a Copy of This"
DESCRIPTION = "Two of them have been lying side by side in the dark, and one has put out a thin arm and pulled the other close. It is not a kiss. It has got a small ring with a message on it, how to live through something that kills people like us, and it is copying it out as it hands it over, and keeping the first one. In a minute they will both know. They need not even be the same kind of person. In a day everybody in the town will know, and somebody in a hospital will be wondering why the medicine has stopped working."
SUBJECT = "Bacteria sharing a gene by conjugation, a ring of DNA, a plasmid, passed through a thin tube."
ORIGIN = {
    "maker": "somebody who had already been ill with it",
    "today": "copying it out",
    "needs": "a minute lying side by side",
}
GIVER, TAKER, NOTE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
ACROSS = np.array([1.0, 0.0, 0.0])
OPEN = W.unit([0.0, 0.0, -1.0])


def bean(w, y, dom, turn):
    """One of them, cut open down the side you come from: two coats, and all that he has in a tangle."""
    c = np.array([0.0, y, 120.0])
    for shell, r, thick in ((0, 300, 10), (1, 258, 8)):
        for i in range(-15, 16):
            x = 45.0 * i
            t = max(0.0, abs(x) - 380) / 320
            if t >= 1:
                continue
            rr = r * math.sqrt(1 - t * t)
            n = max(6, int(round(math.tau * rr / 47)))
            for k in range(n):
                f = math.tau * (k + 0.5 * (i % 2)) / n
                o = np.array([0, math.cos(f), math.sin(f)])
                if o @ OPEN > (0.10 if shell else 0.0):
                    continue
                d = W.unit(o + ACROSS * math.copysign(t, x) * 1.1)
                p = c + ACROSS * x + o * rr
                if fits(p, 455, 1130):
                    w.part = "coat" if shell == 0 else "lining"
                    if shell and (i + k) % 2:
                        continue
                    w.plate(p, d, W.unit(np.cross(o, d) if t == 0 and False else np.cross(d, np.cross(ACROSS, o)) if t else ACROSS), (math.tau * rr / n - 6, thick, 40), dom if shell == 0 else W.BLUE)
    pts = []                                                                 # everything else that he knows
    for i in range(330):
        a = math.tau * i / 330
        pts.append(c + np.array([380 * math.sin(3 * a + turn), 150 * math.sin(7 * a) * math.cos(2 * a), -40 + 125 * math.cos(11 * a + turn)]))
    for i in range(330):
        a, b = pts[i], pts[(i + 1) % 330]
        m = (a + b) / 2
        if fits(m, 470):
            w.part = "tangle"
            w.plate(m, W.tangent_pair(W.unit(b - a))[0], W.unit(b - a), (13, 13, np.linalg.norm(b - a) * 0.94), dom if i % 9 else W.BLUE)
    for s in (-1, 1):                                                        # tails
        for q in range(3):
            line = []
            for i in range(24):
                g = 0.42 * i + 2.1 * q
                line.append(c + np.array([s * (690 + 14.0 * i), 0, 0]) * [1, 1, 1] + np.array([0, 0.42 * -np.sign(y) * 13.0 * i + (26 + 1.2 * i) * math.sin(g) + 60 * (q - 1), -9.0 * i + (26 + 1.2 * i) * math.cos(g)]))
            for a, b in zip(line, line[1:]):
                if fits((a + b) / 2, far=1140):
                    w.part = "tail"
                    w.plate((a + b) / 2, W.tangent_pair(W.unit(b - a))[0], W.unit(b - a), (12, 12, np.linalg.norm(b - a) * 0.92), dom)


def message(w, c, r, whole, part):
    """The small ring, two strands, with what it says on the rungs of it."""
    n = 66
    for i in range(int(n * whole)):
        f = math.tau * i / n + 0.9
        o = np.array([math.cos(f), math.sin(f), 0])
        t = np.array([-math.sin(f), math.cos(f), 0])
        g = 0.62 * i
        q = o * math.cos(g) + OPEN * math.sin(g)
        for s in (-1, 1):
            w.part = part
            w.plate(c + o * r + q * 31 * s, q, t, (26, 24, math.tau * r / n * 0.94), NOTE)
        if i % 2:
            w.part = "rung"
            w.plate(c + o * r, t, q, (9, 9, 34), W.BLUE)


def arm(w):
    """A thin arm, and the copy going along it as it is made."""
    top, low = np.array([-330.0, 452.0, -60.0]), np.array([-330.0, -452.0, -60.0])
    pts = []
    for i in range(29):
        t = i / 28
        p = top * (1 - t) + low * t
        pts.append(p + np.array([-190 * math.sin(math.pi * t), 0, -250 * math.sin(math.pi * t)]))
    for i in range(28):
        a, b = pts[i], pts[i + 1]
        d = W.unit(b - a)
        u, v = W.tangent_pair(d)
        for k in range(8):
            f = math.tau * k / 8 + 0.24 * i
            o = u * math.cos(f) + v * math.sin(f)
            if o @ OPEN > 0.55:
                continue
            w.part = "arm"
            w.plate((a + b) / 2 + o * 56, o, d, (37, 9, np.linalg.norm(b - a) * 0.86), GIVER if i < 14 else W.BLUE)
        g = 0.75 * i
        w.part = "copy"
        w.plate((a + b) / 2 + (u * math.cos(g) + v * math.sin(g)) * 18, u, d, (27, 27, np.linalg.norm(b - a) * 0.95), NOTE)
    for y, s in ((452.0, 1), (-452.0, -1)):
        for i in range(16):
            f = math.tau * i / 16
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "door"
            w.plate(np.array([-330.0, y, -60.0]) + o * 82, UP * s, o, (30, 34, 34), NOTE)


def crumbs(w):
    """The rest of the town, asleep, further off."""
    for i in range(34):
        d = W.fibonacci(34)[i]
        p = d * (1010 + 60 * math.sin(3 * i))
        if abs(p[1]) > 520 and p[2] > -700 and abs(p[0]) < 760 or p[2] < -820:
            continue
        a = W.tangent_pair(d)[i % 2]
        b = np.cross(d, a)
        for k in range(-2, 3):
            for e in range(6):
                f = math.tau * e / 6
                o = d * math.cos(f) + b * math.sin(f)
                q = p + a * 27 * k + o * (31 if abs(k) < 2 else 21)
                if fits(q, far=1140):
                    w.part = "sleeper"
                    w.plate(q, o, a, (28 if abs(k) < 2 else 18, 9, 23), GIVER if i % 7 == 3 else TAKER)


def build(w):
    top, low = np.array([110.0, 690.0, -20.0]), np.array([110.0, -690.0, -20.0])
    message(w, top, 178, 1.0, "message")
    message(w, low, 178, 0.62, "message")
    arm(w)
    bean(w, 690.0, GIVER, 0.0)
    bean(w, -690.0, TAKER, 1.3)
    crumbs(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "message", "rung", "copy", "door", "arm", "coat", "lining", "tangle", "tail", "sleeper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-150, 60, -930], [-20, 0, 60], 110),
    "note": eye([-60, 330, -760], [40, 700, 60], 102),
    "arm": eye([-900, 120, -640], [-420, 0, -120], 96),
    "copy": eye([330, -330, -800], [20, -680, 60], 102),
}
PARTS = {"nucleus": "Windings", "membrane": "Beads", "cytoplasm": ("Spore", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tardigrade", "Mass", 4), ("Krill", "Time", 4), ("Eel", "Charge", 3), ("Moth", "Space", 3))]
HIVES = []
