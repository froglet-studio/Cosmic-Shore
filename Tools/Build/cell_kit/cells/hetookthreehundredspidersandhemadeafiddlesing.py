"""Sssh. She is right behind you. No, it is the fiddle.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hetookthreehundredspidersandhemadeafiddlesing"
SEED = 4352
NAME = "It Was Fourteen Thousand Bits and They Were All Hers"
DESCRIPTION = "And there is a man in Japan and he likes spiders. And he has got three hundred, and they are big yellow ones and they are all ladies. And when she lets herself down on a thread it is the good thread, the one that holds her. And he winds it off her, and she does not mind, she is thinking about something else. And one bit of it you can not even see. And so he got three thousand and he twisted them one way. And he got three of those and he twisted them the other way. And he twisted them so hard that they were not round any more, they were all squashed in together with no holes in between. And that is a string! And it was brown and it shone. And he did four of them and one was thicker. And he put them on a fiddle that was three hundred years old. And he had learned the fiddle specially. And he played it, and it was soft and it was deep, and it was as if it was talking with its mouth shut. And the people who had got better fiddles than him all stopped and looked round. And at home they were all sitting in their corners. And they have not got ears, they do it with their feet. And every single one of them had a foot on her string."
SUBJECT = "Violin strings made of thousands of twisted spider silk threads, golden orb weavers, Nara 2012"
ORIGIN = {
    "maker": "a man who learned the fiddle specially",
    "today": "the good thread, the one that holds her",
    "needs": "three hundred big yellow ladies",
}
SPID, FIDDLE, THREAD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is her and the core is her tummy, and she has got a foot on every string
    FY = -800; PL = "those are her legs and she listens with them"; PS = "and those are the strings and they are all hers"
    for g, x in enumerate((-660, -540, 540, 660)):
        R = 26 - 3 * (g % 4)
        for k in range(2): pts = [P(x + math.cos(b) * R, y, 90 + math.sin(b) * R) for y in np.arange(-660, 860, 62) if math.hypot(x, y) < 1040 for b in [y * 0.011 + math.pi * k]]; tube(w, pts, [19] * len(pts), THREAD if k else W.BLUE, PS, 5, 60)
    for e in (-1, 1):
        for k, (a0, kx, ky, fx, fy) in enumerate(((58, 560, 800, 590, 420), (24, 860, 470, 700, 120), (-14, 900, -60, 730, -260), (-46, 700, -480, 560, -640))):
            a = math.radians(a0); s0 = P(e * math.cos(a) * 480, math.sin(a) * 480, -60); kn = P(e * kx, ky, -190); ft = P(e * fx, fy, -10 if k else 0); tube(w, [s0, (s0 + kn) / 2 + UP * 20, kn], [40, 36, 32], SPID, PL, 7, 58); tube(w, [kn, (kn + ft) / 2 + P(e * 20, 0, 0), ft], [32, 25, 17], SPID, PL, 6, 58); ball(kn, P(44, 44, 44), W.BLUE, PL, 26, 12, None, None)
    PH = "that is her head and she has got eight eyes"; ball(P(0, 600, -80), P(150, 116, 130), SPID, PH, 42, 14, None, None); [fill(w, P(x, y, -220 + 0.4 * abs(x)), P(0, 0.1, -1), UP, (30, 16, 30), W.BLUE if m % 2 else THREAD, PH, 446, 1130) for m, (x, y) in enumerate(((-26, 640), (26, 640), (-74, 652), (74, 652), (-40, 590), (40, 590), (-92, 596), (92, 596)))]
    # that is him and he is playing it, and that is the fiddle
    PM = "that is him and he is playing her"; c = P(-60, FY + 14, -740); f = W.unit(P(0.3, 0, -0.95)); man(w, c, UP, f, THREAD, 2.0, ((1.1, 1.6), (0.9, 1.2)), 0.0, part=PM); hd(c + UP * 392, 56, W.unit(P(0.6, -0.1, -0.7)), W.BLUE, SPID, PM)
    PV = "and that is the fiddle and it is three hundred years old"; q = c + P(130, 300, -80); disc(q, W.unit(P(0.1, 0.5, -0.85)), 62, FIDDLE, PV, 30, 26); disc(q + P(84, 22, 0), W.unit(P(0.1, 0.5, -0.85)), 48, FIDDLE, PV, 28, 26); rod(q + P(130, 36, 0), q + P(250, 70, 0), 18, W.BLUE, PV, 40); rod(q + P(20, -110, -60), q + P(60, 150, -60), 13, THREAD, "and that is the bow", 50)
    PO = "those are the rest of them and they are all ladies"; PB = "and that is one letting herself down"
    def spider(c, n, u_, k, C, Q):
        n, u_ = W.unit(n), W.unit(u_); s_ = np.cross(n, u_); ball(c, P(50, 50, 50) * k, C, Q, 25, 12, None, None); ball(c + u_ * 66 * k, P(30, 30, 30) * k, W.BLUE, Q, 19, 11, None, None); [tube(w, [c + (s_ * e * 44 + u_ * 14 * (m - 1.5)) * k, c + (s_ * e * 104 + u_ * 44 * (m - 1.5)) * k + n * 44 * k, c + (s_ * e * 146 + u_ * 74 * (m - 1.5)) * k], [11, 10, 8], C, Q, 4, 40) for e in (-1, 1) for m in range(4)]
    for g in range(9): a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); spider(o * 800 + UP * (FY + 90), UP, -o, 1.35, (SPID, FIDDLE, THREAD)[g % 3], PO)
    for g, (x, y, z) in enumerate(((-420, -330, -520), (430, -400, -500))): rod(P(x, y + 60, z), P(x, y + 420, z - 40 + 0), 11, THREAD, PB, 60); spider(P(x, y, z), P(0, 0, -1), P(0, -1, 0), 1.0, SPID, PB)
    PP = "and those are the people who had better ones"
    for Q, x, z, C in ((PP, 370, -640, FIDDLE), (PP, -430, -620, THREAD)): c = P(x, FY + 14, z); f = W.unit(P(-x, 60, 200)); spin(c, [(0, 118), (150, 84), (250, 60), (282, 28)], Q, lambda m, a, i, C=C: W.BLUE if i % 5 == 0 else C, 40, 12); hd(c + UP * 340, 52, f, W.BLUE, SPID, Q)

    floors.lay(w, "rings", FY - 6, "and that is the stage", FIDDLE, THREAD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is one letting herself down", "and that is the bow", "and that is the fiddle and it is three hundred years old", "that is her head and she has got eight eyes", "that is him and he is playing her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "spider": eye([-60, 160, -1950], [0, 60, 0], 98),
    "fiddle": eye([0, -330, -1850], [0, -540, -720], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Fiddles", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Centrocercus", "Time", 4), ("Velociraptor", "Charge", 2), ("Toucan", "Mass", 4), ("Theraphosa", "Space", 4), ("Tapejara", "Mass", 2))]
HIVES = []
