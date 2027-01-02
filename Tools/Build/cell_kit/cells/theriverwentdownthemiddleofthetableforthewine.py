"""Pass the salt. No, float it. There. It is coming down to you.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theriverwentdownthemiddleofthetableforthewine"
SEED = 4073
NAME = "He Was a Cardinal and He Did Not Like Warm Wine"
DESCRIPTION = "It is a table and it is made of stone, and it is as long as a street, and there is a river down the middle of it. And it is in a garden on a hill, and he was a cardinal and he was very rich, and it was very hot. And all the wine got warm. And so he had the river brought through the table. And they put the bottles in it to keep cold. And if you wanted something you did not ask, you waited, and it came past, and there were little dishes like boats, and there were some like birds, with an olive in. And the water comes all the way down the hill and it goes over a thing like a lobster, a long one, all stairs, and then two big giants lie down and look at it, and then it goes under the table and up. And there was a very important man who came, and he was cross, and he said, it is too much, it is only a table, you could have built a hospital. And the cardinal said, I made the poor people build it so that they would have some money. And then he pressed a tap and it all squirted up from the chairs."
SUBJECT = "Cardinal's Table, Villa Lante Bagnaia, Cardinal Gambara, water table, catena d'acqua, Pliny"
ORIGIN = {
    "maker": "the salt, it has gone past three times now",
    "today": "could you, no, it is coming, wait, it is nearly, THERE",
    "needs": "a cold drink, and nobody to say what it cost",
}
TABLE, RIVER, RED = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the table, it goes right round the core, it is a street, and there is a river down the middle of it with dishes in
    PT_ = "it is a table and it has got a river down the middle"; FY = -800
    for g in range(6):
        if g in (2, 3): continue
        R = 560 + 74 * g; k = round(math.tau * R / 88); [fill(w, P(math.cos(b) * R, -430 , math.sin(b) * R), UP, P(-math.sin(b), 0, math.cos(b)), (70, 22, math.tau * R / k * 0.92), W.BLUE if (n + g) % 9 == 0 else RED if g in (0, 5) and n % 2 else TABLE, PT_, 446, 1130) for n in range(k) for b in [math.tau * n / k] if np.linalg.norm(P(R, -430, 0)) < 1085]
    for h in range(2): R = 712 + 66 * h; k = 60; [fill(w, P(math.cos(b) * R, -478 + 7 * math.sin(6 * b), math.sin(b) * R), W.unit(P(0.2 * math.sin(6 * b), 1, 0.2 * math.cos(6 * b))), P(-math.sin(b), 0, math.cos(b)), (60, 12, math.tau * R / k * 0.9), W.BLUE if (n + h) % 4 == 0 else RIVER, PT_, 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for i in range(16): a = math.tau * (i + 0.5) / 16; c = P(math.cos(a) * 640, -505, math.sin(a) * 640); [fill(w, c - UP * (20 + 78 * m) + P(0, 0, 0), P(math.cos(a), 0, math.sin(a)), UP, (74, 60, 73), W.BLUE if m == 0 and i % 2 else TABLE, "those are the legs and it is all stone", 446, 1130) for m in range(4)]
    # those are the dishes, they are little boats and there are birds, and there are bottles, and it is all going round
    PD = "those are the dishes and they are little boats"
    for i in range(14):
        a = math.tau * i / 14 + 0.16; c = P(math.cos(a) * 745, -436, math.sin(a) * 745); d = P(-math.sin(a), 0, math.cos(a)); s = P(math.cos(a), 0, math.sin(a))
        if i % 3 == 0: [fill(w, c + UP * (30 * g) + (s * math.cos(b) + d * math.sin(b)) * (28 if g < 3 else 12), s * math.cos(b) + d * math.sin(b), UP, (30 if g < 3 else 13, 10, 28), W.BLUE if g == 1 else RED, "and those are the bottles and they are cold now", 446, 1130) for g in range(5) for b in [math.tau * n / 5 for n in range(5)]]
        else: [fill(w, c + d * (g - 1) * 50 + UP * (12 * abs(g - 1)) + s * e * 26, W.unit(UP * 0.6 + s * e), W.unit(d + UP * 0.3 * (g - 1)), (44, 11, 46), W.BLUE if g == 1 else (RED, TABLE)[i % 2], PD, 446, 1130) for g in range(3) for e in (-1, 1)]; [ball(c + d * (g - 1) * 34 + UP * 40, P(15, 15, 15), RIVER if g % 2 else RED, PD, 6, 9) for g in range(3)]
    # that is him, he is all in red with a big hat, and those are the other ones, they are waiting for the salt
    PM = "that is the cardinal and he pressed the tap"; a = math.radians(-118); c = P(math.cos(a) * 500, -600, math.sin(a) * 500)
    seats = [(-115, RED, PM), (-65, TABLE, "that one is waiting for the salt")] + [(-10 + 40 * i, (TABLE, RIVER, RED)[i % 3], "that one is waiting for the salt") for i in range(6)]
    for (dg, C, nm) in seats:
        a = math.radians(dg); c = P(math.cos(a) * 1010, -470, math.sin(a) * 1010) * 0.965; f = P(-math.cos(a), 0, -math.sin(a)); big = nm == PM; kk = 1.35
        sit(w, c, f, C, kk, ((1.0, 1.1), (0.9, 1.5)), nm); h = c + UP * 122 * kk; hd(h, 38, f, W.BLUE, RIVER if C != RIVER else TABLE, nm, False); [fill(w, h + UP * 36 + P(math.cos(b), 0, math.sin(b)) * 48, UP, P(math.cos(b), 0, math.sin(b)), (44, 13, 50), RED, nm, 446, 1130) for b in [math.tau * n / 7 for n in range(7)]] if big else None
    # and that is where it comes from, it comes down the stairs, it is a long lobster, and those are the two giants
    PL = "that is the lobster and the water comes down it"
    for m in range(11):
        y = 700 - 96 * m; z = 470 + 34 * m; wd = 150 + 14 * m
        [fill(w, q, W.unit(P(0, 0.8, -0.6)), X, (92, 13, 62), W.BLUE if (g + m) % 3 == 0 else RIVER, PL, 446, 1130) for g in range(-2, 3) for q in [P(g * 66, y + 16 * abs(math.sin(1.5 * g)), z)] if 520 < np.linalg.norm(q) < 1085 and y > -380]
        [fill(w, q, W.unit(P(-e * 0.5, 0.6, -0.6)), W.unit(P(e * 0.5, -0.8, 0.3)), (56, 26, 90), TABLE if m % 3 else RED, PL, 446, 1130) for e in (-1, 1) for q in [P(e * (196 + 34 * abs(math.sin(1.2 * m))), y, z - 20)] if 520 < np.linalg.norm(q) < 1085 and y > -380]
    for e in (-1, 1):
        c = P(e * 560, 130, 520); tube(w, [c + P(e * 260, -200, -60), c + P(e * 150, -130, -60), c + P(0, -60, -30), c + P(e * -90, 90, 0)], [66, 92, 108, 96], TABLE, "and those are the giants and they are lying down to look", 9, 80, lambda t, k: W.BLUE if k == 0 else TABLE, th=14); hd(c + P(e * -120, 230, 0), 84, W.unit(P(-e * 0.5, -0.2, -1)), W.BLUE, RED, "and those are the giants and they are lying down to look", True)
    # there it goes, it squirts up out of the chairs
    for i in range(8):
        a = math.radians(-155 + 36 * i * 1.15); c = P(math.cos(a) * 900, -430, math.sin(a) * 900); [fill(w, c * 1.0 + P(math.cos(a) * -60 * (g / 6) ** 2, 104 * g, math.sin(a) * -60 * (g / 6) ** 2), W.unit(P(-math.cos(a), 0, -math.sin(a))), W.unit(P(0.12 * math.sin(2 * g + i), 1, 0.1)), (26 + 7 * g, 10, 88), W.BLUE if g == 5 else RIVER, "and that is the squirt and it comes out of the chairs", 446, 1130) for g in range(7) if np.linalg.norm(c + P(0, 104 * g, 0)) < 1070]

    floors.lay(w, "plots", FY - 6, "that is the garden and it is ever so tidy", RED, RIVER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a table and it has got a river down the middle", "that is the cardinal and he pressed the tap", "that is the lobster and the water comes down it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "table": eye([-60, 350, -1950], [0, -60, 0], 86),
    "dishes": eye([-500, 150, -1700], [-150, -430, -700], 46),
    "lobster": eye([500, 950, -1300], [0, 200, 480], 58),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Birdcages", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Stag", "Time", 2), ("Chelodina", "Space", 4), ("Matamata", "Charge", 4), ("Protoceratops", "Mass", 2))]
HIVES = []
