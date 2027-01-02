"""Hold the post. Now STEP. No, the other foot. Oh dear.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "thepavementwasgoingandtheystoodstillonit"
SEED = 4103
NAME = "There Was a Fast One and There Was a Slow One and a Post"
DESCRIPTION = "It is a pavement and it is going along, and the people on it are standing still. And it was in Paris and there was a very big party for all of the world, and it was so big that your feet hurt. And so somebody made a pavement, out of wood, and it went round in a big loop, up in the air, on legs, past everybody's windows. And there were three bits, side by side, and one did not move, and one went slowly, and one went fast. And you got on the slow one, and you held on to a post, there was a post with a knob on, and then you stepped on to the fast one. And ladies fell over. And gentlemen fell over on purpose so that they could help the ladies. And a man went round on it five times and he read his newspaper. And there was a man with a camera, and he was one of the very first ones, and you can see it, everybody is waving and holding on to their hats. And the people who lived upstairs had to have their curtains shut. And it made a noise like a train. And when the party was over they took it down, and everybody had to walk."
SUBJECT = "Trottoir roulant, rue de l'Avenir, Paris Exposition 1900 moving sidewalk, Edison and Lumiere film"
ORIGIN = {
    "maker": "the man with the newspaper, this is his sixth time",
    "today": "step, wobble, hold the post, STEP, wave",
    "needs": "somewhere to get off, and a hat that stays on",
}
ROAD, LADY, PARIS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the pavement, it goes round the core in a big loop, there is a fast bit and a slow bit and a bit that stays still
    PV = "that is the pavement and it is the pavement that is walking"; FY = -800
    def on(b, r, y): return P(math.cos(b) * r, y + math.sin(b) * 0.40 * r, math.sin(b) * r)
    nn = W.unit(P(0, 1, -0.40))
    for (ri, (r, C, k, dy)) in enumerate(((560, ROAD, 40, 60), (670, LADY, 32, 26), (785, PARIS, 44, -8))):
        for n in range(k): b = math.tau * n / k; fill(w, on(b, r, -140 + dy), nn, W.unit(on(b + 0.05, r, 0) - on(b - 0.05, r, 0)), (100, 18, math.tau * r / k * (0.78 if ri == 0 else 0.9)), W.BLUE if n % (3 if ri == 0 else 5) == 0 else C, PV, 446, 1130)
    for n in range(20): b = math.tau * n / 20 + 0.1; [fill(w, on(b, 615, -140 + 60) + nn * (40 + 50 * g), on(b, 1, 0) * P(1, 0, 1), nn, (15, 15, 46), PARIS if g % 2 else W.BLUE, "those are the posts and you hold on to the knob", 446, 1130) for g in range(3)]; ball(on(b, 615, -80) + nn * 190, P(26, 26, 26), LADY, "those are the posts and you hold on to the knob", 11, 10)
    # those are the legs it stands on, it is up in the air, and those are the houses, they have got their curtains shut
    for n in range(16):
        b = math.tau * n / 16; q = on(b, 720, -200); L = q[1] - FY; [fill(w, P(q[0], FY + L * (g + 0.5) / max(1, int(L / 96)), q[2]), P(math.cos(b), 0, math.sin(b)), UP, (34, 34, 88), W.BLUE if g == 1 else PARIS if g % 2 else ROAD, "those are the legs and it makes a noise like a train", 446, 1130) for g in range(max(0, int(L / 96))) if np.linalg.norm(P(q[0], FY + L * (g + 0.5) / max(1, int(L / 96)), q[2])) < 1085]
    for i in range(14):
        a = math.radians(-14 + 208 * i / 13); e_ = P(math.cos(a), 0, math.sin(a)); t_ = P(-math.sin(a), 0, math.cos(a))
        for m in range(8 + i % 3): q = e_ * 960 + UP * (-330 + 98 * m); [fill(w, q * 1.0 + t_ * dx * 52, e_, UP, (96, 14, 92), W.BLUE if m % 2 and dx > 0 else PARIS if (i + m) % 2 else LADY, "those are the houses and they have got their curtains shut", 446, 1130) for dx in (-1, 1) if np.linalg.norm(q + t_ * dx * 52) < 1090]
    # those are the people, that lady is wobbling, that man is reading his newspaper, and that one has got a camera
    PL = "those are the people and they are standing still and going along"
    for i in range(15):
        b = math.radians(196 + 24 * i); r = (560, 670)[i % 2]; q = on(b, r, -140 + (60, 26)[i % 2]) + nn * 12; t_ = W.unit(on(b + 0.05, r, 0) - on(b - 0.05, r, 0)); f = W.unit(P(t_[0], 0, t_[2])); up = W.unit(UP + f * (0.32 if i % 4 == 1 else 0.05))
        if math.sin(b) < -0.86 and i % 2 == 0: continue
        man(w, q, up, f, (LADY, PARIS, ROAD)[i % 3], 1.15, ((0.9, 1.2), (0.6, 1.0)) if i % 3 == 0 else ((0.9, 2.0), (0.9, 1.9)) if i % 4 == 1 else ((0.3, 0.4), (0.7, 2.5)), 0.2, part=PL); h = q + up * 226; hd(h, 36, f, W.BLUE, (PARIS, ROAD, LADY)[i % 3], PL, i % 2 == 0); fill(w, h + up * 40, up, f, (92 if i % 2 == 0 else 60, 16 if i % 2 == 0 else 46, 92 if i % 2 == 0 else 60), (ROAD, LADY, PARIS)[i % 3], PL, 446, 1130); fill(w, q + up * 150 + f * 86, W.unit(f - UP * 0.4), up, (92, 10, 66), W.BLUE, PL, 446, 1130) if i % 3 == 0 else None
    PC = "that is the man with the camera and they are all waving at him"; c = P(330, FY + 14, -740); f = W.unit(P(-0.5, 0.3, 0.6)); f0 = W.unit(P(-0.6, 0, 0.6)); man(w, c, UP, f0, PARIS, 1.6, ((1.0, 1.4), (1.0, 1.4)), 0.0, part=PC); hd(c + UP * 314, 44, f0, W.BLUE, LADY, PC, False); q = c + f0 * 150 + UP * 280; fill(w, q, f, UP, (84, 110, 84), ROAD, PC, 446, 1130); disc(q + f * 74, f, 32, W.BLUE, PC, 24, 14); [fill(w, q - UP * (70 + 62 * g) + P(dx * (10 + 16 * g), 0, dz * (8 + 14 * g)), Z, UP, (13, 13, 57), ROAD, PC, 446, 1130) for g in range(3) for (dx, dz) in ((-1, 0), (1, 0), (0, -1))]
    PF = "that gentleman has fallen over and it was on purpose"; c = P(-330, FY + 60, -740); man(w, c, W.unit(P(1, 0.25, 0)), W.unit(P(0.2, 1, -0.4)), LADY, 1.6, ((0.9, 1.9), (0.9, 1.4)), 0.5, part=PF); hd(c + W.unit(P(1, 0.25, 0)) * 314, 43, W.unit(P(0.2, 0.7, -0.7)), W.BLUE, ROAD, PF, False)

    floors.lay(w, "street", FY - 6, "that is the ordinary road and nobody wants it", LADY, ROAD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the people and they are standing still and going along", "that is the pavement and it is the pavement that is walking", "that is the man with the camera and they are all waving at him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pavement": eye([-60, 460, -1900], [0, -80, 0], 88),
    "people": eye([-500, 150, -1700], [-150, -230, -550], 50),
    "camera": eye([150, -350, -1950], [80, -620, -740], 46),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Bunting", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Space", 4), ("Earwig", "Charge", 4), ("Dryocopus", "Time", 4), ("Silverfish", "Mass", 5), ("Greyhound", "Time", 4))]
HIVES = []
