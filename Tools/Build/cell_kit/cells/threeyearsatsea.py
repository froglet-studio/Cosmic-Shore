"""He has got a dead whale's tooth, and three years.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threeyearsatsea"
SEED = 3011
NAME = "There Was Nothing Else to Do"
DESCRIPTION = "They were on a ship, and it was for three years, and there were whales about twice. And in between there was nothing. There was the sea. And so they gave them all a tooth. It is as big as a shoe. And he rubbed it on a shark until it was smooth, on the outside of a shark, and then he got a sail needle, and he scratched his house on it. You can not see it when you scratch it. It is white on white. And then he rubs in the black off the lamp, and he wipes it, and there it all is! There is his house, and his gate, and his wife at the gate. And she has got the wrong nose, because he could not remember, and so he did her hat bigger. And he did a whale, breaking a boat in half, and that one is very good. He had seen that one. She had it on the mantelpiece for all of her life. She never did tell him about the nose."
SUBJECT = "scrimshaw, a sperm whale tooth engraved by a whaling sailor with a sail needle and lamp black, showing ship, whale and wife"
ORIGIN = {
    "maker": "a sailor with a sail needle, and nothing else to do",
    "today": "he is doing her hat a bit bigger",
    "needs": "to remember her nose",
}
SEA, INK, TOOTH = W.TEAMS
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

SHIP = (
    "..........I...................",
    "....I.....I....I..............",
    "....II...III...II.............",
    "...III..IIIII..III............",
    "..IIII..IIIII..IIII...........",
    "..IIII.IIIIIII.IIII...........",
    "...III.IIIIIII..III...........",
    "....H.....H.....H......HHH....",
    "H...H.....H.....H...H.HHHHHH..",
    "HHHHHHHHHHHHHHHHHHHHH.HHH.HHH.",
    ".HHbHbHbHbHbHbHbHHH....H...HH.",
    "..HHHHHHHHHHHHHHHHH........HH.",
    "bsssbbsssbbsssbbsssbbsssbHHHss",
    "ssssssssssssssssssssssssssssss",
    ".sssbbsssbbsssbbsssbbsssbbsss.",
)
HOME = (
    "....II...........IIIII.......",
    "...IIII.........IIIIIII......",
    "..IIIIII......IIIIIIIIIII....",
    ".IIIIIIII.........bbb........",
    "IIIIIIIIII.......bIbIb.......",
    ".sssssss.........bbbbbI......",
    ".sbsssbs..........bbb........",
    ".sssssss.........sssss.......",
    ".sbsbsbs.I.I.I.I.sssssb.I.I..",
    ".sssbsss.IIIIIIIsssssssIIII..",
    ".sssbsss.I.I.I.Isssssss.I.I..",
    "ssssssssssssssssssssssssssss.",
)

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    D = 41.5
    n = 86
    rows = 41
    def mid(y):                                                              # it leans over, like a real one
        t = (y + 760) / 1720
        return P(150 * t ** 2 - 40, y, 90 * t ** 2 - 30)
    def rad(y):
        t = (y + 760) / 1720
        return 600 * max(0.02, 1 - t ** 2.7) ** 0.5 + 26 * math.sin(t * 3)
    pic = {}
    for a, row in enumerate(SHIP):
        for b, ch in enumerate(row):
            if ch != ".":
                pic[(21 - a, b - 11)] = "o" if ch == "I" else ("I" if ch == "H" else ch)
    for a, row in enumerate(HOME):
        for b, ch in enumerate(row):
            if ch != ".":
                pic[(12 - a, b - 42)] = ch                               # and his house is round the side
    for m in range(rows):
        y = -760 + D * (m + 0.5)
        r = rad(y)
        c = mid(y)
        for i in range(n):
            g = math.tau * i / n
            if m > 26 and i % 2 or m > 34 and i % 4:
                continue
            step = 1 if m <= 26 else (2 if m <= 34 else 4)
            o = P(math.sin(g), 0, -math.cos(g))
            k = i if i < n / 2 else i - n
            ch = pic.get((m - 2, k)) or pic.get((m - 2, k + n)) or pic.get((m - 2, k - n))
            slope = (rad(y + 8) - rad(y - 8)) / 16
            nn = W.unit(o - UP * slope)
            back = m < 24 and (k >= 22 or k < -42) or 15 <= m < 26 and abs(k) > 24
            if ch == "o":                          # the sails let the light through
                continue
            if back:                                                         # they are hollow, at that end
                continue
            dom = {"I": INK, "s": SEA, "b": W.BLUE, None: TOOTH}[ch]
            scratch = ch is not None
            fill(w, c + o * (r - (0 if not scratch else -9)), nn, UP + o * slope, (math.tau * r / n * step * 0.93, 20 if scratch else 9.5, D * 0.94), dom, "drawing" if scratch else "tooth", 424, 1172)
    for i in range(40):                                                      # the edge of it, all worn
        g = math.tau * i / 40
        o = P(math.sin(g), 0, -math.cos(g))
        if 1.62 < g < 3.2:
            continue
        fill(w, mid(-775) + o * (rad(-740) - 26), UP, o, (math.tau * 590 / 40 * 0.85, 22, 60), W.BLUE, "edge", 424, 1172)
    tip = P(-300, 90, -742)                                                  # he got a sail needle
    d = W.unit(P(-0.62, -0.30, -0.42))
    for i in range(12):
        q = tip + d * (16 + 33 * i)
        fill(w, q, np.cross(d, UP), d, (8 + 1.6 * i, 8 + 1.6 * i, 31), W.BLUE, "needle", 424, 1172)
    hold = tip + d * 270
    for k in range(4):                                                       # and that is his hand
        a = hold + P(20 - 14 * k, 70 - 46 * k, -28)
        tube(w, [a + P(66, 14, 26), a + P(0, 36, -30), a + P(-110, 10, -30), a + P(-190, -40, 40)], [19, 25, 27, 30], INK, "hand", 7, 32, lambda u, g: W.BLUE if u < 0.45 else INK)
    tube(w, [hold + P(-170, -60, 40), hold + P(-250, -170, 150), hold + P(-240, -330, 260)], [84, 88, 96], SEA, "sleeve", 11, 40, lambda u, g: W.BLUE if u < 0.35 else SEA)
    for k in range(16):                                                      # the sea. There was the sea
        for i in range(46):
            r = 640 + 34 * k
            g = math.tau * i / 46
            y = -900 + 40 * math.sin(3 * g + k * 0.7) + 0.0 * k
            if (i + 3 * k) % 7 == 0:
                continue
            fill(w, P(r * math.cos(g), y, r * math.sin(g)), P(0.1 * math.sin(g), 1, 0), P(-math.sin(g), 0, math.cos(g)), (30, 11, math.tau * r / 46 * 0.88), W.BLUE if (i + 2 * k) % 9 == 0 else SEA, "sea", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "drawing", "hand", "sleeve", "tooth", "edge", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1160], [0, 60, 0], 114),
    "house": eye([-980, -60, 560], [0, -120, 0], 108),
    "needle": eye([-640, 260, -960], [-160, 40, -330], 96),
    "inside": eye([820, -240, 700], [0, 40, 0], 108),
}
PARTS = {"nucleus": "Halfanhourround", "membrane": "Fathoms", "cytoplasm": ("Catacomb", "even"), "sky": "Flukes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
