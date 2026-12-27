"""It is all pipes, and it is on the outside.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "insidesoutside"
SEED = 2933
NAME = "They Have Put It On Inside Out"
DESCRIPTION = "Two men wanted to build a museum, and they were young, and they did it for a joke, really, they never thought that anybody would pick them. There were six hundred and eighty one people who had a go, and it was them. And they said, the trouble with a building is all the pipes. They take up the room. So we will put them on the outside. So they did. The blue ones are for air, and the green ones are for water, and the yellow ones have got the electric in. And the red ones are for people. There is a stair, in a glass pipe, and it goes up the front of it, back and forth, like a caterpillar, and you can see right over Paris. And inside there is nothing. There is only floor. You can put a wall where you like and then you can have it somewhere else on Tuesday. And everybody was so cross. They said that it was a factory. They said that somebody had left the scaffolding up. A lady hit one of them with her umbrella, he was only standing in the street, in the rain, looking up at it, and he said to her that he had made it. And then they opened the door, and there were five times as many as they had thought. They wore the carpet out."
SUBJECT = "Pompidou Centre Paris, Richard Rogers and Renzo Piano, inside-out building, coloured pipes, escalator tube, high-tech architecture 1977"
ORIGIN = {
    "maker": "two young men, who did it for a joke and then had to build it",
    "today": "the pipes are on the outside, and everybody is going up in one of them",
    "needs": "somebody to come and hit it with an umbrella",
}
WATER, PEOPLE, AIR = W.TEAMS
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


def pipe(w, pts, r, dom, part, n=9, step=52.0, bands=0):
    """A pipe, and it goes round corners. A band every so often, where it is bolted."""
    last = None
    for a, b in zip(pts, pts[1:]):
        d = b - a
        m = max(1, int(np.linalg.norm(d) / step))
        ax = W.unit(d)
        x, y = W.tangent_pair(ax)
        for i in range(m):
            p = a + d * (i + 0.5) / m
            band = bands and i % bands == 0
            for e in range(n):
                g = math.tau * e / n
                o = x * math.cos(g) + y * math.sin(g)
                q = p + o * (r + (9 if band else 0))
                if fits(q, 455, 1160):
                    w.part = part
                    w.plate(q, o, ax, (math.tau * r / n * 0.92, 13, np.linalg.norm(d) / m * 0.92), W.BLUE if band else dom)


def build(w):
    F = -600.0                                                               # the front of it
    for i, x in enumerate((-690.0, -590.0, -500.0, 470.0, 560.0, 680.0)):    # up, and then over the top and in
        top = 520 - 60.0 * (i % 3)
        dom = (AIR, WATER, PEOPLE)[i % 3]
        pipe(w, [np.array([x, -700.0, F]), np.array([x, top, F]), np.array([x, top + 90, F + 100]), np.array([x, top + 90, 300.0])], 40, dom, "pipe", bands=6)
    for i, x in enumerate((-300.0, -120.0, 90.0, 280.0)):
        pipe(w, [np.array([x, 560.0, 380.0]), np.array([x, 560.0, F + 130]), np.array([x, 640.0, F + 60]), np.array([x, 770.0, F + 60])], 58, AIR if i % 2 else WATER, "funnel", n=11)
        for e in range(16):                                                  # and it opens at the top, like something on a ship
            g = math.tau * e / 16
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = np.array([x, 800.0, F + 60]) + o * 84
            if fits(p, 455, 1165):
                w.part = "funnel"
                w.plate(p, o - UP * 0.55, UP, (31, 13, 62), AIR if i % 2 else WATER)
    n = 6
    flights = [np.array([-430.0 if k % 2 == 0 else 400.0, -560.0 + 200.0 * k, F - 130]) for k in range(n)]
    for a, b in zip(flights, flights[1:]):                                   # the caterpillar: up and along, and up and back
        d = b - a
        ax = W.unit(d)
        side = np.cross(ax, Z)
        m = int(np.linalg.norm(d) / 46)
        for i in range(m):
            p = a + d * (i + 0.5) / m
            for e in range(9):
                g = -0.35 + 3.85 * e / 8
                o = side * math.sin(g) * (1 if side[1] > 0 else -1) - Z * math.cos(g)
                q = p + o * 74
                if fits(q, 455, 1165) and (i % 2 == 0 or e % 4 == 0):
                    w.part = "stairs"
                    w.plate(q, o, ax, (28, 12, 40), PEOPLE)
            q = p - side * 58 * (1 if side[1] > 0 else -1)
            if fits(q, 455, 1165):
                w.part = "step"
                w.plate(q, UP, X, (40, 16, 96), PEOPLE)
        for i in range(3):
            p = a + d * (0.22 + 0.28 * i) - UP * 52 - Z * 4
            if fits(p + UP * 40, 480, 1130):
                man(w, p, UP, W.unit(np.array([d[0], 0, 0])), AIR, 0.52, ((0.4, 0.2), (0.4, 0.2)), stride=0.5, part="going up")
    for j in range(6):                                                       # nothing inside it, only floor
        y = -620 + 215.0 * j
        for i in range(-12, 13):
            for z in (F + 60, F + 60 + 1080):
                p = np.array([62.0 * i, y, z])
                if fits(p, 455, 1160):
                    w.part = "floor"
                    w.plate(p, UP, X, (57, 20, 34), W.BLUE)
        for i in range(-6, 6):
            for s in (-1, 1):
                a, b = np.array([124.0 * i, y, 560.0]), np.array([124.0 * (i + 1), y + 215.0, 560.0])
                if s < 0:
                    a, b = a + UP * 215, b - UP * 215
                for k in range(3):
                    p = a + (b - a) * (k + 0.5) / 3
                    if fits(p, 455, 1150) and y < 440:
                        w.part = "brace"
                        w.plate(p, Z, b - a, (15, 13, 74), WATER if (i + j) % 2 else AIR)
    for i in range(-14, 15):                                                 # the square, which goes down to it
        for j in range(-15, -9):
            p = np.array([60.0 * i, -735.0 - 8 * (j + 15), 60.0 * j])
            if fits(p, 470, 1160):
                w.part = "square"
                w.plate(p, UP, X, (55, 13, 55), PEOPLE if (i + j) % 4 else AIR)
    man(w, np.array([120.0, -730, -800]), UP, X, WATER, 0.9, ((0.3, 1.0), (0.2, 0.1)), stride=0.3, part="umbrella")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "going up", "umbrella", "stairs", "step", "funnel", "pipe", "brace", "floor", "square")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1175], [0, 0, 0], 112),
    "caterpillar": eye([-820, -420, -960], [300, 120, -640], 88),
    "funnels": eye([620, 900, -900], [-60, 640, -300], 96),
    "square": eye([420, -620, -1060], [-160, 60, -500], 100),
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Bicycles", "cytoplasm": ("Umbrella", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Glasscud", "Time", 3), ("Butterfly", "Time", 3), ("Gecko", "Time", 3))]
HIVES = []
