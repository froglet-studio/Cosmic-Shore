"""It has got a keyboard and it has got a bow, and they do not agree.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sixteenstringsthatnobodytouches"
SEED = 3026
NAME = "Nobody Is Touching Those Ones"
DESCRIPTION = "He has got it on his belly, on a strap, like a tray of ice creams, and it is a violin only somebody has been at it. It has got little wooden keys all along underneath. He pushes one up and a tiny flag goes and leans on the string for him. So he has not got to use his fingers at all, he said, which is good, because it is minus twenty and he is outside a church. And there is a very short bow. And it is a tune. But it is not only a tune, because there is a sort of a shining on it, that goes on after he has stopped. And I said, what is that? And he said, look underneath. There are twelve more strings! They are under the other ones, and he can not even get at them. The bow does not touch them. The keys do not touch them. Nobody touches them. They just hear their own name and they join in. If you play somebody else's note they do not do anything, they just hang there. That is all that they are for. They have been in there for six hundred years, waiting for somebody to say it. I tried saying mine to a piano, with the pedal down. It said it back."
SUBJECT = "a nyckelharpa, keyed fiddle, sympathetic strings resonating, tangents, short bow"
ORIGIN = {
    "maker": "somebody in Sweden, on a church door, six hundred years ago",
    "today": "the tune has stopped and the shining has not",
    "needs": "somebody to say their name",
}
FIDDLE, KEYS, SHINING = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    A = W.unit(P(0.94, 0.34, 0))                                             # it goes across, with its neck up a bit
    B = P(-A[1], A[0], 0)
    at = lambda s, t, z: A * s + B * t + P(0, 0, z)
    half = lambda s: 250 if s > 300 else np.interp(s, [-1000, -960, -820, -620, -400, -250, -60, 140, 300], [30, 190, 330, 372, 330, 268, 330, 300, 190])
    for z, tag in ((-452, "front"), (452, "back")):                          # a violin, only somebody has been at it
        for i in range(27):
            s = -985 + 48 * i
            if s > 290:
                continue
            h = half(s)
            n = max(1, round(2 * h / 52))
            for j in range(n):
                t = -h + (j + 0.5) * 2 * h / n
                if z < 0 and (s ** 2 + t ** 2 < 330 ** 2 and s > -300 or abs(abs(t) - 180) < 26 and -640 < s < -470):
                    continue
                edge = j in (0, n - 1)
                fill(w, at(s, t, z * (1 - 0.10 * (t / 372) ** 2)), Z, A, (2 * h / n * 0.92, 9, 45), W.BLUE if edge else FIDDLE, tag, 424, 1172)
    for i in range(54):                                                      # its sides
        s = -985 + 24.4 * i
        for e in (-1, 1):
            h = half(s)
            sl = (half(s + 8) - half(s - 8)) / 16
            for j in range(12):
                z = -410 + 74.5 * j
                fill(w, at(s, e * (h + 6), z), B * e - A * sl, Z, (23 * math.hypot(1, sl) * 0.95, 7, 69), FIDDLE if j % 5 else W.BLUE, "sides", 424, 1172)
    for i in range(26):                                                      # and a neck like a plank
        s = 300 + 33 * i
        if s > 1130:
            continue
        for j in range(4):
            fill(w, at(s, -84 + 56 * j, -300), Z, A, (52, 42, 31), W.BLUE if i in (0, 24) else FIDDLE, "neck", 424, 1172)
    for k in range(17):                                                      # little wooden keys, all along underneath
        s = 330 + 41 * k
        up = 46 if k in (5, 9, 12) else 0                                    # he pushes one up
        for m in range(2 if k % 5 in (1, 4) else 3):
            fill(w, at(s, -190 - 58 * m + up, -372), Z, B, (29, 42, 54), KEYS, "keys", 424, 1172)
        fill(w, at(s, -250 - 58 * (1 if k % 5 in (1, 4) else 2) + up, -372), B, A, (46, 13, 30), W.BLUE, "keys", 424, 1172)
        for e in range(4):                                                   # and a tiny flag goes and leans on the string
            fill(w, at(s, -78 + 52 * e + up * 0.4, -396), A, Z, (24, 10, 54), KEYS if e % 2 else W.BLUE, "flags", 424, 1172)
    for e in range(4):                                                       # these are the ones that he plays
        t = -72 + 48 * e
        for i in range(56):
            s = -640 + 32 * i
            if s > 1110:
                continue
            fill(w, at(s, t * (1.35 if s < -560 else 1), -540 + 82 * max(0, s) / 1100), Z, A, (13, 13, 29), W.BLUE, "strings", 424, 1172)
    for j in range(12):                                                      # look underneath. There are twelve more
        t = -154 + 28 * j
        f = 2 + j % 4
        for i in range(62):
            s = -640 + 28.6 * i
            if s > 1120:
                continue
            u = (s + 640) / 1760
            shine = 21 * math.sin(math.pi * f * u) * math.sin(math.pi * u) ** 0.4
            fill(w, at(s, t, -478 + shine), Z, A + P(0, 0, 0.0), (15, 17, 26), SHINING, "nobody touches them", 424, 1172)
    for j in range(9):                                                       # the bridge
        t = -192 + 48 * j
        for m in range(3 if j % 2 == 0 else 2):
            fill(w, at(-655, t, -486 - 34 * m), A, B, (31, 26, 44), KEYS if m else W.BLUE, "bridge", 424, 1172)
    c = at(-480, 30, -604)                                                   # and there is a very short bow
    d = W.unit(B * 0.96 + A * 0.28)
    for i in range(33):
        s = -400 + 25 * i
        fill(w, c + d * s, Z, d, (46, 12, 23), W.BLUE, "bow", 424, 1172)
        bend = 88 * math.cos(s / 400 * math.pi / 2.1) + 24
        fill(w, c + d * s + P(0, 0, -bend), Z, d + P(0, 0, 0.35 * math.sin(s / 400 * math.pi / 2.1)), (36, 32, 23), KEYS, "bow", 424, 1172)
    h0 = c - d * 420
    tube(w, [h0 + d * 34 + P(0, 0, -70), h0 - d * 60 + P(-30, -30, -40), h0 + P(-130, -190, 60), h0 + P(-330, -300, 120)], [46, 52, 62, 82], SHINING, "his arm", 11, 38, lambda u, g: W.BLUE if u < 1 else SHINING)
    for k in range(5):                                                       # it goes on after he has stopped
        r = 640 + 104 * k
        for i in range(84):
            g = math.tau * i / 84
            if (i * 5 + k * 3) % 7 < 2 + k:
                continue
            o = P(0, math.cos(g), math.sin(g))
            q = at(-150 + 34 * k, 0, 0) + o * r
            if q[2] < -300 and abs(q[1]) < 480:
                continue
            fill(w, q, o, np.cross(A, o), (30, 13, math.tau * r / 84 * 0.8), SHINING if k % 2 == 0 else W.BLUE, "a sort of a shining", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "keys", "flags", "bow", "his arm", "strings", "nobody touches them", "bridge", "neck", "front", "back", "sides", "a sort of a shining")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 118),
    "keys": eye([620, -220, -1010], [420, 60, -300], 92),
    "end": eye([-1010, 160, -640], [0, 0, -200], 100),
    "above": eye([160, 960, -700], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Guitarist", "membrane": "Score", "cytoplasm": ("Note", "even"), "sky": "Lookout"}
FLORA = [
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("YetiCrab", "Time", 4), ("Bear", "Mass", 2), ("Velociraptor", "Space", 2), ("Lyrebird", "Charge", 4), ("Opisthocomus", "Mass", 4))]
HIVES = []
