"""All of them on! Yes, ALL of them. Right to the end.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyputninetysixsteamenginesonittoseeifitbroke"
SEED = 4091
NAME = "And Everybody Stood a Little Bit Back"
DESCRIPTION = "It is a bridge and it is like a coat hanger, and it is all steam engines on the top. And it was new and nobody had been on it. And they said, we had better see. And so they got every engine that they could find, and there were ninety-six, and they drove them on, very slowly, buffer to buffer, until it was full right up, and there was not any room. And they left them there. And they all looked underneath it with a little telescope. And it went down a tiny bit, as much as your finger. And they left them on it for three weeks to be sure. And then they had a party to open it, and there was a man with some scissors, and he was very important. And a man on a horse went galloping up with a sword and he cut the ribbon first. And he was not invited. And they took him away and they tied up the ribbon again, and they did it properly. And his horse was called Tina. And they paint it all of the time, and when they get to the end they go back to the beginning."
SUBJECT = "Sydney Harbour Bridge load test 1932, ninety-six steam locomotives, Francis de Groot cuts the ribbon"
ORIGIN = {
    "maker": "the man with the scissors, he had been practising",
    "today": "chuff, chuff, stop, look underneath, one finger",
    "needs": "a ninety-seventh one, in case, and a new ribbon",
}
BRIDGE, ENGINE, CITY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the bridge, it is like a coat hanger, it goes right over, and the core is hanging where the road is
    PB = "that is the bridge and it is like a coat hanger"; FY = -800
    def arch(x, h, y0): return y0 + h * (1 - (x / 960) ** 2)
    for z in (-250, 250):
        for (lvl, h, y0) in ((0, 830, -80), (1, 760, 110)):
            xs = [-900 + 1800 * i / 26 for i in range(27)]
            for i in range(26):
                a_, b_ = P(xs[i], arch(xs[i], h, y0 if lvl == 0 else y0), z), P(xs[i + 1], arch(xs[i + 1], h, y0), z); m_ = (a_ + b_) / 2; d = W.unit(b_ - a_)
                if 508 < np.linalg.norm(m_) < 1085: fill(w, m_, W.unit(np.cross(d, Z)), d, (54, 40, np.linalg.norm(b_ - a_) * 0.9), W.BLUE if i % 5 == 0 else BRIDGE, PB, 446, 1130)
        for i in range(27):
            x = -900 + 1800 * i / 26; lo, hi = arch(x, 830, -80), arch(x, 760, 110); a_, b_ = P(x, lo + 34, z), P(x + (68 if i % 2 else 0), hi - 34, z)
            if lo > hi: a_, b_ = P(x, hi + 34, z), P(x, lo - 34, z)
            L = np.linalg.norm(b_ - a_)
            if L > 30 and 508 < np.linalg.norm((a_ + b_) / 2) < 1085: fill(w, (a_ + b_) / 2, Z, W.unit(b_ - a_), (20, 20, L * 0.86), W.BLUE if i % 4 == 0 else BRIDGE, "and those are the crossed bits and there are six million rivets", 446, 1130)
    for x in [-900 + 1800 * i / 14 for i in range(1, 14)]:
        [fill(w, P(x, y, z), Z, UP, (15, 15, 88), BRIDGE, "and those are the strings that hold it up", 446, 1130) for z in (-250, 250) for y in range(-330, int(arch(x, 830, -80)) - 60, 98) if 508 < np.linalg.norm(P(x, y, z)) < 1085]
    # that is the road, and those are the engines, there are ninety-six, they are buffer to buffer
    for i in range(20): [fill(w, P((i - 9.5) * 100, -470, z), UP, X, (120, 18, 94), W.BLUE if (i + j) % 7 == 0 else BRIDGE if j % 2 else CITY, "that is the road and it went down as much as your finger", 446, 1130) for (j, z) in enumerate((-420, -290, -160, -30, 100, 230)) if 508 < np.linalg.norm(P((i - 9.5) * 100, -470, z)) < 1085]
    PE = "those are the engines and there are ninety-six of them"
    for (r, z) in enumerate((-400, -160)):
        for i in range(6):
            x = -760 + 304 * i + 40 * r; c = P(x, -430, z)
            if np.linalg.norm(P(x, -330, z)) < 512 or abs(x) > 800: continue
            [fill(w, c + X * (u_ - 1.5) * 52 + P(0, 74 + math.sin(v) * 40, math.cos(v) * 40), P(0, math.sin(v), math.cos(v)), X, (31, 12, 48), W.BLUE if u_ == 3 and v_ % 3 == 0 else ENGINE, PE, 446, 1130) for u_ in range(4) for v_ in range(7) for v in [math.tau * v_ / 7]]
            [fill(w, c + P(-126, 86, s_ * 34), Z, UP, (46, 14, 130), CITY if s_ > 0 else ENGINE, PE, 446, 1130) for s_ in (-1, 1)]; fill(w, c + P(-126, 160, 0), UP, X, (96, 14, 64), W.BLUE, PE, 446, 1130); [fill(w, c + P(66, 142 + 34 * g, 0), X, UP, (30 + 10 * g, 30 + 10 * g, 32), ENGINE if g == 0 else CITY, PE, 446, 1130) for g in range(2)]
            [disc(c + P(u_ * 56 - 30, 32, -56), -Z, 29, CITY, PE, 20, 10) for u_ in (-1.4, 0, 1.4)]
    for e in (-1, 1): [fill(w, P(e * 860, FY + 60 + 96 * m, z) + P(dx * 47, 0, 0), Z, UP, (90, 46, 91), W.BLUE if (m + dx) % 5 == 0 else CITY if (m % 2) else BRIDGE, "those are the towers and they do not do anything", 446, 1130) for m in range(7) for dx in (-1, 1) for z in (-200, 200) if np.linalg.norm(P(e * 900, FY + 60 + 96 * m, z)) < 1085]
    # that is the man on the horse, he was not invited, and that is the ribbon, and that is the man with the scissors
    PH = "that is the man on the horse and he was not invited"; c = P(-190, FY + 20, -690); f = X; ball(c + UP * 170, P(130, 56, 56), ENGINE, PH, 32, 14); [fill(w, c + X * dx + P((60 if dx > 0 else -40) * (m == 0) * 0.5, 40 + 66 * m, dz), Z, W.unit(P((0.4 if dx > 0 else -0.3) * (1 - m), 1, 0)), (26, 26, 60), ENGINE, PH, 446, 1130) for dx in (-90, 90) for dz in (-34, 34) for m in range(2)]; tube(w, [c + P(110, 200, 0), c + P(170, 280, 0), c + P(200, 330, 0)], [44, 34, 30], ENGINE, PH, 7, 48, lambda t, k: W.BLUE if k == 0 else ENGINE, th=11); ball(c + P(250, 318, 0), P(58, 28, 28), ENGINE, PH, 20, 12); [fill(w, c + P(-150 - 30 * g, 190 - 46 * g, 0), Z, W.unit(P(-0.5, -1, 0)), (24, 18, 48), W.BLUE, PH, 446, 1130) for g in range(3)]
    sit(w, c + UP * 226, f, CITY, 1.5, ((0.9, 1.0), (0.6, 2.4)), PH); hd(c + UP * 410, 42, f, W.BLUE, BRIDGE, PH, False); [fill(w, c + P(120 + 62 * g, 430 + 40 * g, -40), Z, W.unit(P(1, 0.62, 0)), (20, 12, 66), W.BLUE, PH, 446, 1130) for g in range(3)]
    for i in range(7): x = 170 + 62 * i; fill(w, P(x, FY + 190 - 34 * math.sin(math.pi * i / 6) - (90 if i == 0 else 0), -740 + 10 * i), -Z, W.unit(P(1, -0.3 * math.cos(math.pi * i / 6), 0)) if i else UP, (44, 12, 58), W.BLUE if i % 3 == 1 else CITY, "and that is the ribbon and it was meant to be for somebody else", 446, 1130)
    PS = "and that is the man with the scissors"; c = P(440, FY + 14, -640); f = W.unit(P(-0.8, 0, -0.4)); man(w, c, UP, f, CITY, 1.7, ((0.9, 1.2), (0.3, 2.0)), 0.0, part=PS); hd(c + UP * 333, 47, f, W.BLUE, ENGINE, PS, False); [fill(w, c + UP * (396 + 40 * g), UP, X, (92 if g == 0 else 62, 16 if g == 0 else 50, 92 if g == 0 else 62), ENGINE, PS, 446, 1130) for g in range(2)]

    floors.lay(w, "planks", FY - 6, "that is the harbour and there are boats coming to look", ENGINE, CITY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the engines and there are ninety-six of them", "that is the bridge and it is like a coat hanger", "that is the man on the horse and he was not invited")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bridge": eye([-60, 200, -1950], [0, 40, 0], 90),
    "engines": eye([-900, 0, -1700], [-200, -380, -300], 48),
    "horse": eye([60, -350, -1950], [80, -600, -700], 42),
}
PARTS = {"nucleus": "Gears", "membrane": "Kites", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Symphysodon", "Time", 4), ("FlyingFrog", "Space", 3), ("Waterscorpion", "Mass", 4), ("Shoebill", "Charge", 4), ("Spoonbill", "Space", 3))]
HIVES = []
