#!/usr/bin/env python3
"""Lessons on a wall: four crystals, four hands, four odd fish."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def cut(f, side, part, deep=8.0, step=4.7, holes=(), thin=2.8):
    """A shape filled with square tiles on both faces, fatter in the middle, open wherever one of holes(x, y) says so."""
    def within(x, y):
        c, j = False, len(side) - 1
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
            j = i
        return c
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = (max(xs) - min(xs)) / 2 + step, (max(ys) - min(ys)) / 2 + step
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (k + 0.5)
            if not within(x, y) or any(h(x, y) for h in holes):
                continue
            z = thin + deep * max(0.0, 1.0 - ((x - mx) / rx) ** 2) * max(0.0, 1.0 - ((y - my) / ry) ** 2)
            for g in (-1.0, 1.0):
                f.plate(at(x, y, z * g), W.unit(NEAR * g + RIGHT * (x - mx) * 0.006 + UP * (y - my) * 0.006), UP, (step * 0.94, 2.6, step * 0.94), part)


def disc(a, b, p, q=None):
    return lambda x, y: math.hypot((x - a) / p, (y - b) / (q or p)) < 1.0


def four_crystals():
    """Four crystals out of the ground, each keeping to its own rule: cubes grown into one another, a bunch of six-sided points on a rock, two square pyramids base to base, and a ball of twelve equal faces."""
    f = Figure()

    def face(ps, part, tile=6.4, edge=3.0):
        """A flat face tiled in rows, with a bright bar along every side."""
        ps = [np.asarray(p, float) for p in ps]
        c = sum(ps) / len(ps)
        n = W.unit(np.cross(ps[1] - ps[0], ps[2] - ps[1]))
        if float(n @ (c - face.mid)) < 0:
            n = -n
        a = W.unit(ps[1] - ps[0])
        b = np.cross(n, a)
        P2 = [(float((p - c) @ a), float((p - c) @ b)) for p in ps]
        R = max(math.hypot(*p) for p in P2)
        k = int(R / tile) + 1
        turn = 1.0 if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(P2, P2[1:] + P2[:1])) > 0 else -1.0
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                x, y = i * tile, j * tile
                if all(turn * ((x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)) / math.hypot(x1 - x0, y1 - y0) > tile * 0.5 + 1.2 for (x0, y0), (x1, y1) in zip(P2, P2[1:] + P2[:1])):
                    f.plate(c + a * x + b * y, n, a, (tile * 0.9, 2.4, tile * 0.9), part)
        return ps

    def bars(edges, part, w=3.4):
        for p, q in edges:
            L = float(np.linalg.norm(q - p))
            m = max(1, int(L / 9.0))
            d = W.unit(q - p)
            for i in range(m):
                o = p + (q - p) * (i + 0.5) / m
                f.plate(o, W.unit(o - face.mid), d, (w, w, L / m * 0.93), part)

    def solid(mid, faces, part):
        face.mid = mid
        seen = {}
        for ps in faces:
            face(ps, part)
            for p, q in zip(ps, ps[1:] + ps[:1]):
                key = tuple(sorted((tuple(np.round(p, 1)), tuple(np.round(q, 1)))))
                seen[key] = (np.asarray(p, float), np.asarray(q, float))
        bars(seen.values(), part + " edge")

    def cube(c, s, turn, tip, part="cube"):
        a = RIGHT * math.cos(turn) + NEAR * math.sin(turn)
        b = NEAR * math.cos(turn) - RIGHT * math.sin(turn)
        u = W.unit(UP + a * tip)
        a = W.unit(a - u * float(a @ u))
        b = np.cross(u, a) * (1 if float(np.cross(u, a) @ b) > 0 else -1)
        v = [c + (a * x + u * y + b * z) * s / 2 for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        solid(c, [[v[i] for i in q] for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))], part)
    cube(at(-70.0, 52.0), 50.0, 0.62, 0.0)
    cube(at(-34.0, 86.0, 4.0), 30.0, 0.30, 0.25)
    cube(at(-104.0, 86.0, 6.0), 24.0, 0.9, -0.2)
    cube(at(-26.0, 36.0, 10.0), 22.0, 1.0, 0.1)
    for x, z, r, L, lean, tz in ((62.0, 0.0, 15.0, 74.0, 0.0, 0.0), (36.0, 5.0, 10.0, 48.0, -0.42, 0.1), (88.0, 4.0, 11.0, 52.0, 0.40, 0.1), (50.0, 19.0, 8.4, 34.0, -0.2, 0.5), (76.0, -16.0, 9.0, 58.0, 0.2, -0.4)):   # the points
        d = W.unit(UP + RIGHT * lean + NEAR * tz)
        e = W.unit(np.cross(d, NEAR))
        g = np.cross(d, e)
        o = at(x, 20.0, z)
        ring = [e * math.cos(TAU * k / 6 + 0.3) + g * math.sin(TAU * k / 6 + 0.3) for k in range(6)]
        lo, hi, tip = [o + u * r for u in ring], [o + d * L + u * r for u in ring], o + d * (L + r * 1.6)
        solid(o + d * L * 0.5, [[lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]] for k in range(6)] + [[hi[k], hi[(k + 1) % 6], tip] for k in range(6)], "point")
    for k in range(30):                                          # their rock
        b = 2.4 * k
        q = math.sqrt((k + 0.5) / 30)
        f.plate(at(62.0, 15.0 - 9.0 * q * q) + (RIGHT * math.cos(b) * 44.0 + NEAR * math.sin(b) * 30.0) * q, W.unit(UP + (RIGHT * math.cos(b) + NEAR * math.sin(b)) * q), W.unit(RIGHT + NEAR * math.sin(k)), (10.0, 6.0, 9.0), "rock")
    c, s = at(-62.0, -47.0), 50.0                                # the double pyramid
    eq = [c + (RIGHT * math.cos(TAU * k / 4 + 0.45) + NEAR * math.sin(TAU * k / 4 + 0.45)) * s * 0.94 for k in range(4)]
    solid(c, [[eq[k], eq[(k + 1) % 4], c + UP * s * g] for k in range(4) for g in (-1.0, 1.0)], "pyramid")
    c, s = at(60.0, -50.0), 45.0                                 # twelve faces
    g = (1 + math.sqrt(5)) / 2
    tw = lambda v: c + W.unit(RIGHT * (v[0] * 0.94 + v[2] * 0.34) + UP * (v[1] * 0.96 + v[2] * 0.1) + NEAR * (v[2] * 0.93 - v[0] * 0.34)) * s
    V = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    V += [v for a in (-1, 1) for b in (-1, 1) for v in ((0, a / g, b * g), (a / g, b * g, 0), (a * g, 0, b / g))]
    faces = []
    for a in (-1, 1):
        for b in (-1, 1):
            for n in ((0, a * g, b), (a * g, b, 0), (a, 0, b * g)):
                n = np.array(n, float)
                on = sorted(V, key=lambda v: -float(np.dot(v, n)))[:5]
                m = sum(np.array(v, float) for v in on) / 5
                h = W.unit(np.array(on[0], float) - m)
                q = np.cross(n / np.linalg.norm(n), h)
                on.sort(key=lambda v: math.atan2(float(np.dot(np.array(v, float) - m, q)), float(np.dot(np.array(v, float) - m, h))))
                faces.append([tw(v) for v in on])
    solid(c, faces, "twelve")
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def four_hands():
    """Four hands, palm to you, each made for its one job: a mole's broad spade with its claws, a sloth's three long hooks, a tree frog's thin fingers with a round pad to each, and a bat's, four fingers grown so long that they carry a wing."""
    f = Figure()

    def finger(pts, w0, w1, part="finger", step=5.6):
        string(f, pts, [w0 + (w1 - w0) * i / (len(pts) - 1) for i in range(len(pts))], 0.9, part, step=step)
    X, Y = -64.0, 54.0                                           # the mole
    cut(f, [(X - 15, Y - 46), (X + 15, Y - 46), (X + 19, Y - 28), (X + 34, Y - 16), (X + 38, Y + 4), (X + 27, Y + 20), (X, Y + 26), (X - 27, Y + 20), (X - 38, Y + 4), (X - 34, Y - 16), (X - 19, Y - 28)], "spade", 7.0, step=4.8)
    for k in range(5):
        a = math.radians(90.0 + (2 - k) * 31.0)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        r0 = 24.0 + 9.0 * abs(math.cos(a))
        finger([at(X, Y - 2.0) + v * r0, at(X, Y - 2.0) + v * (r0 + 15.0) + NEAR * 3.0, at(X, Y - 2.0) + v * (r0 + 29.0) + NEAR * 9.0], 10.0, 3.0, "claw")
    X, Y = 62.0, 56.0                                            # the sloth
    cut(f, [(X - 15, Y - 48), (X + 15, Y - 48), (X + 17, Y - 20), (X + 21, Y - 2), (X + 19, Y + 12), (X - 19, Y + 12), (X - 21, Y - 2), (X - 17, Y - 20)], "arm", 9.0, step=4.8)
    for k in range(10):
        for g in (-1.0, 1.0):
            f.plate(at(X + 20.0 * g, Y - 44.0 + 5.4 * k), NEAR, W.unit(-UP + RIGHT * 0.9 * g), (1.8, 1.8, 11.0), "hair")
    for k in (-1.0, 0.0, 1.0):
        o = at(X + 13.0 * k, Y + 14.0)
        way = [o, o + UP * 14.0 + NEAR * 2.0 + RIGHT * 2.0 * k, o + UP * 30.0 + NEAR * 8.0 + RIGHT * 4.0 * k, o + UP * 42.0 + NEAR * 20.0 + RIGHT * 5.0 * k, o + UP * 42.0 + NEAR * 36.0 + RIGHT * 5.0 * k, o + UP * 32.0 + NEAR * 47.0 + RIGHT * 4.0 * k]
        hose(f, way, 4.4, 1.8, 13, "hook", around=6)
    X, Y = -64.0, -66.0                                          # the frog
    string(f, [at(X + 6.0, Y - 52.0), at(X, Y - 28.0)], [11.0, 10.0], 0.95, "wrist", step=6.0)
    shell(f, at(X, Y - 14.0), UP, RIGHT, NEAR, 14.0, 14.0, 6.0, 5, 13, "palm", thick=2.8)
    for a, L in ((158.0, 40.0), (112.0, 54.0), (70.0, 56.0), (24.0, 42.0)):
        v = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        o = at(X, Y - 14.0)
        finger([o + v * 14.0, o + v * (14.0 + L * 0.5) + NEAR * 3.0, o + v * (6.0 + L)], 5.4, 4.0)
        shell(f, o + v * (13.0 + L), NEAR, UP, RIGHT, 5.4, 9.4, 9.4, 4, 11, "pad", thick=2.8)
        f.plate(o + v * (14.0 + L * 0.5) + NEAR * 6.0, NEAR, v, (6.6, 3.0, 5.0), "knuckle")
    wrist = at(26.0, -46.0)                                      # the bat
    string(f, [at(6.0, -116.0), at(14.0, -80.0), wrist], [6.0, 5.0, 5.0], 0.95, "bone", step=6.0)
    string(f, [wrist, at(18.0, -32.0), at(22.0, -22.0)], [4.0, 3.4, 2.0], 0.95, "thumb", step=5.0)
    tips = (((62.0, -20.0), (118.0, -30.0)), ((66.0, -44.0), (124.0, -66.0)), ((58.0, -70.0), (104.0, -108.0)), ((42.0, -86.0), (58.0, -122.0)))
    lines = []
    for mid, tip in tips:
        way = [wrist, at(*mid, 5.0), at(*tip)]
        string(f, way, [4.6, 4.0, 2.6], 0.95, "bone", step=6.0)
        lines.append(way)
    lines.append([wrist, at(14.0, -80.0), at(6.0, -116.0)])
    on = lambda way, q: way[0] + (way[1] - way[0]) * q * 2 if q < 0.5 else way[1] + (way[2] - way[1]) * (q * 2 - 1)
    for one, two in zip(lines, lines[1:]):                       # thin skin between the fingers
        for i in range(1, 10):
            q = (i + 0.5) / 10
            p, w = on(one, q), on(two, q)
            L = float(np.linalg.norm(w - p))
            m = int((L - 5.0) / 6.0)
            for j in range(m):
                u = (j + 0.5) / m
                c = p + (w - p) * (2.6 / L + u * (1 - 5.2 / L)) - W.unit((p + w) / 2 - wrist) * 9.0 * q * math.sin(math.pi * u) - NEAR * 2.0
                f.plate(c, NEAR, W.unit(w - p), (6.0, 1.8, (L - 5.0) / m * 0.86), "skin")
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def four_odd_fish():
    """Four fish that nobody would guess were fish: a pufferfish blown up into a ball of spikes, a seahorse upright with its tail curled, an ocean sunfish that is all head with a fin above and a fin below, and a moray eel leaning out in a long S with its mouth open."""
    f = Figure()
    X, Y = -62.0, 60.0                                           # the puffer
    shell(f, at(X, Y), RIGHT, UP, NEAR, 32.0, 31.0, 30.0, 10, 24, "puffer", thick=3.0,
          skip=lambda p: math.hypot(float(p @ RIGHT) - X - 19.0, float(p @ UP) - Y - 11.0) < 7.0)
    m = 58
    for k in range(m):
        h = 1.0 - 2.0 * (k + 0.5) / m
        b = k * math.pi * (3.0 - math.sqrt(5.0))
        u = UP * h + (RIGHT * math.cos(b) + NEAR * math.sin(b)) * math.sqrt(1 - h * h)
        if float(u @ RIGHT) > 0.80 or float(u @ RIGHT) < -0.9:
            continue
        f.plate(at(X, Y) + u * 40.0, W.unit(np.cross(u, UP + RIGHT * 0.3)), u, (2.4, 2.4, 13.0), "spike")
    for g in (-1.0, 1.0):
        shell(f, at(X + 19.0, Y + 11.0, 21.0 * g), W.unit(NEAR * g + RIGHT * 0.6), UP, RIGHT, 3.4, 4.0, 4.0, 3, 8, "eye", thick=2.4)
    for k in range(9):
        b = TAU * k / 9
        f.plate(at(X + 34.0, Y - 1.0) + (UP * math.cos(b) + NEAR * math.sin(b)) * 5.4, RIGHT, UP * -math.sin(b) + NEAR * math.cos(b), (4.0, 5.0, 3.6), "lips")
    for k in range(5):
        a = math.radians(180.0 + (k - 2) * 17.0)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        for i in range(2):
            f.plate(at(X - 30.0, Y) + v * (6.0 + 8.0 * i), NEAR, v, (4.0 + 1.4 * i, 2.8, 7.6), "tail")
    X, Y = 58.0, 58.0                                            # the seahorse
    way = [at(X + 4.0, Y + 34.0), at(X - 6.0, Y + 22.0), at(X + 2.0, Y + 6.0), at(X + 9.0, Y - 10.0), at(X + 3.0, Y - 27.0), at(X - 8.0, Y - 42.0), at(X - 4.0, Y - 59.0), at(X + 13.0, Y - 64.0), at(X + 24.0, Y - 52.0), at(X + 14.0, Y - 43.0)]
    wide = (8.0, 9.0, 13.0, 14.4, 9.4, 6.4, 5.0, 4.2, 3.6, 3.0)
    for i in range(33):
        s = i / 32 * 9 * 0.999
        k = int(s)
        p = way[k] + (way[k + 1] - way[k]) * (s - k)
        d = W.unit(way[min(9, k + 1)] - way[k])
        r = wide[k] + (wide[k + 1] - wide[k]) * (s - k)
        r *= 1.12 if i % 2 else 0.94
        e = np.cross(d, NEAR)
        n = max(4, int(TAU * r / 6.0))
        for j in range(n):
            b = TAU * j / n
            u = e * math.cos(b) + NEAR * math.sin(b) * 0.74
            f.plate(p + u * r, W.unit(u), d, (TAU * r / n * 0.86, 3.0, 4.0), "seahorse")
    shell(f, at(X + 13.0, Y + 40.0), RIGHT, UP, NEAR, 15.0, 11.4, 9.0, 6, 13, "head", thick=2.8, skip=lambda p: math.hypot(float(p @ RIGHT) - X - 14.0, float(p @ UP) - Y - 42.0) < 4.0)
    string(f, [at(X + 25.0, Y + 37.0), at(X + 48.0, Y + 29.0)], [7.0, 6.4], 0.95, "snout", step=5.6)
    for k in range(4):
        f.plate(at(X + 3.0 + 4.4 * k, Y + 53.0 + 2.0 * math.sin(2 * k)), NEAR, W.unit(UP + RIGHT * 0.2 * (k - 1.5)), (2.8, 2.6, 9.0), "crown")
    for k in range(5):
        a = math.radians(180.0 + (k - 2) * 16.0)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(X - 8.0, Y - 2.0) + v * 8.0, NEAR, v, (3.6, 2.4, 14.0), "fan")
    X, Y = -60.0, -60.0                                          # the sunfish
    cut(f, [(X + x, Y + y) for x, y in ((46, 2), (38, 16), (20, 26), (-6, 29), (-28, 24), (-34, 12), (-36, -4), (-32, -20), (-14, -28), (10, -27), (32, -17), (43, -6))], "sunfish", 9.0, step=4.7, holes=[disc(X + 29, Y + 6, 4.4), lambda x, y: x > X + 40.0 and abs(y - Y - 0.0) < 2.4])
    for g in (-1.0, 1.0):
        cut(f, [(X - 14, Y + 28 * g), (X - 22, Y + 44 * g), (X - 30, Y + 62 * g), (X - 36, Y + 60 * g), (X - 36, Y + 40 * g), (X - 32, Y + 24 * g)], "tall fin", 2.0, step=4.7)
        f.plate(at(X + 11.0, Y + 1.0, 14.0 * g), NEAR, RIGHT, (9.0, 3.0, 13.0), "side fin")
    for k in range(9):
        y = Y - 21.0 + 5.4 * k
        f.plate(at(X - 43.0 - (2.6 if k % 2 else 0.0), y), NEAR, UP, (8.0, 3.4, 5.0), "frill")
    way = [at(18.0, -122.0), at(48.0, -116.0), at(74.0, -106.0), at(74.0, -90.0), at(50.0, -78.0), at(42.0, -52.0), at(62.0, -36.0), at(82.0, -34.0)]     # the moray
    hose(f, way, 6.0, 11.0, 34, "moray", around=10)
    for i in range(24):
        s = i / 24 * 6.4
        k = int(s)
        p = way[k] + (way[k + 1] - way[k]) * (s - k)
        d = W.unit(way[k + 1] - way[k])
        e = np.cross(d, NEAR)
        f.plate(p - e * (10.0 + 6.0 * s / 6.4), NEAR, W.unit(-e - d * 0.3), (6.6, 2.4, 8.0), "back fin")
    cut(f, [(80, -46), (78, -24), (90, -19), (102, -20), (122, -28), (122, -32), (104, -33), (92, -38), (104, -42), (118, -50), (114, -54), (96, -52)], "moray head", 6.0, step=4.0, holes=[disc(99, -26, 3.0)])
    for k in range(4):
        f.plate(at(103.0 + 4.8 * k, -35.4 - 0.2 * k), NEAR, UP, (1.8, 2.0, 5.0), "tooth")
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourCrystals": (four_crystals, "Four crystals, each by its own rule: grown-together cubes, six-sided points on a rock, a double pyramid, a ball of twelve faces", "Nobody cut these. They were just very sure of themselves. Each element is its own plant."),
    "FourHands": (four_hands, "Four hands and their trades: a mole's spade, a sloth's hooks, a tree frog's pads, a bat's wing", "A digger, a hanger-on, a climber and a flyer, and all of them would be no use at the piano. Each element is its own plant."),
    "FourOddFish": (four_odd_fish, "Four odd fish: a pufferfish, a seahorse, an ocean sunfish and a moray eel", "They were told what a fish looks like, and they said they would think about it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
