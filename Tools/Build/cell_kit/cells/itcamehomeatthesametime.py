"""They lit it at both ends, more or less, and the two bits came home together.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itcamehomeatthesametime"
SEED = 2860
NAME = "It Made No Difference Which Way They Went"
DESCRIPTION = "Everybody knew that there was something that light went along in. It stood to reason. Waves go in the sea. And if we are going round the sun at such a rate then there must be a wind of it in your face, and you ought to be able to tell. So there were two men in a cellar, and they had a great flat stone floating in a bath of mercury, so that it would not shake, and they turned it round very slowly and walked along beside it with an eye to a hole. They had cut some light in half. One half went up and back. The other half went across and back. It is harder to swim up a river and back than it is over and back, you can try it. So one of them would be late. They walked round and round. They did it at noon and at six o'clock. And the two halves came home at the same time, every time, whatever they did. They were most upset. It was the best thing that ever did not happen to anybody. There is not any wind. There is nothing there for it to go in, and it goes."
SUBJECT = "The Michelson-Morley experiment, luminiferous aether, interferometer, beam splitter, sandstone slab floating on mercury, Cleveland 1887, speed of light, interference fringes"
ORIGIN = {
    "maker": "two men in a cellar, and a bath of mercury",
    "today": "it has come home at the same time again",
    "needs": "a wind, and there is not one",
}
LIGHT, STONE, MEN = W.TEAMS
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

LEVEL = W.unit(np.array([0.0, 0.94, -0.34]))     # it is tipped up a little, for you to see
A = W.unit(np.cross(LEVEL, Z))
B = np.cross(LEVEL, A)
TURN = 0.52                                      # how far round they have got
E = A * math.cos(TURN) + B * math.sin(TURN)
F = np.cross(LEVEL, E)


def at(x, y, up=0.0):
    return E * x + F * y - LEVEL * (600 - up)


def mirror(w, c, n, tall=108, dom=None):
    n = W.unit(n)
    s = np.cross(LEVEL, n)
    for x in (-1, 1):
        for y in (-1, 1):
            w.part = "mirror"
            w.plate(c + s * 27 * x + LEVEL * 27 * y, n, LEVEL, (51, 15, 51), W.BLUE)
        for y in range(-2, 3):
            w.plate(c + s * 62 * x + LEVEL * 25 * y, n, LEVEL, (15, 26, 23), STONE)
    for m in range(2):
        w.plate(c - LEVEL * (68 + 24 * m) - n * 4, n, LEVEL, (24, 24, 22), STONE)


def beam(w, a, b, dom, part, wide=15):
    d = b - a
    long = np.linalg.norm(d)
    n = max(1, round(long / 38))
    for m in range(n):
        p = a + d * (m + 0.5) / n
        if fits(p, 440, 1165):
            w.part = part
            w.plate(p, LEVEL, d, (wide, wide, long / n * 0.8), dom if m % 4 else W.BLUE)


def build(w):
    for x in range(-7, 8):                                                   # the stone
        for y in range(-7, 8):
            edge = max(abs(x), abs(y)) == 7
            p = at(74 * x, 74 * y, 0)
            if fits(p, 470, 1165):
                w.part = "stone"
                w.plate(p, LEVEL, E, (70, 28 if edge else 12, 70), STONE if edge or (x + y) % 6 == 0 else W.BLUE)
    for i in range(74):                                                      # the bath that it floats in
        g = math.tau * i / 74
        o = A * math.cos(g) + B * math.sin(g)
        for r, up, dom in ((842, -40, MEN), (806, -66, W.BLUE), (870, -78, W.BLUE)):
            p = o * r - LEVEL * (600 - up)
            if fits(p, 470, 1168):
                w.part = "bath"
                w.plate(p, LEVEL if r != 870 else o, np.cross(LEVEL, o), (34, 14, math.tau * r / 74 * 0.93), dom if i % 2 or r != 842 else W.BLUE)
    u = 104.0                                                                # there it goes. It is cut in half, in the middle
    mid = at(0, 0, 118)
    n = E + F
    s = np.cross(LEVEL, W.unit(n))
    for y in (-1, 0, 1):
        for x in (-1, 1):
            w.part = "half"
            w.plate(mid + s * 24 * x + LEVEL * (25 * y - 4), n, LEVEL, (45, 12, 23), LIGHT if y else W.BLUE)
    ends = []
    for k, d in enumerate((E, F, -E, -F)):
        t = np.cross(LEVEL, d)
        for j in (-1, 1):
            c = mid + d * 455 + t * 92 * j - LEVEL * 10
            mirror(w, c, -d)
    for d, dom in ((E, LIGHT), (F, LIGHT)):                                  # up and back, and over and back
        t = np.cross(LEVEL, d)
        for j in range(4):
            a = mid + d * 432 * (1 if j % 2 == 0 else -1) + t * (-105 + 62 * j)
            b = mid - d * 432 * (1 if j % 2 == 0 else -1) + t * (-105 + 62 * (j + 1))
            if j == 0:
                beam(w, mid + d * 40, a, dom, "light")
            beam(w, a, b, dom, "light")
    c = at(-455, 330, 60)                                                    # the lamp that it came from
    for q in W.fibonacci(26):
        w.part = "lamp"
        w.plate(c + LEVEL * 60 + q * np.array([40, 52, 40]), q, W.tangent_pair(q)[0], (27, 12, 27), LIGHT if q[1] > -0.3 else W.BLUE)
    beam(w, c + LEVEL * 60 + W.unit(mid - c) * 56, mid - W.unit(mid - c) * 46, LIGHT, "light", 18)
    for i in range(10):                                                      # round and round they go, with an eye to the hole
        g = math.tau * (i + 0.35) / 10
        o = A * math.cos(g) + B * math.sin(g)
        p = o * 935 - LEVEL * 690
        t = np.cross(LEVEL, o)
        if fits(p, 480, 1170) and fits(p + UP * 250, 470, 1170):
            man(w, p, UP, t * 0.8 - o * 0.6, MEN if i % 3 else LIGHT, 1.2, ((0.5, 0.35), (0.3, -0.5)), stride=0.8 if i % 2 else -0.8, hat=MEN, part="man")
    for k in range(13):                                                      # and what they saw, light and dark and light, and it never moved
        a = -1.05 + 2.1 * k / 12
        for m in range(17):
            b = 0.55 + 0.72 * m / 16
            o = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
            w.part = "fringe"
            w.plate(o * 1010, -o, np.cross(o, X), (62 * math.cos(b) + 14, 13, 45), LIGHT if k % 2 == 0 and m % 4 else W.BLUE) if k % 2 == 0 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "half", "mirror", "lamp", "light", "man", "stone", "bath", "fringe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 300, -1125], [0, -120, 0], 118),
    "light": eye([-320, 40, -1080], [0, -420, -160], 100),
    "round": eye([1100, 80, 200], [300, -420, 0], 104),
    "above": eye([0, 1090, -260], [0, -240, 0], 108),
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Signals", "cytoplasm": ("Spark", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
