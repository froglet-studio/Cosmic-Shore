"""He is on the ceiling and he is painting the sky, and it is only a station.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehaddoneitbackwardsandhesaidhehadmeantto"
SEED = 3765
NAME = "It Was All the Wrong Way Round and a Man on a Train Saw"
DESCRIPTION = "There was a railway station, and it was the biggest one, and it had a ceiling. And they said, put the sky on it. And they got a man who knew about the stars, and he did them a drawing, and they got some painters. And it was blue, and there were two thousand five hundred stars, and they were gold, and some of them lit up. And there was a crab, and there was a bull, and there were two fishes. And everybody came in with their cases, and they looked up, and they walked into each other. And there was a man who came in on the train from New Rochelle, and he looked up. And he said, that is backwards. And he told the station master. And they got the drawing out, and he was right, and the whole of the sky was the wrong way round. And somebody had held it on the floor when he should have held it over his head. And they thought about it. And they said, ah, that is because it is not from here. That is what it looks like from the outside. And everybody said, oh. And it got dirty, and it was from people smoking, and you could not see any of it. And they washed it with soap, on a very high ladder. And they left one little square black, and it is by the crab, so that you can see how it was. And there is a clock. And it is right."
SUBJECT = "The backwards zodiac ceiling of Grand Central Terminal in New York, 1913, noticed by a commuter from New Rochelle."
ORIGIN = {
    "maker": "some painters, and somebody who had held it on the floor",
    "today": "the sky has gone up, and it is the wrong way round",
    "needs": "one more star, over by the crab",
}
SKY, STATION, STARS = W.TEAMS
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
    # it had a ceiling, and they said, put the sky on it, and it goes over from this side to that side
    zs = [-560 + 118 * j_ for j_ in range(11)]
    for j_, z in enumerate(zs):
        for n in range(23):
            a = math.radians(8 + 164 * (n + 0.5) / 23); q = P(math.cos(a) * 860, 120 + math.sin(a) * 660, z); 
            if np.linalg.norm(q) < 1080: fill(w, q, W.unit(P(-math.cos(a), -math.sin(a), 0)), Z, (math.radians(164) * 760 / 23 * 0.9, 7, 109), W.BLUE if (j_ * 3 + n) % 13 == 0 else STARS if j_ == 0 and n % 2 else STATION if j_ == 0 else SKY, "it was blue and there were two thousand five hundred stars", 446, 1130)
    def on(a_, z, up=26): a = math.radians(a_); return P(math.cos(a) * (860 - up), 120 + math.sin(a) * (660 - up), z), W.unit(P(-math.cos(a), -math.sin(a), 0))
    def pic(L_, part):
        for (a0, z0), (a1, z1) in L_:
            p0, n0 = on(a0, z0); p1, n1 = on(a1, z1); d = p1 - p0; k = max(1, round(np.linalg.norm(d) / 62))
            [fill(w, p0 + d * (i + 0.5) / k, W.unit(n0 + n1), W.unit(d), (24, 22, np.linalg.norm(d) / k * 0.78), STARS, part, 446, 1130) for i in range(k)]
        for (p, z) in {x for l in L_ for x in l}: q, nn = on(p, z, 58); disc(q, nn, 32, W.BLUE, part, 18, 18)
    crab = [((58, -330), (66, -230)), ((66, -230), (58, -130)), ((58, -130), (48, -230)), ((48, -230), (58, -330)), ((66, -230), (76, -160)), ((76, -160), (84, -250)), ((66, -230), (76, -330)), ((76, -330), (84, -380))]
    fish = [((112, -380), (120, -280)), ((120, -280), (112, -180)), ((112, -180), (104, -280)), ((104, -280), (112, -380)), ((112, -180), (120, -110)), ((112, -180), (104, -110)), ((120, -110), (104, -110)), ((140, -400), (147, -310)), ((147, -310), (140, -220)), ((140, -220), (133, -310)), ((133, -310), (140, -400)), ((140, -220), (147, -160)), ((140, -220), (133, -160)), ((120, -110), (133, -160))]
    bull = [((30, -380), (34, -280)), ((34, -280), (28, -180)), ((34, -280), (42, -330)), ((28, -180), (38, -110)), ((28, -180), (20, -110)), ((38, -110), (44, -30)), ((20, -110), (18, -20))]
    pic(crab, "there was a crab"); pic(fish, "there were two fishes"); pic(bull, "there was a bull")
    for i in range(110): q, nn = on(12 + 156 * ((i * 0.618) % 1), -500 + 1060 * ((i * 0.7549) % 1), 28); (fill(w, q, nn, Z, (15, 13, 15), W.BLUE if i % 3 == 0 else STARS, "it was blue and there were two thousand five hundred stars", 446, 1130) if np.linalg.norm(q) < 1080 else None)
    # they left one little square black, by the crab
    # there was a man on a very high ladder, painting
    lb = P(-420, -560, -520); lt = P(-520, 470, -430); d = W.unit(lt - lb); s_ = X; [rod(lb + s_ * 34 * e, lt + s_ * 34 * e, 13, STATION, "on a very high ladder", 58) for e in (-1, 1)]; [fill(w, lb + d * (30 + 60 * i), np.cross(d, s_), s_, (12, 10, 52), W.BLUE if i % 4 == 0 else STARS, "on a very high ladder", 446, 1130) for i in range(17)]
    b = lb + d * 700 - Z * 50; man(w, b, UP, W.unit(P(-0.6, 0, 0.6)), STARS, 1.25, ((0.7, 2.9), (0.6, 0.8)), 0.0, part="they got some painters"); hd(b + UP * 245, 42, W.unit(P(-0.4, 0.9, 0.2)), W.BLUE, STARS, "they got some painters"); rod(b + P(-70, 330, 0), b + P(-90, 420, 0), 10, STATION, "they got some painters", 40); 
    # everybody came in with their cases, and they looked up, and they walked into each other
    for r in range(6): R = 340 + 116 * r; k = round(math.tau * R / 112); [fill(w, P(math.cos(a) * R, -600, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (107, 7, math.tau * R / k * 0.92), W.BLUE if (n + r) % 3 == 0 else STATION, "the biggest one and it had a ceiling", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 600) < 1105]
    for n in range(15):
        a = math.radians(-90 + 24 * n + 9 * math.sin(3 * n)); R = 690 + 100 * (n % 3); b = P(math.cos(a) * R, -586, math.sin(a) * R); h_ = a + math.pi + 0.9 * math.sin(5 * n); g = P(math.cos(h_), 0, math.sin(h_)); t = np.cross(UP, g); C_ = (STATION, STARS, SKY)[n % 3]
        if np.linalg.norm(b) > 1060 or np.linalg.norm(b + UP * 230) < 520: continue
        man(w, b, UP, g, C_, 1.1, ((0.4, 0.5), (0.2, 0.3)), 0.5, part="everybody came in with their cases"); hd(b + UP * 214, 37, W.unit(g * 0.4 + UP), W.BLUE, C_, "they looked up and they walked into each other"); q = b + t * 74 + UP * 46; [fill(w, q + dd * 25, dd, UP if abs(dd[1]) < 0.5 else g, (84 if abs(dd @ t) > 0.5 else 46, 10, 62 if abs(dd[1]) < 0.5 else 84), (STARS, SKY, STATION)[n % 3], "everybody came in with their cases", 446, 1130) for dd in (t, -t)]
    # and at the end there are the big windows
    for i in (-1, 0, 1):
        for m in range(12):
            for e in (-1, 1): fill(w, P(290 * i + 88 * e, -540 + 68 * m, 700), -Z, UP, (26, 10, 63), STATION if m % 4 else W.BLUE, "the biggest one and it had a ceiling", 446, 1130)
            (fill(w, P(290 * i, -540 + 68 * m, 706), -Z, X, (12, 9, 138), STATION, "the biggest one and it had a ceiling", 446, 1130) if m % 2 else None)
        [fill(w, P(290 * i + 88 * math.cos(v), 250 + 88 * math.sin(v), 700), -Z, P(-math.sin(v), math.cos(v), 0), (26, 18, 36), STATION, "the biggest one and it had a ceiling", 446, 1130) for v in np.linspace(0.2, math.pi - 0.2, 7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a crab", "there were two fishes", "everybody came in with their cases", "they got some painters")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sky": eye([0, -250, -1500], [0, 560, -200], 66),
    "people": eye([-200, -250, -1750], [0, -480, -600], 52),
    "painter": eye([-250, 200, -1500], [-470, 250, -480], 46),
}
PARTS = {"nucleus": "Clocks", "membrane": "Birdcages", "cytoplasm": ("Suitcase", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "TableCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Balistoides", "Mass", 4), ("Tridacna", "Charge", 4), ("Flyingfish", "Charge", 5), ("Trilobite", "Space", 4), ("MantisShrimp", "Time", 4))]
HIVES = []
