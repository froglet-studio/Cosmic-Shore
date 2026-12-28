"""Do not try this one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewenttobedinthedarkforthreedays"
SEED = 3838
NAME = "He Put It Round the Back to See What Colour It Would Go"
DESCRIPTION = "It is an eye and there is something behind it, and it is a very big needle. Isaac Newton. It was in about 1665, and he was twenty two, and he was at Cambridge, and he wanted to know if colours were outside or if they were in your head. So he got a bodkin. It is a sort of a needle for laces and it is not very sharp. And he put it in between his eye and the bone, as far round the back as he could get it. And he pressed. And there were circles. There were white ones and dark ones and coloured ones, and if he kept rubbing they were very plain, and if he stopped they went. And he wrote it down, and he did a drawing of it, with letters, and it has got his eye, and it has got his hand, and he looks all right about it. And before that he had looked at the sun in a mirror, for as long as he could, to see what that did. And what it did was that everything was the sun. He looked at a wall and there was the sun on it. So he shut himself up in the dark for three days, and he tried to think about something else. And it went off. And nobody had told him to do any of it. And then he bought a bit of glass at a fair, and he put it in the window, and it was a lot easier."
SUBJECT = "isaac newton's bodkin experiment, pressing behind his own eyeball to see coloured circles, laboratory notebook"
ORIGIN = {
    "maker": "a young man at Cambridge who wanted to know where colours are",
    "today": "there are some circles, and they go when he stops",
    "needs": "somebody to tell him not to",
}
LID, RINGS, NEEDLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def on(x_, y_, R): return W.unit(P(math.sin(x_) * math.cos(y_), math.sin(y_), -math.cos(x_) * math.cos(y_))) * R
    # it is an eye, and those are the circles, and they were very plain
    for r in range(9):
        th = 0.20 + 0.135 * r; R = 470 + 5 * r; k = max(8, round(math.tau * R * math.sin(th) / 56)); C = (W.BLUE, RINGS, RINGS, LID, RINGS, NEEDLE, RINGS, W.BLUE, RINGS)[r]
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), -math.cos(th)) * R
            if abs(q[1]) > 330: continue
            fill(w, q, W.unit(q), P(-math.sin(a), math.cos(a), 0), (R * 0.135 * 0.72, 17, math.tau * R * math.sin(th) / k * 0.9), C, "there were circles", 446, 1130)
    # the lids, and there are lashes on them
    for e in (-1, 1):
        for r in range(5):
            for i in range(25):
                u = (i - 12) / 12; x_ = u * 1.12; y0 = e * (0.60 * (1 - abs(u) ** 2.2) + 0.02 + 0.13 * r); q = on(x_, y0 * 1.0, 500 + 22 * r); n = W.unit(q); t_ = W.unit(on(x_ + 0.02, e * (0.60 * (1 - abs((u + 0.018)) ** 2.2) + 0.02 + 0.13 * r), 500 + 22 * r) - q)
                fill(w, q, n, t_, (60, 24 if r == 0 else 13, 500 * 1.12 / 12 * 1.06 * max(math.cos(y0), 0.5)), W.BLUE if r == 0 and i % 3 == 0 else LID, "he put it in between his eye and the bone", 446, 1130)
                if r == 0 and i % 2 == 0 and abs(u) < 0.95: L = 150 if e > 0 else 84; tube(w, [q + n * 14, q + n * L * 0.6 + UP * e * L * 0.25, q + n * L * 0.8 + UP * e * L * 0.8], [13, 11, 7], LID, "he put it in between his eye and the bone", 4, 40)
    for i in range(17): u = (i - 8) / 8; [fill(w, P(u * 540, 700 + 60 * (1 - u * u) + 38 * j_ - 60 * abs(u - 0.15), -330 + 120 * u * u), W.unit(P(0.3 * u, 0.4, -1)), W.unit(P(0.75 + 0 * u, 0.62 - 0.4 * u, 0)), (30, 20, 74), W.BLUE if (i + j_) % 6 == 0 else NEEDLE, "he looks all right about it", 446, 1130) for j_ in range(3)]
    # this is the bodkin, and it goes in at the side and it goes round the back
    pts = [P(1090, -230, -300), P(900, -190, -230), P(720, -150, -130), P(590, -110, 10), P(520, -80, 170), P(400, -60, 330), P(250, -40, 440), P(90, -30, 500)]
    tube(w, pts, [40, 40, 38, 35, 31, 27, 22, 14], NEEDLE, "it was a needle for laces and it was not very sharp", 7, 46, lambda t, k: W.BLUE if k % 5 == 0 else NEEDLE)
    # it is his own hand
    h0 = P(950, -260, -330)
    for i in range(4): q = P(990 - 62 * i, -214 + 12 * i, -276 + 22 * i); tube(w, [q + P(30, -120, 60), q + P(-8, -70, -76), q + P(-20, 10, -84), q + P(-10, 66, -20)], [31, 29, 27, 23], LID, "and he did it with his own hand", 7, 34, lambda t, k: W.BLUE if t > 0.88 else LID)
    tube(w, [P(850, -650, -60), P(900, -520, -130), P(930, -390, -210)], [84, 76, 80], LID, "and he did it with his own hand", 10, 52, lambda t, k: W.BLUE if t < 0.2 else LID)
    # he is in the dark for three days, and then he has got a bit of glass from the fair
    FY = -800
    for r in range(6):
        R = 86 + 112 * r; k = max(8, round(math.tau * R / 112))
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, FY, math.sin(a) * R - 160); (fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (106, 9, math.tau * R / k * 0.93), W.BLUE if (n + 2 * r) % 6 == 0 else NEEDLE, "he shut himself up in the dark", 446, 1130) if np.linalg.norm(q) < 1120 else None)
    for i in range(6): [fill(w, P(330 + 44 * i, FY + 54, -590 + 58 * j_), UP, X, (54, 22, 41), W.BLUE if i in (0, 1) else RINGS if (i + j_) % 2 else LID, "he shut himself up in the dark", 446, 1130) for j_ in range(3)]
    man(w, P(570, FY + 84, -532), W.unit(P(-1, 0.16, 0)), UP, LID, 1.0, ((1.2, 0.3), (0.5, 0.2)), 0.1, part="he shut himself up in the dark"); hd(P(370, FY + 118, -532), 32, W.unit(P(0.2, 1, -0.3)), W.BLUE, W.BLUE, "he shut himself up in the dark", True); [fill(w, P(b_[0], FY + 100 + 34 * m, b_[1]), UP, X, (22, 31, 22), NEEDLE, "he shut himself up in the dark", 446, 1130) for b_ in ((312, -600), (312, -460)) for m in range(2)]
    G = P(-130, FY + 130, -560); [[fill(w, G + W.unit(P(math.cos(b), 0, math.sin(b))) * 34 + UP * (44 * j_), W.unit(P(math.cos(b), 0, math.sin(b))), UP, (98, 13, 41), W.BLUE, "he put it in the window", 446, 1130) for j_ in (-1, 0, 1)] for b in (math.pi / 6, math.pi * 5 / 6, math.pi * 1.5)]; rod(G - UP * 74, G - UP * 122, 24, LID, "he put it in the window", 40)
    rod(P(-560, FY + 360, -500), G + P(-52, 30, 8), 17, W.BLUE, "he put it in the window", 56)
    for j_ in range(5):
        d = W.unit(P(1, -0.05 + 0.13 * (j_ - 2), -0.06 * j_)); [fill(w, G + P(60, 0, -10) + d * (30 + 62 * i) + UP * (j_ - 2) * (9 + 7 * i), W.unit(P(0, 0.2, -1)), d, (17 + 4 * i, 9, 57), (LID, NEEDLE, W.BLUE, RINGS, LID)[j_], "it was a lot easier", 446, 1130) for i in range(5)]
    c = P(-330, FY + 6, -560); man(w, c, UP, W.unit(P(1, 0, -0.35)), LID, 1.35, ((1.5, 1.6), (1.2, 1.4)), 0.2, part="nobody had told him to do any of it"); hd(c + UP * 265, 40, W.unit(P(1, 0, -0.35)), W.BLUE, RINGS, "nobody had told him to do any of it", True)
    for i in range(4): [fill(w, P(-620 + 6 * i, FY + 160 + 74 * i, -470 + 70 * j_), W.unit(P(1, 0, -0.5)), UP, (66, 14, 70), RINGS if j_ != 1 or i != 3 else W.BLUE, "he put it in the window", 446, 1130) for j_ in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was a needle for laces and it was not very sharp", "and he did it with his own hand", "there were circles", "he put it in between his eye and the bone", "nobody had told him to do any of it", "he put it in the window", "it was a lot easier")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "eye": eye([250, -60, -1750], [120, -40, 0], 58),
    "needle": eye([1500, -100, -1000], [500, -120, 0], 48),
    "window": eye([-150, -380, -1650], [-60, -680, -560], 46),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Planets", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiralAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Space", 4), ("AntLion", "Time", 4), ("Warthog", "Mass", 4), ("DesertLocust", "Charge", 4), ("Solifuge", "Charge", 4))]
HIVES = []
