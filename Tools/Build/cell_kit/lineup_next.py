#!/usr/bin/env python3
"""The SECOND LINEUP: more cells not built yet, drawn the same rough way as lineup.py so they can be judged by eye.

    python3 Tools/Build/cell_kit/lineup_next.py [key ...]      # a whole and a near picture each, in $CELL_LOOK_DIR

Every row states its ORIGIN first (what would leave this behind, by the /cell-maker section 3 table), then what a pilot
does there, the plants and creatures the game has for it, and what is missing. Nothing here has been picked by anyone
yet. The picture that numbers them is 25 to 48; the ones built since have left this file
(25 World Turtle, 27 Jaws, 30 Shed Skin, 36 Puffer Circles, 37 Weaver Nests, 38 Egg Ribbon, 40 Contrails, 41 Slime Mould,
42 Brain Coral, 43 Rose). To build another, move its sketch into cells/<key>.py and take it through /cell-maker: the sketches are neither flush
nor balanced to the ship bar.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
from ground import smooth  # noqa: E402
from lineup import B, J, N, OCTA, T, TAU, Seat, ball, surface  # noqa: E402



# ── shapes the first lineup did not need ─────────────────────────────────────────────────────


def frames(path):
    """Unit tangents of a polyline."""
    p = np.asarray(path, float)
    return W.unit(np.gradient(p, axis=0))


# ── bodies: fallen or living ─────────────────────────────────────────────────────────────────


def back_line(t):
    a = t * TAU * 1.86
    return (690 + 190 * t + 40 * math.sin(a * 3)) * W.unit(np.array([math.cos(a), .95 * math.sin(a * .5 + .4) * math.cos(a * 1.07), math.sin(a)]))


def spiralworms(w):
    for i, d in enumerate(W.fibonacci(9)):
        s = Seat(d * 560, d, i * .8)
        ball(w, s.o - s.z * 30, 70, 70, N, thick=5)
        for m in (-1, 1):
            q = Seat(s.p(m * 62, 0, 36), W.unit(s.z + s.x * m * .30), i)
            w.ring(q.p(0, 0, 14), q.z, 24, 14, 6, 9, N)
            H, dom, two = 400 + 60 * math.sin(i * 2.3 + m), T[i % 3], T[(i + (1 if m > 0 else 2)) % 3]
            w.rod([q.p(0, 0, 10), q.p(0, 0, H)], 13, 13, 24, N, taper=lambda t: 1.2 - .7 * t)
            turns, k, a = 5.5, 0, 0.0
            while a < turns * TAU:
                t = a / (turns * TAU)
                R = 138 * (1 - t) ** .85 + 10
                z = 46 + (H - 46) * t
                o = q.polar(1, a) - q.o
                side = np.cross(q.z, o)
                lean = W.unit(o + q.z * .42)
                nn = W.unit(np.cross(lean, side))
                col = dom if int(a / TAU) % 2 == 0 else two
                w.plate(q.o + q.z * z + lean * R * .40, nn, lean, (9, 3, R * .46), col)
                w.plate(q.o + q.z * z + lean * R * .80, nn, lean, (13, 3, R * .30), col)
                w.plate(q.o + q.z * z + lean * (R * .98 + 7), nn, lean, (9, 4, 9), N)
                a += 17 / max(R, 24)


def wentletraps(w):
    for i, d in enumerate(W.fibonacci(6)):
        s = Seat(d * 790, W.unit(np.cross(d, W.fibonacci(6)[(i + 2) % 6]) + .15 * d), i)
        dom, two, turns, H = T[i % 3], T[(i + 1) % 3], 6.0, 760
        ribs = 92
        def c(t):
            g = (1 - t) ** 1.0
            rho = 118 * g + 6
            return s.polar(rho, t * turns * TAU, H * (1 - (1 - t) ** 1.55) - H / 2 + 20), 102 * g + 7
        for k in range(ribs):
            t = k / ribs
            p, r = c(t)
            z = W.unit(c(t + .002)[0] - c(t - .002)[0])
            n = max(7, int(r / 6.0))
            w.ring(p, z, r, 13 * (.45 + .55 * (1 - t)), 14 * (.5 + .5 * (1 - t)), n, N if k % 2 else dom)
            p2, r2 = c(t + .5 / ribs)
            if k % 2 == 0 and r2 > 14:
                m = max(6, int(r2 / 8))
                x, y = W.tangent_pair(z)
                gap = np.linalg.norm(c(t + 1 / ribs)[0] - p)
                for j in range(m):
                    a = j * TAU / m
                    o = x * math.cos(a) + y * math.sin(a)
                    w.plate(p2 + o * r2 * .93, o, z, (2 * r2 * math.sin(math.pi / m) * .7, 3, gap * .55), two)


# ── built and laid by living hands ───────────────────────────────────────────────────────────


# ── what a vessel left ───────────────────────────────────────────────────────────────────────


def flight(i, t):
    a = t * TAU
    tilt = i * TAU / 3
    lat = .62 * math.sin(3 * a + tilt) + .22 * math.sin(5 * a)
    r = 800 + 175 * math.sin(4 * a + tilt * 2) + 60 * math.sin(7 * a)
    return r * np.array([math.cos(lat) * math.cos(2 * a + tilt), math.sin(lat), math.cos(lat) * math.sin(2 * a + tilt)])


# ── living growth ────────────────────────────────────────────────────────────────────────────


def flytraps(w):
    for i, d in enumerate(W.fibonacci(8)):
        s = Seat(d * 735, d, i * 1.2)
        dom, two = T[i % 3], T[(i + 1) % 3]
        A, L = 215, 225
        for m in (-1, 1):
            op = .62 + .16 * math.sin(i * 1.7)
            e1 = W.unit(s.z * math.cos(op) + s.y * m * math.sin(op))
            nn = W.unit(s.y * m * math.cos(op) - s.z * math.sin(op))
            def lobe(u, v, e1=e1, nn=nn):
                x = 2 * u - 1
                y = L * v * (1 - .55 * abs(x) ** 2.6) ** .8
                return s.o + s.x * A * x * (1 - .10 * v) + e1 * y + nn * (62 * math.sin(math.pi * (v * .85)) * (1 - x * x * .8))
            surface(w, lobe, 17, 9, lambda a, b, dom=dom, two=two: dom if b >= 7 else (two if (a + b) % 5 else N), 5, .87)
            for k in range(17):                             # the lashes
                u = (k + .5 + (.25 if m > 0 else -.25)) / 17
                p, q = lobe(u, 1.0), lobe(u, .9)
                x = 2 * u - 1
                z = W.unit(e1 * 1.0 + s.x * x * .55 - nn * .25)
                w.rod([p + z * 6, p + z * 72 - nn * 8, p + z * 135 - nn * 42], 12, 6, 32, N, W.DANGER, normal=nn, taper=lambda t: 1.2 - .8 * t)
            for k in range(3):                              # the trigger hairs
                p = lobe(.32 + .18 * k, .42)
                w.rod([p - nn * 8, p - nn * 52], 5, 5, 22, N)
        w.rod([s.p(x, 0, -14) for x in np.linspace(-A * .92, A * .92, 20)], 26, 16, 25, dom)
        stem = smooth([d * 425, d * 520 + s.y * 22, s.p(-20, 0, -22)], 24)
        w.rod(stem, 34, 16, 24, dom, normal=s.y)
        for m in (-1, 1):
            surface(w, lambda u, v, m=m: d * 440 + s.x * m * (14 + 170 * v) + d * (110 * v - 60 * v * v) + s.y * (u - .5) * 92 * math.sin(math.pi * (.15 + .85 * v)), 3, 7, dom, 4)


def stiltroots(w):
    for i, d in enumerate(OCTA):
        s = Seat(d, d, i * .37)
        dom, two = T[i % 3], T[(i + 1) % 3]
        w.rod([s.p(18 * math.sin(z / 60), 12 * math.cos(z / 70), z) for z in np.linspace(700, 1000, 20)], 58, 50, 26, dom, normal=s.x, taper=lambda t: 1.1 - .5 * t)
        for k in range(15):
            a = k * W.GOLDEN
            far = .34 + .34 * ((k * 7) % 5) / 4
            z0 = 700 + 15 * (k % 8)
            tip = 432 * W.unit(d * math.cos(far) + (s.polar(1, a) - s.o) * math.sin(far))
            top = s.p(0, 0, z0) + (s.polar(1, a) - s.o) * 24
            o = s.polar(1, a) - s.o
            c = smooth([top, top + o * 95 + d * 26, tip + o * -20 + W.unit(tip) * 170 + o * 45, tip], 60)
            w.rod(c, 19, 15, 23, dom if k % 3 else two, normal=np.cross(o, d), taper=lambda t: 1.35 - .65 * t)
            if k % 2 == 0:                                  # a root's own roots
                b = c[30]
                t2 = 432 * W.unit(W.unit(b) + np.cross(d, o) * .26 * (1 if k % 4 else -1))
                w.rod(smooth([b, b + (t2 - b) * .35 + W.unit(b) * 34, t2], 30), 11, 9, 22, two, taper=lambda t: 1.2 - .5 * t)
        for k in range(8):                                  # the crown, in flat pads of leaf
            a = k * TAU / 8 + .2
            o = s.polar(1, a) - s.o
            e = s.p(0, 0, 985) + o * (150 + 55 * (k % 2)) + d * (30 * (k % 2) - 20)
            w.rod(smooth([s.p(0, 0, 915), s.p(0, 0, 960) + o * 70, e], 16), 15, 13, 24, dom, taper=lambda t: 1.2 - .5 * t)
            for j in range(44):
                r, b = 14 * math.sqrt(j + .5), j * W.GOLDEN
                x, y = W.tangent_pair(d)
                w.plate(e + (x * math.cos(b) + y * math.sin(b)) * r + d * (24 - r * r / 330), W.unit(d + .3 * (x * math.cos(b) + y * math.sin(b)) * r / 80), x * math.cos(b) + y * math.sin(b), (18, 4, 21), N if j % 9 == 4 else T[(i + 2) % 3])


def by(d, r, out, side, up, fov=60, look=(0, 0, 0)):
    """A camera beside the subject seated along `d` at `r`: out from the core, and across it by side and up."""
    s = Seat(np.asarray(d, float) * r, d)
    return {"pos": s.p(side, up, out).tolist(), "target": s.p(*look).tolist(), "fov": fov}


def ride(path, t, ahead, lift=0.0, fov=74):
    """A camera on a line, looking along it: what the pilot sees."""
    a, b = np.asarray(path(t), float), np.asarray(path(t + ahead), float)
    return {"pos": (a + W.unit(a) * lift).tolist(), "target": b.tolist(), "fov": fov}


NEAR = {
    "wentletraps": by(W.fibonacci(6)[2], 790, 640, 380, 120, 66),
    "spiralworms": by(W.fibonacci(9)[4], 860, 250, 420, 200),
    "flytraps": by(W.fibonacci(8)[4], 830, 330, 300, 200),
    "stiltroots": by(OCTA[2], 620, 0, 420, 140),
}


def cameras(key):
    return {"whole": {"azimuth": 34, "elevation": 20, "radius": 1000, "distance": .90, "centreOrigin": True, "fov": 48}, "near": NEAR[key]}


# key: (name, what made it, what a pilot does there, plants the game has, creatures the game has, what is missing)
# Living and fallen follow the split Garrett agreed for the first lineup (2026-12-23); nobody has picked from this one yet.
LINEUP = {
    "wentletraps": ("Wentletraps", "Fallen fauna: empty shells, only the ribs still whole", "Corkscrew down a spiral stair of ribs", "Coral, Star Moss, Lantern", "Ammon, Copepod, Brittlestar", "a sea snail"),
    "spiralworms": ("Spiral Worms", "Living fauna: they never leave their tubes, and only the crowns show", "Spin down the coloured spiral of each crown", "Coral, Anemone, Reed", "Clawfish, Copepod, Shark", "a rooted worm that snaps into its tube when passed"),
    "flytraps": ("Flytraps", "Living flora: every lash round the mouth is a sting", "Dare the open jaws and clear the lashes", "Cacti, Moss Campion, Haircap", "Bee, Wisp, Beetle", "a trap that shuts"),
    "stiltroots": ("Stilt Roots", "Living flora: six trees that stand clear of the core on their own roots", "Run the arcade of arches under every tree", "Reed, Beard Lichen, Coral", "Heron, Tadpole, Rootvole", "a plant that grows roots down from above"),
}


def draw(keys, out, size=(960, 630), only=None):
    import look
    paths = []
    for k in keys:
        w = W.World(len(k) * 7 + 3)
        globals()[k](w)
        v = w.by_domain()
        got, _g = look.shoot(w, cameras(k), out, "next_" + k, size=size, only=only)
        paths += got
        print(f"{k:14} {len(w.c):6} prisms, {w.outside:4} outside, teams {[round(v[t] / max(1, max(v[q] for q in T)), 2) for t in T]}", flush=True)
    return paths


if __name__ == "__main__":
    import tempfile
    draw(sys.argv[1:] or list(LINEUP), os.environ.get("CELL_LOOK_DIR", os.path.join(tempfile.gettempdir(), "cell_looks")))
