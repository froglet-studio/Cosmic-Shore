"""Do not swallow it! Oh. Well, now you really are ill.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heatethetoadandthenthedoctormadehimbetter"
SEED = 4066
NAME = "He Got Paid for It but He Did Not Like the Legs"
DESCRIPTION = "It is a cart and it is at a fair, and there is a man on the top in a big hat and he is shouting. And he has got a bottle. And there is a boy and he is holding up a toad, and it is a very big one. And everybody thought that if you ate a toad you would die straight away. And the boy eats it. And he falls down, and he goes all stiff, and he kicks. And all the ladies scream. And the man in the hat says, stand back! And he gives him one spoonful from the bottle. And the boy sits up, and he says, I feel ever so well. And so everybody buys a bottle. And it is only water with some treacle in. And the next day they go to the next town and he has to eat another one. And he did not always really eat it, sometimes it went up his sleeve, but sometimes there was somebody looking. And if you do anything that your master says, even a horrid thing, they call you a toady. And that is why. And the toad did not think much of it either."
SUBJECT = "Toad eater, mountebank's assistant at a fair, quack medicine, origin of toady"
ORIGIN = {
    "maker": "the boy, he would like to be a baker now",
    "today": "ladies and gentlemen, stand back, STAND BACK, give him air",
    "needs": "something else for tea, just once",
}
TOAD, CART, BOY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the toad, it is a very big one, it is sitting there, and the core is its tummy
    PT_ = "it is a toad and it is a very big one"; FY = -800
    for (j, d) in enumerate(W.fibonacci(560)):
        q = d * P(700, 545, 610) + P(0, -30, 60)
        if d[2] < -0.30 and abs(d[0]) < 0.62 and -0.75 < d[1] < 0.62: continue
        if 505 < np.linalg.norm(q) < 1085: n_ = W.unit(d / P(700, 545, 610)); fill(w, q, n_, W.tangent_pair(n_)[0], (78, 13, 78), W.BLUE if j % 13 == 0 else CART if j % 11 == 0 else TOAD, PT_, 446, 1130)
    for (j, d) in enumerate(W.fibonacci(70)):
        q = d * P(760, 590, 660) + P(0, -30, 60); ball(q, P(34, 34, 34), CART if j % 2 else TOAD, "and those are its lumps and you must not touch them", 12, 11) if d[1] > 0.1 and not (d[2] < -0.1 and abs(d[0]) < 0.6) and np.linalg.norm(q) < 1050 else None
    # those are its eyes, they are on the top, they are gold, and that is its mouth, it goes all the way along
    PE = "it is looking at him and it does not think much of it"
    for e in (-1, 1): c = P(e * 330, 560, -330); ball(c, P(130, 124, 120), BOY, PE, 62, 15, lambda d: TOAD if d[1] > 0.35 or d[2] > 0.2 else BOY); ball(c + P(0, -6, -122), P(84, 26, 20), W.BLUE, PE, 18, 12)
    [fill(w, P(math.sin(b) * 610, 350 - 66 * math.cos(b) , -100 - 480 * math.cos(b)), W.unit(P(math.sin(b), 0.1, -math.cos(b))), W.unit(P(math.cos(b), 0.1 * math.sin(b), math.sin(b))), (54 - 26 * m, 22, 78), BOY if m else TOAD, PE, 446, 1130) for m in range(1) for b in [math.radians(-62 + 124 * n / 15) for n in range(16)]]
    for e in (-1, 1):
        tube(w, [P(e * 560, -260, -260), P(e * 700, -430, -420), P(e * 610, -640, -500), P(e * 520, -760, -560)], [104, 88, 66, 56], TOAD, "those are its arms and it is standing its ground", 9, 78, lambda t, k: W.BLUE if k % 9 == 0 else TOAD, th=14); [fill(w, P(e * 520 + 62 * (g - 1), -778, -640 - 10 * abs(g - 1)), UP, W.unit(P(0.5 * (g - 1), 0, -1)), (40, 26, 100), CART if g == 1 else TOAD, "those are its arms and it is standing its ground", 446, 1130) for g in range(3)]
    # and that is the boy, he is holding up a small one, his mouth is open, and that is the man with the big hat and the bottle
    PB = "that is the boy and he has to eat it"; c = P(-170, FY + 14, -790); f = W.unit(P(0.1, 0.0, -1)); man(w, c, UP, f, BOY, 1.55, ((0.6, 2.0), (0.4, 0.4)), 0.0, part=PB); h = c + UP * 304; hd(h, 43, W.unit(P(0.1, 0.55, -0.8)), W.BLUE, CART, PB, False); t0 = h + P(66, 120, -30); ball(t0, P(44, 32, 40), TOAD, PB, 18, 12); [ball(t0 + P(e * 24, 34, -18), P(12, 12, 11), BOY, PB, 6, 8) for e in (-1, 1)]
    PM = "that is the doctor and he is not a doctor"; b0 = P(330, FY, -690)
    for g in range(4): [fill(w, b0 + P((g - 1.5) * 80, 118, (j - 0.5) * 80), UP, X, (75, 15, 75), W.BLUE if (g + j) % 3 == 0 else CART, "that is his cart and it is painted", 446, 1130) for j in range(2)]
    for e in (-1, 1): disc(b0 + P(e * 110, 70, -104), -Z, 76, CART, "that is his cart and it is painted", 28, 14, lambda t: W.BLUE if t < 0.3 or t > 0.85 else CART)
    c = b0 + UP * 134; man(w, c, UP, W.unit(P(-0.3, 0, -1)), CART, 1.6, ((0.6, 2.0), (0.9, 1.4)), 0.0, part=PM); h = c + UP * 314; hd(h, 44, W.unit(P(-0.3, 0, -1)), W.BLUE, BOY, PM, False); [fill(w, h + UP * (40 + 50 * g) + P(math.cos(b), 0, math.sin(b)) * ((92, 48, 48)[g]), P(math.cos(b), 0, math.sin(b)) if g else UP, UP if g else P(math.cos(b), 0, math.sin(b)), (44, 13, 47), BOY if g else W.BLUE, PM, 446, 1130) for g in range(3) for b in [math.tau * n / (12 if g == 0 else 7) for n in range(12 if g == 0 else 7)]]; bt = c + P(-120, 372, -50); [fill(w, bt + UP * (30 * g) + P(math.cos(b), 0, math.sin(b)) * (26 if g < 2 else 12), P(math.cos(b), 0, math.sin(b)), UP, (28 if g < 2 else 13, 9, 27), W.BLUE if g == 1 else TOAD, "and that is the bottle and it is only treacle", 446, 1130) for g in range(3) for b in [math.tau * n / 5 for n in range(5)]]

    for i in range(10):
        a = math.radians(18 + (162 - (18)) * i / max(1, 10 - 1)); c = P(math.cos(a) * 870, FY + 10, math.sin(a) * 870); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (BOY, CART)[i % len((BOY, CART))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="they have all gone ooh and one lady has fallen over"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (BOY, CART)[(i + 1) % len((BOY, CART))], "they have all gone ooh and one lady has fallen over", i % 3 == 0)

    floors.lay(w, "street", FY - 6, "stones", CART, BOY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a toad and it is a very big one", "that is the boy and he has to eat it", "that is the doctor and he is not a doctor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "toad": eye([-60, 120, -1950], [0, 40, 0], 86),
    "eyes": eye([350, 900, -1600], [0, 520, -330], 50),
    "stage": eye([-100, -350, -1950], [60, -580, -720], 44),
}
PARTS = {"nucleus": "Flasks", "membrane": "Festmasks", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Space", 4), ("Sunbittern", "Time", 4), ("Otter", "Mass", 2), ("Heron", "Charge", 4), ("Triops", "Time", 4))]
HIVES = []
