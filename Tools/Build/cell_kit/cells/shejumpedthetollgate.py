"""It is a horse and it is going over the gate.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shejumpedthetollgate"
SEED = 3314
NAME = "He Had to Be in Two Places Before the Shops Shut"
DESCRIPTION = "He had robbed somebody, and he said, I could not have done it, I was in York. And it is two hundred miles. So he had to go there. And he had a black mare, and she was called Bess, and there was nobody faster. And there were three men behind him the whole way with their pistols out. And there was a gate over the road where you have to pay, and it had got spikes on the top, and the man would not open it. And there was a donkey cart in front of it. And they went over the lot. And all night it was church bells, one town and then the next one. And he gave her a bit of beef to hold in her mouth, and he washed her in beer. And he got her across a river. And you could see the big church, it had three towers, and it was going to strike. And she lay down. And she was only a bit away. And he sat in the road with her head on his knee. And he got in there and he asked the mayor what time it was, so that he would remember. And that is all made up. Somebody else did the ride, and it was a different horse. The real one was a butcher and he stole sheep, and they caught him because he shot a chicken. And his old teacher knew his writing."
SUBJECT = "Dick Turpin the highwayman rides Black Bess from London to York, from Rookwood by Ainsworth: the black mare leaping the turnpike gate, three pursuers with pistols, York Minster at dawn"
ORIGIN = {
    "maker": "a farmer, who wanted a fast one",
    "today": "she is in the air",
    "needs": "somebody to hold his hat",
}
GATE, BESS, ROAD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    body = [P(-560, 420, 40), P(-430, 590, 10), P(-180, 660, -30), P(120, 680, -60), P(360, 640, -90), P(500, 640, -110)]      # and they went over the lot
    tube(w, body, [130, 168, 150, 156, 160, 110], BESS, "they went over the lot", 17, 56, lambda t, k: W.BLUE if k % 17 == 4 or (k + int(t * 30)) % 23 == 0 else BESS)
    tube(w, [P(440, 640, -100), P(590, 740, -130), P(700, 810, -170)], [124, 92, 66], BESS, "there was nobody faster", 12, 50, lambda t, k: W.BLUE if k % 6 == 0 else BESS)
    tube(w, [P(660, 830, -160), P(770, 760, -210), P(860, 660, -260)], [74, 60, 42], BESS, "there was nobody faster", 10, 46, lambda t, k: W.BLUE if t > 0.8 else BESS)
    for g in (-1, 1): fill(w, P(660, 900, -160 + 40 * g), P(0.3, 0, -1), UP + X * 0.3, (34, 18, 60), BESS, "there was nobody faster", 446, 1130); fill(w, P(770, 778, -210 + 66 * g), P(0, 0, g), X, (20, 16, 28), GATE, "there was nobody faster", 446, 1130)
    for m in range(9): p = P(640 - 40 * m, 890 - 26 * m, -140 + 6 * m); [fill(w, p + P(-20 - 34 * q, 20 + 14 * q, 20 * math.sin(m + q)), -Z, P(-1, 0.45, 0), (26, 16, 50), W.BLUE if (m + q) % 3 == 0 else ROAD, "there was nobody faster", 446, 1130) for q in range(3) if np.linalg.norm(p) < 1060]
    for m in range(9): t = m / 8; p = P(-640 - 260 * t, 470 + 50 * math.sin(t * 4) - 40 * t, 60); [fill(w, p + UP * 24 * q * (1 + t), -Z, P(-1, 0.6 * math.cos(t * 4), 0), (26, 16, 56), W.BLUE if (m + q) % 4 == 0 else ROAD, "they went over the lot", 446, 1130) for q in (-1, 0, 1)]
    for g, pts in ((-1, [P(420, 520, -170), P(600, 480, -260), P(660, 330, -300), P(560, 230, -330)]), (1, [P(420, 520, 10), P(640, 540, 10), P(760, 420, 10), P(690, 300, 0)])): tube(w, pts, [74, 52, 36, 34], BESS, "they went over the lot", 9, 46, lambda t, k: W.BLUE if t > 0.85 else BESS)
    for g, pts in ((-1, [P(-540, 380, -80), P(-690, 230, -160), P(-640, 60, -200), P(-800, -60, -220)]), (1, [P(-560, 400, 150), P(-740, 300, 190), P(-760, 120, 200), P(-900, 20, 200)])): tube(w, pts, [104, 66, 40, 34], BESS, "they went over the lot", 10, 46, lambda t, k: W.BLUE if t > 0.88 else BESS)
    c = P(150, 780, -60); sit(w, c - UP * 20, X, GATE, 1.35, ((1.5, 0.2), (0.9, 1.7)), "he had robbed somebody"); [fill(w, c + P(-60 - 46 * m, 190 - 26 * m + 14 * math.sin(m), 26 * q), UP + X * 0.4, X, (32, 13, 43), W.BLUE if m == 3 else ROAD, "he had robbed somebody", 446, 1130) for m in range(4) for q in (-1, 0, 1) if np.linalg.norm(c + P(-60 - 46 * m, 190 - 26 * m, 0)) < 1080]; fill(w, c + UP * 268, UP, X, (40, 13, 118), GATE, "he had robbed somebody", 446, 1130)
    for i in range(-10, 11):                                                  # there was a gate where you have to pay
        x = i * 68; [fill(w, P(x, -760 + 62 * r, -500), -Z, UP, (26, 24, 57), W.BLUE if r == 5 else GATE, "there was a gate where you have to pay", 446, 1130) for r in range(6) if np.linalg.norm(P(x, -760 + 62 * r, -500)) < 1095]; [fill(w, P(x, -386 + 34 * q, -500), -Z, UP, (24 - 9 * q, 18, 32), W.BLUE, "it had got spikes on the top", 446, 1130) for q in range(2) if np.linalg.norm(P(x, -386 + 34 * q, -500)) > 456]
    for y in (-720, -580, -450): [fill(w, P(i * 86, y, -534), -Z, X, (40, 26, 81), GATE if i % 3 else W.BLUE, "there was a gate where you have to pay", 446, 1130) for i in range(-8, 9) if np.linalg.norm(P(i * 86, y, -534)) < 1090]
    for g in (-1, 1): [fill(w, P(g * 760, -760 + 70 * r, -440), n, UP, (84, 24, 66), W.BLUE if r in (0, 6) else ROAD, "there was a gate where you have to pay", 446, 1130) for r in range(8) for n in (X, -X) if False]; [fill(w, P(g * 760 + 44 * nx, -740 + 70 * r, -440 + 44 * nz), P(nx, 0, nz), UP, (84, 24, 66), W.BLUE if r == 7 else GATE, "there was a gate where you have to pay", 446, 1130) for r in range(8) for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if np.linalg.norm(P(g * 760, -740 + 70 * r, -440)) < 1090]; ball(P(g * 760, -130, -440), 60, W.BLUE, "there was a gate where you have to pay", 30, 14, lambda q: GATE if abs(q[1]) < 0.2 else W.BLUE)
    for n in range(3):                                                        # there were three men behind him the whole way
        c = P(-560 - 40 * n, -830, -130 + 250 * n); f = W.unit(P(1, 0, -0.1)); beast(w, c, UP, f, (ROAD, GATE, ROAD)[n], 0.95, legs=92, neck=(82, 92), trim=W.BLUE, part="there were three men behind him"); sit(w, c + UP * 150, f, (GATE, ROAD, GATE)[n], 0.95, ((1.8, 0.6), (0.9, 0.4)), "there were three men behind him") if np.linalg.norm(c) < 1060 else None
    dk = P(170, -830, -160); beast(w, dk, UP, X, ROAD, 0.8, ears=78, trim=W.BLUE, part="there was a donkey cart in front of it"); [fill(w, dk + P(-250 + 0 * i + 50 * i, 110, 60 * j), UP, X, (56, 24, 47), W.BLUE if j == 0 else GATE, "there was a donkey cart in front of it", 446, 1130) for i in range(4) for j in (-1, 0, 1)]
    ym = P(640, -640, 330)                                                    # it had three towers and it was going to strike
    for x, z, hh in ((-110, -90, 9), (110, -90, 9), (0, 130, 11)): [fill(w, ym + P(x + 62 * nx, -160 + 58 * r, z + 62 * nz), P(nx, 0, nz), UP, (118, 22, 54), W.BLUE if r in (hh - 1, 4) else ROAD, "it had three towers", 446, 1130) for r in range(hh) for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 452 < np.linalg.norm(ym + P(x, -160 + 58 * r, z)) < 1095]; [fill(w, ym + P(x + 50 * a, -150 + 58 * hh, z + 50 * b), -Z, UP, (18, 18, 46), W.BLUE, "it had three towers", 446, 1130) for a in (-1, 1) for b in (-1, 1) if np.linalg.norm(ym + P(x, -150 + 58 * hh, z)) < 1080]
    for i in range(150): a = i * W.GOLDEN; r = 930 * math.sqrt((i + 0.5) / 150); p = P(math.cos(a) * r, -880 + 16 * math.sin(i * 1.7), math.sin(a) * r); fill(w, p, UP, X, (80, 22, 90), W.BLUE if i % 6 == 0 else GATE if abs(p[2]) > 480 and i % 2 else ROAD, "it is two hundred miles", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was nobody faster", "he had robbed somebody", "it had got spikes on the top", "there were three men behind him", "there was a donkey cart in front of it", "it had three towers", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "leap": eye([980, 620, -1100], [120, 420, 0], 86),
    "gate": eye([-560, -420, -1240], [-60, -500, 0], 84),
    "chase": eye([-1020, -240, 760], [-300, -420, 0], 90),
}
PARTS = {"nucleus": "Itisgreener", "membrane": "Wildwest", "cytoplasm": ("Nurseryfloor", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("SwordBill", "Mass", 4), ("Goose", "Time", 5), ("Spirobranchus", "Space", 4), ("Corgi", "Charge", 4))]
HIVES = []
