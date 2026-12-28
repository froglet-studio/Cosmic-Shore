"""Hold still, Bluebell. It is only paint. Lift your tail.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theypaintedeyesonthecowsbottomandthelionwentaway"
SEED = 4355
NAME = "He Had Crept Up for an Hour and She Was Looking at Him"
DESCRIPTION = "And there are lions and there are cows, and the cows go out in the morning and some of the time one does not come back. And the farmer gets cross and he goes after the lion. And so it is bad for everybody. And there was a man and he was watching a lion, and it was creeping up on an antelope, and she turned round and looked at it. And it stopped! And it lay down and it pretended. Because it is no good if they have seen you. And he thought, I have got an idea. And he cut a potato! And he made a stamp, and he dipped it in the paint. And he did two great big eyes on every cow, one on each side of her bottom. And some he did with only a cross on. And some he did not do. And they went out, two thousand of them, for four years. And they went along eating, and their bottoms were looking at everything. And the lions took some of the plain ones, and they took some of the crosses. And they never took one with eyes on, not one, ever. And there was a lion in the grass, and he had been so quiet. And he looked up. And he said, sorry, madam."
SUBJECT = "Eyes painted on the rumps of cattle stop lions from attacking, Botswana, Okavango 2020, eye spots as a defence"
ORIGIN = {
    "maker": "half a potato and some paint",
    "today": "a farmer who was cross",
    "needs": "a lion who was very sorry",
}
PAINT, COWC, LION = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]

    def spin(c, prof, part, col, s=60, th=13, a0=0.0, a1=math.tau, ax=UP, sx=X):          # a pot, a bell or a skirt, turned on a wheel; the colour None leaves a gap; -90 degrees is the front
        c = np.array(c, float); ax = W.unit(np.array(ax, float)); sx = W.unit(np.array(sx, float) - ax * (np.array(sx, float) @ ax)); sz = np.cross(sx, ax)
        for m in range(len(prof) - 1):
            (y0, r0), (y1, r1) = prof[m], prof[m + 1]; L = math.hypot(y1 - y0, r1 - r0); nn = max(1, round(L / s))
            for v in range(nn):
                t = (v + 0.5) / nn; y = y0 + (y1 - y0) * t; r = r0 + (r1 - r0) * t; k = max(3, round(r * (a1 - a0) / s))
                for i in range(k):
                    a = a0 + (a1 - a0) * (i + 0.5) / k; C = col(m, a, i)
                    if C is None: continue
                    o = sx * math.cos(a) + sz * math.sin(a); fill(w, c + o * r + ax * y, W.unit(o * (y1 - y0) - ax * (r1 - r0)), (o * (r1 - r0) + ax * (y1 - y0)) / L, (r * (a1 - a0) / k * 0.92, th, L / nn * 0.93), C, part, 446, 1130)
    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her bottom and those are the eyes that they painted, and the core is just where it is
    FY = -800; PB = "that is her bottom and it is looking at you"; PE = "and those are the eyes and they did them with a potato"
    def bottom(x, y):
        a = abs(x); d = math.hypot(a - 560, y - 250)
        if d < 250: return PAINT if d < 84 else W.BLUE if d < 168 else PAINT
        if y > -260: return COWC if (x / 880) ** 2 + ((y - 120) / 720) ** 2 < 1 else None
        return COWC if 240 < a < 620 else None
    mask(bottom, 40, PB)
    [fill(w, P(e * 560 + math.cos(b) * 272, 250 + math.sin(b) * 272, 14), P(0, 0, -1), P(-math.sin(b), math.cos(b), 0), (26, 16, 74), LION, PE, 446, 1130) for e in (-1, 1) for m in range(20) for b in [math.tau * m / 20] if 470 < math.hypot(e * 560 + math.cos(b) * 272, 250 + math.sin(b) * 272) < 1060]
    PT_ = "and that is her tail and she has lifted it up"; tube(w, [P(0, 640, -40), P(90, 800, -120), P(260, 880, -200), P(420, 800, -260)], [34, 30, 26, 22], COWC, PT_, 6, 52); ball(P(452, 740, -280), P(46, 70, 46), LION, PT_, 27, 12, None, None)
    # that is the lion and he has seen that she has seen him
    PL = "that is the lion and he is saying sorry, madam"; c = P(-150, FY + 14, -740); f = W.unit(P(0.6, 0.35, 0.7)); g_ = W.unit(P(0.6, 0, 0.7)); s_ = np.cross(UP, g_); rows(c + UP * 100 - g_ * 60, P(86, 160, 84), 38, 13, PL, lambda q, r, i: W.BLUE if (r + i) % 6 == 0 else LION, lambda q: True, g_, s_); h = c + UP * 210 + g_ * 90; hd(h, 66, f, W.BLUE, LION, PL); u_ = W.unit(np.cross(f, s_)); [fill(w, h - f * 16 + (s_ * math.cos(b) + u_ * math.sin(b)) * 106, f, s_ * math.cos(b) + u_ * math.sin(b), (44, 15, 70), PAINT if m % 2 else LION, "and that is his hair", 446, 1130) for m in range(13) for b in [math.tau * m / 13]]; [ball(c + s_ * e * 60 + g_ * 130 + UP * 20, P(32, 24, 50), LION, PL, 20, 12, None, None) for e in (-1, 1)]; tube(w, [c + UP * 90 - g_ * 200, c + UP * 60 - g_ * 270 + s_ * 40, c + UP * 150 - g_ * 290 + s_ * 80], [16, 14, 13], LION, PL, 5, 40)
    # that is the man with the potato
    PM = "that is the man and that is his potato"; c = P(370, FY + 14, -690); f = W.unit(P(-0.6, 0.2, 0.7)); man(w, c, UP, W.unit(P(-0.6, 0, 0.7)), PAINT, 1.9, ((1.0, 1.3), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, f, W.BLUE, COWC, PM); disc(c + UP * 424, UP, 88, LION, PM, 40, 12); PP = "and that is the potato and he has cut it in half"; q = c + P(-110, 290, -90); ball(q, P(44, 58, 40), LION, PP, 25, 12, None, None); disc(q - Z * 58, P(0, 0, -1), 40, PAINT, PP, 24, 12); spin(P(180, FY + 14, -800), [(0, 60), (90, 74)], "and that is the paint", lambda m, a, i: W.BLUE if i % 3 == 0 else PAINT, 38, 13)
    PO = "those are the rest of them going out and they are all looking backwards"; PG = "and that is the long grass and there is somebody in it"
    for g in range(8):
        a = math.radians(6 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * 810 + UP * (FY + 200); C = (COWC, LION, COWC, PAINT)[g % 4]; rows(c, P(100, 104, 74), 40, 13, PO, lambda q, r, i, C=C: C); [disc(c - o * 88 + s_ * e * 48 + UP * 26, -o, 38, W.BLUE, PO, 22, 12) for e in (-1, 1)]; [fill(w, c - o * 106 + s_ * e * 48 + UP * 26, -o, UP, (24, 11, 24), PAINT if C is not PAINT else LION, PO, 446, 1130) for e in (-1, 1)]; [rod(c + s_ * e * 54 - UP * 100, c + s_ * e * 54 - UP * 180, 25, C, PO, 40) for e in (-1, 1)]; tube(w, [c - o * 76 + UP * 80, c - o * 116 + UP * 30, c - o * 120 - UP * 70], [13, 12, 14], C, PO, 5, 40)
    for g in range(30): a = math.radians(-8 + 6.8 * g); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * (650 + 60 * (g % 2)) + UP * (FY + 14); fill(w, c + UP * 60, -o, W.unit(UP + s_ * 0.3 * math.sin(g)), (26, 12, 118), LION if g % 3 else W.BLUE, PG, 446, 1130)

    floors.lay(w, "furrows", FY - 6, "and that is where they have their dinner", LION, PAINT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his hair", "and that is the potato and he has cut it in half", "and that is the paint", "and those are the eyes and they did them with a potato", "that is the lion and he is saying sorry, madam", "that is the man and that is his potato")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottom": eye([-60, 160, -1950], [0, 80, 0], 98),
    "lion": eye([0, -330, -1850], [0, -600, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Festmasks", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Colinus", "Charge", 4), ("StagBeetle", "Mass", 4), ("Mantid", "Time", 4), ("Equus", "Charge", 2))]
HIVES = []
