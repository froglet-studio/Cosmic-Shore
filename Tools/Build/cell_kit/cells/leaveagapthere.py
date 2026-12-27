"""He left some gaps, and he told them what would be in them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leaveagapthere"
SEED = 2839
NAME = "There Ought to Be One Here"
DESCRIPTION = "He wrote all of them on cards. There were sixty-three, one card for every sort of stuff that there is, with what it weighs and what it is like. He took them on the train. He liked playing patience, so he laid them out in rows, and moved them about, and he had been at it for three days and he had not been to bed. If you go from the light ones to the heavy ones then they get more and more like something, and then it starts again. It is like a tune. But it did not quite come out. Anybody else would have pushed them up. He left a hole. He said, there ought to be one here, and nobody has found it yet, and it will be a grey sort of metal, and it will melt if you hold it, and it will weigh this much. They thought that he was a bit much. It took them six years, and somebody found it in a rock, and wrote to say it did not weigh what he had said. He wrote back and told them to weigh it again. He had his hair cut once a year."
SUBJECT = "Mendeleev's periodic table, element cards laid out like patience, gaps for undiscovered elements gallium and germanium, Dmitri Mendeleev, atomic weight, St Petersburg 1869"
ORIGIN = {
    "maker": "a man on a train who liked playing patience",
    "today": "he has been at it for three days, and it has nearly come out",
    "needs": "somebody to go and find the ones that are not there",
}
LIGHT, HEAVY, GAP = W.TEAMS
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

# The cards, as he had them. A dot is where he said that there ought to be one.
ROWS = (("H",),
        ("Li", "Be", "", "", "", "", "", "", "", "", "", "", "B", "C", "N", "O", "F"),
        ("Na", "Mg", "", "", "", "", "", "", "", "", "", "", "Al", "Si", "P", "S", "Cl"),
        ("K", "Ca", ".", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", ".", ".", "As", "Se", "Br"),
        ("Rb", "Sr", "Y", "Zr", "Nb", "Mo", ".", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn", "Sb", "Te", "I"),
        ("Cs", "Ba", "La", "Ce", "Ta", "W", ".", "Os", "Ir", "Pt", "Au", "Hg", "Tl", "Pb", "Bi"),
        ("", "", "Di", "Er", "Th", "U"))
METAL = {"B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "As", "Se", "Br", "Te", "I", "H"}


def card(w, c, f, u, dom, marks, gap=False, part="card"):
    """A card, which has gone a little bit soft at the corners."""
    f = W.unit(f)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    for x in range(3):
        for y in range(4):
            rim = x != 1 or y in (0, 3)
            if gap and not rim:
                continue
            p = c + s * 42 * (x - 1) + u * 42 * (y - 1.5)
            if fits(p, 455, 1168):
                w.part = part
                w.plate(p, f, u, (39, 17 if gap else 9, 39), dom if gap else W.BLUE)
    if gap:                                                                  # what will be in it
        for y in (-1, 1):
            w.part = "guess"
            w.plate(c + u * 18 * y, f, s, (12, 12, 26), dom)
        return
    for i in range(marks):                                                   # how heavy it is, in strokes, and a bar across the top
        w.part = "mark"
        w.plate(c + f * 11 + s * (26 * (i % 4) - 39) + u * (12 - 46 * (i // 4)), f, u, (13, 10, 38), dom)
    w.part = "mark"
    w.plate(c + f * 11 + u * 62, f, s, (22, 10, 104), dom)


def build(w):
    known = [q for r in ROWS for q in r if q and q != "."]
    assert len(known) == 63 and len(set(known)) == 63                        # that is how many there were
    n = 0
    for i, row in enumerate(ROWS):
        for j, name in enumerate(row):
            if not name:
                continue
            g = math.radians(-90 + 33 + 17.2 * (j + 0.4))                    # in one long bend, right round behind the core and back
            o = np.array([math.cos(g), 0, math.sin(g)])
            y = 520 - 186 * i
            r = math.sqrt(1055 ** 2 - (y * 0.92) ** 2)
            lean = 0.55 * y / 1000
            f = -o - UP * lean
            c = o * r + UP * y
            if name == ".":
                card(w, c, f, UP, GAP, 0, True)
                continue
            n += 1
            card(w, c, f, UP, LIGHT if name in METAL else HEAVY, 1 + (n - 1) * 8 // 63)
    c = np.array([40.0, -800.0, -690.0])                                     # him, sitting on his trunk, with one left over
    f = W.unit(np.array([-0.35, 0, -0.93]))
    s = np.cross(UP, f)
    k = 1.7
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    for x in range(-1, 2):
        for z in range(-2, 3):
            for y in (0, 1):
                w.part = "trunk"
                w.plate(h(24 * x - 10, 12 + 25 * y, 26 * z), UP, f, (41, 38, 37), GAP if (z + 2) % 2 == 0 else W.BLUE)
    w.part = "man"
    T.limb(w, [h(-10, 66), h(-8, 100), h(-6, 132)], 25 * k, HEAVY, 19 * k)
    for q in W.fibonacci(30):
        w.plate(h(0, 170) + q * 28 * k, q, W.tangent_pair(q)[0], (18 * k, 10 * k, 18 * k), W.BLUE if q @ f > 0.35 else LIGHT)
    for i in range(11):                                                      # hair that is cut once a year, and the beard
        g = math.tau * i / 11
        o = f * math.cos(g) + s * math.sin(g)
        front = o @ f > 0.4
        for m in range(4 if front else 3):
            w.part = "hair"
            w.plate(h(0, 158 - 20 * m if front else 176 - 24 * m) + o * (29 + (3 if front else 7) * m) * k, o, UP - o * 0.2, (17 * k, 9 * k, 22 * k), LIGHT)
    for e in (-1, 1):
        w.part = "man"
        T.limb(w, [h(4, 60, 13 * e), h(50, 62, 15 * e), h(56, 28, 16 * e), h(62, 4, 16 * e)], 12 * k, W.BLUE, 19 * k)
        T.limb(w, [h(-6, 126, 28 * e), h(18, 98, 44 * e), h(56, 106, 30 * e)], 10 * k, HEAVY, 18 * k)
    card(w, h(74, 124, 34), f + UP * 0.3, UP, HEAVY, 5, False, "hand")
    rng = np.random.default_rng(1869)
    for i in range(15):                                                      # some that he has tried and thrown down
        g = math.tau * i / 15
        p = np.array([math.cos(g) * 640, -760.0 + 40 * rng.random(), math.sin(g) * 560])
        if abs(p[0]) < 260 and p[2] < 0:
            continue
        a = rng.uniform(0, math.tau)
        card(w, p, UP + 0.3 * rng.normal(size=3), [math.cos(a), 0, math.sin(a)], (LIGHT, HEAVY)[i % 2], 1 + i % 8, False, "thrown")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "hair", "mark", "guess", "hand", "card", "trunk", "thrown")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -40, 0], 118),
    "man": eye([-60, -500, -1130], [20, -620, -600], 90),
    "gaps": eye([-420, 240, -420], [900, -40, 500], 100),
    "side": eye([-760, 420, -880], [0, -60, 0], 112),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Bottles", "cytoplasm": ("Confetti", "even"), "sky": "Letter"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
