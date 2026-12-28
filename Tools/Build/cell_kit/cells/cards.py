"""Houses of cards on a dealt table, and between them whole packs caught in the air.

A house is tents of two cards with a flat card across each pair of tops, one tent fewer to every storey. From the top of one house to the
foot of the next a pack springs over in a long arc, every card turned a little further than the last. The table is dealt in fans.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "cards"
SEED = 373
NAME = "House of Cards"
DESCRIPTION = "Card houses stand five storeys high with a way through every tent. Run the tunnels at the bottom, then ride the arc of a springing pack from one house to the next."
ORIGIN = {
    "maker": "flat grazers that sleep leaning on each other, and climb on the sleepers to sleep higher",
    "today": "a grazer that stops moving is alone where it stopped (ECOSYSTEM 41.3.3)",
    "needs": "a creature that rests against another, and a colony that rests in storeys",
}
CARD = (76.0, 112.0)
HOUSES = W.fibonacci(10)


def card(w, c, n, up, team, size=CARD, pips=1, border=True):
    """One card: its face in two halves, its back another colour, and its pips standing a little proud."""
    n = W.unit(n)
    up = W.unit(up - n * (up @ n))
    x = np.cross(up, n)
    a, b = size
    for s in (-1, 1):
        w.plate(c + up * s * b * 0.25, n, x, (b * 0.485, 5, a * 0.96), team)
    if pips:
        spots = {1: ((0, 0),), 2: ((0, 0.27), (0, -0.27)), 3: ((0, 0.3), (0, 0), (0, -0.3)), 4: ((-0.22, 0.27), (0.22, 0.27), (-0.22, -0.27), (0.22, -0.27))}[pips]
        for u, v in spots:
            w.plate(c + x * u * a + up * v * b + n * 5.5, n, W.unit(up + x), (15, 3, 15), W.BLUE)


def seat(i):
    d = HOUSES[i]
    u, v = W.tangent_pair(d)
    g = 0.9 * i + 0.4
    a = u * math.cos(g) + v * math.sin(g)
    return d, a, np.cross(d, a), 5 if i % 3 != 1 else 4


LEAN = math.radians(21)
FLOOR = CARD[1] * math.cos(LEAN) + 9
WIDE = 2 * CARD[1] * math.sin(LEAN) + 11


def house(w, i):
    d, a, b, storeys = seat(i)
    w.part = "house"
    base = 474 + 0.5 * (WIDE * storeys / 2) ** 2 / 474 * 0.35
    for s in range(storeys):
        n = storeys - s
        rows = 3 if s == 0 else 2 if s < 3 else 1
        h = base + FLOOR * s
        team = W.TEAMS[i % 3]                                    # one pack to a house, and its floors laid face down in white
        for r in range(rows):
            y = (r - (rows - 1) / 2) * (CARD[0] + 5)
            for k in range(n):
                x = (k - (n - 1) / 2) * WIDE
                for sd in (-1, 1):
                    up = d * math.cos(LEAN) - a * sd * math.sin(LEAN)
                    out = a * sd * math.cos(LEAN) + d * math.sin(LEAN)
                    card(w, d * (h + FLOOR / 2 - 4) + a * (x + sd * (CARD[1] / 2 * math.sin(LEAN) + 4)) + b * y, out, up, team, pips=1 + (k + s + r) % 4)
            for k in range(n - 1):
                x = (k - (n - 2) / 2) * WIDE
                card(w, d * (h + FLOOR - 4) + a * x + b * y, d, a, W.BLUE, (CARD[0], WIDE * 0.95), 0)
                if s in (1, 2) and k == 0 and r == 0:
                    w.sow(d * (h + FLOOR + 1) + a * x + b * y, d, W.CLIMB if s == 1 else W.LEDGE)
    top = d * (base + FLOOR * storeys + 26)
    for k in range(4):                                           # the last card of all, on its corner: an ace
        g = math.tau * k / 4 + math.pi / 4
        w.plate(top + (d * math.sin(g) + a * math.cos(g)) * 17, b, d, (21, 6, 21), W.BLUE)
    return base + FLOOR * storeys


def spring(w, i, j, roof, team, back):
    """A pack let go from the top of house i to the foot of house j."""
    di, dj = seat(i)[0], seat(j)[0]
    n = 40
    P = []
    for t in np.linspace(0, 1, n + 1):
        d = W.unit(W.unit(di) * (1 - t) + W.unit(dj) * t + 0.0)
        g = np.arccos(np.clip(di @ dj, -1, 1))
        d = (math.sin((1 - t) * g) * di + math.sin(t * g) * dj) / math.sin(g)
        side = W.unit(np.cross(di, dj))
        r = min(1090, (roof + 60) * (1 - t) + 540 * t + 640 * t * (1 - t))
        P.append(W.unit(d + side * 0.26 * math.sin(math.pi * t) * (1 if i % 2 else -1)) * r)
    P = np.array(P)
    w.part = "spring"
    for k in range(2, n - 3):
        go = W.unit(P[k + 1] - P[k - 1])
        up = W.unit(np.cross(np.cross(go, W.unit(P[k])), go))
        x = np.cross(up, go)
        roll = 0.11 * k
        u2 = up * math.cos(roll) + x * math.sin(roll)
        # each card tips over as it goes: edge on at the ends, open to the pilot in the middle
        tip = math.pi / 2 * math.sin(math.pi * k / n)
        nn = go * math.cos(tip) + np.cross(u2, go) * math.sin(tip)
        card(w, P[k], nn, u2, team if (k // 4) % 2 else back, (52, 78), 0)
    return P


def fans(w):
    """Hands of nine, held open at nobody's height."""
    rng = np.random.default_rng(SEED)
    room = detail.Room(w)
    laid = 0
    for _ in range(4000):
        if laid == 15:
            break
        d = W.unit(rng.normal(size=3))
        c = d * rng.uniform(640, 1030)
        if not room.free(c, 128, 10):
            continue
        n = W.unit(rng.normal(size=3) + 0.6 * d)
        u, v = W.tangent_pair(n)
        w.part = "hand"
        for k in range(9):
            g = (k - 4) * 0.235
            o = u * math.cos(g) + v * math.sin(g)
            card(w, c + o * 66 - u * 48 + n * (k - 4) * 7.5, n, o, W.TEAMS[laid % 3] if k % 2 else W.BLUE, (58, 92), 1 if k % 2 else 0)
        w.sow(c - u * 60, -u, W.BASKET)
        room.see()
        laid += 1


def table(w):
    """The table, dealt all over: rosettes of cards, each overlapping the next like slates."""
    seats = W.fibonacci(44)
    w.part = "table"
    for i, d in enumerate(seats):
        u, v = W.tangent_pair(d)
        n = 10
        for k in range(n):
            g = math.tau * k / n + 0.7 * i
            o = u * math.cos(g) + v * math.sin(g)
            q = np.cross(d, o)
            c = W.unit(d * 460 + o * 47) * 456
            up = W.unit(c)
            w.plate(c, W.unit(up + q * 0.30), o, (32, 5, 50), (W.RUBY, W.RUBY, W.GOLD)[i % 3] if k % 2 else W.BLUE)
        w.plate(d * 456, d, u, (17, 5, 17), W.BLUE)
        if (HOUSES @ d).max() < math.cos(0.30):
            w.sow(d * 463, d, W.BED if i % 2 else W.WATER)


def draught(w):
    """Somebody has opened a door. What was not leaning on anything is in the air."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 330)
    w.part = "loose card"
    for k, p in enumerate(e.places(70, 80, 205)):
        q = W.unit(p)
        a, b = W.tangent_pair(q)
        n = W.unit(q * math.cos(1.3 * k) + a * math.sin(1.3 * k) + 0.5 * b * math.cos(2.9 * k))
        setting.card(w, p, n, W.unit(a * math.cos(k) + b * math.sin(k)), min(118, 0.98 * float(e.clear(p)[0])), W.TEAMS[k % 2], k // 2, 0.2 + 0.5 * ((k * 0.618) % 1))


def build(w):
    roofs = [house(w, i) for i in range(len(HOUSES))]
    done = set()
    for i in range(len(HOUSES)):
        far = [(abs(np.arccos(np.clip(HOUSES[i] @ HOUSES[j], -1, 1)) - 1.15), j) for j in range(len(HOUSES)) if j != i and (j, i) not in done]
        j = min(far)[1]
        done.add((i, j))
        spring(w, i, j, roofs[i], W.TEAMS[i % 3], W.BLUE)
    draught(w)
    fans(w)
    table(w)


def at(i, x, y, z, tx, ty, tz, fov=86):
    d, a, b, _s = seat(i)
    return {"pos": (d * z + a * x + b * y).tolist(), "target": (d * tz + a * tx + b * ty).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "house": at(0, 130, 470, 640, 0, 0, 700),
    "tunnel": at(2, -0.5 * WIDE * 0, 210, 526, 0, 0, 526, 84),
    "spring": at(3, 260, -330, 900, -40, 0, 860),
    "table": at(5, 330, 230, 640, 60, 60, 480, 92),
}
PARTS = {"nucleus": "Tophat", "membrane": "Thisisyourcard", "cytoplasm": ("Endgame", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.45},
    {"species": "RockJasmine", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.7},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Coral", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 1.1},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 5), ("Beetle", "Mass", 5), ("Silkmoth", "Time", 5), ("Dragonfly", "Space", 4), ("FrilledLizard", "Charge", 3))]
HIVES = []
