"""It is a duck and it is made of brass and it eats its dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allofitcameout"
SEED = 3187
NAME = "You Can Look Right Inside It"
DESCRIPTION = "He made a duck. It could flap and it could drink and it could go quack, and it stood on a big box, and it had four hundred bits in just the one wing. And you held out some corn, and it stretched out its neck, and it ate it out of your hand. It gulped. And you waited for a minute. And then it did a poo. And that was what everybody had come for. They paid as much as a week's money. All of the ladies looked at it with their fans up, and the king came. And he said that it went down a tube and it all got dissolved in there, like in a real one. And he left the feathers off so that you could see it. And it was a hundred years, and a magician had to mend it, and he took the lid off. And there were two boxes. There was one where the corn went, and it stopped in there, and there was another one that he had filled up before with bread, and it was green. So it was not even its own. And I think that it was still good. I think that it was still a very good duck. I told everybody at school that I did the volcano by myself."
SUBJECT = "Vaucanson's digesting duck automaton of 1739, gilded copper, eats grain, hidden compartment"
ORIGIN = {
    "maker": "four hundred bits, and that was only the one wing",
    "today": "it has had its dinner and everybody is waiting",
    "needs": "somebody to not look in the other box",
}
DUCK, STAND, CROWD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    A = P(690, 500, 455)                                                     # you can look right inside it
    for m in range(19):
        t = (m + 0.5) / 19
        th = math.pi * t
        r = math.sin(th)
        n = max(6, round(math.tau * 480 * r / 74))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            q = P(math.cos(th), math.sin(a) * r, math.cos(a) * r)
            if q[2] < -0.10 and (q[0] / 0.66) ** 2 + ((q[1] - 0.02) / 0.72) ** 2 < 1:
                continue
            v = q / A
            p = q * A
            if np.linalg.norm(p) > 470:
                fill(w, p, v, P(-1, 0.25 * math.sin(3 * a), 0) - W.unit(v) * (W.unit(v) @ P(-1, 0, 0)), (64, 14, 84), W.BLUE if (i * 5 + m * 3) % 17 == 0 or m == 9 else DUCK, "it is made of brass", 446, 1130)
    for i in range(44):                                                      # the little window all round
        a = math.tau * i / 44
        x, y = 0.69 * math.cos(a), 0.02 + 0.75 * math.sin(a)
        z = -math.sqrt(max(0.02, 1 - x * x - y * y))
        fill(w, P(x, y, z) * A * 1.03, P(x, y, z) / A, P(-math.sin(a), math.cos(a), 0), (42, 40, 58), W.BLUE if i % 4 == 0 else CROWD, "you can look right inside it", 446, 1130)
    np0 = [P(560, 200, -60), P(760, 420, -110), P(800, 640, -200), P(690, 760, -330)]              # it stretched out its neck
    tube(w, np0, [170, 120, 92, 84], DUCK, "it stretched out its neck", 12, 50, lambda t, g: W.BLUE if 1.9 < t < 2.15 else DUCK)
    hd = P(640, 770, -420); f = W.unit(P(-0.25, -0.35, -0.9)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(hd, (104, 96, 112), DUCK, "it stretched out its neck", 38, 14, lambda q: W.BLUE if q[1] > 0.93 else DUCK)
    for i in range(5):
        for j in (-1, 0, 1):
            fill(w, hd + f * (116 + 36 * i) + s * j * (34 + 5 * i) + u * (4 + 5 * i), u, f, (33 + 5 * i, 20, 35), STAND, "it eats its dinner", 446, 1130)
            fill(w, hd + f * (112 + 34 * i) + s * j * (30 + 5 * i) - u * (28 + 14 * i), u, f, (29 + 5 * i, 18, 33), STAND, "it eats its dinner", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            a = math.tau * i / 8
            fill(w, hd + f * 44 + s * e * 98 + u * 34 + (f * math.cos(a) + u * math.sin(a)) * 28, s * e, f, (20, 22, 20), CROWD, "it stretched out its neck", 446, 1130)
    for r in range(4):                                                       # it could flap
        for i in range(9):
            t = i / 8
            root = P(200 - 640 * t * 0.9, 540 + 250 * math.sin(1.9 * t) + 0 * r, -60 + 30 * r)
            dn = W.unit(P(-0.75 - 0.2 * t, 0.62 - 0.9 * (r / 3), 0.12 * r))
            L = 3 + r
            for k in range(L):
                q = root + dn * (46 + 58 * k) + P(0, -46 * r, 0)
                if 540 < np.linalg.norm(q) < 1112:
                    fill(w, q, P(0.1, 0.2, -1), dn, (54, 13, 55), W.BLUE if k == L - 1 else DUCK if (k + i) % 4 else CROWD, "four hundred bits in just the one wing", 446, 1130)
    for i in range(5):
        for j in range(-2, 3):
            q = P(-690 - 48 * i, 190 + 58 * i + 6 * i * i, 52 * j * (1 - 0.1 * i))
            fill(w, q, P(0.6, 1, 0), P(-1, 0.7, 0), (48, 15, 60), W.BLUE if i == 4 else DUCK, "it is made of brass", 446, 1130)
    for x0 in (-40, 160):                                                    # and it stood on a big box
        tube(w, [P(x0, -480, -40), P(x0 + 10, -590, -50)], [46, 40], STAND, "it stood on a big box", 9, 44, lambda t, g: STAND)
        for k in range(-1, 2):
            for i in range(3):
                fill(w, P(x0 + 40 + 40 * i, -612, -60 + k * (18 + 22 * i)), UP, X + Z * 0.5 * k, (36, 18, 42), STAND if i < 2 else W.BLUE, "it stood on a big box", 446, 1130)
    for (n, al, W0, D0) in ((P(0, 0, -1), X, 520, 330), (P(0, 0, 1), X, 520, 330), (X, Z, 330, 520), (-X, Z, 330, 520)):
        for i in range(round(W0 / 38)):
            for m in range(5):
                x = -W0 + 76 * (i + 0.5)
                q = n * D0 + al * x + UP * (-664 - 56 * m)
                panel = m in (1, 2, 3) and i % 4 in (1, 2)
                if n[2] == -1 and 4 < i < 9 and 0 < m < 4:                   # there were two boxes
                    continue
                if np.linalg.norm(q) < 1112:
                    fill(w, q, n, al, (52, 30, 72), W.BLUE if m in (0, 4) else CROWD if panel else STAND, "it stood on a big box", 446, 1130)
    for i in range(-6, 7):
        for k in range(-4, 5):
            fill(w, P(78 * i, -632, 74 * k), UP, X, (70, 26, 74), W.BLUE if abs(i) == 6 or abs(k) == 4 else STAND, "it stood on a big box", 446, 1130)
    for m in range(2):
        for i in range(-2, 3):
            for y in range(2):
                q = P(-95 + 190 * m + 34 * (i * 0.9), -860 + 46 * y, -330 + 14 * y)
                fill(w, q, -Z, X, (42, 26, 30), CROWD if m else W.BLUE, "there were two boxes", 446, 1130)
        for g in range(9):
            a = 2.4 * g
            fill(w, P(-95 + 190 * m + 40 * math.cos(a), -790 + 9 * (g % 3), -300 + 30 * math.sin(a)), P(math.cos(a), 1, math.sin(a)), X, (26, 18, 26), DUCK if m else CROWD, "there were two boxes", 446, 1130)
    def lady(c, f, k, dm, king=False):                                       # they paid a week's money
        f = W.unit(f); s = np.cross(UP, f)
        man(w, c, UP, f, dm, k, ((0.6, 1.0), (0.5, 0.2)), 0.1, part="they paid a week's money")
        for m in range(5):
            r = (34 + 20 * m) * k
            for i in range(12):
                a = math.tau * (i + 0.5 * (m % 2)) / 12
                v = f * math.cos(a) + s * math.sin(a)
                fill(w, c + UP * (112 - 27 * m) * k + v * r, v + UP * 0.4, UP - v * 0.4, (math.tau * r / 12 * 0.9, 13, 27 * k), W.BLUE if m == 4 or (i + m) % 5 == 0 else dm, "they paid a week's money", 446, 1130)
        h = c + UP * k * 186
        for m in range(4):
            r = (34 - 4 * abs(m - 1)) * k
            for i in range(8):
                a = math.tau * i / 8
                v = f * math.cos(a) + s * math.sin(a)
                fill(w, h + UP * (28 + 26 * m) * k + v * r, v, UP, (math.tau * r / 8 * 0.9, 13, 24 * k), (STAND if king else W.BLUE) if m < 3 or king else dm, "they paid a week's money", 446, 1130)
        for i in range(7):                                                   # with their fans up
            a = -1.2 + 2.4 * i / 6
            q = c + (UP * 150 + f * 74 + s * 52) * k + (UP * math.cos(a) + s * math.sin(a)) * 44 * k
            fill(w, q, f, UP * math.cos(a) + s * math.sin(a), (19 * k, 13, 56 * k), W.BLUE if i % 2 else STAND, "they had got their fans up", 446, 1130)
    lady(P(-640, -860, -330), P(0.75, 0, 0.1), 1.35, CROWD); lady(P(640, -860, -330), P(-0.75, 0, 0.1), 1.4, CROWD, True)
    lady(P(-430, -900, -590) * 0.97, P(0.5, 0, 0.6), 1.25, DUCK); lady(P(400, -900, -610) * 0.97, P(-0.5, 0, 0.6), 1.2, CROWD)
    lady(P(-690, -850, 80), P(1, 0, 0), 1.25, CROWD); lady(P(690, -850, 80), P(-1, 0, 0), 1.25, DUCK)
    hn = hd + f * 330 - UP * 120                                             # it ate it out of your hand
    for i in range(16):
        g = i * W.GOLDEN; r = 17 * math.sqrt(i)
        q = hn + P(r * math.cos(g), 9 * math.sin(i), r * math.sin(g))
        if np.linalg.norm(q) < 1112:
            fill(w, q, UP, X, (24, 24, 24), W.BLUE if i % 3 else DUCK, "it ate it out of your hand", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it ate it out of your hand", "they had got their fans up", "there were two boxes", "limb", "you can look right inside it", "it eats its dinner", "it stretched out its neck", "they paid a week's money", "four hundred bits in just the one wing", "it is made of brass", "it stood on a big box")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([420, 480, -1290], [560, 600, -300], 84),
    "box": eye([-140, -520, -1260], [0, -740, -200], 88),
    "wing": eye([-760, 700, -940], [-160, 200, 0], 98),
}
PARTS = {"nucleus": "Gears", "membrane": "Clockwork", "cytoplasm": ("Cog", "even"), "sky": "Allatsea"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cockroach", "Time", 3), ("Uroplatus", "Space", 4), ("Hylobates", "Mass", 4), ("Kestrel", "Charge", 2), ("Yi", "Charge", 4))]
HIVES = []
