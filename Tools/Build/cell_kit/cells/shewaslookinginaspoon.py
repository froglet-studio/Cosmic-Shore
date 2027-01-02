"""It is a lady and she can do it backwards.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewaslookinginaspoon"
SEED = 3336
NAME = "Hold Still and Keep Smoking"
DESCRIPTION = "She was only little and they had no money, so she got the gun down off the wall and she shot their dinner. And she always got it in the head so that it did not spoil. And she paid for the house. And there was a man who went round theatres shooting things, and he said, I will bet you I can beat anybody in this town. And it was a girl of fifteen, and she had got a bonnet on. And he missed one. And she did not. And he married her. And he said, you had better do it from now on, and I will hold the things up. So he had a playing card, sideways. Not the front of it, the edge. And she cut it in half. And then before the bits had come down she put six more in it. And he had a cigarette in his mouth. And a king said, do me, and she shot the end off, and some people have wished since then that she had been a bit worse at it. And she could do it with her back to you, looking in a mirror. And she could do it lying across a chair. And she could throw up six glass balls and then jump over a table and pick the gun up. And Sitting Bull called her Little Sure Shot, and he said that she was his daughter. And when they had a bad day, and she missed, then she used to go off and kick something."
SUBJECT = "Annie Oakley, the sharpshooter of Buffalo Bill's Wild West: shooting backwards over her shoulder with a hand mirror, glass balls thrown in the air, splitting a playing card edge-on, Frank Butler holding the cigarette"
ORIGIN = {
    "maker": "a cabinet maker, for the wall",
    "today": "she can see you in it",
    "needs": "somebody brave with a cigarette",
}
MIRROR, GLASS, GIRL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for h, (r, z, wd) in enumerate(((486, -40, 44), (548, -90, 62), (616, -60, 56), (668, 0, 40))):      # looking in a mirror
        k = round(math.tau * r / 66); [fill(w, P(math.cos(a) * r, math.sin(a) * r * 1.0 + 30, z), P(math.cos(a) * (h - 1.2) * 0.6, math.sin(a) * (h - 1.2) * 0.6, -1), P(-math.sin(a), math.cos(a), 0), (wd, 30, math.tau * r / k * 0.93), W.BLUE if h == 1 and i % 2 else GLASS if h == 0 else MIRROR, "looking in a mirror", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)]) if np.linalg.norm(P(math.cos(a) * r, math.sin(a) * r + 30, z)) > 458]
    for i in range(14): a = math.tau * i / 14; c = P(math.cos(a) * 716, math.sin(a) * 716 + 30, 0); [fill(w, c + P(math.cos(b + a), math.sin(b + a), 0) * 40, -Z, P(-math.sin(b + a), math.cos(b + a), 0), (17, 20, 33), GLASS if i % 2 else MIRROR, "looking in a mirror", 446, 1130) for b in [math.tau * j / 7 for j in range(7)] if np.linalg.norm(c) < 1080] if abs(a - 4.0) > 0.35 else None
    hdl = W.unit(P(-0.62, -0.78, -0.1)); s0 = P(0.78, -0.62, 0)
    for m in range(7): c = hdl * (720 + 56 * m) - Z * 10; wd = (84, 60, 48, 48, 56, 76, 64)[m]; [fill(w, c + (s0 * math.cos(b) + Z * math.sin(b)) * wd * 0.62, s0 * math.cos(b) + Z * math.sin(b), hdl, (wd * 0.62, 20, 52), W.BLUE if m in (1, 5) else MIRROR, "looking in a mirror", 446, 1130) for b in [math.tau * i / 7 for i in range(7)] if np.linalg.norm(c) < 1080]
    c = P(-160, -860, -560); f = P(-0.9, 0, -0.35); man(w, c, UP, f, GIRL, 2.3, ((0.4, 1.6), (0.7, 1.2)), 0.2, part="she can do it backwards"); hd = c + UP * 182 * 2.3; s = W.unit(np.cross(UP, W.unit(f)))
    for h in range(5): R = 58 + 26 * h; y = 96 * 2.3 - 40 * h; k = round(math.tau * R / 44); [fill(w, c + P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.6, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.6, (41, 15, 44), W.BLUE if h == 4 or i % 5 == 0 else GIRL, "she had got a bonnet on", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    disc(hd + UP * 44, UP, 118, GLASS, "she had got a bonnet on", 34, 14, lambda t: W.BLUE if t > 0.9 else GLASS); ball(hd + UP * 46, 66, GLASS, "she had got a bonnet on", 28, 13, None, lambda q: q[1] > 0.1)
    for m in range(6): fill(w, hd - W.unit(f) * (60 + 6 * m) - UP * (10 + 32 * m) + s * 12 * math.sin(m), -f, UP, (34, 18, 31), W.BLUE if m % 3 == 2 else MIRROR, "she had got a bonnet on", 446, 1130)
    g0, g1 = c + P(-40, 350, -50), P(560, -330, -640); rod(g0, g1, 26, MIRROR, "she got the gun down off the wall", 50, 5); rod(g0 - UP * 30, g0 + (g1 - g0) * 0.45 - UP * 26, 20, GLASS, "she got the gun down off the wall", 44)
    c = P(800, -720, -190); man(w, c, UP, P(-0.75, 0, -0.65), GIRL, 1.95, ((1.5, 1.4), (0.2, 0.1)), part="I will hold the things up"); hd = c + UP * 182 * 1.95; d = W.unit(P(-0.75, 0, -0.65))      # and he had a cigarette in his mouth
    [fill(w, hd + d * (72 + 26 * m) - UP * 14, UP, d, (13, 13, 24), W.BLUE if m < 3 else GLASS, "hold still and keep smoking", 446, 1130) for m in range(4)]; [fill(w, hd + d * 170 + UP * (10 + 26 * m) + X * 14 * math.sin(m * 1.1), -Z, UP + X * 0.5 * math.cos(m * 1.1), (12, 12, 25), W.BLUE, "hold still and keep smoking", 446, 1130) for m in range(6)]
    cd = c + d * 150 + UP * 345; [fill(w, cd + UP * 27 * (r - 1) + s * 0 + P(-0.65, 0, 0.75) * 25 * q + X * (16 if r > 1 else 0), P(-0.75, 0, -0.65), UP, (24, 12, 26), W.BLUE if (r + q) % 2 else MIRROR, "she cut it in half", 446, 1130) for r in range(4) for q in (-1, 0, 1)]
    for n in range(7):                                                        # she could throw up six glass balls
        a = math.radians(150 - 20 * n); c = P(math.cos(a) * 820, 60 + math.sin(a) * 590, -420); 
        if np.linalg.norm(c) > 1040: c = c * 1040 / np.linalg.norm(c)
        for j, q in enumerate(W.fibonacci(30)): out = 1 if n not in (2, 5) else 1.5 + 0.9 * ((j * 0.618) % 1); fill(w, c + q * 62 * out, q + (P(0, 0, 0) if out == 1 else P(math.sin(j), math.cos(j * 2), 0) * 0.6), W.tangent_pair(q)[0], (32 if out == 1 else 24, 13, 32 if out == 1 else 36), W.BLUE if j % 5 == 0 else GLASS, "she could throw up six glass balls", 446, 1130)
        [fill(w, c + P(-0.8, -0.6, 0) * (100 + 34 * m) , -Z, P(0.8, 0.6, 0), (12, 12, 26), W.BLUE, "she could throw up six glass balls", 446, 1130) for m in range(3) if n not in (2, 5) and np.linalg.norm(c + P(-0.8, -0.6, 0) * (100 + 34 * m)) > 760]
    for i in range(130): a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -905, math.sin(a) * r * 0.82); fill(w, p, UP, X, (84, 22, 84), W.BLUE if i % 6 == 0 else GIRL if i % 2 else MIRROR, "a man who went round theatres", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hold still and keep smoking", "she cut it in half", "she got the gun down off the wall", "she had got a bonnet on", "she can do it backwards", "I will hold the things up", "limb", "she could throw up six glass balls")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-420, -260, -1420], [-140, -460, 0], 68),
    "him": eye([1080, -160, -1080], [480, -360, 0], 74),
    "balls": eye([-760, 660, -1160], [0, 240, 0], 82),
}
PARTS = {"nucleus": "Dice", "membrane": "Closeshave", "cytoplasm": ("Bauble", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 3), ("Macaw", "Time", 3), ("Earwig", "Charge", 4), ("Silverfish", "Space", 5), ("Musca", "Time", 4))]
HIVES = []
