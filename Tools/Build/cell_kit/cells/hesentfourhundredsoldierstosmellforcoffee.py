"""SNIFF. It is number twelve. They are having it with cake.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hesentfourhundredsoldierstosmellforcoffee"
SEED = 4081
NAME = "You Had to Drink Beer and the Old Ladies Hid the Pot"
DESCRIPTION = "It is a nose, and it has got a soldier on it, and he is sniffing. And there was a king and he wanted everybody to drink beer. Because he had beer when he was a boy, and his daddy did, and all the soldiers did, and coffee cost a lot of money and it came from somebody else. And so he said that nobody could cook it. And only posh people were allowed. And so everybody did it in secret, in the cellar, with a blanket over the window. But you can not hide the smell. And so he had four hundred soldiers and they had all got hurt in the war and they had not got any work. And he said, you are the sniffers. And they went up and down the street with their noses up. And if they smelled it they could come right into your house, and look in the bed, and look in the teapot, and you had to pay. And everybody hated them. And people had carrots instead, burned ones, and acorns. And there was a picture and somebody hung it up, and it was the king and he was grinding coffee. And the king said, hang it lower, they can not see it up there."
SUBJECT = "Kaffeeriecher, coffee sniffers of Frederick the Great, Prussia 1781, coffee roasting ban"
ORIGIN = {
    "maker": "the coffee, it is under a blanket, it is quite hot",
    "today": "sniff, sniff, no, that is a horse, sniff, THAT",
    "needs": "a carrot that tastes of coffee, or a cold",
}
NOSE, SOLDIER, KING = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the nose, it is as big as a house, the core is right at the top where the smell goes, and it is coming down the street
    PN = "that is the nose and it is going down the street"; FY = -800
    for (j, d) in enumerate(W.fibonacci(360)):
        c_ = P(0, 0, 0); sx = 1.0 + 0.32 * max(0, -d[1]); q = d * P(560 * sx, 640, 600)
        if (d[2] < -0.35 and abs(d[0]) < 0.55 and -0.45 < d[1] < 0.55): continue
        if 505 < np.linalg.norm(q) < 1085: n_ = W.unit(d / P(560, 640, 600)); fill(w, q, n_, W.tangent_pair(n_)[1], (88, 13, 88), W.BLUE if j % 13 == 0 else NOSE, PN, 446, 1130)
    for e in (-1, 1):
        c = P(e * 590, -440, -190); [fill(w, q, W.unit(d), W.tangent_pair(d)[1], (72, 14, 72), W.BLUE if j % 11 == 0 else NOSE, "and those are the holes and he has got a hair", 446, 1130) for (j, d) in enumerate(W.fibonacci(90)) for q in [c + d * P(215, 180, 235)] if not (d[1] < -0.45) and 508 < np.linalg.norm(q) < 1085]; disc(c + P(0, -110, 0), -UP, 110, KING, "and those are the holes and he has got a hair", 32, 13, lambda t: W.BLUE if t > 0.8 else KING)
        ball(P(e * 330, 610, -340), P(112, 70, 60), W.BLUE, PN, 34, 14); ball(P(e * 330, 596, -396), P(34, 34, 18), KING, PN, 12, 11); [fill(w, P(e * (240 + 62 * g), 720 - 12 * (g - 1.5) ** 2, -330), W.unit(P(0, 0.4, -1)), W.unit(P(1, -0.12 * e * (g - 1.5), 0)), (34, 26, 57), SOLDIER, PN, 446, 1130) for g in range(4)]
    # that is the smell, it is coming out of the cellar, it is curly, and that is the pot, the old ladies have got it
    PS = "that is the smell and you can not hide it"
    for i in range(4):
        pts = [P(-560 + 40 * i + 70 * math.sin(1.1 * g + 1.6 * i), -600 + 130 * g, -560 - 30 * i + 70 * math.cos(1.1 * g + i) + 24 * g) for g in range(5)]; [fill(w, (pts[g] + pts[g + 1]) / 2, W.unit(np.cross(pts[g + 1] - pts[g], Z) + P(0, 0, 0.01)), W.unit(pts[g + 1] - pts[g]), (52 - 7 * g, 10, 116), W.BLUE if (g + i) % 3 == 0 else KING, PS, 446, 1130) for g in range(4) if 520 < np.linalg.norm((pts[g] + pts[g + 1]) / 2) < 1080]
    PO = "those are the old ladies and they are hiding the pot"; c = P(-300, FY + 76, -590); ball(c, P(74, 66, 74), KING, PO, 27, 14); [fill(w, c + UP * (74 + 20 * g), UP, X, (70 - 34 * g, 16, 70 - 34 * g), W.BLUE if g else KING, PO, 446, 1130) for g in range(2)]; tube(w, [c + P(-60, 0, 0), c + P(-116, 30, 0), c + P(-128, 76, 0)], [18, 14, 11], KING, PO, 5, 44, lambda t, k: KING, th=9)
    for e in (-1, 1): q = P(-300 + e * 160, FY + 28, -540 + 20 * e); f = W.unit(P(-e * 0.7, 0, -0.7)); sit(w, q, f, SOLDIER, 1.6, ((0.9, 0.9), (0.9, 0.9)), PO); hd(q + UP * 196, 43, f, W.BLUE, NOSE, PO, True)
    # and those are the soldiers, there are four hundred, they have got their noses up, one has got a wooden leg
    PM = "those are the sniffers and they have all got their noses up"
    for (i, (x, z)) in enumerate(((130, -800), (330, -740), (520, -640), (690, -480), (780, -280))):
        c = P(x, FY + 14, z); f = W.unit(P(-0.7, 0, -0.55)); man(w, c, UP, f, SOLDIER, 1.6, ((0.2, 0.3), (0.2, 0.3)), 0.45, part=PM); h = c + UP * 314; t_ = W.unit(f + UP * 0.6); hd(h, 44, t_, W.BLUE, SOLDIER, PM, False); [fill(w, h + t_ * (58 + 26 * g), W.unit(np.cross(t_, P(-f[2], 0, f[0]))), t_, (26 - 8 * g, 24 - 8 * g, 24), NOSE, PM, 446, 1130) for g in range(2)]; [fill(w, h + UP * (46 + 38 * g) - f * 8 + W.unit(P(-f[2], 0, f[0])) * u_ * 24, f, UP, (44, 40, 36), KING if g else W.BLUE, PM, 446, 1130) for g in range(3) for u_ in (-1, 1)]

    for i in range(7):
        a = math.radians(30 + (150 - (30)) * i / max(1, 7 - 1)); c = P(math.cos(a) * 880, FY + 10, math.sin(a) * 880); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (KING, SOLDIER)[i % len((KING, SOLDIER))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="nobody has got any coffee, no, it is carrots"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (KING, SOLDIER)[(i + 1) % len((KING, SOLDIER))], "nobody has got any coffee, no, it is carrots", i % 3 == 0)

    floors.lay(w, "street", FY - 6, "that is the street and it smells of cake", SOLDIER, KING)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the nose and it is going down the street", "those are the sniffers and they have all got their noses up", "those are the old ladies and they are hiding the pot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nose": eye([-60, 120, -1950], [0, 20, 0], 88),
    "sniffers": eye([250, -300, -1950], [420, -580, -640], 48),
    "ladies": eye([-500, -350, -1950], [-350, -640, -620], 42),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Gaslights", "cytoplasm": ("Spore", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 3), ("Tapirus", "Time", 2), ("Chlamydoselachus", "Space", 4), ("Lemur", "Mass", 3), ("Musca", "Charge", 4))]
HIVES = []
