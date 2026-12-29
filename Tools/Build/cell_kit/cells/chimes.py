"""Wind, made so that you can hear which way it is going.

A tube held where it does not move will ring for a long time. The place is a little less than a quarter of the way down, and the note goes as one over
the square of the length, so to go up by eight notes you do not cut the tube in half. Somebody had to find that out by cutting tubes.
"""
import math

import numpy as np

import land
import world as W

KEY = "chimes"
SEED = 1327
NAME = "Any Breath at All"
DESCRIPTION = "Nine sets of wind chimes hang from the sky on long cords, all leaning with one great wind. Go down between the tubes from the longest to the shortest, round the striker, and out past the sail. Rings of sound spread from the ones that have just been struck."
ORIGIN = {
    "maker": "something that hangs where the air goes by and answers it",
    "today": "sound here has pipes and strings and a keeper (The Organ, String Halls)",
    "needs": "a thing that is only finished when the wind arrives",
}
H = W.frame([0.60, 0.45, 0.66], [0.8, -0.3, -0.5])
G0 = 456.0
WIND = H[:, 1]                                                   # it goes round this
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
TUNE = (1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2)          # five notes, and round again


def axes(k):
    """Down for a hanging thing is not quite down when there is a wind: the lower it is, the further it has gone."""
    d = SPOTS[k]
    g = np.cross(WIND, d)
    g = W.unit(g) if np.linalg.norm(g) > 0.2 else W.tangent_pair(d)[0]
    return d, g, np.cross(d, g)


def hang(d, g, s, u, v, drop, light=1.0):
    """A place `drop` below the top of a set, blown along by how light it is."""
    q = 0.20 * light * (drop / 420) ** 1.25
    return d * (1112 - drop * math.cos(q)) + g * (u + drop * math.sin(q)) + s * v


def tube(w, top, foot, r, hue, band, up):
    """Six long flats, open at both ends, a cord hole and a coloured collar at the place that keeps still."""
    ax = W.unit(foot - top)
    a, b = W.tangent_pair(ax)
    L = np.linalg.norm(foot - top)
    n = max(3, round(L / 31))
    still = 0.224                                                # where a free bar does not move
    for j in range(n):
        f = (j + 0.5) / n
        w.part = "tube"
        for i in range(6):
            e = math.tau * i / 6
            o = a * math.cos(e) + b * math.sin(e)
            c = band if abs(f - still) < 0.5 / n + 1e-9 or abs(f - 1 + still) < 0.5 / n + 1e-9 else hue
            w.plate(top + ax * L * f + o * r, o, ax, (r * 0.94, 5, L / n * 0.95), c)


def ring(w, c, axis, r, wide, thick, hue, n=None, fill=0.94, part="disc"):
    a, b = W.tangent_pair(axis)
    n = n or max(8, int(math.tau * r / 25))
    w.part = part
    for i in range(n):
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, axis, np.cross(axis, o), (wide, thick, (math.tau * r / n - 0.42 * wide * math.tau / n) * fill), hue(i) if callable(hue) else hue)


def cord(w, a, b, thick=4):
    w.part = "cord"
    w.rod([a, b], thick, thick, 28, W.BLUE, normal=W.tangent_pair(W.unit(b - a))[0], fill=0.92)


def chime(w, k):
    d, g, s = axes(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    n = (6, 8, 5, 7, 6, 8, 5, 6, 7)[k]
    R = 74.0 + 5 * n
    long = 345.0 + 22 * math.cos(1.9 * k)
    lid = 95.0
    at = lambda u, v, drop, light=1.0: hang(d, g, s, u, v, drop, light)
    c = at(0, 0, lid)
    ax = W.unit(at(0, 0, lid - 10) - at(0, 0, lid + 10))
    for r, wide, hue in ((R + 6, 27, team), (R - 22, 24, W.BLUE), (R - 48, 24, other)):
        ring(w, c, ax, r, wide, 11, hue)
    for i in range(4):                                           # up to one hook
        e = math.tau * i / 4 + 0.4
        cord(w, at(0, 0, 8), at((R - 8) * math.cos(e), (R - 8) * math.sin(e), lid - 9), 5)
    struck = (2 * k + 1) % n
    for i in range(n):
        e = math.tau * i / n
        L = long / math.sqrt(TUNE[i])
        off = 0.0 if i != struck else 11.0                       # still swinging away from the blow
        u, v = (R + off) * math.cos(e), (R + off) * math.sin(e)
        start = lid + 34
        top, foot = at(u, v, start), at(u, v, start + L)
        tube(w, top, foot, 17.5, team if i % 2 else third, other, d)
        for q in (1, -1):
            cord(w, at(R * math.cos(e) + 9 * q, R * math.sin(e), lid + 9), at(u + 12 * q, v, start + 0.18 * L), 3.5)
        if i == struck:                                          # the note going out
            m = at(u, v, start + 0.62 * L)
            o = W.unit(g * math.cos(e) + s * math.sin(e))
            for j, r in enumerate((52, 92, 138)):
                ring(w, m + o * (42 + 38 * j), o, r, 7, 5, (other, team, W.BLUE)[j], n=int(math.tau * r / 21), fill=0.55, part="note")
    # the striker, and the sail that pulls it about
    mid = at(0, 0, lid + 34 + long * 0.50, 1.25)
    cord(w, c - ax * 10, mid + ax * 9)
    ax2 = W.unit(c - mid)
    for r, wide, hue in ((37, 23, third), (15, 19, W.BLUE)):
        ring(w, mid, ax2, r, wide, 14, hue)
    low = at(0, 0, lid + 34 + long * 1.0 + 38, 1.7)
    cord(w, mid - ax2 * 10, low)
    down = W.unit(low - mid)
    f = np.cross(down, s)
    w.part = "sail"
    for j, wide in enumerate((26, 58, 78, 74, 50, 20)):          # a leaf-shaped board, face to the wind
        cuts = max(1, round(wide / 27))
        for q in range(cuts):
            w.plate(low + down * (9 + 19 * j) + s * wide * ((q + 0.5) / cuts - 0.5), f, down, (wide / cuts * 0.92, 6, 17.5), team if (j + q) % 2 else other)


def bells(w):
    """Strings of small bells between the great ones, belling out downwind."""
    near = []
    for i in range(9):
        for j in sorted((q for q in range(9) if q != i), key=lambda q: -(SPOTS[i] @ SPOTS[q]))[:2]:
            if (min(i, j), max(i, j)) not in near:
                near.append((min(i, j), max(i, j)))
    for m, (i, j) in enumerate(near):
        a, b = SPOTS[i], SPOTS[j]
        q = math.acos(max(-1, min(1, a @ b)))
        P = []
        for t in np.linspace(0.13, 0.87, 60):
            d = (a * math.sin((1 - t) * q) + b * math.sin(t * q)) / math.sin(q)
            g = np.cross(WIND, d)
            P.append(d * (1085 - 210 * math.sin(math.pi * t)) + g * 95 * math.sin(math.pi * t))
        P = W.resample(np.array(P), 24)
        w.part = "cord"
        w.rod(P, 4, 4, 24, W.BLUE, normal=W.unit(np.cross(a, b)), fill=0.92)
        for h in range(3, len(P) - 3, 5):
            d = W.unit(P[h])
            g = np.cross(WIND, d)
            u = W.unit(d - 0.45 * g)
            x, y = W.tangent_pair(u)
            hue = W.TEAMS[(m + h) % 3]
            for r, drop, tilt in ((8, 13, 0.55), (13, 26, 0.25), (18, 39, 0.55)):
                w.part = "bell"
                for z in range(6):
                    e = math.tau * z / 6
                    o = x * math.cos(e) + y * math.sin(e)
                    w.plate(P[h] - u * drop + o * r, W.unit(o + u * tilt), W.unit(-u + o * tilt), (r * 0.86, 4, 12.5), hue if drop != 26 else W.TEAMS[(m + h + 1) % 3] if z % 2 else hue)
            w.plate(P[h] - u * 50, x, u, (6, 6, 13), W.BLUE)


def ground(w):
    """Sand, combed into ripples square to the wind, with a smooth hollow under every set."""
    n = 2400
    N = land.noise(SEED + 1, 3.0)
    for i, d in enumerate(W.fibonacci(n) @ H.T):
        g = np.cross(WIND, d)
        far = np.linalg.norm(g)
        g = W.unit(g) if far > 1e-6 else W.tangent_pair(d)[0]
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        e = math.atan2(d @ H[:, 2], d @ H[:, 0])
        s = 26 * e + 2.2 * N(d)                                  # which ripple, going round with the wind
        up = math.sin(s)
        if q < 118:                                              # rings in the sand, from the noise of it
            t = np.cross(SPOTS[k], d)
            t = W.unit(t) if np.linalg.norm(t) > 1e-6 else g
            w.part = "hollow"
            w.plate(d * (G0 - 13), d, t, (25, 5, 27), W.TEAMS[k % 3] if int(q / 27) % 2 else W.BLUE)
        else:
            w.part = "sand"
            tilt = 0.34 if math.cos(s) > 0 else -0.55
            w.plate(d * (G0 - 14 + 6 * up), W.unit(d - g * tilt * min(1, 2 * far)), np.cross(d, g), (25, 6, 28), W.TEAMS[(k + 1) % 3] if up > 0.80 else W.BLUE)
        if i % 47 == 0:
            w.sow(d * (G0 - 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 47) % 3])


def build(w):
    for k in range(9):
        chime(w, k)
    bells(w)
    ground(w)
    land.first(w, "bell", "tube", "sail", "disc", "note", "cord", "hollow", "sand")


def by(k, u, v, drop, look=280, fov=80):
    d, g, s = axes(k)
    return {"pos": hang(d, g, s, u, v, drop, 0).tolist(), "target": hang(d, g, s, 0, 0, look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "set": by(0, 100, 430, 300, 320),
    "below": by(1, 60, 110, 610, 180, 92),
    "between": by(3, 30, 60, 330, 430, 100),
    "note": by(4, -330, 260, 250),
    "bells": by(6, 380, -260, 130, 250, 86),
}
PARTS = {"nucleus": "Windcups", "membrane": "Windmill", "cytoplasm": ("Pappus", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Silkmoth", "Time", 5), ("Hummingbird", "Charge", 5), ("Jerboa", "Mass", 4))]
HIVES = []
