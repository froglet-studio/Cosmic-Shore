"""You think you have got to the last one. Give it a twist.
"""
import math

import numpy as np

import land
import world as W

KEY = "nesting"
SEED = 1931
NAME = "There Is Always One More Inside"
DESCRIPTION = "A family of wooden dolls stands in a ring round the world, biggest to smallest, each one hollow and each the right size to hold the next. Some have been twisted open with their heads lifted off, and there is somebody inside every one. Fly in at the waist, once round the doll in the middle, and out under the hat."
ORIGIN = {
    "maker": "a turner with one good log and no wish to waste any",
    "today": "bodies here are shed and left behind when they are outgrown (Shed Skin)",
    "needs": "a body that keeps every size it has ever been",
}
G0 = 456.0
H = W.frame([0.25, 0.86, 0.42], [0.9, -0.3, 0.1])
PROFILE = ((0.0, 0.195), (0.10, 0.262), (0.24, 0.288), (0.38, 0.270), (0.50, 0.215), (0.55, 0.190), (0.62, 0.212), (0.72, 0.228), (0.82, 0.215), (0.90, 0.172), (0.96, 0.105), (1.0, 0.03))
SPLIT = 0.44
#          how tall, where along the ring in degrees, open?
FAMILY = ((600, 0, True), (500, 60, False), (430, 111, True), (360, 157, False), (300, 196, True), (240, 230, False), (185, 258, False), (135, 280, False), (95, 297, False))


def radius(y):
    return float(np.interp(y, [p[0] for p in PROFILE], [p[1] for p in PROFILE]))


def stand(degrees, lat=0.0, h=0.0):
    e = math.radians(degrees)
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    d = o * math.cos(lat) + H[:, 1] * math.sin(lat)
    return d * (G0 + h), d, H[:, 1] * math.cos(lat) - o * math.sin(lat), H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)


def doll(w, p, u, f, tall, k, y0=0.0, y1=1.0, fine=1.0):
    """The part of a doll between y0 and y1 of its height: p is the middle of its foot, f is the way it looks."""
    s = np.cross(u, f)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    rows = max(9, round(17 * fine))
    P = lambda a, y, out=0.0: p + (f * math.cos(a) + s * math.sin(a)) * (radius(y) + out) * tall + u * y * tall
    for j in range(rows):
        y = (j + 0.5) / rows
        if not y0 <= y < y1:
            continue
        r = radius(y)
        slope = (radius(min(1, y + 0.03)) - radius(max(0, y - 0.03))) / 0.06
        n = max(6, round((25 if r > 0.15 else 15) * fine * r / 0.24))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            b = (a + math.pi) % math.tau - math.pi
            o = f * math.cos(a) + s * math.sin(a)
            v = W.unit(u + o * slope)
            face = 0.60 < y < 0.85 and (b / 1.02) ** 2 + ((y - 0.72) / 0.14) ** 2 < 1
            apron = (b / 0.95) ** 2 + ((y - 0.25) / 0.20) ** 2 < 1
            w.part = "face" if face else "wood"
            hue = W.BLUE if face or apron else C if y < 0.07 or 0.52 < y < 0.60 else A if y > 0.52 else B
            w.plate(P(a, y), W.unit(o - u * slope), np.cross(u, o), (tall / rows * math.hypot(1, slope) * 0.95, max(4, tall * 0.014), math.tau * r * tall / n * 0.95), hue)
    q = lambda a, y, out=0.022: (P(a, y, out), W.unit(f * math.cos(a) + s * math.sin(a)))
    if y1 > 0.8:                                                 # the face, painted on
        w.part = "paint"
        for z in (-1, 1):
            c, o = q(0.40 * z, 0.735)
            w.plate(c, o, u, (tall * 0.052, tall * 0.014, tall * 0.066), W.TEAMS[0])
            c, o = q(0.40 * z, 0.730, 0.036)
            w.plate(c, o, u, (tall * 0.024, tall * 0.012, tall * 0.036), W.TEAMS[1])
            c, o = q(0.40 * z, 0.795)
            w.plate(c, o, W.unit(np.cross(u, o) + u * 0.25 * z), (tall * 0.014, tall * 0.012, tall * 0.075), W.TEAMS[1])
            c, o = q(0.62 * z, 0.660)
            w.plate(c, o, u, (tall * 0.062, tall * 0.012, tall * 0.052), W.TEAMS[2])
            for t in range(3):                                   # and the hair, parted in the middle
                c, o = q((0.17 + 0.25 * t) * z, 0.852 - 0.012 * t * t)
                w.plate(c, o, W.unit(np.cross(u, o) * z - u * 0.35 * t), (tall * 0.030, tall * 0.012, tall * 0.056), W.TEAMS[2])
            c, o = q(0.12 * z, 0.640)
            w.plate(c, o, W.unit(np.cross(u, o) + u * 0.30 * z), (tall * 0.022, tall * 0.012, tall * 0.046), W.TEAMS[2])
            c, o = q(0.20 * z, 0.560, 0.03)                       # the knot in the scarf
            w.plate(c, o, W.unit(np.cross(u, o) + u * 0.5 * z), (tall * 0.036, tall * 0.018, tall * 0.060), C)
        for t in range(9):                                       # spots all over the scarf
            a, y = math.pi + 0.62 * (t - 4) * 0.98, 0.70 + 0.09 * (t % 2)
            if abs((a + math.pi) % math.tau - math.pi) > 1.25:
                c, o = q(a, y)
                w.plate(c, o, W.unit(u + np.cross(u, o)), (tall * 0.03, tall * 0.010, tall * 0.03), C)
    if y0 < 0.1:                                                 # a rose on the apron, and leaves
        w.part = "paint"
        c, o = q(0, 0.27, 0.026)
        g = np.cross(u, o)
        w.plate(c, o, u, (tall * 0.040, tall * 0.016, tall * 0.040), W.TEAMS[2] if A != W.TEAMS[2] else W.TEAMS[1])
        for ring, (m, rr, long, hue) in enumerate(((5, 0.052, 0.052, A), (8, 0.105, 0.058, B if B != A else C))):
            for t in range(m):
                a = math.tau * (t + 0.5 * ring) / m
                x, y = math.cos(a) * rr, math.sin(a) * rr
                cc, oo = q(x / 0.285, 0.27 + y, 0.024)
                w.plate(cc, oo, W.unit(np.cross(u, oo) * math.cos(a) + u * math.sin(a)), (tall * 0.036, tall * 0.012, tall * long), hue)
        for t in range(12):                                      # flowers round the back
            a, y = 1.25 + 3.75 * (t // 2) / 5, 0.17 + 0.15 * (t % 2)
            for m in range(4):
                b = math.tau * (m + 0.5) / 4
                cc, oo = q(a + math.cos(b) * 0.025 / 0.28, y + math.sin(b) * 0.025, 0.02)
                w.plate(cc, oo, u, (tall * 0.026, tall * 0.010, tall * 0.026), W.BLUE if m % 2 else C)


def lip(w, p, u, f, tall, r, hue):
    """Where the two halves meet."""
    s = np.cross(u, f)
    w.part = "lip"
    for i in range(26):
        a = math.tau * (i + 0.5) / 26
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(p + o * r * tall, o, np.cross(u, o), (tall * 0.030, tall * 0.020, math.tau * r * tall / 26 * 0.95), hue)


def family(w):
    for k, (tall, deg, opened) in enumerate(FAMILY):
        p, u, n, g = stand(deg, 0, -4)
        f = W.unit(n + g * 0.45 * math.sin(1.9 * k) )
        fine = 1.0 if tall > 280 else 0.72 if tall > 160 else 0.56
        if not opened:
            doll(w, p, u, f, tall, k, 0, 1, fine)
            continue
        doll(w, p, u, f, tall, k, 0, SPLIT, fine)
        lip(w, p + u * tall * (SPLIT + 0.012), u, f, tall, 0.246, W.TEAMS[(k + 2) % 3])
        small = tall * 0.60
        doll(w, p + u * tall * 0.055, u, f, small, k + 1, 0, 1, 0.72)
        s = np.cross(u, f)                                       # the top, lifted off and tipped back
        a = 0.62
        v, h = u * math.cos(a) - f * math.sin(a), f * math.cos(a) + u * math.sin(a)
        top = p + u * tall * (0.055 + 0.62) - f * tall * 0.36
        doll(w, top - v * tall * SPLIT, v, h, tall, k, SPLIT + 0.02, 1, fine)
        lip(w, top, v, h, tall, 0.250, W.TEAMS[(k + 2) % 3])


def halves(w):
    """At either end of the world, half of the one they all came out of."""
    for z in (-1, 1):
        u = H[:, 1] * z
        f = H[:, 0]
        tall = 1000
        if z > 0:                                                # the bottom half, tipped up, with one more in it
            v = W.unit(u + f * 0.35)
            g = W.unit(f - v * (f @ v))
            c = u * 640
            doll(w, c, v, g, tall, 1, 0, SPLIT, 1.45)
            lip(w, c + v * tall * SPLIT, v, g, tall, 0.250, W.TEAMS[0])
            doll(w, c + v * 60, v, g, 330, 2, 0, 1, 0.9)
        else:                                                    # and the top half, going over like a bell
            v = W.unit(u + f * 0.30)
            g = W.unit(f - v * (f @ v))
            c = u * 545 - v * tall * SPLIT
            doll(w, c, v, g, tall, 1, SPLIT + 0.03, 1, 1.45)
            lip(w, c + v * tall * (SPLIT + 0.012), v, g, tall, 0.250, W.TEAMS[0])


def paints(w):
    """The painter's things, not put away."""
    for i in range(9):
        lat = (0.80, -0.80, 0.62)[i % 3]
        p, u, n, g = stand(20 + 40 * i, lat, 230 + 90 * (i % 4))
        hue = W.TEAMS[i % 3]
        if i % 2:
            v = W.unit(g + u * 0.6 * math.sin(i) + n * 0.4)
            s = np.cross(v, u)
            s = W.unit(s)
            o = np.cross(s, v)
            w.part = "brush"
            for h in range(6):
                t = 13 - 1.4 * h
                w.plate(p - v * 36 * h, s, v, (t, t, 34), W.TEAMS[(i + 1) % 3])
            w.plate(p + v * 32, s, v, (18, 18, 27), W.BLUE)
            for m in range(6):
                a = math.tau * m / 6
                q = s * math.cos(a) + o * math.sin(a)
                w.plate(p + v * 71 + q * 7, q, W.unit(v - q * 0.13), (10, 6, 50), hue)
        else:
            v = W.unit(u + g * 0.5 * math.cos(2 * i))
            a0, b0 = W.tangent_pair(v)
            w.part = "pot"
            for h in range(3):
                for m in range(12):
                    a = math.tau * (m + 0.5 * (h % 2)) / 12
                    o = a0 * math.cos(a) + b0 * math.sin(a)
                    w.plate(p + v * (h - 1) * 23 + o * 42, o, np.cross(v, o), (21, 6, 20.5), hue if h == 1 else W.BLUE)
            for m in range(7):
                a = math.tau * m / 7
                w.plate(p + v * 26 + (a0 * math.cos(a) + b0 * math.sin(a)) * 23, v, a0, (15, 6, 15), hue)
            w.plate(p + v * 26, v, a0, (19, 6, 19), hue)
            for m in range(4):                                   # it has dripped
                w.plate(p + a0 * 47 - v * (20 + 27 * m), a0, v, (9 - m, 6, 22), hue)


def ground(w):
    """A cloth with a border at either side of the ring, stitched with trees and birds."""
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        unit_ = max(1, round(math.tau * r / 38 / 12))
        n = 12 * unit_ if r > 70 else max(4, round(math.tau * r / 38))
        band = abs(j - (m - 1) / 2)
        for i in range(n):
            p, u, k, g = stand(360 * (i + 0.5) / n, lat, 0)
            x = (i % unit_ + 0.5) / unit_ - 0.5                  # across one repeat of the pattern
            row = band - 6
            diamond = abs(x) * 7 + abs(row - 3.0) < 3.4
            border = 5 < band < 6 or 11.6 < band < 13
            w.part = "cloth"
            hue = W.TEAMS[2] if border else W.TEAMS[1] if 6 <= band < 12 and diamond and (int(abs(x) * unit_) + int(row)) % 2 == 0 else W.TEAMS[0] if band > 13 and (i + j) % 3 == 0 else W.BLUE
            w.plate(u * (G0 - (12 if border else 18)), u, g, (35, 7, math.tau * r / n * 0.95), hue)
            if 6 < band < 15 and (3 * i + 5 * j) % 17 == 0:
                w.sow(u * (G0 - 12), u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    family(w)
    halves(w)
    paints(w)
    ground(w)
    land.first(w, "paint", "face", "lip", "wood", "brush", "pot", "cloth")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def meet(k, away, right, high, th, fov=80):
    tall, deg, _ = FAMILY[k]
    p, u, n, g = stand(deg, 0, 0)
    f = W.unit(n + g * 0.45 * math.sin(1.9 * k))
    return look(p + f * away + np.cross(f, u) * right + u * high, p + u * th, fov, u)


SHOTS = {
    "whole": {"azimuth": 28, "elevation": 40, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "biggest": meet(0, 560, 150, 420, 300, 84),
    "closed": meet(1, 400, -40, 390, 290),
    "row": look(stand(292, 0.85, 330)[0], stand(228, 0.05, 90)[0], 86),
    "inside": meet(2, 210, 60, 330, 150, 90),
    "half": look(H[:, 1] * 1080 + H[:, 0] * 430 + H[:, 2] * 180, H[:, 1] * 800 + H[:, 0] * 60, 92, H[:, 1]),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Itisallhers", "cytoplasm": ("Petal", "streams"), "sky": "Colony"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Hare", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
