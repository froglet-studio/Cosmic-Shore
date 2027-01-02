#!/usr/bin/env python3
"""An antibody, the lattice of a diamond and a kidney cut open (FigureFlora).

    python3 Tools/Build/remedy_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def lock_and_key():
    """An antibody as every textbook draws it: a letter Y of two long chains side by side, bent apart at the hinge, a shorter chain lying along the outside of each arm, little bridges between them, and a notch at the tip of each arm that fits one thing only. In one notch that thing has just been caught. The crystal is in the fork."""
    f = Figure()

    def tube(points, part, root=False, r=7.4, bore=7):
        line = smooth(points, closed=False, passes=3)
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        n = round(run[-1] / 8.2)
        for i in range(n):
            a, m, b = (np.array([np.interp(run[-1] * (i + q) / n, run, line[:, c]) for c in (0, 1)]) for q in (0.03, 0.5, 0.97))
            d = X * (b - a)[0] + Y * (b - a)[1]
            long = float(np.linalg.norm(d))
            d = d / long
            e = np.cross(d, F)
            w = r * (0.80 + 0.26 * abs(math.sin(math.pi * run[-1] * (i + 0.5) / n / 37.0)))          # it swells and narrows: one swelling to a fold of the chain
            for k in range(bore):
                a = (k + 0.5 * (i % 2)) * TAU / bore
                o = e * math.cos(a) + F * math.sin(a)
                f.plate(spot(m[0], m[1], 0.0) + o * w, o, d, (TAU * w / bore * 0.92, 3.4, long), part, root=root and i == n // 2 and k == 0)
        for q, at in ((0, 0.0), (-1, run[-1])):          # closed ends
            d = line[1] - line[0] if q == 0 else line[-1] - line[-2]
            d = W.unit(X * d[0] + Y * d[1])
            f.plate(spot(*line[q], 0.0), d, F, (r * 1.2, 3.0, r * 1.2), part)
    lean = math.radians(41.0)
    for s in (-1, 1):
        arm = np.array([s * math.sin(lean), math.cos(lean)])
        out = np.array([s * math.cos(lean), -math.sin(lean)])
        hinge = np.array([s * 10.2, -24.0])
        tube([(s * 10.2, -100.0), (s * 10.2, -60.0), tuple(hinge), tuple(hinge + arm * 40.0), tuple(hinge + arm * 92.0)], "heavy chain", root=True)
        side = hinge + out * 20.6
        tube([tuple(side + arm * 14.0), tuple(side + arm * 50.0), tuple(side + arm * 92.0)], "light chain")
        for q in (26.0, 34.0):          # the bridges
            f.plate(spot(*(hinge + arm * q + out * 10.3), 0.0), F, spot(*out), (3.4, 6.0, 5.0), "bridge")
        tip = hinge + arm * 96.0 + out * 10.3
        for e in (-1.0, 1.0):          # the notch: a horn at the end of each chain
            for z in (-1, 0, 1):
                c = tip + out * e * 12.6 + arm * (5.0 - 1.5 * abs(z))
                f.plate(spot(*c, 5.6 * z), W.unit(spot(*out) * e), W.unit(spot(*arm) + spot(*out) * e * 0.2), (5.2, 4.0, 12.0), "horn")
        if s > 0:          # what it was made to catch
            globe(f, spot(*(tip + arm * 8.0), 0.0), 8.4, "caught", up=spot(*arm))
    for y in (-44.0, -52.0):
        f.plate(spot(0.0, y, 0.0), F, X, (3.4, 6.0, 5.0), "bridge")
    return f.finish(13.0, heart=ROOM)


def hard_as_it_gets():
    """The lattice of a diamond, one cell of it, as it stands in glass cases at school: a ball at each corner of a cube, one in the middle of each face and four within, every inner ball holding on to exactly four others, and the edges of the cube as thin rods. The crystal is in the middle, where there is room."""
    f = Figure()
    a = 104.0
    turn, tip = math.radians(27.0), math.radians(17.0)
    e1 = X * math.cos(turn) + F * math.sin(turn)
    e3 = F * math.cos(turn) - X * math.sin(turn)
    e2 = Y * math.cos(tip) + e3 * math.sin(tip)
    e3 = e3 * math.cos(tip) - Y * math.sin(tip)

    def at(p):
        return (e1 * (p[0] - 0.5) + e2 * (p[1] - 0.5) + e3 * (p[2] - 0.5)) * a
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    face = [(0.5, 0.5, 0), (0.5, 0.5, 1), (0.5, 0, 0.5), (0.5, 1, 0.5), (0, 0.5, 0.5), (1, 0.5, 0.5)]
    inner = [(0.25, 0.25, 0.25), (0.75, 0.75, 0.25), (0.75, 0.25, 0.75), (0.25, 0.75, 0.75)]
    for q, group in enumerate((inner, face, corner)):
        for k, p in enumerate(group):
            globe(f, at(p), 9.4, ("inner", "face", "corner")[q], up=e2, root=(q == 0))
    for p in inner:
        for g in corner + face:
            d = at(g) - at(p)
            if float(np.linalg.norm(d)) < a * 0.45:
                u = W.unit(d)
                bar(f, at(p) + u * 11.6, at(g) - u * 11.6, 5.0, 5.0, "bond", step=8.0)
    for g in corner:
        for h in corner:
            if g < h and sum(abs(x - y) for x, y in zip(g, h)) == 1:
                u = W.unit(at(h) - at(g))
                bar(f, at(g) + u * 11.8, at(h) - u * 11.8, 1.9, 1.9, "edge", step=11.0)
    return f.finish(13.0, heart=ROOM)


def clean_water():
    """A kidney cut open along its length: a bean with a thick rind, seven striped wedges inside with their points toward the hollow side, a branching funnel that gathers from every point, and one long pipe that leaves it downward, with a vein and an artery above. The crystal is in the funnel."""
    f = Figure()
    bean = [(20.0, 26.0), (29.0, 48.0), (20.0, 70.0), (-6.0, 80.0), (-36.0, 68.0), (-56.0, 38.0), (-62.0, 0.0), (-56.0, -38.0), (-36.0, -68.0), (-6.0, -80.0), (20.0, -70.0), (29.0, -48.0), (20.0, -26.0)]
    rim = smooth(bean, closed=False, passes=3)
    ribbon(f, rim, (-9.0, 0.0, 9.0), 8.4, 5.0, "rind", step=8.6)
    mid = np.array([4.0, 0.0])
    for k in range(7):          # the wedges
        a = math.radians(180.0 + (k - 3) * 41.0)
        u = np.array([math.cos(a), math.sin(a)])
        far = min((p for p in rim), key=lambda p: -float((p - mid) @ u) / (1e-6 + float(np.linalg.norm(p - mid))))
        long = float(np.linalg.norm(far - mid))
        t = np.array([-u[1], u[0]])
        for j in range(-2, 3):
            near, end = mid + u * long * 0.47 + t * 2.0 * j, mid + u * (long - 6.4 - 1.0 * j * j) + t * 6.0 * j
            bar(f, spot(end[0], end[1], -2.5), spot(near[0], near[1], -2.5), 3.6 if j % 2 else 4.6, 3.4, "wedge", step=9.0)
        cup, neck = mid + u * long * 0.44, mid + u * 14.0          # its cup and branch of the funnel
        for e in (-1.0, 1.0):
            bar(f, spot(*(cup + t * 7.0 * e), 0.0), spot(*(neck + t * 3.4 * e), 0.0), 9.0, 3.0, "funnel", step=8.6, face=X * t[0] * e + Y * t[1] * e, root=(e > 0))
    pipe = smooth([(14.0, 0.0), (30.0, -10.0), (38.0, -34.0), (40.0, -70.0), (37.0, -108.0)], closed=False, passes=3)
    for z in (-4.0, 4.0):
        ribbon(f, pipe, (z,), 6.0, 7.0, "pipe", step=8.6)
    for y, part in ((9.0, "artery"), (20.0, "vein")):
        ribbon(f, smooth([(18.0, y - 2.0), (40.0, y), (62.0, y + 3.0), (80.0, y + 4.0)], closed=False, passes=2), (0.0,), 7.6, 8.0, part, step=8.6)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "LockAndKey": (lock_and_key, "a letter Y of long chains in pairs, a shorter chain along each arm, little bridges between, and a notch at each tip with a ball caught in one",
        "It fits one thing in all the world, and it will know that thing again. Each element is its own plant."),
    "HardAsItGets": (hard_as_it_gets, "a cube of thin rods with a ball at every corner, one in every face and four inside, each inner ball holding four others",
        "Pencil lead, with better manners. Each element is its own plant."),
    "CleanWater": (clean_water, "a bean cut open: a thick rind, seven striped wedges pointing inward, a branching funnel, and a long pipe leading down and away",
        "It has washed the same few litres forty times since yesterday. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
