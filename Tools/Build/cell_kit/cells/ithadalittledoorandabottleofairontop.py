"""Breathe in. That's it. Good girl. Who is a good girl?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "ithadalittledoorandabottleofairontop"
SEED = 4034
NAME = "It Fell Off Its Perch and They Shut It In and Turned a Tap"
DESCRIPTION = "It is a cage and it is a very posh one, and there is a canary in it, and it is feeling poorly. And they went down the mine with a canary, because of the bad air, you cannot smell it and you cannot see it. And the bird was little and it got dizzy first. And when it fell off the perch you had to run. And that was good for you and it was not good for the canary. And somebody thought, that is not fair. And so he made a box, and it had got a round door with bars on it, and a glass front, and a bottle on the top like a little fire extinguisher. And when the bird went plop you shut the door and you turned the tap, and it was all good air in there. And it sat up. And it had a shake. And the men used to whistle to them. And they had names. And then they got a machine with a number on, and all the men were sad."
SUBJECT = "Canary resuscitator cage with oxygen cylinder, Siebe Gorman, John Scott Haldane, coal mine rescue"
ORIGIN = {
    "maker": "a canary, she is feeling a bit better",
    "today": "tweet, she said, but not a very big one",
    "needs": "a nice perch, and a whistle, and a day off",
}
CAGE, BIRD, COAL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the box, it has got a round door and it is shut, and there is a bottle of air on the top, and the core is the good air
    PC = "it was a posh box and it had got its own air in a bottle"; FY = -800; HX, HY, HZ = 560, 500, 430
    for e in (-1, 1):
        for g in (-1, 1): [fill(w, P(e * HX, y, g * HZ), P(e, 0, g) / 1.4142, UP, (64, 44, 83), W.BLUE if m % 4 == 0 else CAGE, PC, 446, 1130) for m in range(12) for y in [(m - 5.5) * 88]]
        for g in range(13): [fill(w, P((g - 6) * 88, e * (HY + 10), z), UP * e, X, (60, 44, 83), W.BLUE if g % 4 == 0 else CAGE, PC, 446, 1130) for z in (-HZ, HZ)]
        for g in range(9): [fill(w, P(s_ * HX, e * (HY + 10), (g - 4) * 88), UP * e, Z, (60, 44, 83), CAGE, PC, 446, 1130) for s_ in (-1, 1)]
        for g in range(9):
            for m in range(10): fill(w, P(e * (HX + 8), (m - 4.5) * 88, (g - 4) * 88), X * e, UP, (83, 11, 83), W.BLUE if (g + m) % 2 else CAGE, PC, 446, 1130) if (g + m) % 3 == 0 else None
    for i in range(12):
        for j_ in range(9): fill(w, P((i - 5.5) * 90, -HY - 18, (j_ - 4) * 90), UP, Z, (85, 14, 85), W.BLUE if (i + j_) % 4 == 0 else CAGE, PC, 446, 1130); fill(w, P((i - 5.5) * 90, HY + 18, (j_ - 4) * 90), UP, Z, (85, 14, 85), W.BLUE if (i + 2 * j_) % 5 == 0 else CAGE, PC, 446, 1130)
    k = 34; PD = "that is the little door and you had to shut it quick"
    for n in range(k): a = math.tau * n / k; [fill(w, P(math.cos(a) * r, math.sin(a) * r, -HZ - 10 - 20 * (r < 470)), W.unit(P(math.cos(a) * 0.3, math.sin(a) * 0.3, -1)), P(-math.sin(a), math.cos(a), 0), (46, 30, math.tau * r / k * 0.92), W.BLUE if n % 5 == 0 else CAGE, PD, 446, 1130) for r in (470, 416)]
    for i in range(-3, 4): x = i * 112; h_ = math.sqrt(max(0, 390 ** 2 - x * x)); m_ = max(1, int(2 * h_ // 86)); [fill(w, P(x, (m - (m_ - 1) / 2) * 86, -HZ - 40), -Z, UP, (15, 15, 80), W.BLUE if m % 3 == 0 else CAGE, PD, 446, 1130) for m in range(m_)]
    # that is the bottle, and there is a tap on it, and it goes psss
    PB = "and that is the bottle and he turned the tap"; tube(w, [P(-420, 660, -60), P(-300, 660, -60), P(180, 660, -60), P(300, 660, -60)], [70, 112, 112, 60], BIRD, PB, 13, 82, lambda t, k: W.BLUE if k in (1, 5) else BIRD, th=14); tube(w, [P(330, 660, -60), P(420, 660, -60), P(440, 560, -60)], [30, 28, 24], COAL, PB, 7, 50, th=12); [fill(w, P(400 + math.cos(b) * 56, 730, -60 + math.sin(b) * 56), UP, P(-math.sin(b), 0, math.cos(b)), (24, 18, 54), COAL if n % 2 else W.BLUE, PB, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    # that is her, she is on her perch, in the door, and she has got her beak open, and she is yellow
    PH = "she sat up and she had a shake and they all whistled"; B = P(-330, -330, -640)
    ball(B, P(110, 130, 104), BIRD, PH, 88, 14, lambda d: W.BLUE if d[1] < -0.55 and d[2] < 0 else BIRD); H = B + P(40, 170, -30); ball(H, P(78, 74, 76), BIRD, PH, 50, 13); [ball(H + P(e * 44 + 20, 16, -58), P(16, 17, 13), COAL, PH, 11, 11) for e in (-1, 1)]; [fill(w, H + P(40 + 20 * g, -8 + 14 * g * s_, -92 - 14 * g), W.unit(P(0, s_, -0.3)), W.unit(P(0.5, 0.35 * s_, -1)), (34 - 12 * g, 14, 44), W.BLUE, PH, 446, 1130) for g in range(2) for s_ in (-1, 1)]
    [fill(w, B + P(e * 112, 10 - 46 * g, 30 + 34 * g), W.unit(P(e, 0.1, 0)), W.unit(P(0.1 * e, -0.75, 0.6)), (74 - 8 * g, 14, 90), W.BLUE if g == 1 else BIRD, PH, 446, 1130) for e in (-1, 1) for g in range(3)]; [fill(w, B + P(0, -110 - 60 * g, 110 + 34 * g), W.unit(P(0, 0.4, 1)), W.unit(P(0.1 * (g % 2), -1, 0.4)), (66, 13, 74), W.BLUE if g == 2 else BIRD, PH, 446, 1130) for g in range(3)]
    tube(w, [P(-640, -480, -640), P(-330, -480, -640), P(0, -480, -640)], [15, 15, 15], CAGE, PH, 6, 70, th=11); [fill(w, B + P(e * 36, -140, -20), W.unit(P(0, 0, -1)), UP, (14, 13, 42), COAL, PH, 446, 1130) for e in (-1, 1)]
    # and those are the men, they have got lamps on their heads, and it is all black, it is the mine
    PM = "the men had got names for them and they whistled on the way"
    for (x, z, k_) in ((330, -700, 1.9), (650, -430, 1.75), (-690, -380, 1.75), (700, 120, 1.6)): c = P(x, FY + 12, z); f = W.unit(P(-0.8 * np.sign(x), 0, -0.35)); man(w, c, UP, f, COAL, k_, ((0.7, 1.7), (0.2, 0.3)), 0.1, part=PM); h = c + UP * k_ * 196; hd(h, 27 * k_, W.unit(f + UP * 0.3), W.BLUE, COAL, PM, False); [fill(w, h + UP * (24 + 16 * g) * k_ / 1.6, UP, f, ((66 - 20 * g) * k_ / 1.6, 15, (76 - 24 * g) * k_ / 1.6), CAGE, PM, 446, 1130) for g in range(2)]; ball(h + UP * 34 * k_ / 1.6 + f * 44, P(18, 18, 14), W.BLUE, PM, 11, 11)
    for i in range(23):
        a = math.radians(-22 + 224 * i / 22)
        for m in range(11):
            y = FY + 40 + 92 * m; R = 900 - 50 * math.sin(1.9 * i) - 40 * math.cos(2.3 * m + i); q = P(math.cos(a) * R, y, math.sin(a) * R); n_ = W.unit(P(-math.cos(a) + 0.4 * math.sin(3 * i + m), 0.35 * math.cos(2 * m + i), -math.sin(a) + 0.3 * math.sin(m)))
            if np.linalg.norm(q) < 1070: fill(w, q, n_, W.unit(UP - n_ * n_[1]), (108, 13, 82), W.BLUE if (3 * i + 5 * m) % 23 == 0 else COAL if (i + m) % 5 else CAGE, "it is all coal and you can not smell the bad air", 446, 1130)

    floors.lay(w, "steps", FY - 6, "that is the floor of the mine and there is a rail on it", BIRD, COAL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was a posh box and it had got its own air in a bottle", "she sat up and she had a shake and they all whistled", "the men had got names for them and they whistled on the way")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "box": eye([-200, 160, -1950], [0, 40, 0], 84),
    "canary": eye([-500, -250, -1850], [-310, -260, -640], 34),
    "miners": eye([200, -300, -1950], [420, -600, -560], 42),
}
PARTS = {"nucleus": "Molecule", "membrane": "Signals", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Monstera", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Space", 4), ("Dryocopus", "Mass", 4), ("Earwig", "Time", 4), ("Tapirus", "Charge", 2), ("WeaverBird", "Charge", 4))]
HIVES = []
