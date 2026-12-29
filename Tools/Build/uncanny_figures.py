#!/usr/bin/env python3
"""Four plants that look like something else: doll's eyes, Buddha's hand, organ pipe coral and devil's claw (FigureFlora).

    python3 Tools/Build/uncanny_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground; OrganPipe suits water. Written into the game by author_figure_flora_assets.py. The crystal
is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W


def ball(f, at, look, r, part, pupil=None):
    """A round berry of six faces; the one it looks out of carries a dark spot."""
    x, z = frame(look)
    for v, u in ((look, x), (x, z), (-x, z), (z, x), (-z, x)):
        f.plate(at + v * r * 0.70, v, u, (r * 1.02, r * 0.46, r * 1.02), part)
    if pupil:
        f.plate(at + look * r * 1.12, look, x, (r * 0.66, r * 0.40, r * 0.66), pupil)


def dolls_eyes():
    """Doll's eyes: tall stems, and up each a spike of thick bare stalks that stick straight out, every one with a round eye on the end looking at you."""
    f = Figure()
    for k, (tall, turn, lean, rows) in enumerate(((9, 0.3, 0.30, 5), (4, 3.5, 0.95, 4))):
        o = polar(1, turn)
        stem = walk(o * 9.4 - UP * 13.0, lambda t, o=o, lean=lean: UP + o * lean * (1 - 0.8 * t), tall, 5.8)
        stalk(f, stem, lambda t: 3.0, "stem")
        p, g = tip(stem)
        spike = walk(p, lambda t, g=g: g + UP * 0.6, rows, 8.8)
        stalk(f, spike, lambda t: 3.0 - 0.8 * t, "stem", False)
        for j, (c, h, L, t) in enumerate(spike):
            x, z = frame(h)
            n = 4
            for s in range(n):
                v = ring(h, x, z, (s + 0.5 * (j % 2)) * TAU / n + 0.4)
                d = W.unit(v + h * (0.16 + 0.35 * t))
                reach = 11.5 - 4.0 * t
                f.plate(c + d * (1.8 + reach / 2), square(h, d), d, (2.1, 2.1, reach * 0.94), "stalk")
                ball(f, c + d * (1.8 + reach + 4.0), d, 4.6 - 0.8 * t, "eye", "pupil")
        e, h = tip(spike)
        ball(f, e + h * 5.0, h, 4.0, "eye", "pupil")
    for k in range(3):                                      # leaves of three toothed leaflets, low, between the stems
        turn = (1.5, 2.5, 5.2)[k]
        o = polar(1, turn)
        post = walk(o * 9.6 - UP * 11.0, lambda t, o=o: o * (0.7 + 0.7 * t) + UP * (0.75 - 0.6 * t), 4, 5.6)
        stalk(f, post, lambda t: 1.8, "stem")
        e, g = tip(post)
        for i in range(3):
            d = W.unit(polar(1, turn + (i - 1) * 0.95) + UP * 0.05)
            v = W.unit(W.np.cross(UP, d))
            R = 17.0 if i == 1 else 13.0
            for y, w in ((0.18, 0.30), (0.42, 0.52), (0.66, 0.44), (0.88, 0.20)):
                for m in (-1, 1):
                    h = W.unit(v * m + UP * 0.25)
                    f.plate(e + d * R * y + h * R * w * 0.27, W.unit(W.np.cross(d, h)), W.unit(d + h * 0.25), (R * w * 0.48, 1.1, R * 0.20), "leaf")
    return f.finish(12.0, heart=ROOM)


def buddhas_hand():
    """Buddha's hand: a citron that has come apart into fingers, a big one and a small one, held up on a bent bough with a few leaves at the wrist."""
    f = Figure()

    def hand(at, up, s, fingers, spin):
        x, z = frame(up)
        for j, (y, r) in enumerate(((1.0, 5.4), (6.6, 9.4), (12.2, 11.0))):          # the palm, ribbed
            n = 9
            for i in range(n):
                v = ring(up, x, z, (i + 0.5 * (j % 2)) * TAU / n)
                d = W.unit(up + v * (0.55, 0.36, 0.16)[j])
                f.plate(at + (up * (y + 2.6) + v * r) * s, square(v, d), d, (r * 0.56 * s, 2.4 * s, 5.4 * s), "palm")
        for i, (a, out, n, w, curl) in enumerate(fingers):
            v = ring(up, x, z, a + spin)
            side = W.unit(W.np.cross(up, v))
            r = 9.4 if out > 0.5 else 3.6
            path = walk(at + (up * 18.6 + v * r) * s, lambda t, v=v, side=side, out=out, curl=curl: up + v * (out * 1.25 - 1.9 * t * t * abs(curl) * (out > 0.5)) + side * 1.1 * curl * math.sin(3.4 * t), n, 5.2 * s)
            for j, (c, g, L, t) in enumerate(path):
                b = square(v, g)
                wide = w * (1.0 - 0.10 * (j % 2) - 0.25 * t * t) * s
                f.plate(c, b, g, (wide, wide * 0.86, L * 0.93), "finger")
            e, g = tip(path)
            f.plate(e + g * 1.2 * s, square(v, g), g, (w * 0.52 * s, w * 0.46 * s, 2.4 * s), "nail")

    bough = walk(-UP * 13.0 + polar(9.6, 0.4), lambda t: UP + polar(1, 0.4 + 1.2 * t) * 0.35, 5, 5.8)
    stalk(f, bough, lambda t: 4.4 - 0.8 * t, "bough")
    p, g = tip(bough)
    big = [((i + 0.5) * TAU / 9, 0.62 + 0.10 * (i % 2), (8, 7, 9, 7, 8)[i % 5], 5.8, (0.55, -0.25, 0.8, 0.35, -0.5)[i % 5]) for i in range(9)] + [(i * TAU / 4 + 0.3, 0.16, (9, 8, 10, 8)[i], 4.4, (0.2, 0.5, -0.2, 0.4)[i]) for i in range(4)]
    hand(p, W.unit(g + UP * 0.6), 1.0, big, 0.0)
    twig = walk(-UP * 11.0 - polar(9.8, 0.9), lambda t: -polar(1, 0.9) * (1.2 - 0.9 * t) + UP * (0.4 + 0.9 * t), 5, 5.6)
    stalk(f, twig, lambda t: 3.4, "bough")
    q, h = tip(twig)
    small = [((i + 0.5) * TAU / 7, 0.60, (6, 5, 7, 6)[i % 4], 5.8, (0.4, 0.8, -0.3, 0.6)[i % 4]) for i in range(7)] + [(i * TAU / 2, 0.14, 7 - i, 4.6, 0.3) for i in range(2)]
    hand(q, W.unit(h + UP * 0.2), 0.66, small, 0.4)
    for c, g, L, t in (bough[1], bough[3], twig[1], twig[3]):          # leaves on the boughs
        for m in (-1, 1):
            o = W.unit(square(polar(1, 2.2 + 1.6 * m + 3.0 * t), g) + UP * 0.25)
            v = W.unit(W.np.cross(UP, o))
            for y, w in ((3.2, 3.4), (7.6, 5.0), (12.0, 3.4), (15.4, 1.6)):
                f.plate(c + o * (2.0 + y), W.unit(W.np.cross(o, v)), o, (w, 1.1, 3.9), "leaf")
    return f.finish(12.0, heart=ROOM)


def organ_pipe():
    """Organ pipe coral: a crowd of straight round tubes standing side by side, tied together by level floors, each with an eight-armed star at its mouth."""
    f = Figure()
    spots = [(0.0, 0.0)] + [(16.5, i * TAU / 5 + 0.2) for i in range(5)] + [(31.0, i * TAU / 8 + 0.1) for i in range(8)]
    for k, (d, a) in enumerate(spots):
        at = polar(d, a) if d else UP * 0.0
        low = 12.0 if k == 0 else -13.0
        tall = (7, 9, 6, 10, 7, 8, 5, 7, 4, 8, 5, 4, 6, 5)[k]
        lean = polar(1, a) * (0.05 if d < 20 else 0.12) if d else UP * 0.0
        path = walk(at + UP * low, lambda t, lean=lean: UP + lean, tall, 6.4)
        for j, (c, g, L, t) in enumerate(path):
            x, z = frame(g)
            for s in range(6):
                v = ring(g, x, z, s * TAU / 6)
                f.plate(c + v * 3.7, v, g, (3.5, 1.3, L * 0.90), "pipe", j == 0 and s == 0)
        e, g = tip(path)
        x, z = frame(g)
        for s in range(8):                                  # the star at the mouth
            v = ring(g, x, z, s * TAU / 8)
            f.plate(e + g * 1.3 + v * 4.6, W.unit(g - v * 0.2), W.unit(v + g * 0.35), (1.7, 1.2, 5.8), "arm")
        for j in range(1, tall):                            # the floors that tie the pipes together
            if (j + (0 if d < 20 else 1)) % 3:
                continue
            c, g, L, t = path[j]
            q = c - g * L * 0.5
            for s in range(6):
                v = ring(g, *frame(g), (s + 0.5) * TAU / 6)
                f.plate(q + v * 6.9, g, v, (6.4, 1.4, 4.0), "floor")
    return f.finish(14.0, heart=ROOM)


def devils_claw():
    """Devil's claw: a low plant of round leaves, and on it ribbed pods that have split at the end into two long hooks, curling round to meet."""
    f = Figure()
    for k, (turn, size, tall) in enumerate(((0.4, 1.0, 5), (2.6, 0.78, 4), (4.6, 0.62, 3))):
        o = polar(1, turn)
        side = polar(1, turn + math.pi / 2)
        stem = walk(o * 9.4 - UP * 13.0, lambda t, o=o: UP * (1.0 - 0.35 * t) + o * (0.45 + 0.5 * t), tall, 5.8)
        stalk(f, stem, lambda t: 3.4 - 0.8 * t, "stem")
        p, g = tip(stem)
        ax = W.unit(o * 0.45 + UP)
        pod = walk(p, lambda t, ax=ax: ax, 4, 6.0 * size)
        x, z = frame(ax)
        for j, (c, h, L, t) in enumerate(pod):
            r = (3.4, 5.6, 6.0, 4.4)[j] * size
            for s in range(8):                              # ribs of the pod, thick and thin
                v = ring(h, x, z, s * TAU / 8)
                f.plate(c + v * r, square(v, h), h, (r * (0.42 if s % 2 else 0.60), (2.8 if s % 2 else 1.6) * size, L * 0.92), "ridge" if s % 2 else "pod")
        e, h = tip(pod)
        for m in (-1, 1):                                   # the two hooks
            hook = walk(e + side * m * 2.6 * size + ax * 0.6, lambda t, m=m: ax * math.cos(2.75 * t - 1.2) - side * m * math.sin(2.75 * t - 1.2) + o * (1.5 * t * t - 0.1), 15, 5.8 * size)
            for j, (c, d, L, t) in enumerate(hook):
                w = (7.2 * (1 - t) ** 0.75 + 1.0) * size
                f.plate(c, square(o, d), d, (w, w * 0.80, L * 0.93), "hook")
        for i in range(2):                                  # crest of short teeth down the pod's front
            c, h2, L, t = pod[1 + i]
            f.plate(c + o * 8.4 * size, square(side, W.unit(o + ax * 0.4)), W.unit(o + ax * 0.4), (1.4 * size, 1.4 * size, 3.4 * size), "ridge")
    for k in range(4):                                      # round leaves on short stalks, low and out of the way of the hooks
        o = polar(1, 1.5 + k * 1.62)
        post = walk(o * 9.6 - UP * 12.0, lambda t, o=o: o * 1.0 + UP * (0.35 - 0.3 * t), 3 + k % 2, 5.4)
        stalk(f, post, lambda t: 1.9, "stem")
        e, g = tip(post)
        n = W.unit(UP + o * 0.25)
        x, z = square(o, n), W.unit(W.np.cross(n, square(o, n)))
        f.plate(e + x * 8.6, n, x, (3.6, 1.2, 3.6), "leaf")
        for r, count, w, L in ((4.4, 6, 3.6, 4.4), (9.2, 10, 4.6, 4.2)):
            for s in range(count):
                v = x * math.cos((s + 0.5) * TAU / count) + z * math.sin((s + 0.5) * TAU / count)
                f.plate(e + x * 8.6 + v * r, W.unit(n - v * 0.18), W.unit(v + n * 0.18), (w, 1.2, L), "leaf")
    return f.finish(14.0, heart=ROOM)


SPECIES = {
    "DollsEyes": (dolls_eyes, "tall spikes of thick bare stalks, each with a round eye on its end",
        "All of them were looking the other way until just now. Each element is its own plant."),
    "BuddhasHand": (buddhas_hand, "a fruit come apart into long curling fingers, a big one and a small one",
        "It has been about to take hold of something for years. Each element is its own plant."),
    "OrganPipe": (organ_pipe, "a crowd of straight tubes tied together by level floors, a star at every mouth",
        "It knows one very long chord and it is still on it. Each element is its own plant."),
    "DevilsClaw": (devils_claw, "ribbed pods that split into two long hooks, over a low plant of round leaves",
        "It does not chase anybody. It waits by the path with its arms open. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
