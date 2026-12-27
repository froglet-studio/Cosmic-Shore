#!/usr/bin/env python3
"""The trail of whirls behind a post in a stream, and one string sounding four notes (FigureFlora).

    python3 Tools/Build/ripple_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from primer_figures import F, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def left_right():
    """What a stream does behind a post: it lets go a whirl on one side, then one on the other, then the first side again, all the way down, each a little wider than the last. The stream outside bulges round every one. The crystal is between two whirls."""
    f = Figure()
    post = -112.0
    disc = [(0.0, 0.0)] + [(8.6 * math.cos(a), 8.6 * math.sin(a)) for a in np.linspace(0.0, TAU, 7)[:-1]]
    for u, v in disc:          # the post, seen end on
        f.plate(spot(post + u, v, 0.0), F, Y, (8.2, 14.0, 8.2), "post")
    ribbon(f, np.array([(post + 17.0 * math.cos(a), 17.0 * math.sin(a)) for a in np.linspace(0.0, TAU, 40)]), (0.0,), 14.0, 3.6, "post", step=8.6)
    step = 45.0
    first = post + 40.0

    def centre(k):
        return np.array([first + step * k, (1.0 if k % 2 else -1.0) * (19.0 + 1.2 * k)])
    for k in range(5):          # the whirls, side about, each hung on a long tail that comes from the other side
        v = 1.0 if k % 2 else -1.0
        c, r1 = centre(k), 17.0 + 1.5 * k
        coil = [(c[0] + (2.6 + (r1 - 2.6) * q) * math.cos(v * (-math.pi / 2 - (1.0 - q) * 1.9 * TAU)), c[1] + (2.6 + (r1 - 2.6) * q) * math.sin(v * (-math.pi / 2 - (1.0 - q) * 1.9 * TAU))) for q in np.linspace(0.0, 1.0, 140)]
        ribbon(f, np.array(coil), (0.0,), 6.0, 2.6, "whirl", step=6.2, root=True)
    for v in (-1.0, 1.0):          # the stream outside them, bulging round every whirl
        xs = np.linspace(post - 26.0, first + step * 4.6, 160)
        run = np.array([(x, v * (27.5 + 0.07 * (x - post) + 13.0 * math.exp(-((x - post) / 20.0) ** 2) * 0.4 + sum((13.0 + 2.2 * k) * math.exp(-((x - centre(k)[0]) / 24.0) ** 2) for k in range(5) if (1.0 if k % 2 else -1.0) == v))) for x in xs])
        ribbon(f, run, (0.0,), 6.0, 2.6, "stream", step=8.6)
    return f.finish(13.0, heart=ROOM)


def one_string():
    """One string sounding: whole at the top, then in two halves, in three and in four, each drawn at both ends of its swing so that it shows as a row of long beads between two posts. The crystal is in the whole one."""
    f = Figure()
    half = 84.0
    rows = ((0.0, 20.0), (-41.0, 13.0), (-72.0, 11.0), (-101.0, 9.6))
    for k, (y, swing) in enumerate(rows):
        for s in (-1.0, 1.0):
            run = np.array([(x, y + s * swing * math.sin((x + half) / (2 * half) * (k + 1) * math.pi)) for x in np.linspace(-half, half, 160)])
            ribbon(f, run, (0.0,), 7.0, 3.0, "string", step=8.6, root=k == 0)
    for s in (-1.0, 1.0):
        bar(f, spot(s * (half + 5.4), 24.0, 0.0), spot(s * (half + 5.4), -114.0, 0.0), 10.0, 7.0, "post", step=9.4)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "LeftRight": (left_right, "a round post with a row of whirls behind it, one on this side and one on that by turns, between two lines of stream",
        "Every flag you ever saw was doing this. Each element is its own plant."),
    "OneString": (one_string, "two posts with four strings between them: one long bead, two, three and four",
        "One string, and every note it has. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
