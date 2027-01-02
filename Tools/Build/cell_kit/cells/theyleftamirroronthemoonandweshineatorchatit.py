"""Hold the torch still. Stiller. Now wait two and a half seconds.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theyleftamirroronthemoonandweshineatorchatit"
SEED = 4348
NAME = "It Is Going Away and It Is as Quick as Your Fingernails"
DESCRIPTION = "And they left some boots up there and they left a flag. And they left a tray of mirrors. And they are not flat ones, they are corners, a hundred little corners. And if you throw a ball at a corner it comes back to you, and it does not matter how you throw it. And so there is a man on a mountain with a big green torch. And he points it at the tray. And by the time it gets there it is as wide as a town. And it is only a tray. And off it goes, and he has a sip of his tea. And it comes back! And it is only one bit of light, it is only one, out of a number that goes off the page. And it lands in his telescope. And he says, there you are. And he looks at the clock and it was two seconds and a half. And he does it every night. And because of that he knows how far it is to a finger. And he knows that it is going away. It is only as much as your nails grow. And nobody has said anything to it. And the people who put it there have all gone home, and most of them are dead now, and it still answers."
SUBJECT = "Lunar laser ranging, the retroreflector tray left on the Moon in 1969, green laser from a mountain, the Moon recedes as fast as fingernails grow"
ORIGIN = {
    "maker": "some people who have all gone home",
    "today": "a big green torch",
    "needs": "a hundred little corners",
}
TRAY, TORCH, DUSTM = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the tray and those are the corners, and the core is the one bit of light and it is coming back
    FY = -800; PT_ = "that is the tray that they left"; PC = "and those are the corners and it always comes back"
    for i in range(-4, 5):
        for j_ in range(-3, 5):
            x, y = i * 184, j_ * 176 - 20
            if math.hypot(x, y) < 545 or abs(x) > 760 or y > 740 or y < -600: continue
            [fill(w, P(x, y, 10) + P(math.cos(b), math.sin(b), 0) * 62, W.unit(P(-math.cos(b) * 0.7, -math.sin(b) * 0.7, -0.75)), P(-math.sin(b), math.cos(b), 0), (52, 15, 64), (W.BLUE, TRAY, TORCH)[m % 3], PC, 446, 1130) for m in range(6) for b in [math.tau * m / 6]]; fill(w, P(x, y, 44), P(0, 0, -1), UP, (54, 14, 54), W.BLUE, PC, 446, 1130)
    for i in range(-11, 12): [fill(w, P(i * 76, y, 20), P(0, 0, -1), X, (54, 30, 73), W.BLUE if i % 5 == 0 else DUSTM, PT_, 446, 1130) for y in (-650, 800) if math.hypot(i * 76, y) < 1080]
    for j_ in range(-8, 11): [fill(w, P(e * 860, j_ * 72 + 40, 20), P(0, 0, -1), UP, (54, 30, 69), W.BLUE if j_ % 5 == 0 else DUSTM, PT_, 446, 1130) for e in (-1, 1) if math.hypot(860, j_ * 72 + 40) < 1080 and -630 < j_ * 72 + 40 < 770]
    # that is the torch and that is it going up, and that is the one bit coming back
    PB = "that is the green light and it is going up there"; a, b = P(-620, FY + 170, -470), P(-330, 380, -330); d = W.unit(b - a); L = np.linalg.norm(b - a); s_ = W.unit(np.cross(d, Z)); [fill(w, a + d * (130 + 66 * m) + s_ * h * (30 + 4 * m), P(0, 0, -1), d, (27 + 4 * m, 40, 62), W.BLUE if m % 5 == 0 else TORCH, PB, 446, 1130) for m in range(13) for h in (-1, 0, 1) if np.linalg.norm(a + d * (130 + 66 * m)) > 520]
    PQ = "and that is the big torch"; [fill(w, a + d * (20 + 60 * m) + (s_ * math.cos(b_) + np.cross(d, s_) * math.sin(b_)) * (50 + 12 * m), s_ * math.cos(b_) + np.cross(d, s_) * math.sin(b_), d, (46 + 10 * m, 14, 56), W.BLUE if q % 4 == 0 else DUSTM, PQ, 446, 1130) for m in range(2) for q in range(7) for b_ in [math.tau * q / 7]]
    [ball(P(420 - 36 * m, 300 - 170 * m, -420 - 60 * m), P(25, 25, 25), W.BLUE if m % 2 else TORCH, "and that is the one that came back", 17, 12, None, None) for m in range(6)]
    # that is the man with his tea, and those are the boots and that is the flag
    PM = "that is the man and he has a sip of his tea"; c = P(170, FY + 14, -770); f = W.unit(P(-0.6, 0.7, 0.4)); spin(c, [(0, 122), (160, 88), (270, 62), (302, 32)], PM, lambda m, a, i: W.BLUE if i % 5 == 0 else TRAY, 40, 12); hd(c + UP * 360, 55, f, W.BLUE, DUSTM, PM); q = c + P(-150, 230, -20); spin(q, [(0, 34), (76, 46)], "and that is his tea", lambda m, a, i: W.BLUE if i % 3 == 0 else TORCH, 30, 12); rod(c + P(-60, 220, -20), q + P(54, 40, 0), 18, TRAY, PM, 34)
    PF = "and that is the flag"; c = P(500, FY + 14, -540); rod(c, c + UP * 420, 16, DUSTM, PF, 60); [fill(w, c + P(46 + 60 * i, 390 - 52 * m, 10 * math.sin(i * 1.6)), P(0, 0, -1), X, (48, 13, 56), (W.BLUE if (i + m) % 2 else TRAY) if i < 2 and m < 2 else (TORCH if m % 2 else W.BLUE), PF, 446, 1130) for i in range(4) for m in range(4)]
    PO = "those are the stones and nobody has moved them"; PZ = "and those are the boots and there is nobody in them"
    [(ball(P(x, FY + 40, z), P(40, 28, 74), DUSTM, PZ, 25, 12, None, None), spin(P(x, FY + 50, z + 34), [(0, 38), (96, 38)], PZ, lambda m, a, i: W.BLUE if i % 3 == 0 else DUSTM, 32, 12)) for x, z in ((-190, -720), (-80, -760))]
    for g in range(10): a = math.radians(0 + 20 * g); o = P(math.cos(a), 0, math.sin(a)); r = 70 + 40 * (g * 0.7549 % 1); rows(o * 810 + UP * (FY + r * 0.7), P(r * 1.2, r * 0.9, r), 40, 13, PO, lambda q, r_, i, g=g: W.BLUE if (r_ + i) % 5 == 0 else (DUSTM, TRAY)[g % 2])

    floors.lay(w, "stones", FY - 6, "and that is the Moon and it is all dust", TRAY, TORCH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the one that came back", "that is the green light and it is going up there", "and that is his tea", "and those are the boots and there is nobody in them", "and that is the flag", "and that is the big torch")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tray": eye([-60, 160, -1950], [0, 60, 0], 98),
    "boots": eye([0, -330, -1850], [0, -580, -690], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Dice", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ankylosaur", "Space", 2), ("Stegosaur", "Charge", 2), ("Llama", "Space", 2), ("Weta", "Mass", 4), ("Diplodocus", "Space", 2))]
HIVES = []
