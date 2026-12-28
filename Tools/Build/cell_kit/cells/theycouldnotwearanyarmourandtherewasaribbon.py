"""Sir. SIR. You will have to leave that at the door.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theycouldnotwearanyarmourandtherewasaribbon"
SEED = 4171
NAME = "Clank Clank Clank and Everybody Pretended Not to Hear"
DESCRIPTION = "It is the parliament, and there is a row of pegs, and on every peg there is a bit of pink ribbon, and it is for your sword. And there is a man coming in and he goes, clank. And seven hundred years ago there was a king, and all his friends used to come to the meetings in their armour, and they brought their men with them, and if they did not like what you said they stood up, all shiny. And so he made a law. And it says, no armour. And nobody has ever rubbed it out. And so you still can not. And there are two red lines on the carpet, and they are two swords apart, and you must not put your toe over it when you are cross. And so nobody can poke anybody. And they have not got any swords. And the ribbons are still there, and somebody irons them, and a lady hung her umbrella on hers. And there was one man, he thought, what if it is under my jumper. And he sat down. And it was like some saucepans. And the speaker said, order. And he stood up, and he said, I agree, and his visor fell down. And then he could not vote, because he did not fit in the door. And there is a helmet in lost property. And it has been there since 1313. And it has got a mouse in it, and it is on the committee."
SUBJECT = "Statute Forbidding Bearing of Armour 1313, Westminster cloakroom sword ribbons, sword lines on the carpet"
ORIGIN = {
    "maker": "the one who is in there, and he is keeping quiet",
    "today": "clank, order, clank, sorry, clank, squeak",
    "needs": "a tin of oil",
}
CARPET, ARMOUR, RIBBON = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the armour, it is as big as the parliament, the core is where his tummy is, and that is the helmet
    FY = -800; PA = "that is the suit of armour and it says it is a jumper"
    for r in range(11):
        y = -440 + 84 * r; R = 540 + 50 * math.sin(math.pi * r / 10) if r < 9 else 500; n = 32
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            if (math.sin(a) < -0.3 and -380 < y < 400 and abs(math.cos(a)) < 0.8) or np.linalg.norm(P(R, y, 0)) < 512: continue
            fill(w, P(math.cos(a) * R, y, math.sin(a) * R * 0.98), W.unit(P(math.cos(a), 0.2, math.sin(a))), UP, (math.tau * R / n * 0.92, 15, 80), W.BLUE if r in (0, 5) else ARMOUR, PA, 446, 1130)
    PH = "that is his helmet and it fell down when he said I agree"
    for g in range(6):
        y = 560 + 70 * g; R = 210 if g < 4 else (170, 96)[g - 4]
        for i in range(14): a = math.tau * i / 14; fill(w, P(math.cos(a) * R, y, math.sin(a) * R - 20), W.unit(P(math.cos(a), 0.2 if g > 3 else 0, math.sin(a))), UP, (math.tau * R / 14 * 0.9, 16, 66), W.BLUE if g == 2 and math.sin(a) < 0.2 and i % 2 else CARPET if g == 2 and math.sin(a) < 0.2 else ARMOUR, PH, 446, 1130)
    [fill(w, P(0, 950 + 24 * math.sin(g), 60 * g - 70), X, W.unit(P(0, 0.5, 1)), (44, 20, 62), RIBBON if g % 2 else W.BLUE, "and that is his feather", 446, 1130) for g in range(5) if np.linalg.norm(P(0, 960, 60 * g - 70)) < 1088]
    for e in (-1, 1):
        ball(P(e * 660, 470, 0), P(160, 140, 160), ARMOUR, "and those are his arms and they go clank", 44, 14); tube(w, [P(e * 760, 320, -20), P(e * 830, 80, -40), P(e * 800, -160, -90), P(e * 690, -330, -180)], [96, 92, 88, 80], ARMOUR, "and those are his arms and they go clank", 9, 84, lambda t, k: W.BLUE if int(t * 9) % 4 == 3 else ARMOUR, th=14)
    # those are the pegs, they go all the way round, every one has got a ribbon, and those are the two red lines
    PR = "that is a ribbon and it is for your sword"
    for i in range(26):
        a = math.radians(360 * i / 26 + 4); b0 = P(math.cos(a), 0, math.sin(a)); s_ = P(-math.sin(a), 0, math.cos(a)); c = b0 * 860 + UP * (FY + 40)
        if abs(math.cos(a)) < 0.3 and math.sin(a) < 0: continue
        [fill(w, c + UP * 74 * g, b0, UP, (44, 26, 70), W.BLUE if g == 2 else CARPET, "those are the pegs", 446, 1130) for g in range(4)]; [fill(w, c - b0 * 40 + UP * (190 - 44 * g) + s_ * e * (16 + 14 * g), b0, W.unit(UP + s_ * e * 0.5 * (1 if g else -1)), (28, 11, 48), RIBBON, PR, 446, 1130) for g in range(3) for e in (-1, 1)]
    for x in (-150, 150): [fill(w, P(x, FY + 26, -780 + 88 * g), UP, Z, (40, 18, 82), RIBBON, "that is the line and you must not put your toe over", 446, 1130) for g in range(18) if np.linalg.norm(P(x, FY, -780 + 88 * g)) < 1088]
    PM = "those are the ones who are cross and they are two swords apart"
    for i in range(12):
        s_ = -1 if i % 2 else 1; z = -760 + 110 * (i // 2); c = P(s_ * (250 + 16 * (i // 2)), FY + 14, z); f = P(-s_, 0, 0); C = CARPET if s_ < 0 else RIBBON; man(w, c, UP, f, C, 1.45, ((0.9, 1.7), (0.4, 0.4)), 0.0, part=PM); ball(c + UP * 304, P(36, 42, 36), W.BLUE, PM, 21, 12)
    PS = "that is the speaker and he can hear some saucepans"; c = P(0, FY + 14, -420 - 200); f = P(0, 0, -1); sit(w, c + UP * 60, f, CARPET, 1.9, ((0.9, 1.2), (0.8, 0.9)), PS); hd(c + UP * 300, 48, f, W.BLUE, W.BLUE, PS, True)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 17 == 0 else CARPET if (i + j_) % 2 else RIBBON if i % 3 == 0 else CARPET, "that is the carpet", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is a ribbon and it is for your sword", "that is the speaker and he can hear some saucepans", "those are the ones who are cross and they are two swords apart", "that is his helmet and it fell down when he said I agree")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "armour": eye([-60, 160, -1950], [0, 40, 0], 92),
    "helmet": eye([-300, 900, -1500], [0, 720, 0], 46),
    "floor": eye([0, 0, -1950], [0, -640, -600], 54),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Tracery", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Moth", "Space", 2))]
HIVES = []
