"""Get your coat. He has come down. Look at him.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hekeptafroginajarwithaladderforhishat"
SEED = 4353
NAME = "He Went Up One Rung and Everybody Hung Out Their Washing"
DESCRIPTION = "And he is a green one and he lives in a jar on the window sill. And there is some water at the bottom and a bit of moss, and there is a ladder. And somebody made that ladder, with a knife, out of matches. And if it is going to be nice he goes up. And if it is going to rain he goes down and he sits in the water with his back to you. And that is because when it is warm the flies go up, and so he goes up, only there are not any flies in a jar. And he has not worked that out. And Granddad looks at him every morning before he puts his hat on. And there was one in the post office and everybody went by him. And one day he was right at the top! And they all hung their washing out, the whole street of them, and they had a wedding outside. And it came down like a bath. And nobody spoke to him. And a professor came and he wrote it down for a month, and he said that he is right about as often as you are if you throw a penny. And Granddad said, well, what does the penny eat. And he gave him a fly."
SUBJECT = "Weather frog, a tree frog in a jar with a little ladder that climbs in fine weather, the German Wetterfrosch"
ORIGIN = {
    "maker": "somebody who made a ladder out of matches",
    "today": "a jar on the window sill",
    "needs": "a penny, which is right just as often",
}
FROG, LADDER, RAIN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the jar and that is him looking out of the top of it, and the core is the weather and it is in there with him
    FY = -800; PJ = "that is the jar and it had gherkins in it"; PW = "and that is his water"; PF = "that is him and he is at the top and it is going to be nice"
    for e in (-1, 1):
        for m in range(17): y = -640 + 71 * m; x = 640 - (max(0, y - 380) * 0.55 if y < 560 else 99); fill(w, P(e * x, y, 60), P(0, 0, -1), UP, (44, 60, 67), W.BLUE if m % 3 else RAIN, PJ, 446, 1130) if math.hypot(x, y) > 480 else None
    for y, hw in ((-660, 640), (560, 590)): [fill(w, P(x, y, 60), P(0, 0, -1), X, (44, 60, 72), W.BLUE if i % 3 else RAIN, PJ, 446, 1130) for i in range(-9, 10) for x in [i * 76] if abs(x) < hw and (y < 0 or abs(x) > 420)]
    for i in range(-8, 9):
        for j_ in range(3): x, y = i * 74, -600 + 66 * j_ + 12 * math.sin(i * 0.9 + j_); fill(w, P(x, y, 90), P(0, 0, -1), X, (62, 18, 70), W.BLUE if j_ == 2 else RAIN, PW, 446, 1130) if math.hypot(x, y) > 480 else None
    PL = "that is the ladder and it is matches"; [rod(P(490 + 60 * (u - 0.5) * 2, -560, -60), P(500 + 60 * (u - 0.5) * 2, 520, -120), 19, LADDER, PL, 62) for u in (0, 1)]; [rod(P(434, -500 + 108 * m, -66 - 6 * m), P(560, -500 + 108 * m, -66 - 6 * m), 17, W.BLUE if m % 3 == 0 else LADDER, PL, 50) for m in range(10)]
    def frog(c, f, k, C, Q):
        f = W.unit(f); s_ = np.cross(UP, f); rows(c + UP * 60 * k, P(92, 66, 96) * k, 34, 13, Q, lambda q, r, i: W.BLUE if q[1] < -0.1 and q[2] > 0.2 else C); h = c + UP * 118 * k + f * 62 * k; ball(h, P(84, 50, 66) * k, C, Q, 32, 12, None, None); [(ball(h + s_ * e * 52 * k + UP * 48 * k, P(28, 28, 28) * max(1, k), W.BLUE, Q, 18, 11, None, None)) for e in (-1, 1)]; [tube(w, [c + s_ * e * 90 * k + UP * 40 * k - f * 40 * k, c + s_ * e * 160 * k + UP * 90 * k, c + s_ * e * 150 * k + UP * 10 + f * 90 * k], [28 * k, 26 * k, 17 * k], C, Q, 6, 44) for e in (-1, 1)]; [fill(w, c + s_ * (e * 130 + 34 * m) * k + f * 130 * k + UP * 6, UP, f, (20, 12, 52 * k), LADDER, Q, 446, 1130) for e in (-1, 1) for m in (-1, 0, 1)]
    frog(P(0, 610, 0), P(0, -0.1, -1), 2.1, FROG, PF)
    # that is Granddad and that is his hat, and that is the washing, and that is another one and he says rain
    PG = "that is Granddad and he looks at him every morning"; c = P(-330, FY + 14, -680); f = W.unit(P(0.6, 0.5, 0.6)); man(w, c, UP, W.unit(P(0.6, 0, 0.6)), LADDER, 1.9, ((0.3, 0.6), (0.2, 0.2)), 0.0, part=PG); hd(c + UP * 372, 54, f, W.BLUE, RAIN, PG); disc(c + P(120, 210, -60), P(0, 1, -0.3), 66, RAIN, "and that is his hat and he has not put it on yet", 34, 13); ball(c + P(120, 238, -66), P(42, 34, 42), RAIN, "and that is his hat and he has not put it on yet", 24, 12, None, None)
    PR = "and that is the one in the post office and he says rain"; c = P(120, FY + 14, -760); spin(c, [(0, 130), (150, 130)], PR, lambda m, a, i: None if i % 2 else W.BLUE, 46, 12); frog(c + UP * 24, P(0.2, 0, 1), 0.86, FROG, PR)
    PK = "that is the washing and they all hung it out"; [rod(P(x, FY + 14, z), P(x, FY + 330, z), 18, LADDER, PK, 60) for x, z in ((300, -700), (640, -300))]; q0, q1 = P(300, FY + 320, -700), P(640, FY + 320, -300); d = W.unit(q1 - q0); nn = np.cross(d, UP); rod(q0, q1, 11, W.BLUE, PK, 60); [fill(w, q0 + d * (70 + 92 * g) - UP * (40 + 52 * m), nn, UP, (76, 12, 49), (RAIN, FROG, LADDER, RAIN, FROG)[g] if m else W.BLUE, PK, 446, 1130) for g in range(5) for m in range(3 if g % 2 else 2)]
    PO = "those are the ones who had a wedding outside"
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 810 + UP * (FY + 14); C = (RAIN, LADDER, FROG)[g % 3]; spin(c, [(0, 112), (150, 76), (240, 56), (272, 26)], PO, lambda m, a, i, C=C: W.BLUE if i % 4 == 0 else C, 40, 12); hd(c + UP * 330, 52, -o, W.BLUE, (LADDER, FROG, RAIN)[g % 3], PO); rod(c + UP * 390 + P(0, 0, 0), c + UP * 470, 12, W.BLUE, PO, 36); [fill(w, c + UP * 478 + P(math.cos(b) * 62, -14, math.sin(b) * 62), W.unit(UP + P(math.cos(b), 0, math.sin(b)) * 0.5), P(math.cos(b), 0, math.sin(b)), (58, 11, 84), C, PO, 446, 1130) for q in range(6) for b in [math.tau * q / 6]] if g % 2 else None

    floors.lay(w, "star", FY - 6, "and that is the window sill", LADDER, RAIN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is his hat and he has not put it on yet", "and that is the one in the post office and he says rain", "that is him and he is at the top and it is going to be nice", "that is Granddad and he looks at him every morning", "that is the washing and they all hung it out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jar": eye([-60, 160, -1950], [0, 80, 0], 98),
    "granddad": eye([0, -330, -1850], [-40, -580, -690], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Icicles", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Charge", 4), ("SugarGlider", "Space", 3), ("Tipula", "Mass", 4), ("Yi", "Time", 4), ("Caddis", "Charge", 4))]
HIVES = []
