"""One at a time, and never a big one on top of a little one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "neverontopofalittle"
SEED = 2812
NAME = "When They Have Finished It Will Be the End of the World"
DESCRIPTION = "There are three poles and sixty-four plates, and they started off all on the one pole with the biggest at the bottom. They have to get them onto that pole over there. You may only move one at a time. You may never put a big one down on top of a little one. That is all. Some monks are doing it, and they do one every second, all day and all night, and they have got it written down that when the last one goes on then that will be the end of the world. You need not pack. If they never drop one, and they never stop for soup, it will take five hundred and eighty thousand million years. The youngest one has worked out that the little plate moves every other go. He does the little plate. He says it is not very interesting but he does get to sit by the window."
SUBJECT = "The Tower of Hanoi puzzle, Tower of Brahma, sixty-four discs on three pegs, monks moving one disc at a time, never a larger on a smaller, recursion, exponential, two to the power sixty-four"
ORIGIN = {
    "maker": "somebody who was asked for a puzzle, and some monks",
    "today": "it is the little plate's go, as it is every other time",
    "needs": "five hundred and eighty thousand million years, and no soup",
}
FIRST, SECOND, THIRD = W.TEAMS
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
PLATES = 13
GONE = 5461 + 24                                # how many goes they have had


def poles():
    """Which plate is on which pole. It is played, by the rule, from the beginning."""
    on = [list(range(PLATES, 0, -1)), [], []]
    step = 0

    def move(n, a, b, c):
        nonlocal step
        if n == 0 or step >= GONE:
            return
        move(n - 1, a, c, b)
        if step < GONE:
            assert not on[b] or on[b][-1] > on[a][-1]
            on[b].append(on[a].pop())
            step += 1
        move(n - 1, c, b, a)
    move(PLATES, 0, 1, 2)
    return on


def frame(i):
    g = math.radians((90, 210, 330)[i])
    u = np.array([math.cos(g), math.sin(g), 0.0])
    return u, np.array([-u[1], u[0], 0.0]), np.array([0, 0, -1.0])


def plate(w, c, u, s, f, n, dom):
    """One of the plates. n is how big, from one up."""
    R = 96 + 24 * n
    for r, thick, wide in ((R - 22, 68, 44), (R - 70, 40, 46), (R - 118, 40, 44), (R - 166, 40, 44), (R - 214, 40, 44)):
        if r < 34:
            continue
        k = max(7, int(math.tau * r / 46))
        for j in range(k):
            g = math.tau * (j + 0.5 * (n % 2)) / k
            o = s * math.cos(g) + f * math.sin(g)
            w.part = "plate"
            w.plate(c + o * r, u, np.cross(u, o), (wide, thick, math.tau * r / k * 0.92), W.BLUE if wide == 46 and j % 2 else dom)


def pole(w, i, stack):
    u, s, f = frame(i)
    dom = W.TEAMS[i]
    for m in range(16):
        c = u * (470 + 43 * m)
        for k in range(6):
            g = math.tau * k / 6
            o = s * math.cos(g) + f * math.sin(g)
            w.part = "pole"
            w.plate(c + o * 17, o, u, (16, 10, 40), W.BLUE)
    for q in W.fibonacci(22):
        if np.linalg.norm(u * 1125 + q * 30) < 1160:
            w.part = "pole"
            w.plate(u * 1125 + q * 30, q, W.tangent_pair(q)[0], (22, 10, 22), dom)
    for j, n in enumerate(stack):
        plate(w, u * (520 + 92 * j), u, s, f, n, dom)
    top = 520 + 92 * len(stack)
    return u, s, f, top


def build(w):
    on = poles()
    small = next(i for i in range(3) if 1 in on[i])
    on[small].remove(1)
    tops = []
    for i in range(3):
        tops.append(pole(w, i, on[i]))
    a, b = frame(small)[0], frame((small + 1) % 3)[0]                        # the little one, on its way over
    way = W.unit(a * 1.0 + b * 1.0)
    c = way * 850 + np.array([0, 0, -330.0])
    plate(w, c, W.unit(way + np.array([0, 0, -0.9])), np.array([-way[1], way[0], 0]), W.unit(np.cross(W.unit(way + np.array([0, 0, -0.9])), np.array([-way[1], way[0], 0]))), 1, W.TEAMS[small])
    man(w, way * 520 + np.array([0, 0, -360.0]), way, np.array([0.2, 0.1, 1.0]) * -1, W.TEAMS[small], 1.5, ((0.5, 1.35), (0.5, 1.35)), part="monk")
    robe(w, way * 520 + np.array([0, 0, -360.0]), way, W.TEAMS[small], 1.5)
    for i in range(3):                                                       # the others, who have got the rest of them to do
        u, s, f, top = tops[i]
        v = frame((i + 2) % 3)[0]
        g = W.unit(u * 0.35 + v * 1.0)
        if g @ way > 0.9:
            continue
        for e, k in ((0, 1.25), (1, 1.05)):
            p = g * 420 + np.array([0, 0, -400.0 + 800 * e])
            d = W.TEAMS[(i + e + 1) % 3]
            man(w, p, g, W.unit(u - g * (u @ g)), d, k, ((0.9, 0.5), (0.9, 0.2)), part="monk")
            robe(w, p, g, d, k)
    for i in range(150):                                                     # the floor, which is round
        q = W.fibonacci(150)[i]
        if q[2] > 0.92 or q[2] < -0.80 or any(q @ frame(j)[0] > 0.93 for j in range(3)):
            continue
        w.part = "floor"
        w.plate(q * 482, q, W.tangent_pair(q)[0], (66, 12, 66), W.BLUE)


def robe(w, c, u, dom, k):
    """They all have the same coat."""
    a, b = W.tangent_pair(W.unit(u))
    for m in range(3):
        r = (54 - 8 * m) * k
        for j in range(12):
            g = math.tau * j / 12
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "robe"
            w.plate(c + u * (22 + 34 * m) * k + o * r, o + 0.2 * u, u, (r * 0.5, 9, 31 * k), dom if j % 4 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "plate", "robe", "monk", "pole", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1174], [0, 0, 0], 118),
    "little": eye([-520, 330, -980], [-260, 420, -200], 96),
    "side": eye([1040, 420, -300], [0, 0, 0], 112),
    "above": eye([240, 1110, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Onetopofanother", "cytoplasm": ("Coin", "even"), "sky": "Portholes"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
