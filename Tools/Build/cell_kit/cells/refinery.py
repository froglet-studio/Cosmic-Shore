"""Everything that boils, boils at its own height.

Heat the black stuff from the ground and send it up a tall pipe full of trays. The lightest part goes to the top and comes off as gas. A little lower comes what
drives a car, then what flies an aeroplane, then what oils a hinge, and at the bottom is the road. It never stops, day or night, because it takes a week to start.
"""
import math

import numpy as np

import land
import world as W

KEY = "refinery"
SEED = 1373
NAME = "It Takes a Week to Start"
DESCRIPTION = "Five refineries stand lit up for the night shift, with stairs winding up tall columns, round tanks on legs, and a flame at the top of every stack. Follow a pipe from the furnace to the column, go up round the stairs past each landing, and come down between the tanks."
ORIGIN = {
    "maker": "a gut that sorts what it eats by how high each part will float",
    "today": "pipes here go round and round and meet nobody (Pipework)",
    "needs": "a works, where every pipe has somewhere to be",
}
H = W.frame([0.50, 0.55, 0.67], [0.9, 0.1, -0.6])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(5)]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.3 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def spot(k, u, v, h=0.0):
    """A place on the works floor: u and v along the ball, h above it."""
    d, x, y = axes(k)
    u, v = u * 1.18, v * 1.18
    r = math.hypot(u, v)
    if r < 1e-6:
        return d * (G0 + h), d
    n = d * math.cos(r / G0) + (x * u + y * v) / r * math.sin(r / G0)
    return n * (G0 + h), n


def ring(w, c, ax, r, wide, thick, team, n=None, lie=False, fill=0.94, skip=None):
    a, b = W.tangent_pair(ax)
    n = n or max(6, int(math.tau * r / 27))
    for i in range(n):
        if skip and skip(i, n):
            continue
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        t = np.cross(ax, o)
        long = (math.tau * r / n - (wide * 0.45 * math.tau / n if lie else 0)) * fill
        w.plate(c + o * r, ax if lie else o, t, (wide, thick, long), team(i) if callable(team) else team)


def column(w, k, u, v, r, tall, cuts, turn, main):
    """Smooth drum, a coloured belt at each tray where something is drawn off, a landing at each, and one stair going round it."""
    c, n = spot(k, u, v)
    a, b = W.tangent_pair(n)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    sides = max(8, int(math.tau * r / 26))
    rows = max(3, round(tall / 40))
    belts = [round((i + 1) * rows / (cuts + 1)) for i in range(cuts)]
    w.part = "drum"
    for j in range(rows):
        for i in range(sides):
            e = math.tau * i / sides
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + n * tall * (j + 0.5) / rows + o * r, o, n, (math.tau * r / sides * 0.88, 8, tall / rows * 0.95), W.BLUE if j in belts or i % 4 == 1 else team[main])
    ring(w, c + n * (tall + 7), W.unit(n), r * 0.66, r * 0.55, 9, team[main], lie=True)
    w.part = "stair"
    steps = int(tall / 9.5)
    R = r + 21
    for i in range(steps):
        e = turn * i * 23.0 / R
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + n * (8 + i * 9.5) + o * R, n, np.cross(n, o), (22, 4, 17), team[2])
        if i % 3 == 0:
            w.plate(c + n * (8 + i * 9.5 + 19) + o * (R + 12), o, n, (4, 4, 24), W.BLUE)
    w.part = "landing"
    for m, j in enumerate(belts):
        h = tall * (j + 1) / rows
        ring(w, c + n * h, n, r + 43, 16, 5, W.BLUE, lie=True)
        ring(w, c + n * (h + 19), n, r + 50, 4, 5, team[(main + 1) % 3], n=max(8, int((r + 50) / 7)), fill=0.93)
    return c + n * tall, n, [tall * (j + 0.5) / rows for j in belts]


def stack(w, k, u, v, tall):
    """The flare: three long legs, a pipe, and a flame leaning off with the wind."""
    c, n = spot(k, u, v)
    a, b = W.tangent_pair(n)
    d, x, y = axes(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    w.part = "stack"
    m = round(tall / 38)
    for i in range(m):
        for q in range(4):
            o = a * math.cos(q * math.pi / 2) + b * math.sin(q * math.pi / 2)
            w.plate(c + n * tall * (i + 0.5) / m + o * 9, o, n, (15, 5, tall / m * 0.95), team[2] if i % 2 else W.BLUE)
    for q in range(3):
        o = a * math.cos(q * math.tau / 3) + b * math.sin(q * math.tau / 3)
        w.rod([c + o * 62, c + n * tall * 0.82 + o * 18], 6, 6, 32, W.BLUE, normal=np.cross(n, o), fill=0.95)
        for i in range(1, 6):
            f = i / 7
            p = a * math.cos((q + 1) * math.tau / 3) + b * math.sin((q + 1) * math.tau / 3)
            s = 62 - 44 * f
            w.plate(c + n * tall * 0.82 * f + (o + p) * s / 2, n, W.unit(p - o), (5, 5, max(6, s * 1.732 * 0.8)), team[1])
    wind = W.unit(np.cross(H[:, 0], n))
    w.part = "flame"
    top = c + n * (tall + 6)
    for j in range(7):                                           # tongues round a hollow heart
        f = j / 6
        wide = 40 * math.sin(math.pi * (0.16 + 0.78 * f)) + 3
        m = top + n * 21 * j + wind * (5.5 * j ** 1.55)
        ax = W.unit(n * 21 + wind * 8 * (j + 0.5) ** 0.55)
        p, q = W.tangent_pair(ax)
        cnt = max(3, int(math.tau * wide / 22))
        for i in range(cnt):
            e = math.tau * (i + 0.5 * (j % 2)) / cnt + 0.3 * j
            o = p * math.cos(e) + q * math.sin(e)
            w.plate(m + o * wide, o, W.unit(ax + o * (0.35 - 0.8 * f)), (15, 5, 25), team[0])


def globe(w, k, u, v, r):
    """Gas has to be kept in a ball, or it finds the corner."""
    c, n = spot(k, u, v, r + 34)
    a, b = W.tangent_pair(n)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    w.part = "globe"
    rows = max(5, int(math.pi * r / 27))
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        wide = r * math.sin(t)
        cnt = max(4, int(math.tau * wide / 28))
        for i in range(cnt):
            e = math.tau * (i + 0.5 * (j % 2)) / cnt
            o = n * math.cos(t) + (a * math.cos(e) + b * math.sin(e)) * math.sin(t)
            w.plate(c + o * r, o, a * -math.sin(e) + b * math.cos(e), (math.pi * r / rows * 0.90, 8, math.tau * wide / cnt * 0.86), W.BLUE if j == rows // 2 or j == 1 else team[1])
    w.part = "leg"
    for i in range(8):
        e = math.tau * i / 8
        o = a * math.cos(e) + b * math.sin(e)
        p = c + o * (r + 7)
        w.plate(p - n * (r + 34) / 2, o, n, (8, 8, r + 30), team[2])


def tank(w, k, u, v, r, tall):
    """Wide, low and full. The lid floats, so you can see how much is left."""
    c, n = spot(k, u, v)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    w.part = "tank"
    for j in range(round(tall / 26)):
        ring(w, c + n * (13 + 26 * j), n, r, 24.5, 7, W.BLUE if j == 0 else team[2])
    h = tall * (0.35 + 0.1 * (k % 4))
    for q in range(int(r / 27)):
        ring(w, c + n * h, n, r - 22 - 26 * q, 24, 6, team[q % 2], lie=True)
    a, b = W.tangent_pair(n)
    w.part = "stair"
    for i in range(int(tall / 8)):
        e = i * 20.0 / (r + 14) + k
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + n * (6 + 8 * i) + o * (r + 15), n, np.cross(n, o), (17, 4, 15), team[1])


def pipe(w, pts, team, r=9):
    """Four flats and a collar at each bend."""
    w.part = "pipe"
    for a, b in zip(pts, pts[1:]):
        g = b - a
        L = np.linalg.norm(g)
        if L < 20:
            continue
        g = g / L
        p, q = W.tangent_pair(g)
        m = max(1, round((L - 2 * r) / 34))
        for i in range(m):
            c = a + g * (r + (L - 2 * r) * (i + 0.5) / m)
            for o in (p, q, -p, -q):
                w.plate(c + o * r * 0.80, o, g, (r * 1.15, 4, (L - 2 * r) / m * 0.95), team)
    for a in pts[1:-1]:
        w.part = "bend"
        w.plate(a, W.unit(a), W.tangent_pair(W.unit(a))[0], (r * 2.1, r * 2.1, r * 2.1), W.BLUE)


def works(w, k):
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    grand = 1.0 + 0.12 * math.cos(2.3 * k)
    big, n, cut = column(w, k, 0, 0, 50, 430 * grand, 4, 1, 0)
    two, n2, cut2 = column(w, k, -128, 62, 33, 300 * grand, 2, -1, 1)
    stack(w, k, 40, -205, 470 * grand)
    globe(w, k, 166, 76, 74)
    globe(w, k, 58, 206, 60)
    tank(w, k, -96, -112, 62, 104)
    tank(w, k, 178, -96, 54, 78)
    d, x, y = axes(k)

    def out(u, v, h):
        return spot(k, u, v, h)[0]
    # four things come off at four heights and each goes to its own place
    for h, t, (gu, gv, gh) in ((cut[3], 0, (58, 206, 164)), (cut[2], 1, (166, 76, 192)), (cut[1], 2, (178, -96, 84)), (cut[0], 1, (-96, -112, 112))):
        L = math.hypot(gu, gv)
        i, o = 66, 118              # out past the landings, down the side, across, and down again
        low = gh + 44
        aim = (gu / L, gv / L)
        pipe(w, [out(aim[0] * i, aim[1] * i, h), out(aim[0] * o, aim[1] * o, h), out(aim[0] * o, aim[1] * o, low), out(gu, gv, low), out(gu, gv, gh)], team[t])
    pipe(w, [out(-64, 30, cut2[1] + 6), out(-96, 46, cut2[1] + 6)], team[2])
    w.part = "furnace"                                           # where it all starts: a box with a glow in the door
    f, m = spot(k, -215, -10)
    s = W.unit(x - m * (x @ m))
    t = np.cross(m, s)
    for i in range(3):
        for z in (1, -1):
            for j in range(3):
                w.plate(f + s * (i - 1) * 27 + t * z * 40 + m * (13 + 26 * j), t * z, s, (24, 7, 25), W.BLUE if j else team[0])
        w.plate(f + s * (i - 1) * 27 + m * 82, m, s, (76, 7, 25), team[1] if i == 1 else W.BLUE)
    for j in range(3):
        w.plate(f + s * 24 + m * (13 + 24 * j), s, t, (21, 6, 62 - 18 * j), team[j % 2])
    pipe(w, [f + m * 96, spot(k, -215, -10, 150)[0], out(-60, -2, 150)], team[0], 11)


def rack(w):
    """Between one works and the next, three pipes side by side on hoops. It is one long river, and it only goes one way."""
    near = set()
    for i in range(5):
        for j in sorted((q for q in range(5) if q != i), key=lambda q: -(SPOTS[i] @ SPOTS[q]))[:2]:
            near.add((min(i, j), max(i, j)))
    for m, (i, j) in enumerate(sorted(near)):
        a, b = SPOTS[i], SPOTS[j]
        q = math.acos(max(-1, min(1, a @ b)))
        s = W.unit(np.cross(a, b))
        n = int(q * 500 / 33)
        for t in range(n):
            f = 0.32 + 0.36 * (t + 0.5) / n
            u = (a * math.sin((1 - f) * q) + b * math.sin(f * q)) / math.sin(q)
            u = W.unit(u)
            g = np.cross(s, u)
            for v in (-1, 0, 1):
                w.part = "rack"
                w.plate(u * (G0 + 62) + s * v * 21, u, g, (15, 13, 0.36 * q * 518 / n * 0.95), W.TEAMS[(m + v) % 3])
            if t % 5 == 2:
                w.part = "hoop"
                for z in (1, -1):
                    w.plate(u * (G0 + 24) + s * z * 38, s, u, (8, 7, 62), W.BLUE)
                w.plate(u * (G0 + 47), u, s, (8, 6, 66), W.BLUE)


def ground(w):
    """Concrete in slabs, with a lit road round every works."""
    for i, d in enumerate(W.fibonacci(2200) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        road = 330 < q < 358
        w.part = "road" if road else "floor"
        w.plate(d * (G0 - 14), d, t, (25, 6, 28), W.TEAMS[k % 3] if road else W.BLUE)
        if i % 13 == 0 and q > 310:
            w.sow(d * (G0 - 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 13) % 3])


def build(w):
    for k in range(5):
        works(w, k)
    rack(w)
    ground(w)
    land.first(w, "flame", "bend", "stair", "landing", "drum", "globe", "furnace", "leg", "stack", "tank", "rack", "hoop", "pipe", "road", "floor")


def by(k, u, v, h, look=200, fov=80, lu=0, lv=0):
    p, n = spot(k, u, v, h)
    return {"pos": p.tolist(), "target": spot(k, lu, lv, look)[0].tolist(), "fov": fov, "up": n.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "works": by(0, 380, -40, 300, 230, 80),
    "stairs": by(1, 20, -130, 170, 330, 92),
    "tanks": by(2, 330, 230, 190, 130, 84, 90, 110),
    "flare": by(3, 60, -420, 520, 480, 78, 40, -205),
    "over": by(4, -250, 220, 520, 160, 84),
}
PARTS = {"nucleus": "Traffic", "membrane": "Secretbase", "cytoplasm": ("Repairs", "streams"), "sky": "Dockside"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Swallow", "Space", 5), ("Beetle", "Mass", 5), ("Silkmoth", "Time", 4))]
HIVES = []
