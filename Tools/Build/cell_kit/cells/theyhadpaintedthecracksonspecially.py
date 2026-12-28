"""It is a farm and somebody has given the cows a wash.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadpaintedthecracksonspecially"
SEED = 3505
NAME = "She Had Her Own Farm and They Washed the Eggs for Her"
DESCRIPTION = "She lived in the biggest house that there was, and it had got seven hundred rooms, and you could not even have a drink of water without somebody handing it to you. And there were about four people for that. And she was fed up. So she had a village made, and it was at the bottom of the garden. And it had got a lake, and it had got a mill, and the wheel went round and it was not joined to anything. And there was a dairy and it was all marble. And the houses were new, and they had a man come and paint some cracks on. And she had a straw hat and a white frock on, and she went down there to be ordinary. And there were some cows, and one was called Brunette and one was called Blanchette. And they were washed in the mornings before she got up, and they had a ribbon on. And there were some eggs. And somebody had been and got them, and they gave them a wipe, and then they put them back under the hen. And she found them. And she was so pleased. And the milk bucket was the best china, and it had got her initials on. And there were real people who lived just down the road. And they had cracks as well. And they did not have any eggs. And they used to look through the fence."
SUBJECT = "The Hameau de la Reine, Marie Antoinette's model village and farm at Trianon in the park of Versailles, 1783, by Richard Mique: the mill, the marble dairy, the marlborough tower, washed cows and Sevres milk pails."
ORIGIN = {
    "maker": "a painter, and he had done the cracks as well",
    "today": "she has just found one",
    "needs": "somebody to talk to",
}
LAKE, QUEEN, HAY = W.TEAMS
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
    for i in range(17):                                                       # and she had a village made, and the houses were new
        for j in range(11):
            x = -640 + 80 * i; y = -560 + 92 * j
            if x * x + y * y < 452 ** 2 or y > 380: continue
            bm = i in (0, 5, 11, 16) or j in (0, 5) or (i + j) % 8 == 0 and abs(x) > 420; fill(w, P(x, y, 60), P(0, 0, -1), UP, (76, 17, 88), W.BLUE if (i * 7 + j * 3) % 9 == 0 else HAY if bm else QUEEN, "she had a village made", 446, 1130) if np.linalg.norm(P(x, y, 60)) > 460 else None
    for r in range(8):                                                        # and it had got a roof like a hat
        for i in range(19):
            x = (-820 + 91 * i) * (1 - 0.075 * r); y = 430 + 70 * r - 0.00013 * x * x; z = -180 + 52 * r; fill(w, P(x + 20 * (r % 2), y, z), P(0, 0.75, -1), P(0.12 * math.sin(i * 2 + r), 0.8, 0.6), (84, 26, 104), W.BLUE if (i * 5 + r * 3) % 13 == 0 else HAY, "it had got a roof like a hat", 446, 1130) if 480 < np.linalg.norm(P(x, y, z)) < 1080 else None
    for i in range(38): a = math.tau * i / 38; [fill(w, P(math.cos(a) * (476 + 50 * v), math.sin(a) * (476 + 50 * v), 10 - 30 * v), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (46, 22, 76), W.BLUE if (i + v) % 5 == 0 else LAKE if v == 0 else HAY, "she used to look out of the window", 446, 1130) for v in (0, 1)]
    wc = P(800, -330, -60)                                                    # and the wheel went round and it was not joined to anything
    for i in range(20): a = math.tau * i / 20; [fill(w, wc + P(math.cos(a) * 250, math.sin(a) * 250, 60 * g), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (26, 32, 72), W.BLUE if i % 5 == 0 else QUEEN, "it was not joined to anything", 446, 1130) for g in (-1, 1)]; fill(w, wc + P(math.cos(a) * 285, math.sin(a) * 285, 0), P(-math.sin(a), math.cos(a), 0), P(math.cos(a), math.sin(a), 0), (108, 13, 62), LAKE if i % 3 else W.BLUE, "it was not joined to anything", 446, 1130); (rod(wc + P(math.cos(a), math.sin(a), 0) * 40, wc + P(math.cos(a), math.sin(a), 0) * 225, 19, HAY, "it was not joined to anything", 56) if i % 4 == 0 else None)
    for n in range(4): x = -540 + 27 * n; [rod(P(q[0], q[1], 34), P(q[2], q[3], 34), 12, W.BLUE, "they had a man come and paint some cracks on", 40) for q in ((-600, 300 - 60 * n, -560 + 20 * n, 250 - 60 * n),)] if n < 3 else None
    for x in range(-12, 13):                                                  # and it had got a lake
        for z in range(-9, 8):
            p = P(x * 88, -800 + 20 * math.sin(x * 0.9 + z * 0.5), z * 88); d = math.hypot((x - 1.5) / 5.6, (z + 3.6) / 3.8)
            if np.linalg.norm(p) < 1090: fill(w, p, P(0.12 * math.cos(x * 0.9), 1, 0), X, (82, 14, 82), W.BLUE if d < 1 and math.sin(x * 0.9 + z * 0.5) > 0.8 or 0.98 < d < 1.12 else LAKE if d < 1 else HAY if (x + z) % 3 == 0 else QUEEN if (x * 3 + z * 5) % 11 == 0 else LAKE, "it had got a lake", 446, 1130)
    q0 = P(-430, -780, -560); f = W.unit(P(0.5, 0.1, -0.8)); man(w, q0, UP, f, QUEEN, 2.5, ((1.1, 1.3), (0.9, 1.1)), 0.1, part="she had a straw hat and a white frock on")
    [fill(w, q0 + UP * (230 - 52 * m) + P(math.cos(q) * (56 + 44 * m), 0, math.sin(q) * (56 + 44 * m)), P(math.cos(q), 0.6, math.sin(q)), UP, ((56 + 44 * m) * 0.62, 13, 58), W.BLUE if (z + m) % 3 == 0 else QUEEN, "she had a straw hat and a white frock on", 446, 1130) for m in range(4) for z in range(10) for q in [math.tau * z / 10]]
    [fill(w, q0 + UP * 476 + P(math.cos(q) * r, 0, math.sin(q) * r), UP + P(0.1 * math.cos(q), 0, 0), P(math.cos(q), 0, math.sin(q)), (r * 0.6, 13, 52), W.BLUE if r > 100 and z % 3 == 0 else HAY, "she had a straw hat and a white frock on", 446, 1130) for r in (54, 108) for z in range(10) for q in [math.tau * z / 10]]; ball(q0 + UP * 500, (58, 50, 58), HAY, "she had a straw hat and a white frock on", 28, 12, lambda q: LAKE if q[1] < 0.2 else HAY, lambda q: q[1] > -0.3)
    c = P(330, -620, -580); g = -1                                            # and they were washed in the mornings, and they had a ribbon on
    ball(c, (150, 92, 80), W.BLUE, "they had a ribbon on", 42, 13, lambda q: QUEEN if math.sin(q[0] * 5 + 1) + math.sin(q[1] * 6 + q[2] * 4) > 0.7 else W.BLUE); [tube(w, [c + P(e * 100, -60, 44 * z_), c + P(e * 108, -170, 44 * z_)], [26, 19], W.BLUE, "they had a ribbon on", 7, 38, lambda t, k: QUEEN if t > 0.8 else W.BLUE) for e in (-1, 1) for z_ in (-1, 1)]; tube(w, [c + P(-140, 30, 0), c + P(-220, 80, -20)], [54, 46], W.BLUE, "they had a ribbon on", 10, 38); hc = c + P(-260, 96, -40); ball(hc, (58, 50, 46), W.BLUE, "they had a ribbon on", 26, 12); ball(hc + P(-56, -22, -10), (32, 28, 32), QUEEN, "they had a ribbon on", 18, 12); [fill(w, hc + P(20, 62, 40 * e), P(0, 0, -1), P(0.2, 1, 0), (18, 14, 52), HAY, "they had a ribbon on", 446, 1130) for e in (-1, 1)]; [fill(w, c + P(-196 + 6 * v, 20 + 50 * abs(v) * 0.3 - 40, -60 - 6 * abs(v)), P(0, 0, -1), P(v or 0.1, 0.6, 0), (44, 14, 56), LAKE, "they had a ribbon on", 446, 1130) for v in (-1, 0, 1)]; tube(w, [c + P(150, 40, 0), c + P(200, -30, 0), c + P(196, -110, 0)], [12, 11, 17], QUEEN, "they had a ribbon on", 5, 38)
    [ball(P(-150 + 52 * n, -740 + 12 * (n % 2), -640), (21, 27, 21), W.BLUE if n % 2 else HAY, "they gave them a wipe", 13, 11) for n in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had a straw hat and a white frock on", "they had a ribbon on", "they gave them a wipe", "it was not joined to anything", "she used to look out of the window", "it had got a roof like a hat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "farm": eye([0, 160, -1950], [0, 0, 0], 74),
    "queen": eye([-480, -120, -1500], [-200, -260, -100], 70),
    "wheel": eye([800, 40, -1450], [260, -160, 0], 72),
}
PARTS = {"nucleus": "Mills", "membrane": "Ducklings", "cytoplasm": ("Eggshell", "even"), "sky": "Poplars"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Space", 4), ("Squirrel", "Mass", 3), ("Gallus", "Time", 4), ("Helix", "Charge", 4), ("Triturus", "Charge", 4))]
HIVES = []
