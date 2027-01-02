"""You have not seen Louisiana yet, it is on the other roll.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthreemilesandhewoundthehandle"
SEED = 3851
NAME = "It Was Three Miles Long and They Wound It Past You"
DESCRIPTION = "It is a painting and you do not walk along it, it comes along to you. John Banvard. He was in a little boat on the Mississippi for a year, and he did all of it, every bend, and he shot his dinner. And then he got a big shed, in Louisville, and he got some cloth, and he painted the river. The whole river. It was twelve feet high, and he said that it was three miles long. It was not three miles, it was about half a mile. But that is still a lot. And it was on two big rollers, and there was somebody at the back with a handle. And you sat there, in the dark, and it went past, like out of the side of a boat. And there was a lady on the piano, and he stood at the side with a stick, and he said that is a panther. And one way it went up the river, and then for the next lot of people it went down it, so that they did not have to wind it back. And there were sea captains who got up and shouted. And the Queen had it at Windsor. And he was the richest painter that there had ever been. And he built a castle, and he had a museum, but there was another man with a museum. And it all went. And they cut it up. They think that some of it is in the walls of some houses in South Dakota, to keep the wind out."
SUBJECT = "john banvard's moving panorama of the mississippi, three-mile painting on rollers, 1846"
ORIGIN = {
    "maker": "a painter who went down the river for a year in a little boat",
    "today": "that is a panther",
    "needs": "you have not seen Louisiana yet",
}
ROLLS, SUN, RIVER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it goes on for three miles, and it goes from that roll on to that one
    def cv(u): a = math.pi * (1.0 - u) ; return P(math.cos(a) * 800, 0, 120 + math.sin(a) * 640)
    NU, NV = 40, 13
    for i in range(NU):
        u = (i + 0.5) / NU; p_ = cv(u); t_ = W.unit(cv(u + 0.01) - cv(u - 0.01)); n = W.unit(np.cross(t_, UP)); n = n if n @ p_ < 0 else -n; L = np.linalg.norm(cv(u + 0.5 / NU) - cv(u - 0.5 / NU))
        for r in range(NV):
            y = -430 + 84 * r; v = r / (NV - 1); q = p_ + UP * y
            if np.linalg.norm(q) > 1115: continue
            sh = 0.34 + 0.05 * math.sin(9 * u); hill = 0.60 + 0.10 * math.sin(7 * u + 1) + 0.05 * math.sin(19 * u); bend = 0.10 + 0.14 * (0.5 + 0.5 * math.sin(11 * u)); sun = math.hypot((u - 0.24) * 26, (v - 0.80) * 13) < 1.9
            C = W.BLUE if v < 0.02 or v > 0.98 else RIVER if v < sh and abs(v - bend) > 0.06 else W.BLUE if v < sh else SUN if v < hill and (i // 3) % 2 == 0 else ROLLS if v < hill else SUN if sun else W.BLUE if (i * 5 + r * 3) % 13 == 0 else RIVER if (r % 2) else ROLLS
            fill(w, q, n, UP, (L * 0.93, 9, 79), C, "it was three miles long", 446, 1130)
    # there is a boat on it, and it has got two chimneys and a wheel
    bc = cv(0.80) + UP * -170; nb = W.unit(-bc * P(1, 0, 1)); tb = W.unit(np.cross(UP, nb)); [fill(w, bc + nb * 40 + tb * 46 * i + UP * 44 * j_, nb, tb, (40, 16, 43), W.BLUE if j_ == 1 and i % 2 else SUN, "you could see every bend", 446, 1130) for j_ in range(3) for i in range(-3 + j_, 4 - j_)]; [rod(bc + nb * 40 + tb * 40 * e + UP * 110, bc + nb * 40 + tb * 40 * e + UP * 240, 24, SUN, "you could see every bend", 40) for e in (-1, 1)]; [fill(w, bc + nb * 44 - tb * 190 + (tb * math.cos(a) + UP * math.sin(a)) * 52, nb, tb * math.cos(a) + UP * math.sin(a), (22, 16, 60), SUN, "you could see every bend", 446, 1130) for a in [math.tau * k / 8 for k in range(8)]]
    # it was on two big rollers
    for e in (-1, 1):
        c = P(e * 850, 0, 60)
        for r in range(15):
            y = -600 + 80 * r; R = 96 if 1 < r < 13 else 58
            for n in range(12): a = math.tau * (n + 0.5 * (r % 2)) / 12; q = c + P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 12 * 0.92, 13, 75), W.BLUE if (n + r) % 5 == 0 else ROLLS, "it was on two big rollers", 446, 1130) if np.linalg.norm(q) < 1130 else None)
        for y in (-520, 520): (disc(c + UP * y, UP, 148, ROLLS, "it was on two big rollers", 40, 18) if np.linalg.norm(c + UP * y) < 1020 else None)
    # there was somebody at the back with a handle
    c = P(760, -590, -330); man(w, c, W.unit(P(0.2, 1, 0)), W.unit(P(0.3, 0, 1)), SUN, 1.35, ((1.4, 1.6), (1.4, 1.0)), 0.5, part="he wound the handle"); hd(c + UP * 262, 38, W.unit(P(0.3, 0, 1)), W.BLUE, SUN, "he wound the handle", False); [fill(w, P(770, -420, -190) + (UP * math.cos(a) + X * math.sin(a)) * 92, Z, W.unit(-UP * math.sin(a) + X * math.cos(a)), (22, 18, 42), ROLLS, "he wound the handle", 446, 1130) for a in [math.tau * k / 13 for k in range(13)]]; rod(P(770, -420, -190), P(832, -350, -190), 18, SUN, "he wound the handle", 34)
    # he has got a stick, and he is saying that it is a panther
    FY = -760
    for r in range(9):
        for i in range(17): x, z = -760 + 95 * i, -760 + 95 * r; q = P(x, FY, z); (fill(w, q, UP, X, (89, 10, 89), W.BLUE if (i + 2 * r) % 6 == 0 else RIVER, "you sat there in the dark", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    c = P(-590, FY + 10, -400); f = W.unit(P(0.4, 0, -1)); man(w, c, UP, f, SUN, 1.65, ((1.0, 2.7), (0.5, 0.5)), 0.1, part="he said that is a panther"); hd(c + UP * 323, 46, f, W.BLUE, ROLLS, "he said that is a panther", False); rod(c + P(-70, 440, -10), P(-690, -110, -190), 14, W.BLUE, "he said that is a panther", 46)
    pc = P(-640, 60, -170); beast(w, pc, UP, W.unit(P(0.9, 0, -0.35)), ROLLS, 1.5, legs=60, neck=(40, 10), ears=13, nose=26, tail=((-50, 14), (-96, 54)), trim=W.BLUE, part="he said that is a panther")
    # everybody came, and there was a lady on the piano
    for r in range(3):
        for i in range(7 - r):
            x = -210 + 100 * i + 50 * r - 30; z = -640 + 130 * r; c = P(x, FY + 10, z); C = (SUN, ROLLS)[(i + r) % 2]; fill(w, c + UP * 34, UP, X, (72, 13, 58), W.BLUE, "there were sea captains who got up and shouted", 446, 1130); up_ = (i, r) in ((2, 0), (4, 1))
            if up_: man(w, c, UP, Z, C, 1.1, ((0.8, 2.8), (0.5, 2.7)), 0.0, part="there were sea captains who got up and shouted"); hd(c + UP * 215, 31, Z, W.BLUE, C, "there were sea captains who got up and shouted", False)
            else: ball(c + UP * 92, P(33, 46, 24), C, "there were sea captains who got up and shouted", 23, 10); ball(c + UP * 164, P(25, 27, 25), C, "there were sea captains who got up and shouted", 17, 9)
    pn = P(430, FY + 10, -540); [fill(w, pn + P(42 * i, 40 + 44 * j_, 0), -Z, X, (40, 40, 39), W.BLUE if j_ == 1 else SUN, "there was a lady on the piano", 446, 1130) for i in (-1, 0, 1, 2) for j_ in range(4)]; sit(w, pn + P(20, 60, -110), Z, ROLLS, 1.1, ((1.4, 1.3), (1.4, 1.1)), "there was a lady on the piano"); hd(pn + P(20, 196, -110), 30, Z, W.BLUE, SUN, "there was a lady on the piano", True)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said that is a panther", "he wound the handle", "you could see every bend", "there was a lady on the piano", "there were sea captains who got up and shouted")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "river": eye([0, 150, -1950], [0, 40, 0], 66),
    "banvard": eye([-500, -200, -1700], [-330, -480, -350], 48),
    "handle": eye([1100, 0, -1450], [560, -400, -250], 46),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Chandeliers", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anhinga", "Space", 4), ("WaterStrider", "Space", 4), ("Catfish", "Time", 4), ("Albatross", "Mass", 1), ("Crayfish", "Charge", 2))]
HIVES = []
