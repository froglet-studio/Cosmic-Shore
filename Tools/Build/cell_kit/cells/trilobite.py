"""A trilobite rolled up round the core, as they did in danger, with a gap still open between its chin and its tail.

Three lobes run the length of it: that is its name. Thirteen hinged segments arch over between the head shield and the
tail shield, and each ends at the sides in a spine with a window beside it. Inside hang its legs and feathered gills.
"""
import math

import numpy as np

import detail as D
import ground as G
import bodies as B
import world as W

KEY = "trilobite"
SEED = 251
NAME = "Trilobite"
DESCRIPTION = "Something frightened this trilobite, so it rolled up round the core and stayed that way. Slip in between the ribs or under its chin, and fly the round hall past its feathered legs."
PARTS = {"nucleus": "DesertRose", "membrane": "Strata", "cytoplasm": ("Grain", "clumps"),
         "sky": "Murk"}
ORIGIN = {
    "maker": "fallen fauna: a giant that rolled up in danger and died so, its armour whole",
    "today": "a dead giant leaves its body standing (ECOSYSTEM 26.11); no creature rolls up",
    "needs": "a creature that closes when it is hurt: its armour outward, its crystal in the middle, until it feels safe",
}
SIDE = W.unit(np.array([0.80, 0.34, -0.49]))                     # the axle it is rolled about
_U, _V = W.tangent_pair(SIDE)
HEAD, THORAX, END, SEGS = 1.42, 4.55, 5.72, 13


def ground_dir(a, f):
    return (_U * math.cos(a) + _V * math.sin(a)) * math.cos(f) + SIDE * math.sin(f)


def height(a, f):
    """How far the shell stands from the core: a high middle lobe, a furrow each side, and two swelling sides."""
    g = abs(f)
    r = 728 + 118 * math.exp(-(g / 0.25) ** 4) + 62 * math.sin(min(1, max(0, (g - 0.30) / 0.75)) * math.pi)
    if a < HEAD:                                                 # the glabella swells in front, the cheeks are smooth
        q = a / HEAD
        r += 62 * math.exp(-(g / 0.33) ** 4) * math.sin(math.pi * min(1, 0.18 + 0.9 * q)) - 30 * (1 - q) ** 3
        r -= 14 * math.exp(-(g / 0.3) ** 4) * max(0, math.cos(q * 22)) * (q > 0.45)
    return r


def shell(a, f, out=0.0):
    return ground_dir(a, f) * (height(a, f) + out)


def tile(w, a, f, da, df, dom, out=0.0, thick=5, fill=0.86):
    x, y = shell(a + da / 2, f, out) - shell(a - da / 2, f, out), shell(a, f + df / 2, out) - shell(a, f - df / 2, out)
    if np.linalg.norm(x) < 4:
        return
    w.plate(shell(a, f, out), np.cross(x, y), y, (np.linalg.norm(x) * fill, thick, np.linalg.norm(y) * fill), dom)


def shield(w):
    w.part = "head"
    rows = 23
    for i in range(rows):
        a = HEAD * (i + 0.5) / rows
        reach = 1.18 * math.sin(math.pi / 2 * min(1, 0.30 + 0.95 * (i + 0.5) / rows)) ** 0.8
        n = max(8, int(2 * reach * 800 / 47))
        for k in range(n):
            f = -reach + 2 * reach * (k + 0.5) / n
            g = abs(f)
            rim = i == 0 or k in (0, n - 1)
            ripple = int(math.hypot(a - 0.80, (g - 0.62) * 1.05) / 0.105)      # the cheeks are lined in rings round each eye
            lobe = int((a + 0.35 * g) / 0.24)                    # and the glabella is cut into lobes
            dom = W.BLUE if rim or abs(g - 0.32) < 0.025 or (g > 0.34 and ripple % 4 == 3) else W.TEAMS[lobe % 3] if g < 0.34 else W.TEAMS[(ripple + (f > 0)) % 3]
            tile(w, a, f, HEAD / rows, 2 * reach / n, dom)
    w.part = "wart"
    rng = np.random.default_rng(SEED)
    for _ in range(90):
        a, f = rng.uniform(0.2, HEAD - 0.1), rng.uniform(-0.27, 0.27)
        n = ground_dir(a, f)
        w.add(shell(a, f, 9), W.frame(n, SIDE), (13, 13, 14), W.TEAMS[int(a * 5) % 3])
    w.part = "eye"
    for m in (-1, 1):                                            # a crescent wall of lenses, each its own block
        c = shell(0.80, m * 0.62)
        n, fwd = W.unit(c), W.unit(shell(0.75, m * 0.62) - shell(0.85, m * 0.62))
        out = np.cross(n, fwd)
        out = out if out @ SIDE * m > 0 else -out
        for row in range(6):
            for k in range(15):
                b = (k - 7) * 0.19 + 0.09 * (row % 2)
                o = out * math.cos(b) + fwd * math.sin(b)
                p = c + o * (76 - 5 * row) + n * (12 + 15 * row)
                w.add(p, W.frame(o + n * 0.25, n), (13, 12, 13), W.BLUE if (row + k) % 3 == 0 else W.TEAMS[(k // 3 + (m > 0)) % 3])
        for i in range(4):                                       # its lid
            r = 12 + 17 * i
            for k in range(5 + 3 * i):
                b = k * math.tau / (5 + 3 * i)
                w.plate(c + (out * math.cos(b) + fwd * math.sin(b)) * r + n * (108 - 3 * i), n, out * -math.sin(b) + fwd * math.cos(b), (14, 4, math.tau * r / (5 + 3 * i) * 0.82), W.TEAMS[(i + (m > 0)) % 3])
    w.part = "horn"
    for m in (-1, 1):                                            # long spines from the corners of the cheeks, swept back
        pts = [shell(HEAD - 0.05 + 1.35 * t, m * (1.16 + 0.10 * math.sin(math.pi * t)), 10 + 60 * t) for t in np.linspace(0, 1, 40)]
        w.rod(pts, 40, 16, 34, lambda i, n, m=m: W.BLUE if i % 5 == 4 else W.TEAMS[(i // 5 + (m > 0)) % 3], normal=lambda p: p, taper=lambda t: 1.1 - 0.95 * t)


def thorax(w):
    span = (THORAX - HEAD) / SEGS
    for s in range(SEGS):
        a0 = HEAD + span * s
        reach = 1.12 - 0.012 * s
        w.part = "segment"
        own = s % 3
        n = 38
        for row in range(4):                                     # each arch dips under the one before it
            a = a0 + span * (row + 0.5) / 4
            out = (16, 11, 2, -10)[row]
            for k in range(n):
                f = -reach + 2 * reach * (k + 0.5) / n
                g = abs(f)
                bend = 0.10 * max(0, g - 0.34) ** 1.5            # the sides sweep back
                if g > 1.0 and row in (0, 3):
                    continue
                dom = W.BLUE if row == 0 and g > 0.30 or abs(g - 0.31) < 0.03 else W.TEAMS[own if g < 0.31 else (own + 1 + (f > 0)) % 3]
                tile(w, a + bend, f, span / 4, 2 * reach / n, dom, out)
        w.part = "rib"
        for m in (-1, 1):
            pts = [shell(a0 + span * 0.4 + 0.10 * max(0, f - 0.34) ** 1.5 + 0.22 * max(0, f - 1.08) ** 1.0, m * f, 14 - 60 * max(0, f - 1.05)) for f in np.linspace(0.42, 1.40 - 0.006 * s, 20)]
            w.rod(pts, 17, 11, 36, W.TEAMS[(own + 2) % 3], normal=lambda p: p, taper=lambda t: 1.15 - 0.75 * t ** 3)
            if s % 2 == 0:
                w.sow(shell(a0 + span / 2, m * 0.7, 18), ground_dir(a0 + span / 2, m * 0.7), W.LEDGE)
        w.plate(shell(a0 + span * 0.35, 0, 34), SIDE, ground_dir(a0 + 0.6, 0) - ground_dir(a0, 0) * 0.3, (16, 9, 52), W.BLUE)      # a spine on the ridge
        if s % 2:
            w.sow(shell(a0 + span / 2, 0.15, -14), -ground_dir(a0, 0.15), W.WATER)


def tail(w):
    w.part = "tail"
    rows = 19
    for i in range(rows):
        q = (i + 0.5) / rows
        a = THORAX + 0.02 + (END - THORAX - 0.02) * q
        reach = 0.96 * math.cos(q * 1.32) ** 0.62
        n = max(5, int(2 * reach * 790 / 45))
        for k in range(n):
            f = -reach + 2 * reach * (k + 0.5) / n
            g = abs(f)
            rib = math.sin((q * 9 - g * 3.2) * math.tau * 0.5)   # ribs that fan back, all grown into one plate
            dom = W.BLUE if k in (0, n - 1) or i == rows - 1 else W.TEAMS[int((q * 9 - g * 3.2) * 0.5 + 9) % 3]
            tile(w, a, f, (END - THORAX) / rows, 2 * reach / n, dom, 9 * rib)


def legs(w):
    span = (THORAX - HEAD) / SEGS
    for s in range(-3, SEGS + 3):
        a = HEAD + span * (s + 0.5)
        for m in (-1, 1):
            own = W.TEAMS[(s + 3 + (m > 0)) % 3]
            swing = 0.05 * math.sin(s * 0.9)
            hip = shell(a, m * 0.24, -36)
            line = G.smooth(np.array([hip, ground_dir(a + swing, m * 0.50) * 640, ground_dir(a + 1.6 * swing, m * 0.58) * 530, ground_dir(a + 2.4 * swing, m * 0.40) * 438]), 24)
            w.part = "leg"
            w.rod(line, 14, 11, 27, lambda i, n, own=own: W.BLUE if i % 4 == 3 else own, normal=ground_dir(a + math.pi / 2, 0), taper=lambda t: 1.3 - 0.8 * t)
            w.part = "gill"                                      # a feather above each leg
            quill = G.smooth(np.array([hip, ground_dir(a - 0.02, m * 0.58) * 690, ground_dir(a - 0.05, m * 0.86) * 668]), 14)
            w.rod(quill, 8, 6, 30, W.BLUE, normal=lambda p: p)
            for i in range(2, 14):
                w.plate(quill[i] - W.unit(quill[i]) * 26, SIDE, -quill[i] + ground_dir(a + math.pi / 2, 0) * 260, (9, 3, 44), W.TEAMS[(s + 4 + (m > 0)) % 3])
    w.part = "feeler"
    for m in (-1, 1):                                            # two feelers still reach out through the gap
        pts = G.smooth(np.array([ground_dir(0.12, m * 0.12) * 690, ground_dir(-0.12, m * 0.18) * 800, ground_dir(-0.22, m * 0.42) * 960, ground_dir(-0.05, m * 0.72) * 1075, ground_dir(0.25, m * 0.80) * 1120]), 60)
        w.rod(pts, 11, 9, 21, lambda i, n, m=m: W.BLUE if i % 3 == 2 else W.TEAMS[(i // 3 + (m > 0)) % 3], normal=lambda p: p, taper=lambda t: 1.2 - 0.7 * t)


def burrow(w):
    """The track it ploughed before it rolled up: herringbone scratches down both sides of a groove, once round the core."""
    w.part = "track"
    n = 104
    for k in range(n):
        a = k * math.tau / n
        for m in (-1, 1):
            for j in range(4):
                f = 0.05 + 0.105 * j
                c, d = ground_dir(a + 0.055 * j, m * f), ground_dir(a + 0.055 * (j + 1), m * (f + 0.105))
                w.plate(W.unit(c + d) * (438 + 7 * math.sin(math.pi * (j + 0.5) / 4)), c, d - c, (8, 5, 38), W.BLUE if j == 0 else W.TEAMS[(k // 4 + (m > 0)) % 3])
    for k, d in enumerate(W.fibonacci(60)):
        if abs(d @ SIDE) > 0.52:
            w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def build(w):
    shield(w)
    thorax(w)
    tail(w)
    legs(w)
    burrow(w)
    a, b, c = W.TEAMS
    # three lobes give it its name: the middle one is gold from chin to tail
    lobes = lambda side: lambda at, _i: c if abs(math.asin(max(-1.0, min(1.0, float(W.unit(at) @ SIDE))))) < 0.325 else side
    D.paint(w, head=lobes(a), segment=lobes(b), tail=lobes(a), rib=c, horn=c, wart=c, eye=b, leg=a, gill=a, track=a, feeler=b)
    B.first(w, "wart", "rib")


SHOTS = {
    "whole": {"pos": (ground_dir(1.45, 0.62) * 2150).tolist(), "target": [0.0, 0.0, 0.0], "fov": 52},
    "face": {"pos": (ground_dir(0.30, 0.55) * 1420).tolist(), "target": (ground_dir(0.75, 0.05) * 700).tolist(), "fov": 66},
    "hall": {"pos": (ground_dir(2.3, 0.62) * 590).tolist(), "target": (ground_dir(3.1, 0.30) * 610).tolist(), "fov": 92},
    "ribs": {"pos": (ground_dir(3.3, 1.28) * 1080).tolist(), "target": (ground_dir(3.0, 0.75) * 640).tolist(), "fov": 72},
}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Radiolarian", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Frond", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "MapLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Copepod", "Time"), ("Ammon", "Time"), ("Brittlestar", "Time"), ("Clawfish", "Mass"), ("Salp", "Space"))]
HIVES = []
