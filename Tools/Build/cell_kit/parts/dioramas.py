"""Walls with real depth: a toy theatre round the cell. Every picture is cut out in layers, the front one at the wall and
the others up to a sixth further out, so they slide past one another as the pilot flies. A cut-out is filled, so what
stands in front hides what stands behind. Nothing here moves."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .friezes import TAU, line, put, ringed, shape, soft, span
from .membranes import RADIUS, STILL

NEAR, MIDDLE, FAR, DEEP = 1.0, 1.075, 1.155, 90.0     # each a layer DEEP units thick; the kit holds a wall to 1050 to 1400

THICK = 5.0                                         # of the card


def on(x, y, r):
    """Points of the picture on the ball of radius r: x runs round it and y up it, in units at the wall's equator."""
    a, b = np.asarray(x, float) / RADIUS, np.asarray(y, float) / RADIUS
    return r * np.stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)], -1)


def filled(p, r, step=110.0):
    """A closed outline filled on the ball, facing the pilot: strips cut across its longer side at every corner, each cut
    into short lengths. Corners less than three units apart share a cut, so that no strip is a sliver."""
    tall = np.ptp(p[:, 1]) > np.ptp(p[:, 0])
    p = p[:, ::-1] if tall else p
    q = np.roll(p, -1, 0)
    lo, hi = p[:, 0].min(), p[:, 0].max()
    xs = np.unique(np.concatenate([p[:, 0], np.arange(lo, hi, step)]))
    keep = [xs[0]]
    for x in xs[1:]:
        if x - keep[-1] > 3:
            keep.append(x)
    keep[-1] = hi if len(keep) > 1 else keep[-1]
    out = []
    for a, b in zip(keep, keep[1:]):
        m = (a + b) / 2
        over = (p[:, 0] < m) != (q[:, 0] < m)
        u, v = p[over], q[over]
        slope = (v[:, 1] - u[:, 1]) / (v[:, 0] - u[:, 0])
        at = lambda x: u[:, 1] + (np.clip(x, np.minimum(u[:, 0], v[:, 0]), np.maximum(u[:, 0], v[:, 0])) - u[:, 0]) * slope
        left, right = at(a), at(b)
        order = np.argsort(at(m))
        for i, j in zip(order[::2], order[1::2]):
            n = max(1, math.ceil(max(left[j] - left[i], right[j] - right[i]) / (1.5 * step)))
            t = np.linspace(0, 1, n + 1)
            sides = [(np.full(n + 1, a), left[i] + (left[j] - left[i]) * t), (np.full(n + 1, b), right[i] + (right[j] - right[i]) * t)]
            if tall:
                sides = [(y, x) for x, y in sides[::-1]]
            out.append(card(*(on(x, y, deep) for deep in (r, r + THICK) for x, y in sides)))
    return np.concatenate(out)


def card(l, r, l2, r2):
    """One closed strip of card: its left and right edges in front, and the same behind."""
    out = []
    for p, q in ((l, r), (r2, l2), (r, r2), (l2, l)):
        out += [np.stack([p[:-1], q[1:], q[:-1]], 1), np.stack([p[:-1], p[1:], q[1:]], 1)]
    out += [np.array([[l[0], r[0], r2[0]], [l[0], r2[0], l2[0]], [l[-1], r2[-1], r[-1]], [l[-1], l2[-1], r2[-1]]])]
    return np.concatenate(out)


def heights(strokes):
    """How many cut-outs each stroke lies on: one more than the highest that it could touch."""
    boxes, up = [], []
    for p, _closed, _w, *card in strokes:
        lo, hi = np.min(p, 0), np.max(p, 0)
        under = [u for (a, b), u in zip(boxes, up) if (a < hi).all() and (lo < b).all()]
        up.append(max(under, default=0) + (1 if card else 0))
        boxes.append((lo, hi) if card else (hi, lo))         # a bare line hides nothing, so nothing has to clear it
    return up


def cards(layers):
    """layers: (how far out, what is drawn there from the back to the front), a cut-out being a stroke marked "cut".
    The triangles, and which of them are lines."""
    soups, lines = [], []
    for deep, strokes in layers:
        up = heights(strokes)
        step = min(10.0, DEEP / max(up))                     # each cut-out stands a little in front of the one behind it
        for i, ((p, closed, w, *card), high) in enumerate(zip(strokes, up)):
            r = RADIUS * deep - step * high - 0.02 * i
            q = np.concatenate([p, p[:1]]) if closed else p
            pts = [q[:1]]
            for a, b in zip(q, q[1:]):
                n = max(1, math.ceil(np.linalg.norm(b - a) / 90.0))
                pts.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
            q = np.concatenate(pts)
            q = q[:-1] if closed else q
            q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 0.2]]
            if w > 0.1:
                soups.append(M.tube(on(q[:, 0], q[:, 1], r), 1.9 * w * deep, 1.3 * w * deep, up=lambda c: c / np.linalg.norm(c), sides=3, closed=closed))
                lines.append(np.ones(len(soups[-1]), bool))
            if card:
                soups.append(filled(np.asarray(p, float), r + 1.0))
                lines.append(np.zeros(len(soups[-1]), bool))
    return M.join(*soups), np.concatenate(lines)


def stage(layers, times):
    t = TAU * np.arange(times) / times
    c, s, o, one = np.cos(t), np.sin(t), 0 * t, 0 * t + 1
    frames = np.stack([np.stack([c, o, s], 1), np.stack([o, one, o], 1), np.stack([-s, o, c], 1)], 1)
    return cards(layers)[0], np.zeros((times, 3)), frames, np.ones((times, 3)), STILL(times)


def cut(strokes):
    """The same drawing cut out of card: every closed line filled."""
    return [(p, c, w, "cut") if c else (p, c, w) for p, c, w, *_ in strokes]


def moved(strokes, x=0.0, y=0.0, k=1.0, flip=False, turn=0.0):
    """`put`, keeping what is cut out cut out."""
    return [(*a, *s[3:]) for a, s in zip(put([s[:3] for s in strokes], x, y, k, flip, turn), strokes)]


def ground(top, w=6.0, floor=-1010.0):
    """Everything under a line that runs the whole way round, cut out, with only its top edge drawn."""
    p = np.asarray(top, float)
    full = np.vstack([p, [p[-1, 0], floor], [p[0, 0], floor]])
    return [(full, True, 0.01, "cut"), (p, False, w)]


def roll(h, y, deep, waves, late=0.0, n=40):
    x = np.linspace(-h, h, n)
    return np.column_stack([x, y + deep * np.sin(TAU * waves * x / (2 * h) + late)])


def toytheatre():
    """A ship at sea in a toy theatre, between rows of cardboard waves."""
    h = span(6) / 2
    def sea(y, n, tall, late):
        w = 2 * h / n
        one = [(0, 0), (0.18, 0.30), (0.38, 0.78), (0.58, 1.0), (0.80, 0.92), (0.90, 0.66), (0.78, 0.58), (0.68, 0.66), (0.70, 0.34), (0.84, 0.08)]
        return np.array([(-h + w * (i + x) + late, y + tall * z) for i in range(n) for x, z in one] + [(h + late, y)])
    hull = cut(shape((-230, 60), (-250, 150), (-180, 150), (-170, 96), (150, 96), (170, 150), (262, 164), (210, 20), (150, -60), (-170, -60), w=6.4))
    ship = hull + line((-236, 118), (-176, 118), w=4) + [q for x in (-110, -30, 50, 130) for q in ringed(x, 40, 13, 4, 8)]
    for x, top, k in ((-110, 560, 0.9), (30, 640, 1.0), (150, 500, 0.7)):
        ship = line((x, 96), (x, top), w=6) + ship
        for y, wide, deep in ((150, 96, 150), (330, 78, 130), (490, 58, 90)):
            if y + deep > top + 20:
                continue
            ship += cut(soft((x - k * wide, y), (x, y + 18), (x + k * wide, y), (x + k * wide * 1.02 + 12, y + deep * 0.5), (x + k * wide * 0.8, y + deep), (x, y + deep + 12), (x - k * wide * 0.8, y + deep), (x - k * wide * 0.86 + 12, y + deep * 0.5), closed=True, w=5.4))
        ship += cut(shape((x, top), (x + 70, top - 14), (x, top - 30), w=4.4))
    sun = cut(ringed(-340, 430, 120, 6, 30)) + [q for i in range(16) for q in line((-340 + 146 * math.cos(i * TAU / 16), 430 + 146 * math.sin(i * TAU / 16)), (-340 + (200 if i % 2 else 176) * math.cos(i * TAU / 16), 430 + (200 if i % 2 else 176) * math.sin(i * TAU / 16)), w=5)]
    puff = cut(soft((-150, 0), (-160, 44), (-100, 60), (-60, 104), (10, 96), (50, 116), (110, 84), (120, 50), (166, 36), (150, 0), closed=True, w=5.6))
    far = sun + moved(puff, 360, 640, 1.0) + moved(puff, -120, 800, 0.7) + ground(sea(-150, 9, 70, 0), 4.6)
    fish = cut(soft((-90, 0), (-50, 40), (20, 44), (70, 10), (112, 44), (106, -34), (70, -6), (20, -36), (-50, -32), closed=True, w=5.6)) + ringed(-54, 8, 5, 4, 6)
    mid = moved(ship, 60, -190, 1.0, turn=0.07) + ground(sea(-330, 7, 110, 60), 5.4) + moved(fish, -400, -120, 1.0, turn=-0.6)
    near = ground(sea(-560, 5, 170, 0), 7) + ground(sea(-800, 6, 130, 90), 7)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def cottagewood():
    """A wood at night, and one lit window a long way in."""
    h = span(6) / 2
    rng = np.random.default_rng(1611)
    def trunk(x, wide, w, lean=0.0):
        e = 0.16 * wide
        p = [(x - wide * 1.5, -1000), (x - wide * 0.7, -700), (x - wide * 0.5 + e * rng.normal() + lean * 0.4, -200), (x - wide * 0.42 + lean * 0.8 + e * rng.normal(), 300), (x - wide * 0.4 + lean, 960),
             (x + wide * 0.4 + lean, 960), (x + wide * 0.44 + lean * 0.8 + e * rng.normal(), 300), (x + wide * 0.5 + e * rng.normal() + lean * 0.4, -200), (x + wide * 0.75, -700), (x + wide * 1.6, -1000)]
        return cut(soft(*p, closed=True, w=w))
    def branch(x, y, s, k, w):
        return cut(soft((x, y - 16 * k), (x + s * 90 * k, y + 30 * k), (x + s * 170 * k, y + 110 * k), (x + s * 250 * k, y + 140 * k), (x + s * 160 * k, y + 136 * k), (x + s * 70 * k, y + 70 * k), (x, y + 34 * k), closed=True, w=w))
    house = cut(shape((-150, 0), (-150, 130), (150, 130), (150, 0), w=5)) + cut(shape((-186, 122), (-110, 262), (110, 262), (186, 122), w=5.4)) + cut(shape((60, 250), (60, 330), (100, 330), (100, 250), w=4.6)) + shape((-96, 34), (-96, 92), (-30, 92), (-30, 34), w=6) + line((-63, 34), (-63, 92), w=5) + line((-96, 63), (-30, 63), w=5) + shape((30, 0), (30, 96), (84, 96), (84, 0), w=5)
    smoke = soft((80, 336), (60, 390), (104, 440), (70, 510), (120, 580), (90, 660), w=5)
    far = moved(house + smoke, 40, -260, 1.0) + ground(roll(h, -262, 16, 2), 5)
    mid = [q for x, d in ((-520, 50), (-250, 38), (330, 44), (560, 34)) for q in trunk(x, d, 5, rng.normal() * 30)] + branch(-250, 240, 1, 0.7, 5) + branch(330, 120, 1, 0.7, 5) + branch(-520, 420, 1, 0.8, 5) + ground(roll(h, -430, 26, 3, 1.0), 5.4)
    near = trunk(-400, 120, 7, 20) + trunk(250, 96, 7, -30) + branch(-430, 330, -1, 1.0, 6.4) + branch(262, 420, 1, 1.1, 6.4)
    owl = cut(soft((-34, 0), (-42, 60), (-36, 104), (-20, 96), (0, 100), (20, 96), (36, 104), (42, 60), (34, 0), closed=True, w=5)) + ringed(-15, 72, 11, 4.6, 9) + ringed(15, 72, 11, 4.6, 9) + line((-4, 58), (0, 50), (4, 58), w=4)
    near += moved(owl, 430, 516, 1.1) + ground(roll(h, -700, 34, 2, 2.0), 7)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def firs(xs, y, tall, w, rng):
    """Fir trees, each a stack of skirts."""
    out = []
    for x in xs:
        k = tall * rng.uniform(0.8, 1.2)
        side = [(0.0, 1.0), (0.13, 0.72), (0.06, 0.72), (0.21, 0.44), (0.10, 0.44), (0.29, 0.12), (0.05, 0.12), (0.05, 0.0)]
        out += cut(shape(*[(x + k * a, y + k * b) for a, b in side], *[(x - k * a, y + k * b) for a, b in side[::-1][:-1]], w=w))
    return out


def head(k=1.0, wide=1.0):
    """The back of somebody's head and shoulders."""
    return cut(soft(*[(k * wide * x, k * y) for x, y in ((-150, -260), (-140, -60), (-104, -14), (-40, 8), (-34, 30), (-62, 66), (-66, 120), (-40, 166), (0, 180), (40, 166), (66, 120), (62, 66), (34, 30), (40, 8), (104, -14), (140, -60), (150, -260))], closed=True, w=7))


def backrow():
    """The cheapest seats: everybody's heads, one tall hat, and a very small singer a very long way off."""
    h = span(6) / 2
    singer = cut(soft((-60, 0), (-76, 130), (-56, 250), (-72, 330), (-36, 392), (0, 398), (36, 392), (72, 330), (56, 250), (76, 130), (60, 0), closed=True, w=5)) + cut(ringed(0, 436, 38, 5, 14)) + ringed(0, 424, 12, 5, 9)
    singer += cut(soft((-40, 440), (-52, 486), (0, 502), (52, 486), (40, 440), (0, 470), closed=True, w=4.6)) + line((-66, 350), (-150, 400), (-190, 470), w=6) + line((66, 350), (150, 400), (190, 470), w=6) + [q for y in (90, 180) for q in soft((-66, y), (0, y - 18), (66, y), w=4)]
    drapes = [q for s in (-1, 1) for q in cut(soft((s * 640, 800), (s * 330, 800), (s * 370, 520), (s * 470, 260), (s * 540, 200), (s * 470, 60), (s * 500, -140), (s * 640, -140), closed=True, w=5.4))]
    drapes += [q for s in (-1, 1) for x in (400, 470, 545) for q in soft((s * x, 790), (s * (x + 14), 520), (s * (x + 60), 250), w=3.6)]
    swag = cut(soft((-640, 960), (-640, 740), (-480, 680), (-320, 750), (-160, 680), (0, 750), (160, 680), (320, 750), (480, 680), (640, 740), (640, 960), closed=True, w=5.6))
    boards = cut(shape((-640, -140), (-640, -230), (640, -230), (640, -140), w=5)) + [q for x in np.linspace(-560, 560, 8) for q in cut(soft((x - 40, -140), (x - 34, -100), (x, -84), (x + 34, -100), (x + 40, -140), closed=True, w=4.4))]
    far = [(p, c, w * 1.0, *t) for p, c, w, *t in moved(singer, 30, -140, 0.86) + drapes + swag + boards]
    pit = moved(head(0.8), -440, -330) + moved(head(0.8), 180, -350) + moved(head(0.84), 480, -320)
    baton = cut(soft((-100, -200), (-80, 20), (-30, 60), (-34, 90), (-56, 130), (-44, 190), (0, 206), (44, 190), (56, 130), (34, 90), (30, 60), (80, 20), (100, -200), closed=True, w=6)) + line((70, 10), (150, 90), (170, 200), w=9) + line((170, 200), (226, 330), w=4) + line((-70, 10), (-160, 70), (-200, 160), w=9)
    mid = pit + moved(baton, -140, -380, 0.9) + ground([(-h, -560), (h, -560)], 5)
    hat = cut(shape((-62, 150), (-70, 390), (70, 390), (62, 150), w=7)) + cut(soft((-130, 140), (-60, 160), (60, 160), (130, 140), (60, 128), (-60, 128), closed=True, w=7)) + line((-64, 200), (64, 200), w=6)
    bun = cut(ringed(0, 220, 46, 7, 14)) + line((-90, 260), (90, 190), w=6)
    near = moved(head(1.25), -430, -640) + moved(head(1.2) + moved(hat, 0, 26, 1.1), 40, -650) + moved(head(1.15) + moved(bun, 0, 10, 1.1), 420, -660)
    near += moved(head(1.35), -220, -900) + moved(head(1.35), 240, -910) + moved(head(1.35), 628, -900)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def viaductpass():
    """Fir trees, then a train on a viaduct, then the mountains it is going through."""
    h = span(6) / 2
    rng = np.random.default_rng(1613)
    peaks = np.array([(-h, 60), (-520, 210), (-450, 180), (-300, 520), (-230, 440), (-180, 470), (-40, 190), (30, 250), (170, 640), (240, 560), (300, 590), (450, 250), (520, 290), (h, 60)], float)
    snow = [line((-392, 316), (-340, 350), (-316, 318), (-280, 372), (-250, 330), (-210, 372), (-134, 368), w=4), line((74, 370), (120, 440), (150, 400), (190, 466), (220, 410), (270, 470), (300, 420), (366, 442), w=4)]
    moon = cut(ringed(-70, 760, 74, 5, 22)) + ringed(-92, 776, 14, 3.6, 8) + ringed(-46, 740, 20, 3.6, 9)
    far = moon + ground(peaks, 5.4) + [q for s in snow for q in s]
    y, n = -160, 5
    w = 2 * h / n
    arch = []
    for i in range(n):
        x = -h + w * i
        arch += [(x + 26, -1010), (x + 26, y - 190)] + [(x + w / 2 - (w / 2 - 26) * math.cos(t), y - 190 + (w / 2 - 26) * math.sin(t)) for t in np.linspace(0, math.pi, 11)[1:-1]] + [(x + w - 26, y - 190), (x + w - 26, -1010)]
    bridge = [(np.array([(-h, -1010), *arch, (h, -1010), (h, y), (-h, y)]), True, 0.01, "cut")] + line((-h, y), (h, y), w=6) + line((-h, y - 30), (h, y - 30), w=4) + [q for i in range(n) for q in line(*arch[13 * i:13 * i + 13], w=5)]
    coach = cut(shape((0, 16), (0, 96), (150, 96), (150, 16), w=5)) + [q for x in (16, 62, 108) for q in shape((x, 48), (x, 80), (x + 28, 80), (x + 28, 48), w=4.4)] + [q for x in (32, 118) for q in cut(ringed(x, 14, 14, 4.4, 10))]
    engine = cut(shape((0, 16), (0, 116), (62, 116), (62, 84), (120, 84), (124, 130), (150, 130), (154, 84), (184, 84), (184, 16), w=5.4)) + shape((14, 66), (14, 100), (46, 100), (46, 66), w=4.4) + [q for x, r in ((30, 22), (86, 22), (140, 15), (168, 15)) for q in cut(ringed(x, r - 4, r, 4.6, 12))] + line((184, 16), (212, -2), (176, -2), w=4.6)
    train = [q for i in range(4) for q in moved(coach, -500 + 164 * i, y + 4)] + moved(engine, 162, y + 4)
    steam = cut(soft((300, 60), (270, 130), (180, 150), (150, 200), (40, 190), (-20, 240), (-160, 220), (-260, 262), (-180, 180), (-70, 176), (-10, 140), (80, 146), (130, 96), (220, 90), (270, 40), closed=True, w=5))
    mid = moved(steam, 14, y + 90) + bridge + train
    near = firs((-560, -330, -250, 60, 330, 420), -760, 460, 6, rng) + ground(roll(h, -740, 40, 2, 0.6), 7) + firs((-450, 200, 570), -900, 420, 7, rng)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def tigerleaves():
    """Great leaves, a tiger who believes nobody can see it, and a temple nobody has seen for years."""
    h = span(6) / 2
    steps = [(-330, -260)]
    for i in range(6):
        steps += [(-330 + 44 * i, -260 + 84 * (i + 1)), (-330 + 44 * (i + 1), -260 + 84 * (i + 1))]
    steps = steps + [(-x, y) for x, y in steps[::-1]]
    temple = cut(shape(*steps, w=5)) + cut(shape((-90, 244), (-90, 350), (90, 350), (90, 244), w=5)) + cut(shape((-120, 344), (0, 440), (120, 344), w=5)) + shape((-30, 244), (-30, 320), (30, 320), (30, 244), w=4.6) + [q for x in (-34, 34) for q in line((x, -260), (x, 244), w=4.4)] + [q for y in np.arange(-220, 240, 46) for q in line((-34, y), (34, y), w=3.4)] + [q for i in range(1, 6) for q in line((-330 + 44 * i, -260 + 84 * i), (-34, -260 + 84 * i), w=3.4) + line((34, -260 + 84 * i), (330 - 44 * i, -260 + 84 * i), w=3.4)]
    birds = [q for x, y, k in ((-420, 520, 1.0), (-340, 590, 0.8), (380, 640, 0.9)) for q in soft((x - 50 * k, y + 20 * k), (x - 20 * k, y + 26 * k), (x, y), (x + 20 * k, y + 26 * k), (x + 50 * k, y + 20 * k), w=5)]
    far = moved(temple, 90, 0, 1.0) + birds + ground(roll(h, -230, 18, 4), 5)
    ear = lambda s: cut(soft((s * 70, 96), (s * 92, 150), (s * 140, 150), (s * 142, 90), (s * 112, 50), closed=True, w=6))
    face = ear(-1) + ear(1) + cut(soft((-128, 0), (-122, 70), (-70, 112), (0, 122), (70, 112), (122, 70), (128, 0), (150, -50), (104, -70), (70, -116), (0, -134), (-70, -116), (-104, -70), (-150, -50), closed=True, w=7))
    for s in (-1, 1):
        face += soft((s * 30, 22), (s * 52, 44), (s * 82, 40), (s * 88, 20), (s * 58, 12), closed=True, w=6) + ringed(s * 60, 27, 7, 5, 8) + line((s * 20, 74), (s * 58, 92), w=7) + line((s * 26, 54), (s * 74, 68), w=7) + line((s * 122, 16), (s * 92, 4), w=7) + line((s * 126, -22), (s * 88, -20), w=7) + soft((0, -62), (s * 24, -84), (s * 56, -72), w=6) + line((s * 40, -52), (s * 190, -36), w=3) + line((s * 40, -62), (s * 186, -78), w=3)
    face += cut(shape((-24, -24), (24, -24), (0, -54), w=6)) + line((0, 74), (0, 108), w=7)
    fern = lambda x, y, s, k: [q for i in range(7) for q in cut(soft((x + s * k * 40 * i, y + k * (90 * i - 7 * i * i)), (x + s * k * (40 * i + 60), y + k * (90 * i - 7 * i * i + 14)), (x + s * k * (40 * i + 120 - 8 * i), y + k * (90 * i - 7 * i * i - 40)), (x + s * k * (40 * i + 50), y + k * (90 * i - 7 * i * i - 26)), closed=True, w=4.6))]
    mid = moved(face, -190, -270, 1.12) + ground(roll(h, -420, 30, 5, 1.0), 6) + fern(200, -440, 1, 0.8) + fern(560, -440, -1, 0.7)
    def leaf(x, y, turn, k):
        rim = soft((0, 0), (-90, 90), (-130, 230), (-90, 390), (0, 520), (90, 390), (130, 230), (90, 90), closed=True, w=7)
        slits = [q for s in (-1, 1) for i in range(5) for q in soft((s * 8, 90 + 66 * i), (s * 60, 120 + 70 * i), (s * (112 - 9 * abs(i - 1.5)), 126 + 74 * i), w=4.6)]
        return moved(cut(rim) + line((0, -160), (0, 500), w=6) + slits, x, y, k, turn=turn)
    near = leaf(-610, -640, -0.5, 1.15) + leaf(-430, -780, 0.35, 0.95) + leaf(60, -860, -0.12, 0.95) + leaf(330, -760, -0.65, 1.0) + leaf(420, -700, 0.45, 1.15) + leaf(-120, -960, 0.6, 0.9)
    near += moved(leaf(0, 0, 0, 0.9), -250, 1010, 1.0, turn=math.pi - 0.3) + moved(leaf(0, 0, 0, 0.8), 180, 1010, 1.0, turn=math.pi + 0.35)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def lastcaravan():
    """A cactus nobody asked for, a line of camels, and the pyramids they are not going to get to by tonight."""
    h = span(6) / 2
    pyr = lambda x, y, k: cut(shape((x - 300 * k, y), (x, y + 400 * k), (x + 300 * k, y), w=5.4)) + line((x, y + 400 * k), (x + 110 * k, y), w=4.6) + [q for i in range(1, 7) for q in line((x - 300 * k * (1 - i / 7.5), y + 400 * k * i / 7.5), (x + 110 * k * (1 - i / 7.5), y + 400 * k * i / 7.5), w=3)]
    sun = cut(ringed(330, 60, 170, 6, 34)) + [q for i in range(3) for q in line((330 - 150 + 16 * i, 130 - 60 * i), (330 + 150 - 16 * i, 130 - 60 * i), w=3)]
    far = sun + pyr(-140, -230, 1.0) + pyr(190, -230, 0.62) + pyr(-440, -230, 0.5) + ground(roll(h, -228, 10, 2), 5)
    camel = cut(soft((-120, 100), (-126, 150), (-84, 170), (-50, 236), (-20, 172), (10, 172), (44, 236), (76, 170), (104, 150), (136, 140), (156, 190), (160, 230), (190, 244), (228, 224), (222, 206), (190, 200), (182, 150), (160, 104), (120, 86), (84, 96), (80, 50), (84, 4), (60, 4), (58, 50), (44, 90), (-50, 90), (-66, 50), (-62, 4), (-86, 4), (-90, 50), closed=True, w=5.4)) + line((-122, 144), (-146, 90), w=4.4) + ringed(196, 228, 3.4, 3.6, 6)
    rider = cut(soft((-34, 150), (-30, 220), (-10, 262), (14, 262), (32, 220), (30, 150), closed=True, w=5)) + cut(ringed(4, 284, 22, 5, 11)) + line((26, 220), (110, 196), (186, 206), w=4)
    dune = lambda x: -390 + 60 * math.sin(TAU * x / (2 * h) + 0.4) + 14 * math.sin(3 * TAU * x / (2 * h))
    mid = []
    for i, x in enumerate((-470, -160, 150, 460)):
        mid += moved((rider if i % 2 == 0 else cut(shape((-54, 170), (-54, 226), (40, 226), (40, 170), w=5)) + line((-54, 198), (40, 198), w=4)) + camel, x, dune(x) - 18, 0.72)
        mid += line((x + 160 * 0.72, dune(x) + 196 * 0.72 - 10), (x + 230, dune(x + 236) + 90), w=2.6)
    xs = np.linspace(-h, h, 41)
    mid += ground([(x, dune(x)) for x in xs], 6)
    cactus = cut(soft((-46, -40), (-46, 200), (-60, 220), (-130, 214), (-150, 250), (-150, 380), (-120, 410), (-92, 380), (-92, 290), (-46, 276), (-46, 560), (0, 620), (46, 560), (46, 400), (90, 410), (92, 520), (120, 550), (150, 520), (150, 380), (130, 340), (46, 326), (46, -40), closed=True, w=7)) + [q for x in (-16, 16) for q in line((x, 0), (x, 560), w=3.6)] + cut(soft((-24, 612), (-40, 650), (0, 640), (40, 650), (24, 612), closed=True, w=5))
    vulture = cut(soft((-40, 0), (-66, 60), (-50, 120), (-10, 150), (14, 176), (40, 180), (66, 160), (40, 154), (36, 120), (54, 70), (30, 10), closed=True, w=6)) + ringed(34, 168, 4, 4, 6) + soft((-20, 126), (6, 118), (34, 130), w=6)
    skull = cut(soft((-60, 20), (-70, 70), (-30, 96), (40, 90), (110, 40), (120, 10), (60, 4), closed=True, w=6)) + ringed(-14, 56, 14, 5, 9) + soft((-60, 80), (-110, 110), (-120, 170), w=8) + soft((-20, 96), (10, 140), (-10, 190), w=8)
    near = moved(cactus, -420, -760, 1.2) + moved(vulture, -420 + 150 * 1.2 - 34, -760 + 548 * 1.2, 1.0) + moved(cactus, 500, -860, 0.7, flip=True) + ground(roll(h, -740, 46, 1, 2.4), 7) + moved(skull, 110, -690, 1.3)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def nextdoor():
    """A garden fence with a cat on it, the washing, and somebody at every window who was not looking."""
    h = span(6) / 2
    win = lambda x, y: cut(shape((x - 44, y - 58), (x - 44, y + 58), (x + 44, y + 58), (x + 44, y - 58), w=5)) + line((x - 54, y - 64), (x + 54, y - 64), w=6)
    nosy = lambda x, y, s: ringed(x + 10 * s, y + 2, 19, 4.6, 11) + soft((x - 14 + 10 * s, y - 52), (x - 4 + 10 * s, y - 22), (x + 14 + 10 * s, y - 24), (x + 26 + 10 * s, y - 52), w=4.6) + [q for e in (-7, 7) for q in ringed(x + 10 * s + e, y + 4, 4.4, 3.4, 6)] + soft((x - 40 * s, y + 54), (x - 20 * s, y + 10), (x - 34 * s, y - 54), w=4)
    def house(x, tall):
        q = cut(shape((x - 150, -300), (x - 150, tall), (x + 150, tall), (x + 150, -300), w=5.4)) + cut(shape((x - 176, tall - 8), (x, tall + 170), (x + 176, tall - 8), w=5.6)) + cut(shape((x + 70, tall + 90), (x + 70, tall + 190), (x + 116, tall + 190), (x + 116, tall + 60), w=5))
        for i, (a, b) in enumerate(((-74, tall - 100), (74, tall - 100), (-74, tall - 270), (74, tall - 270))):
            q += win(x + a, b) + (nosy(x + a, b, 1 if a < 0 else -1) if (i + int(x) // 100) % 4 else line((x + a, b - 58), (x + a, b + 58), w=4) + line((x + a - 44, b), (x + a + 44, b), w=4))
        return q
    far = house(-450, 250) + house(-140, 330) + house(180, 230) + house(490, 300) + ground([(-h, -300), (h, -300)], 5)
    y = lambda x: 20 - 60 * math.sin(math.pi * (x + h) / (2 * h))
    post = cut(shape((-h - 12, -700), (-h - 12, 60), (-h + 12, 60), (-h + 12, -700), w=5.4))
    mid = post + line(*[(x, y(x)) for x in np.linspace(-h, h, 25)], w=4)
    shirt = cut(shape((-60, 0), (-104, -60), (-76, -84), (-54, -58), (-54, -190), (54, -190), (54, -58), (76, -84), (104, -60), (60, 0), (20, 0), (0, -20), (-20, 0), w=5.4))
    longs = cut(shape((-50, 0), (-58, -230), (-12, -230), (0, -90), (12, -230), (58, -230), (50, 0), w=5.4)) + [q for i in range(3) for q in ringed(0, -20 - 22 * i, 3, 3, 5)]
    sheet = cut(soft((-110, 4), (-108, -120), (-116, -220), (-60, -206), (0, -224), (60, -206), (116, -220), (108, -120), (110, 4), (0, -8), closed=True, w=5.4))
    socks = [q for x in (-34, 34) for q in cut(soft((x - 14, 0), (x - 14, -70), (x + 6, -104), (x + 40, -104), (x + 40, -80), (x + 14, -64), (x + 14, 0), closed=True, w=5))]
    vest = cut(soft((-44, 0), (-38, -40), (-62, -70), (-58, -170), (58, -170), (62, -70), (38, -40), (44, 0), (24, 0), (0, -44), (-24, 0), closed=True, w=5.2))
    for q, x, k in ((shirt, -480, 1.0), (longs, -290, 1.0), (sheet, -90, 1.0), (socks, 90, 1.0), (vest, 240, 1.0), (longs, 390, 0.7), (socks, 510, 0.8)):
        mid += moved(q, x, y(x) - 2, k)
    mid += ground([(-h, -560), (h, -560)], 5)
    n = 11
    w = 2 * h / n
    fence = line((-h, -520), (h, -520), w=6) + line((-h, -780), (h, -780), w=6)
    for i in range(n):
        x = -h + w * (i + 0.5)
        fence += cut(shape((x - 0.42 * w, -1010), (x - 0.42 * w, -450), (x, -396), (x + 0.42 * w, -450), (x + 0.42 * w, -1010), w=6.4)) + ringed(x, -520, 5, 4, 6) + ringed(x, -780, 5, 4, 6)
    cat = cut(soft((-84, 0), (-92, 70), (-50, 128), (0, 130), (22, 150), (22, 206), (40, 186), (64, 188), (84, 208), (88, 150), (70, 118), (62, 60), (66, 0), closed=True, w=6.4)) + [q for x in (42, 66) for q in ringed(x, 156, 6, 4.4, 7)] + line((48, 138), (54, 132), (60, 138), w=4) + soft((-80, 10), (-130, -30), (-134, -110), (-100, -140), (-84, -110), w=9)
    near = fence + moved(cat, -230, -432, 1.15) + moved(cat, 420, -432, 0.8, flip=True)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def millpond():
    """Reeds with a heron in them, a boat that has stopped for lunch, and a windmill on the other bank."""
    h = span(6) / 2
    rng = np.random.default_rng(1618)
    mill = cut(shape((-92, 0), (-60, 280), (60, 280), (92, 0), w=5.4)) + cut(soft((-72, 276), (-60, 330), (0, 364), (60, 330), (72, 276), closed=True, w=5)) + shape((-22, 0), (-22, 70), (22, 70), (22, 0), w=4.6) + [q for y in (130, 210) for q in shape((-14, y), (-14, y + 34), (14, y + 34), (14, y), w=4)]
    for i in range(4):
        a = 0.42 + i * TAU / 4
        c, s = math.cos(a), math.sin(a)
        at = lambda u, v: (u * c - v * s, 320 + u * s + v * c)
        mill += cut(shape(at(40, 6), at(40, 54), at(290, 54), at(290, 6), w=4.6)) + line(at(0, 0), at(296, 0), w=6) + [q for u in range(90, 290, 50) for q in line(at(u, 6), at(u, 54), w=3)] + line(at(40, 30), at(290, 30), w=3)
    poplar = lambda x, k: line((x, -210), (x, -170), w=6) + cut(soft((x - 34 * k, -180), (x - 46 * k, 0), (x - 24 * k, 220 * k), (x, 330 * k), (x + 24 * k, 220 * k), (x + 46 * k, 0), (x + 34 * k, -180), closed=True, w=5))
    far = [q for x, k in ((-560, 0.8), (-450, 1.0), (-340, 0.9), (400, 0.7), (500, 0.9)) for q in poplar(x, k)] + moved(mill, 60, -214, 1.05) + ground(roll(h, -212, 14, 2), 5)
    boat = cut(soft((-230, 30), (-190, -40), (-110, -70), (110, -70), (190, -40), (240, 44), (120, 20), (-110, 16), closed=True, w=6)) + line((-206, 2), (206, 8), w=4)
    eater = cut(soft((-54, 10), (-60, 90), (-40, 140), (0, 152), (40, 140), (56, 90), (50, 10), closed=True, w=5.4)) + cut(ringed(0, 186, 34, 5.4, 14)) + cut(soft((-62, 204), (-34, 214), (-30, 244), (30, 244), (34, 214), (62, 204), closed=True, w=5.4)) + line((46, 116), (96, 96), (70, 150), w=7) + cut(shape((58, 150), (104, 176), (112, 146), w=5)) + [q for x in (4, 20) for q in ringed(x, 190, 3.4, 3.4, 5)]
    dog = cut(soft((-46, 10), (-40, 80), (-10, 110), (-14, 150), (20, 164), (60, 150), (92, 136), (88, 118), (50, 112), (34, 70), (40, 10), closed=True, w=5.4)) + ringed(24, 142, 4, 4, 6) + soft((-10, 150), (-34, 130), (-26, 100), w=6)
    lunch = moved(dog, 104, 10, 0.9, flip=True) + moved(eater, -70, 6, 1.0) + boat
    ripple = lambda x, y, k: [q for i in range(3) for q in soft((x - k * (150 - 36 * i), y - 26 * i), (x - k * 50, y - 26 * i - 8), (x + k * 50, y - 26 * i + 6), (x + k * (150 - 36 * i), y - 26 * i), w=4)]
    swan = cut(soft((-110, 0), (-150, 50), (-110, 60), (-60, 84), (10, 70), (50, 40), (56, 90), (40, 150), (56, 190), (92, 192), (128, 164), (96, 162), (78, 150), (96, 80), (90, 20), (50, -14), (-50, -18), closed=True, w=5.4)) + ringed(80, 178, 3.6, 3.6, 6)
    mid = ground([(-h, -330), (h, -330)], 0.01) + moved(lunch, 210, -350, 1.15) + ripple(210, -450, 1.7) + moved(swan, -40, -520, 1.0) + ripple(-40, -560, 1.0) + ripple(-420, -470, 1.0)
    near = []
    for x in (-600, -545, -470, -60, 470, 525, 590):
        top, lean = rng.uniform(-420, -60), rng.uniform(-40, 40)
        stalk = np.array([[x, -1000], [x + lean * 0.3, -700], [x + lean, top]])
        near += soft(*stalk, w=5) + cut(soft((x + lean - 13, top - 10), (x + lean - 15, top + 70), (x + lean, top + 126), (x + lean + 15, top + 70), (x + lean + 13, top - 10), closed=True, w=5))
        s = 1 if rng.random() < 0.5 else -1
        near += cut(soft((x - 9, -1000), (x + s * 10, -760), (x + s * 60, top - 160), (x + s * 130, top - 210), (x + s * 34, top - 230), (x + 12, -1000), closed=True, w=4.4))
    heron = cut(soft((-150, 150), (-90, 250), (0, 290), (56, 330), (30, 420), (44, 500), (90, 520), (130, 500), (260, 470), (130, 474), (92, 460), (96, 400), (112, 320), (80, 220), (0, 170), closed=True, w=6.6)) + ringed(92, 498, 5, 4.6, 7) + soft((60, 516), (0, 520), (-50, 490), w=6) + line((-16, 176), (-16, -200), w=8) + line((20, 184), (34, 40), (-6, -40), w=8) + soft((-100, 200), (-20, 230), (50, 250), w=5)
    near += moved(heron, -330, -640, 1.1) + ground(roll(h, -820, 30, 3, 0.5), 6.6)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def othersideoftheglass():
    """Noses on the glass, a reef, and something with spots going by that takes a very long time to finish."""
    h = span(6) / 2
    whale = cut(soft((-560, 40), (-570, 100), (-500, 170), (-330, 220), (-160, 236), (-110, 330), (-60, 236), (120, 200), (330, 130), (450, 200), (560, 340), (530, 160), (490, 90), (540, -60), (440, 40), (260, 20), (60, -20), (-60, -40), (-160, -170), (-200, -40), (-420, -30), closed=True, w=6)) + ringed(-470, 100, 9, 5, 9) + soft((-560, 60), (-500, 40), (-430, 50), w=5) + [q for i in range(4) for q in soft((-360 + 26 * i, 40), (-350 + 26 * i, 80), (-360 + 26 * i, 130), w=4.6)]
    whale += [q for i in range(8) for j in range(3) for q in ringed(-230 + 68 * i, 186 - 44 * j - 13 * i, 8, 4, 6)]
    far = moved(whale, 0, 190, 1.0) + ground(roll(h, -390, 34, 3), 5)
    coral = lambda x, y, k: cut(soft(*[(x + k * a, y + k * b) for a, b in ((-20, 0), (-30, 80), (-90, 120), (-110, 200), (-80, 210), (-60, 150), (-20, 130), (-30, 240), (-10, 300), (14, 240), (20, 160), (60, 180), (70, 260), (100, 256), (96, 160), (40, 100), (24, 0))], closed=True, w=5))
    fish = cut(soft((-60, 0), (-30, 34), (20, 34), (54, 6), (88, 36), (88, -34), (54, -6), (20, -34), (-30, -32), closed=True, w=5)) + ringed(-34, 8, 5, 4, 6) + line((-4, 32), (-4, -32), w=4)
    weed = lambda x, y, n: cut(soft(*[(x + 16 * math.sin(1.4 * i) - 11, y + 74 * i) for i in range(n)], (x + 16 * math.sin(1.4 * n), y + 74 * n), *[(x + 16 * math.sin(1.4 * i) + 11, y + 74 * i) for i in range(n)][::-1], closed=True, w=4.6))
    castle = cut(shape((-90, 0), (-90, 180), (-60, 180), (-60, 150), (-30, 150), (-30, 180), (30, 180), (30, 150), (60, 150), (60, 180), (90, 180), (90, 0), w=5.4)) + cut(soft((-30, 0), (-30, 60), (0, 90), (30, 60), (30, 0), closed=True, w=5)) + line((0, 180), (0, 250), (50, 232), (0, 214), w=4.6)
    mid = coral(-520, -460, 1.1) + weed(-390, -460, 6) + moved(castle, -200, -450, 1.0) + coral(140, -470, 0.9) + weed(300, -470, 8) + weed(350, -470, 5) + coral(500, -460, 0.8) + ground(roll(h, -460, 20, 5, 1.0), 5.4)
    mid += moved(fish, -330, 60, 1.0) + moved(fish, -210, -40, 0.8) + moved(fish, 420, 10, 1.1, flip=True) + moved(fish, 60, -90, 0.9)
    def child(k, extra=()):
        return cut(soft((-120, -240), (-112, -70), (-70, -20), (-34, -4), (-36, 24), (-80, 60), (-88, 130), (-50, 190), (0, 204), (50, 190), (88, 130), (80, 60), (36, 24), (34, -4), (70, -20), (112, -70), (120, -240), closed=True, w=7)) + list(extra)
    bunches = [q for s in (-1, 1) for q in cut(soft((s * 78, 130), (s * 140, 160), (s * 160, 90), (s * 140, 20), (s * 108, 70), closed=True, w=6.4))]
    cap = cut(soft((-94, 110), (-80, 190), (0, 226), (80, 190), (94, 110), (0, 92), closed=True, w=6.6)) + cut(ringed(0, 238, 20, 6, 10))
    hand = cut(soft((-24, 0), (-52, 60), (-44, 76), (-24, 56), (-26, 120), (-10, 122), (-4, 74), (4, 128), (20, 124), (16, 72), (38, 108), (50, 96), (30, 40), (22, 0), closed=True, w=6))
    near = moved(hand, -620, -470, 1.3) + moved(hand, -260, -440, 1.3, flip=True) + moved(child(1.0), -440, -740, 1.35) + moved(bunches + child(1.0), -30, -830, 1.2) + moved(child(1.0) + cap, 350, -720, 1.35) + moved(hand, 170, -480, 1.2) + moved(hand, 540, -450, 1.3, flip=True)
    near += [q for x in (-h,) for q in cut(shape((x - 22, -1010), (x - 22, 1010), (x + 22, 1010), (x + 22, -1010), w=6))] + ground([(-h, -930), (h, -930)], 7)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def tentomidnight():
    """Railings, the ghosts who are not supposed to be out until midnight, and a clock that says ten to."""
    h = span(6) / 2
    church = cut(shape((-60, 0), (-60, 460), (60, 460), (60, 0), w=5.4)) + cut(shape((-76, 456), (0, 760), (76, 456), w=5.4)) + line((0, 760), (0, 830), w=5) + line((-24, 800), (24, 800), w=5) + ringed(0, 390, 42, 5, 16) + line((0, 390), (-24, 408), w=5) + line((0, 390), (-14, 422), w=5) + shape((-20, 240), (-20, 300), (0, 326), (20, 300), (20, 240), w=4.6)
    nave = cut(shape((50, 0), (50, 200), (390, 200), (390, 0), w=5.4)) + cut(shape((40, 196), (80, 330), (360, 330), (406, 196), w=5.4)) + [q for x in (120, 210, 300) for q in shape((x, 50), (x, 120), (x + 22, 156), (x + 44, 120), (x + 44, 50), w=5)]
    moon = cut(ringed(-360, 520, 130, 6, 32))
    bat = soft((-70, 10), (-40, 34), (-12, 8), (0, 20), (12, 8), (40, 34), (70, 10), w=5.6)
    far = moon + moved(bat, -330, 540, 1.0) + moved(bat, -430, 470, 0.7) + moved(bat, 330, 560, 0.8) + moved(nave + church, 0, -240, 1.0) + ground(roll(h, -236, 20, 2, 0.7), 5)
    stone = lambda k: cut(soft((-60, 0), (-60, 130), (-40, 176), (0, 190), (40, 176), (60, 130), (60, 0), closed=True, w=5.4)) + line((-30, 120), (30, 120), w=4) + line((-30, 94), (30, 94), w=4) + line((-30, 68), (10, 68), w=4)
    ghost = cut(soft((-90, 0), (-70, 60), (-86, 150), (-150, 190), (-140, 216), (-76, 210), (-62, 290), (0, 330), (62, 290), (76, 210), (140, 240), (156, 216), (86, 150), (74, 60), (96, 0), (54, 24), (24, -10), (-14, 22), (-50, -8), closed=True, w=6)) + [q for x in (-24, 24) for q in ringed(x, 262, 9, 5.4, 8)] + ringed(0, 222, 12, 5, 9)
    watch = ringed(-146, 176, 20, 4.6, 10) + line((-146, 176), (-146, 190), w=4) + line((-146, 176), (-136, 176), w=4)
    mid = moved(stone(1), -520, -440, 1.1) + moved(ghost + watch, -260, -360, 1.0) + moved(stone(1), -80, -440, 1.0, turn=0.12) + moved(ghost, 130, -330, 0.86, flip=True, turn=0.1) + moved(stone(1), 330, -450, 1.2, turn=-0.08) + moved(ghost, 500, -380, 0.72) + ground(roll(h, -430, 24, 4, 1.4), 5.4)
    near, n = [], 15
    w = 2 * h / n
    for i in range(n):
        x = -h + w * (i + 0.5)
        near += line((x, -1010), (x, -470), w=8) + cut(shape((x - 16, -474), (x, -400), (x + 16, -474), (x, -490), w=5))
    near += line((-h, -540), (h, -540), w=8) + line((-h, -900), (h, -900), w=8)
    pillar = cut(shape((-64, -1010), (-64, -330), (64, -330), (64, -1010), w=7)) + cut(shape((-84, -334), (-84, -296), (84, -296), (84, -334), w=7)) + cut(ringed(0, -244, 52, 7, 18)) + [q for y in range(-960, -340, 70) for q in line((-62, y), (62, y), w=4)]
    near += moved(pillar, h * 0.62, 0, 1.0)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def ferncountry():
    """Tree ferns, a very long neck having its breakfast, and a volcano that is only clearing its throat."""
    h = span(6) / 2
    cone = np.array([(-h, -150), (-470, -120), (-330, 20), (-200, 230), (-120, 400), (-60, 380), (0, 396), (60, 376), (110, 400), (210, 200), (360, 0), (500, -120), (h, -150)], float)
    smoke = cut(soft((-60, 400), (-110, 480), (-190, 500), (-200, 590), (-120, 640), (-130, 730), (-30, 770), (60, 740), (150, 760), (190, 670), (130, 600), (150, 520), (70, 480), (50, 400), closed=True, w=5.4)) + soft((-120, 640), (-60, 620), (-30, 650), w=4.4) + soft((60, 740), (50, 690), (90, 660), w=4.4)
    lava = [q for p in (((-60, 380), (-90, 290), (-70, 200), (-120, 90)), ((0, 396), (10, 280), (40, 180), (20, 60)), ((60, 376), (100, 270), (150, 190), (190, 60))) for q in soft(*p, w=4.6)]
    ptero = cut(soft((-120, 40), (-60, 60), (-14, 24), (10, 36), (30, 70), (36, 40), (90, 26), (36, 16), (14, 4), (60, 10), (130, -10), (50, -20), (0, -22), (-40, 6), closed=True, w=5))
    far = smoke + ground(cone, 5.4) + lava + moved(ptero, -400, 420, 1.0) + moved(ptero, 400, 540, 0.7, flip=True)
    neck = cut(soft((-430, 60), (-300, 40), (-220, 110), (-120, 170), (0, 180), (90, 150), (150, 200), (190, 330), (200, 480), (240, 560), (310, 566), (370, 530), (364, 508), (300, 510), (266, 480), (270, 340), (250, 170), (180, 60), (150, 40), (150, -120), (96, -120), (90, 6), (-40, 0), (-60, -120), (-116, -120), (-130, 20), (-220, 10), (-300, 6), closed=True, w=6.4)) + ringed(300, 542, 7, 5, 8) + soft((-100, 20), (-90, 70), (-50, 90), w=4.6) + soft((96, 20), (110, 70), (150, 90), w=4.6) + [q for i in range(5) for q in ringed(-120 + 56 * i, 128 - 4 * abs(i - 2), 9, 4, 7)] + soft((370, 520), (410, 540), (440, 520), w=5) + soft((376, 516), (420, 500), (430, 470), w=5)
    young = moved(neck, 0, 0, 0.42)
    mid = moved(neck, -110, -330, 1.0) + moved(young, 440, -400, 1.0, flip=True) + ground(roll(h, -440, 26, 3, 0.4), 5.6)
    def treefern(x, y, tall, k, lean):
        top = (x + lean, y + tall)
        q = []
        for a in (2.9, 2.35, 1.8, 1.3, 0.75, 0.2):
            c, s = math.cos(a), math.sin(a)
            u = np.linspace(0, 1, 9)
            rib = np.column_stack([top[0] + 330 * k * u * c, top[1] + 330 * k * (u * s * 0.9 + 0.36 * u - 0.86 * u ** 2)])
            side = np.array([-(rib[-1] - rib[0])[1], (rib[-1] - rib[0])[0]])
            side = side / np.linalg.norm(side) * 44 * k
            fat = np.sin(np.pi * np.clip(u * 0.9 + 0.1, 0, 1)) ** 0.7
            zig = np.where(np.arange(9) % 2, 1.0, 0.62)
            q += cut(shape(*(rib + side * (fat * zig)[:, None]), *(rib - side * (fat * zig)[:, None])[::-1], w=5)) + line(*rib, w=4.4)
        t = np.linspace(0, 1, 7)
        cx, cy = x + lean * t ** 2, y + tall * t
        wide = 40 * k * (1.25 - 0.6 * t)
        trunk = cut(shape(*np.column_stack([cx - wide, cy]), *np.column_stack([cx + wide, cy])[::-1], w=6.6)) + [z for i in range(1, 6) for z in soft((cx[i] - wide[i], cy[i]), (cx[i], cy[i] - 14), (cx[i] + wide[i], cy[i]), w=4.4)]
        return trunk + q
    near = treefern(-480, -900, 720, 1.0, -30) + treefern(380, -900, 560, 0.9, 60) + treefern(-90, -960, 330, 0.7, 20) + ground(roll(h, -820, 30, 2, 1.6), 7)
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


def chimneypots():
    """Cats and chimney pots, the houses across the way with their lights on, and the tall part of town."""
    h = span(6) / 2
    rng = np.random.default_rng(1622)
    far = cut(ringed(-250, 640, 100, 6, 26))
    for x, w, t in ((-560, 60, 250), (-420, 76, 420), (-270, 56, 300), (-130, 84, 560), (30, 60, 340), (180, 72, 470), (330, 58, 280), (450, 80, 390), (570, 50, 220)):
        far += cut(shape((x - w, -240), (x - w, t), (x - w * 0.6, t), (x - w * 0.6, t + 50), (x + w * 0.6, t + 50), (x + w * 0.6, t), (x + w, t), (x + w, -240), w=5)) + (line((x, t + 50), (x, t + 170), w=5) if t > 400 else [])
        far += [q for y in range(-60, t - 30, 74) for u in (-0.55, 0.0, 0.55) if rng.random() < 0.55 for q in shape((x + w * u - 9, y), (x + w * u - 9, y + 26), (x + w * u + 9, y + 26), (x + w * u + 9, y), w=4)]
    mid = []
    for i, (x, t) in enumerate(((-520, -60), (-300, 40), (-60, -90), (190, 20), (430, -40))):
        mid += cut(shape((x - 120, -620), (x - 120, t), (x, t + 120), (x + 120, t), (x + 120, -620), w=5.6)) + cut(shape((x + 40, t + 70), (x + 40, t + 150), (x + 84, t + 150), (x + 84, t + 28), w=5))
        for j, (a, b) in enumerate(((-56, -90), (56, -90), (-56, -240), (56, -240))):
            mid += shape((x + a - 28, t + b), (x + a - 28, t + b + 80), (x + a + 28, t + b + 80), (x + a + 28, t + b), w=5.4) + line((x + a, t + b), (x + a, t + b + 80), w=4) + (line((x + a - 28, t + b + 40), (x + a + 28, t + b + 40), w=4) if (i + j) % 2 else [])
    mid += ground([(-h, -620), (h, -620)], 5)
    ridge = np.array([(-h, -640), (-420, -470), (-210, -640), (-20, -760), (210, -560), (430, -740), (h, -640)], float)
    pot = lambda x, y, k: cut(shape((x - 60 * k, y - 160), (x - 60 * k, y + 120 * k), (x + 60 * k, y + 120 * k), (x + 60 * k, y - 160), w=6.6)) + cut(shape((x - 72 * k, y + 114 * k), (x - 72 * k, y + 146 * k), (x + 72 * k, y + 146 * k), (x + 72 * k, y + 114 * k), w=6)) + [q for e in (-34, 34) for q in cut(shape((x + k * (e - 20), y + 146 * k), (x + k * (e - 15), y + 210 * k), (x + k * (e + 15), y + 210 * k), (x + k * (e + 20), y + 146 * k), w=5.6))] + [q for r in range(3) for q in line((x - 58 * k, y + k * (20 + 34 * r)), (x + 58 * k, y + k * (20 + 34 * r)), w=4)]
    sweep = soft((0, 0), (14, 50), (-16, 110), (18, 170), (-10, 230), w=5)
    cat = cut(soft((-70, 0), (-84, 80), (-40, 140), (6, 150), (10, 180), (4, 236), (28, 216), (52, 218), (76, 238), (76, 180), (56, 140), (54, 70), (60, 0), closed=True, w=6.4)) + [q for x in (28, 52) for q in ringed(x, 186, 6, 4.4, 7)] + soft((-68, 14), (-120, 0), (-150, 50), (-130, 110), w=9)
    near = moved(cat, -400, -480, 1.05) + moved(cat, 190, -566, 0.9, flip=True) + pot(-150, -590, 1.0) + moved(sweep, -184, -370, 1.0) + pot(470, -640, 1.1) + ground(ridge, 7)
    for (a, b), (c, d) in zip(ridge, ridge[1:]):
        near += [q for u in (90, 190) for q in line((a, b - u), (c, d - u), w=4.4)]
    return [(FAR, far), (MIDDLE, mid), (NEAR, near)], 6


SCENES = {
    "Toytheatre": toytheatre, "Cottagewood": cottagewood, "Backrow": backrow, "Viaductpass": viaductpass, "Tigerleaves": tigerleaves, "Lastcaravan": lastcaravan,
    "Nextdoor": nextdoor, "Millpond": millpond, "Othersideoftheglass": othersideoftheglass, "Tentomidnight": tentomidnight, "Ferncountry": ferncountry,
    "Chimneypots": chimneypots,
}


def staged(scene):
    def wall():
        return stage(*scene())
    return wall


def lines(name):
    """Which triangles of a wall's piece are lines. The kit turns their normals away from the pilot: the material paints
    what turns away in its rim colour, so a line is lit from everywhere in the cell and the card it lies on stays dark."""
    return cards(SCENES[name]()[0])[1]


DIORAMAS = {name: staged(scene) for name, scene in SCENES.items()}
