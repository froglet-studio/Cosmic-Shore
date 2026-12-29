"""It was four little stars in a row, and in the morning they had changed places.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threestarsthenfour"
SEED = 2847
NAME = "They Were on the Other Side Last Night"
DESCRIPTION = "He had made it himself out of an organ pipe and two bits of glass, and he had a look at the moon, and it had got mountains. So then he had a look at the big bright one. There were three little stars beside it, in a line, two on this side and one on that. It was very pretty and he drew it. And the next night they were all on the other side. He thought that it must be his sums. The night after that it was cloudy, and I do not know how he stood it. Then there were two. Then there were four. He drew it every night, a round thing and some dots, on the back of a letter. They were not stars. They were going round it. And if there was something that went round something else, then not everything went round us. It was only a few dots. They showed him the tools that they had for people who said that kind of thing, and he was an old man by then. The dots have not stopped."
SUBJECT = "Galileo Galilei, the four moons of Jupiter, Galilean satellites, Io Europa Ganymede Callisto, January 1610, telescope, Sidereus Nuncius, notebook sketches night by night"
ORIGIN = {
    "maker": "an organ pipe, two bits of glass and a clear night",
    "today": "it is the thirteenth of January, and there are four",
    "needs": "somebody who will come and look down it for themselves",
}
MOON, TUBE, PAGE = W.TEAMS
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
LEAN = W.unit(np.array([0.16, 0.93, -0.33]))
A = W.unit(np.cross(LEAN, Z))
B = np.cross(LEAN, A)
#              how far out, how far it goes in a night, where it began, how big
MOONS = ((500.0, 3.55, 0.7, 66.0), (650.0, 1.77, 2.9, 62.0), (840.0, 0.88, 4.6, 104.0), (1030.0, 0.38, 1.1, 92.0))


def at(k, night):
    r, day, start, _ = MOONS[k]
    g = start + day * night
    o = A * math.cos(g) + B * math.sin(g)
    return o * r, np.cross(LEAN, o)


def moon(w, c, r, dom, n):
    for q in W.fibonacci(n):
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 12, r * 3.0 / math.sqrt(n)), dom if q @ np.array([0.3, 0.6, -0.74]) > -0.25 else W.BLUE)


def page(w, c, face, night):
    """One night, on the back of a letter: a round thing, and some dots."""
    face = W.unit(face)
    s = W.unit(np.cross(UP, face))
    v = np.cross(face, s)
    for x in range(-4, 5):
        for y in range(-1, 2):
            w.part = "paper"
            w.plate(c + s * 33 * x + v * 37 * y - face * 7 * math.cos(x * 0.8), face, v, (31, 10, 35), W.BLUE)
    for i in range(8):
        g = math.tau * i / 8
        w.part = "ink"
        w.plate(c + face * 20 + s * 17 * math.cos(g) + v * 17 * math.sin(g), face, s * math.cos(g) + v * math.sin(g), (14, 17, 14), PAGE)
    for k in range(4):
        x = (at(k, night)[0] @ A) / 1050 * 138
        if abs(x) > 27:
            w.part = "ink"
            w.plate(c + face * 20 + s * x, face, v, (24, 20, 24), PAGE)


def build(w):
    for k, (r, day, start, size) in enumerate(MOONS):
        n = round(math.tau * r / 37)
        for i in range(n):                                                   # the way it goes
            g = math.tau * i / n
            o = A * math.cos(g) + B * math.sin(g)
            w.part = "path"
            w.plate(o * r, LEAN, np.cross(LEAN, o), (18, 14, 30), W.BLUE if i % 2 else MOON)
        c, t = at(k, 6)
        w.part = "moon"
        moon(w, c, size, MOON, 72 if size > 70 else 40)
        for m in range(1, 6):                                                # where it was on the other nights
            c = at(k, 6 - m)[0]
            w.part = "ghost"
            moon(w, c, size * (0.62 - 0.06 * m), MOON if m < 4 else W.BLUE, 12)
    d = W.unit(np.array([0.70, 0.62, 0.36]))                                 # the pipe, on a stand
    o = np.array([-250.0, -590.0, -760.0])
    a, b = W.tangent_pair(d)
    for m in range(16):
        r = 34 if m < 6 else 43 if m < 11 else 52
        for i in range(9):
            g = math.tau * i / 9
            q = a * math.cos(g) + b * math.sin(g)
            w.part = "tube"
            w.plate(o + d * (31 * m) + q * r, q, d, (r * 0.62, 12, 28), PAGE if m in (0, 5, 10, 15) else TUBE if i % 2 else W.BLUE)
    j = o + d * 210
    for k in range(3):
        g = math.tau * k / 3 + 0.4
        foot = np.array([j[0] + 120 * math.cos(g), -830.0, j[2] + 105 * math.sin(g)])
        T.limb(w, [j - UP * 60, foot], 12, TUBE, 27)
    f = W.unit(np.array([0.9, 0, 0.35]))
    man(w, o - UP * 262 - f * 72, UP, f, TUBE, 1.32, ((0.8, 0.45), (0.8, 0.2)), hat=TUBE, part="man")
    for k, (x, z) in enumerate(((330.0, -760.0), (440.0, -690.0), (545.0, -600.0))):     # people who have been asked to look, and one who will not
        g = W.unit(np.array([-0.9, 0, -0.1])) * (1 if k < 2 else -1)
        man(w, np.array([x, -845.0, z]), UP, g, (PAGE, TUBE, PAGE)[k], (1.3, 1.2, 1.4)[k], ((0.5, 0.7), (0.3, 0.3)) if k < 2 else ((0.7, 0.3), (0.7, 0.3)), hat=(None, PAGE, TUBE)[k], part="man")
    for i in range(260):                                                     # the roof that he did it from
        g = i * W.GOLDEN
        r = 760 * math.sqrt((i + 0.5) / 260)
        p = np.array([r * math.cos(g), -862.0, r * math.sin(g)])
        if p[2] < -330 and fits(p, 480, 1150):
            w.part = "roof"
            w.plate(p, UP, [math.cos(g), 0, math.sin(g)], (52, 12, 40), PAGE if i % 4 == 0 else W.BLUE)
    for k in range(14):                                                      # every night, one above another, round behind
        g = 1.25 + (math.tau - 2.5) * (k + 0.5) / 14
        y = 430.0 + (150 if k % 2 else -40)
        r = 860.0 if k % 2 else 960.0
        page(w, np.array([r * math.sin(g), y, -r * math.cos(g)]), np.array([-math.sin(g), -0.35, math.cos(g)]), k)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "moon", "ghost", "tube", "man", "ink", "paper", "path", "roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 170, -1158], [0, -40, 0], 118),
    "pipe": eye([-60, -420, -1080], [40, -480, -500], 100),
    "nights": eye([0, 120, -1040], [-700, 420, 500], 104),
    "above": eye([200, 1080, -420], [0, -120, 0], 108),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Observatory", "cytoplasm": ("Stargazing", "even"), "sky": "Giantrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
