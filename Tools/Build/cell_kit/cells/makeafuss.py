"""It came off a field in June, and it is a very small hook, and somebody is about to shout.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "makeafuss"
SEED = 2750
NAME = "It Was Only a Bit of Grass and There Is No Need to Shout"
DESCRIPTION = "There is a guard who sits just under the skin of your nose with his pockets full. He has got about a thousand small bags of something that stings, and he is stuck all over with hooks, and each of the hooks is looking for one thing. It was meant for worms. There are not many worms about now. So in comes a bit of grass, off a field, doing no harm at all, and it catches on two of the hooks at once, and that is enough. He lets go of the lot. Everything swells up, and the taps come on, and you sneeze eleven times and say that it must be June."
SUBJECT = "A mast cell bursting with histamine when a grain of pollen catches its antibodies, hay fever, an allergy."
ORIGIN = {
    "maker": "a guard who was told to look out for worms",
    "today": "he has let go of the lot",
    "needs": "a handkerchief",
}
GUARD, POLLEN, STING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AT = W.unit([-0.42, 0.30, -1.0])
GAP = W.unit([0.62, -0.16, -0.80])


def wall(w):
    """Him, all round, with the place where he has come open."""
    R = 690
    for i, d in enumerate(W.fibonacci(1500)):
        a = math.acos(max(-1, min(1, float(d @ GAP))))
        if a < 0.62:
            continue
        lip = a < 0.70
        dent = 70 * math.exp(-(math.acos(max(-1, min(1, float(d @ AT)))) / 0.25) ** 2)
        w.part = "wall"
        w.plate(d * (R - dent + (30 if lip else 12 * math.sin(6 * d[0] + 4 * d[1]))), W.unit(d + (0.8 * W.unit(GAP - d * (d @ GAP)) if lip else 0)), W.tangent_pair(d)[0], (55, 7.5, 55), W.BLUE if lip or i % 7 == 0 else GUARD)


def hook(w, d, r0=712):
    """One of the hooks: a stalk, and two arms at the top of it."""
    a, b = W.tangent_pair(d)
    for k in range(3):
        w.part = "hook"
        w.plate(d * (r0 + 26 + 44 * k), a, d, (17, 17, 40), GUARD)
    for e in (-1, 1):
        u = W.unit(d + 0.95 * a * e)
        for k in range(2):
            w.part = "hook"
            w.plate(d * (r0 + 142) + u * (24 + 42 * k), b, u, (17, 17, 38), GUARD if k == 0 else W.BLUE)


def bags(w):
    """What he has in his pockets, and there it goes."""
    rng = np.random.default_rng(21)
    put = []
    for i in range(9000):
        if len(put) >= 175:
            break
        out = i % 3 == 0
        if out:
            q = W.unit(GAP + 0.52 * rng.normal(size=3))
            p = q * rng.uniform(560, 1105)
            if q @ GAP < 0.80 and np.linalg.norm(p) > 640:
                continue
        else:
            p = W.unit(rng.normal(size=3)) * rng.uniform(515, 622)
        r = rng.uniform(30, 46)
        if any(np.linalg.norm(p - o) < r + z + 12 for o, z in put):
            continue
        put.append((p, r))
        burst = np.linalg.norm(p) > 760
        for k, q in enumerate(W.fibonacci(20)):
            if burst and q @ GAP > 0.45:
                continue
            w.part = "bag"
            w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 0.66, 11, r * 0.66), STING)
        if burst:
            for k in range(7):
                g = W.unit(GAP + 0.7 * rng.normal(size=3))
                c = p + g * (r + rng.uniform(16, 62))
                if fits(c, 470, 1160):
                    w.part = "sting"
                    w.plate(c, g, W.tangent_pair(g)[0], (15, 11, 15), W.BLUE if k % 3 else STING)


def pollen(w, d, r, far, part="pollen"):
    """A bit of grass, which means no harm."""
    c = d * far
    n = int(r * r / 105)
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 3.15 / math.sqrt(n), 13, r * 3.15 / math.sqrt(n)), POLLEN if i % 5 else W.BLUE)
    for q in W.fibonacci(int(r * r / 260)):
        for k in range(2):
            p = c + q * (r + 16 + 22 * k)
            if fits(p, 470, 1165):
                w.part = "spike"
                w.plate(p, W.tangent_pair(q)[0], q, (19 - 9 * k, 19 - 9 * k, 21), POLLEN)


def build(w):
    pollen(w, AT, 132, 985)
    for d, r, far in (([0.95, 0.6, -0.1], 74, 985), ([-1.0, -0.5, 0.2], 86, 985), ([0.1, 1.0, -0.35], 80, 985), ([-0.2, -1.0, -0.45], 72, 985), ([0.3, 0.2, 1.0], 92, 985), ([-0.8, 0.75, 0.6], 70, 985), ([0.8, -0.7, 0.6], 78, 985)):
        pollen(w, W.unit(d), r, far)
    grains = [W.unit(d) for d in ([0.95, 0.6, -0.1], [-1.0, -0.5, 0.2], [0.1, 1.0, -0.35], [-0.2, -1.0, -0.45], [0.3, 0.2, 1.0], [-0.8, 0.75, 0.6], [0.8, -0.7, 0.6])]
    for d in W.fibonacci(118):
        if d @ GAP < 0.74 and d @ AT < 0.955 and all(d @ g < 0.985 for g in grains):
            hook(w, d)
    a, b = W.tangent_pair(AT)
    for e in (-1, 1):
        hook(w, W.unit(AT + 0.15 * a * e), 650)
    bags(w)
    wall(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pollen", "hook", "spike", "bag", "sting", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([330, 160, -1190], [0, 0, 0], 110),
    "pollen": eye([-860, 200, -780], [-300, 200, -760], 92),
    "burst": eye([960, 60, -640], [300, -80, -480], 98),
    "back": eye([-500, 500, 920], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Tractor", "membrane": "Tendrils", "cytoplasm": ("Snowflake", "layers"), "sky": "Longgrass"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
