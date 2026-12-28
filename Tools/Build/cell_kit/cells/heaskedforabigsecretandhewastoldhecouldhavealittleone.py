"""It is a peanut and there is somebody in the middle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heaskedforabigsecretandhewastoldhecouldhavealittleone"
SEED = 3662
NAME = "He Said What Is It For and He Shut the Door for a Week"
DESCRIPTION = "All they grew was cotton, and it was cotton every year, and the ground was so tired. And there was a beetle and it ate all of it. And he had a class, and he had not got any things, and so they went to the rubbish heap and they got some bottles and some string and a lamp. And he said, grow some peanuts, it is good for the ground. And they did. And then there were peanuts everywhere, and they were up to the windows, and nobody wanted them. And that was his fault. And he got up at four and he went for a walk in the wood, and he always had a flower in his coat. And he took a big armful of peanuts into his room, and he shut the door. And he said, now what are you for. And he came out. And it was milk, and it was soap, and it was ink. And there was one for your face, and one for the wood, and one that was nearly coffee. And there were three hundred of them. And he had a waggon with a mule, and he took it round to all the farms, and he showed them. And he went to talk to some very important men, and they gave him ten minutes, and he got things out of his bag. And they said, have as long as you want. And he did not do peanut butter. Everybody thinks he did."
SUBJECT = "George Washington Carver at Tuskegee, the hundreds of products he made from the peanut, crop rotation after the boll weevil, and the Jesup wagon, a movable school."
ORIGIN = {
    "maker": "a farmer who had grown too many",
    "today": "he has just opened the door",
    "needs": "the beetle to come back",
}
SHELL, WOOD, NUT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # a peanut, and there is somebody in the middle: it is lying on a slope, the front is off, and the core is one of the two that live in it
    ax = W.unit(P(0.90, 0.42, 0.06)); ay = W.unit(UP - ax * (UP @ ax)); az = np.cross(ax, ay)
    def rad(t): return max(610 * math.exp(-((t + 60) / 480) ** 4), 400 * math.exp(-((t - 800) / 270) ** 4), 285 if 250 < t < 850 else 0)
    ts = np.arange(-720, 1075, 78)
    for ti, t in enumerate(ts):
        R = max(rad(t), 60); R2 = max(rad(t + 20), 60); k = max(8, round(math.tau * R / 88)); sl = (R2 - R) / 20
        for z_ in range(k):
            q = math.tau * (z_ + 0.5 * (ti % 2)) / k; o = ay * math.cos(q) + az * math.sin(q); p = ax * t + o * (R + 15 * math.cos(9 * q))
            if o @ (-Z) > 0.42 and (o @ UP) < 0.88: continue                      # the front is off
            rib = z_ % 3 == 0 or ti % 3 == 0; (fill(w, p + o * (12 if rib else 0), W.unit(o - ax * sl), W.unit(ax + o * sl), (math.tau * R / k * 0.93, 18 if rib else 8, 74 * min(1.5, math.hypot(1, sl))), W.BLUE if z_ % 3 == 0 and ti % 3 == 0 else SHELL, "it has got a net on the outside and it is all dimples", 446, 1130) if 500 < np.linalg.norm(p) < 1096 else None)
    nt = ax * 800; [fill(w, nt + (ax * d[0] * 230 + ay * d[1] * 180 + az * d[2] * 180), W.unit(ax * d[0] / 230 + ay * d[1] / 180 + az * d[2] / 180), W.tangent_pair(W.unit(ax * d[0] / 230 + ay * d[1] / 180 + az * d[2] / 180))[0], (66, 32, 66), W.BLUE if abs(d[2] + 0.05) < 0.09 else NUT, "and this is the other one", 446, 1130) for d in np.array(W.fibonacci(105)) if np.linalg.norm(nt + ax * d[0] * 230 + ay * d[1] * 180 + az * d[2] * 180) < 1100]
    # he shut the door, and he came out, and it was milk and it was soap and it was ink: three hundred of them, in bottles on a bench
    for i in range(-8, 8): [(fill(w, P(104 * i, -730, -400 - 104 * v), UP, X, (98, 24, 98), W.BLUE if (i + 2 * v) % 5 == 0 else WOOD, "he shut the door for a week", 446, 1130) if 500 < np.linalg.norm(P(104 * i, -730, -400 - 104 * v)) < 1092 else None) for v in range(4)]
    for n in range(17):
        b = P(-660 + 82 * n, -700, -480 - 110 * (n % 3)); H = 2 + (n * 5) % 3; r = 30 + 6 * (n % 2); D_ = (NUT, WOOD, SHELL)[n % 3]
        if np.linalg.norm(b) > 1080 or abs(b[0] - 330) < 110: continue
        [fill(w, b + UP * (26 + 44 * m) + P(math.cos(q), 0, math.sin(q)) * (r if m < H else r * 0.45), P(math.cos(q), 0, math.sin(q)), UP, (math.tau * (r if m < H else r * 0.45) / 6 * 0.95, 11, 42), W.BLUE if m == H - 1 else D_, "it was milk and it was soap and it was ink", 446, 1130) for m in range(H + 1) for q in [math.tau * z_ / 6 for z_ in range(6)]]
    him = P(330, -700, -640); man(w, him, UP, W.unit(P(-0.5, 0.1, -0.85)), WOOD, 2.0, ((1.4, 1.9), (1.1, 1.2)), 0.2, part="he always had a flower in his coat"); h = him + UP * 388; hd(h, 70, P(-0.4, 0, -0.9), W.BLUE, WOOD, "he always had a flower in his coat"); [fill(w, him + P(-70, 262, -96) + P(math.cos(q), math.sin(q), 0) * 24, -Z, P(math.cos(q), math.sin(q), 0), (20, 12, 34), NUT, "he always had a flower in his coat", 446, 1130) for q in [math.tau * z_ / 6 for z_ in range(6)]]
    # the waggon and the mule, and he took it round to all the farms
    m0 = P(-560, -560, 330); 
    for n, d in enumerate(np.array(W.fibonacci(60))):                          # and there were peanuts everywhere, they were up to the windows
        if d[1] > -0.30 and d[2] > -0.5: continue
        c = d * (930 + 60 * math.sin(3 * n)); a1 = W.unit(P(math.cos(n * 2.4), 0.4 * math.sin(n), math.sin(n * 2.4)))
        if d[1] < 0.35 and c[1] < -480 and np.linalg.norm(c) < 1040 and not (c[2] < -330): [ball(c + a1 * 44 * e, (50, 40)[e > 0], NUT if n % 2 else SHELL, "there were peanuts everywhere and they were up to the windows", 26, 12) for e in (-1, 1)]
    bt = P(-480, 330, -600); ball(bt, 80, WOOD, "there was a beetle and it ate all of it", 32, 14, lambda q: W.BLUE if abs(q[0]) < 0.14 else WOOD); [fill(w, bt + P(90 * e + 24 * e, -30 + 40 * m, -20), P(0, 0.3, -1), W.unit(P(e, 0.4 * m, 0)), (15, 13, 74), W.BLUE, "there was a beetle and it ate all of it", 446, 1130) for e in (-1, 1) for m in (-1, 0, 1)]; tube(w, [bt + P(0, 60, -30), bt + P(20, 150, -60), bt + P(80, 200, -90)], [22, 14, 9], WOOD, "there was a beetle and it ate all of it", 6, 34)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he always had a flower in his coat", "there was a beetle and it ate all of it", "it was milk and it was soap and it was ink", "and this is the other one", "there were peanuts everywhere and they were up to the windows")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "peanut": eye([60, 80, -2050], [60, 20, 0], 86),
    "him": eye([-60, -300, -1750], [60, -400, -300], 62),
    "side": eye([-1100, 700, -1250], [60, 40, 0], 78),
}
PARTS = {"nucleus": "Flasks", "membrane": "Beetles", "cytoplasm": ("Leaf", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Spirobranchus", "Space", 4), ("Equus", "Charge", 2), ("LeafInsect", "Mass", 4), ("Badger", "Time", 4))]
HIVES = []
