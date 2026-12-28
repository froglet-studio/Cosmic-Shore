"""Sixty. And one more. Sixty-one. That is the right number.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hecountedthehorseshoesandhesaidgoodnumber"
SEED = 4064
NAME = "Nobody Knows Where It Is and They Still Pay the Rent"
DESCRIPTION = "It is a horseshoe and it is as big as a gate, and there are six of them, and there are sixty-one nails. And there is a man in a wig and he is counting. And it is the rent. And it is for a blacksmith's, and it was in the Strand, and it was eight hundred years ago, and somebody lent him the ground so that he could mend the knights. And one of them broke his shoe right there. And so he has to pay six horseshoes every year, and they are for a great big war horse. And the blacksmith's has gone. And nobody knows where it was, even. And they still pay it. And they are always the same horseshoes, the king lends them back. And there is another one as well, and it is two knives, and one is blunt and one is sharp, and somebody has to chop a stick with them in front of the judge. And the blunt one must only bend it. And then he counts the nails, and he says, good number. And then they all have tea. And it is the oldest thing they do, except for the king."
SUBJECT = "Ceremony of Quit Rents, Royal Courts of Justice, six horseshoes and sixty-one nails, The Forge St Clement Danes, King's Remembrancer"
ORIGIN = {
    "maker": "the horse, it has been gone for ages",
    "today": "fifty-nine, sixty, sixty-one, good number",
    "needs": "somewhere to put them, and a horse to match",
}
IRON, COURT, NAILS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the horseshoe, it is round the core, it is as big as a gate, and it has got nails in it, and there are more behind
    PH = "it is a horseshoe and it is for a very big horse"; FY = -800
    def shoe(c, S, tilt, rows, nm, C=IRON):
        rx = W.unit(P(math.cos(tilt), 0, math.sin(tilt))); nz = W.unit(np.cross(UP, rx)); nz = nz if nz[2] < 0 else -nz; k = max(16, round(38 * S))
        for n in range(k):
            b = math.radians(-128 + 256 * (n + 0.5) / k); u_ = rx * math.sin(b) + UP * math.cos(b) * 1.08; tg = W.unit(rx * math.cos(b) - UP * math.sin(b) * 1.08); arc = math.radians(256) / k
            for g in range(rows): R = S * (560 + 74 * g); q = c + u_ * R; fill(w, q, nz, tg, (66 * min(1, S * 1.0) if S > 0.6 else 74 * S * 0.9, 22, R * arc * 0.93), W.BLUE if (g == 1 and n % 5 == 2 and S > 0.6) else C if g != 1 or S < 0.6 else COURT if n % 5 in (1, 3) and False else C, nm, 446, 1130) if 505 < np.linalg.norm(q) < 1088 else None
        return rx, nz, k
    shoe(P(0, 40, -40), 1.0, 0, 4, PH)
    for i in range(12): b = math.radians(-112 + 224 * i / 11); q = P(math.sin(b) * 672, 40 + math.cos(b) * 725, -104); fill(w, q, -Z, W.unit(P(0.3, 1, 0)), (40, 62, 40), NAILS, "those are the nails and there are sixty-one", 446, 1130); fill(w, q + P(0, 0, -54), -Z, W.unit(P(0.3, 1, 0)), (62, 24, 62), W.BLUE if i % 4 == 0 else NAILS, "those are the nails and there are sixty-one", 446, 1130)
    for i in range(5): a = math.radians(26 + 32 * i); shoe(P(math.cos(a) * 760, 60 + 60 * math.sin(2 * a), math.sin(a) * 760), 0.30, a - math.pi / 2, 2, "and those are the other five and they are always the same ones", COURT if i % 2 else IRON)
    # that is him in the wig, he is counting, that is the table with all the nails on it in rows
    PW = "he has got a wig on and he counts them out loud"; c = P(-40, FY + 14, -600); f = P(0, 0, -1); man(w, c, UP, f, COURT, 2.0, ((0.9, 1.1), (0.9, 1.0)), 0.0, part=PW); h = c + UP * 392; hd(h, 54, f, W.BLUE, NAILS, PW, False); [fill(w, h + P(e * 62, 22 - 38 * m, 6), P(e, 0, -0.2), Z, (32, 20, 60), NAILS, PW, 446, 1130) for e in (-1, 1) for m in range(4)]
    for i in range(11):
        for j in range(2): fill(w, P(-40 + (i - 5) * 78, FY + 150, -840 + 78 * j), UP, X, (73, 14, 73), W.BLUE if (i + j) % 4 == 0 else COURT, "that is the table and there are six rows of ten and one over", 446, 1130)
    [fill(w, P(-40 + (n - 4.5) * 74, FY + 176, -856 + 56 * m), UP, W.unit(P(0.1 * (-1) ** n, 0, 1)), (13, 20, 44), NAILS, "that is the table and there are six rows of ten and one over", 446, 1130) for n in range(10) for m in range(2)]
    # and that is the man with the two knives, he is chopping a stick, the blunt one must only bend it
    PK = "he has got two knives and one is blunt and one is sharp"; c = P(520, FY + 14, -600); f = W.unit(P(-0.35, 0, -1)); man(w, c, UP, f, NAILS, 1.8, ((0.5, 2.05), (0.9, 1.2)), 0.1, part=PK); hd(c + UP * 353, 49, f, W.BLUE, IRON, PK, False); s = P(-f[2], 0, f[0]); o = c + UP * 440 + f * 40 - s * 90; [fill(w, o + UP * (20 + 58 * g) - s * 26 * g, f, W.unit(UP - s * 0.45), (22 if g == 0 else 56 - 8 * g, 14, 56), COURT if g == 0 else W.BLUE, PK, 446, 1130) for g in range(4)]; [fill(w, c + f * 190 + UP * 190 + s * (g - 1.5) * 62 - UP * 10 * abs(g - 1.5), UP, s, (20, 20, 57), W.BLUE if g % 2 else COURT, "and that is the stick", 446, 1130) for g in range(4)]
    c = P(-500, FY + 14, -480); f = W.unit(P(0.5, 0, -0.85)); sit(w, c, f, IRON, 1.8, ((0.6, 0.7), (0.6, 0.7)), "that is the man who pays and he borrowed them"); hd(c + UP * 220, 48, f, W.BLUE, COURT, "that is the man who pays and he borrowed them", False)

    for i in range(10):
        a = math.radians(14 + (166 - (14)) * i / max(1, 10 - 1)); c = P(math.cos(a) * 870, FY + 10, math.sin(a) * 870); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (COURT, NAILS)[i % len((COURT, NAILS))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="those are all the lawyers and they have come for the tea"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (COURT, NAILS)[(i + 1) % len((COURT, NAILS))], "those are all the lawyers and they have come for the tea", i % 3 == 0)

    floors.lay(w, "steps", FY - 6, "it is the court and it is a chequered floor", NAILS, COURT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a horseshoe and it is for a very big horse", "he has got a wig on and he counts them out loud", "he has got two knives and one is blunt and one is sharp")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoe": eye([-60, 90, -1950], [0, 40, 0], 86),
    "wig": eye([-150, -250, -1950], [0, -560, -640], 46),
    "knives": eye([250, -250, -1950], [500, -520, -600], 38),
}
PARTS = {"nucleus": "Gears", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swan", "Mass", 3), ("Meleagris", "Time", 4), ("Otter", "Mass", 2), ("Phoenicopterus", "Space", 4), ("Dytiscus", "Charge", 4))]
HIVES = []
