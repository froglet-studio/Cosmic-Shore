"""The Deinopis: a net-casting spider, thin as a twig, that holds a woven square between its four front limbs and waits to throw it over someone.

THE REAL ANIMAL (Deinopis spinosa): it weaves a new net every night, stretches it to several times its size in an instant, and has the largest eyes of any spider.
THE HYPERSEA'S: N = 2, seen from above. The Weaver sits in its web; this one carries it.

PRISMS: 1 on each limb a side, + 1 sting = 9.
MOTION (science): the hind limbs barely move; the front four push the net forward together and draw it back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -21.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

CAST = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.05, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
WAIT = {"dir": [0.3, 0, 1], "amp": 2.0, "waves": 0.1, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
R = lambda k: K.angles(N)[k]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 5.6), P(4.4, 5.0), P(5.2, 1.0), P(4.6, -5.0), P(3.0, -9.6), P(0.3, -11.0)], (1.8, 1.5), 1.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.16)[0]] + [P(*q) for q in loop(2.6, 4.4, 2.1, 2.3, 10)], (1.5, 2.0), 1.2)          # two eyes that are most of the face
    twig = rib(f"Twig{k}", "Core", [[0, 0, -11.0 - S], P(2.4, -13.6), P(3.4, -20.0), P(4.6, -27.0), P(3.6, -36.0), P(3.0, -48.0), P(1.6, -58.0), P(0.3, -63.0)], (1.8, 1.3), 2.1, sway=STILL)          # a body like a bit of stick, with a knuckle in it
    limbs += [cap, lamp, twig]
    for j in range(4):
        z = -20.0 - 9.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((3.4, 4.4, 3.4, 2.8)[j], z - 1.6)], (1.1, 0.9), 1.7, sway=STILL))
    ends = ((15.0, 26.0), (18.0, 12.0))          # the corners of the net on this side: far and near
    arms = []
    for j in range(2):          # the two pairs that hold it
        root = K.along(cap, (0.24, 0.40)[j])[0]
        knee = ((24.0, 9.0), (28.0, -4.0))[j]
        arms.append(rib(f"Stilt{k}_{j}", f"Cap{k}", [root, P(13.0, (3.0, -3.0)[j]), P(*knee), P((knee[0] + ends[j][0]) / 2 + 2.6, (knee[1] + ends[j][1]) / 2 + 1.2), P(*ends[j])], (1.9, 0.8), 1.8, sway=CAST))
    for j in range(2):          # and the two that hold the rest of it up, swept back like twigs
        root = K.along(cap, (0.56, 0.70)[j])[0]
        knee, foot = ((25.0, -21.0), (15.0, -34.0))[j], ((38.0, -40.0), (22.0, -66.0))[j]
        arms.append(rib(f"Stilt{k}_{j + 2}", f"Cap{k}", [root, P(knee[0] * 0.5 + 2.0, knee[1] * 0.55 - 3.0), P(*knee), P((knee[0] + foot[0]) / 2 + 1.4, (knee[1] + foot[1]) / 2), P(*foot)], (1.9, 0.6), 1.8, sway=WAIT))
    limbs += arms
    far, near = arms[0], arms[1]
    lane = lambda u, v, P=P: P((15.0 * u) * (1 - v) + (18.0 * u) * v, 26.0 * (1 - v) + 12.0 * v - 2.2 * (1 - u) * (1 if v < 0.5 else -1) * abs(1 - 2 * v))
    edge = rib(f"Hem{k}", far["name"], [P(*ends[0]), P(15.0, 21.0), P(16.0, 16.5), P(*ends[1])], (0.8, 0.7), 1.7, sway=CAST)
    limbs.append(edge)
    for j in range(5):          # across: the sticky lines
        v = j / 4
        p = min((K.along(edge, i / 80)[0] for i in range(81)), key=lambda q: math.dist(q, lane(1.0, v)))
        limbs.append(rib(f"Line{k}_{j}", f"Hem{k}", [p, lane(0.66, v), lane(0.33, v), lane(0.01, v)], (0.7, 0.7), 1.6, sway=dict(CAST, amp=0.6)))
    for j, u in enumerate((0.33, 0.66)):          # and along
        limbs.append(rib(f"Warp{k}_{j}", f"Line{k}_0", [lane(u, 0), lane(u, 0.33), lane(u, 0.66), lane(u, 1.0)], (0.7, 0.7), 1.6, sway=dict(CAST, amp=0.6)))
    prisms += K.plates(near, (0.36,), (0.5, 1.6, 3.8)) + K.plates(arms[2], (0.36, 0.72), (0.5, 1.6, 3.8)) + K.plates(arms[3], (0.60,), (0.5, 1.6, 3.8))
membranes += [K.web("Twig0", "Twig1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.8, 1.2), every=5.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Line{{k}}_{j}" for j in range(5)] + ["Warp{k}_0", "Warp{k}_1"] + [f"Hoop{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the net opens before you have finished arriving.", grow=[("stream", "Stilt{k}_0", 0.8, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "everything it touches stays touched.", grow=[("blade", "Stilt{k}_2", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Cap{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a twig that is holding a net. Nothing odd here.", grow=[("prop", "Cap{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "arms wide, and the net wider.", grow=[("thread", "Stilt{k}_2", 0.9, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Deinopis",
    "premise": "It made you something. Hold still while it puts it on you.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Net-casting spider (Deinopis spinosa)", "kept": ["a woven net held between four limbs", "a twig of a body", "two enormous eyes"],
              "changed": ["no up: two faces the same", "spinners replaced by a sting"], "vessel": "no hull carries its own net"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Stay still. Then all at once."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
