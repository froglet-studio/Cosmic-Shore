"""The Bocydium: a tiny treehopper carrying an ornament far too big for it: a stalk up from its shoulders with hairy globes on the ends of its arms, and one long thorn trailing back between clear wings.

THE REAL ANIMAL (Bocydium globulare): the globes are hollow. Nobody is certain what they are for.
THE HYPERSEA'S: N = 2, seen from above. Nothing else here carries its own planets.

PRISMS: 1 on the globe arm, 2 on the wing and 1 on the body a side, + 1 sting = 9.
MOTION (science): the wings fold and open; the globes lag behind and wobble.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.3, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 6.0, "waves": 0.2, "pow": 1.2}
BOB = {"dir": [0.3, 1, 0.1], "amp": 1.5, "waves": 0.4, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.9, 2.6), P(4.4, 4.0), P(5.6, 6.4), P(4.0, 8.8), P(0.3, 9.6)], (1.5, 1.2), 1.3)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.42)[0]] + [P(*q) for q in loop(6.8, 6.4, 1.2, 1.3, 8)], (1.6, 1.5), 0.9)
    side = rib(f"Side{k}", None, [P(1.9, 2.6), P(5.6, 0.6), P(6.6, -5.0), P(5.6, -13.0), P(4.0, -22.0), P(1.6, -31.0)], (1.5, 1.1), 1.8)
    limbs += [cap, lamp, side]
    arm = rib(f"Arm{k}", f"Side{k}", [K.along(side, 0.10)[0], P(9.6, 3.6), P(14.4, 6.0), P(18.6, 6.6)], (1.6, 1.3), 1.7, sway=BOB)
    limbs.append(arm)
    globes = [(f"Arm{k}", P(18.6, 6.6), 23.2, 7.0, 4.6)]
    twig = rib(f"Twig{k}", f"Arm{k}", [K.along(arm, 0.50)[0], P(14.0, 1.0), P(17.0, -3.6)], (1.3, 1.1), 1.7, sway=BOB)
    limbs.append(twig)
    globes.append((f"Twig{k}", P(17.0, -3.6), 20.4, -6.6, 3.6))
    for j, (par, start, r, z, w) in enumerate(globes):          # the globes: a ring, two crossing bands, and hairs
        limbs.append(rib(f"Globe{k}_{j}", par, [start] + [P(r - w * math.cos(0.4 * j + 2 * math.pi * i / 14), z + w * math.sin(0.4 * j + 2 * math.pi * i / 14)) for i in range(15)], (1.7, 1.6), 1.6, sway=BOB))
        limbs.append(rib(f"Band{k}_{j}", f"Globe{k}_{j}", [P(r - w, z), P(r - 0.4 * w, z + 0.35 * w), P(r + 0.4 * w, z + 0.35 * w), P(r + w, z)], (1.1, 1.8), 1.6, sway=BOB))
        limbs.append(rib(f"Belt{k}_{j}", f"Globe{k}_{j}", [P(r - w, z), P(r - 0.4 * w, z - 0.35 * w), P(r + 0.4 * w, z - 0.35 * w), P(r + w, z)], (1.1, 1.8), 1.6, sway=BOB))
        for i in range(8):
            t = -2.45 + 0.70 * i
            limbs.append(rib(f"Hair{k}_{j}_{i}", f"Globe{k}_{j}", [P(r + w * math.cos(t), z + w * math.sin(t)), P(r + (w + 3.4) * math.cos(t), z + (w + 3.4) * math.sin(t))], (0.35, 0.15), 2.0, sway=BOB))
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.28)[0], P(11.0, -11.0), P(15.0, -21.0), P(15.6, -32.0), P(12.0, -41.0)], (1.3, 0.8), 2.1, sway=WING)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.48)[0], P(6.0, -22.0), P(6.0, -32.0), P(8.0, -39.0), P(12.0, -41.4)], (0.9, 0.7), 2.1, sway=WING)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 3))
    limbs.append(rib(f"Vein{k}", f"Sail{k}", [K.along(lead, 0.24)[0], P(10.0, -24.0), P(10.6, -34.0), P(11.4, -40.0)], (0.7, 0.6), 2.1, sway=WING))
    thorn = rib(f"Thorn{k}", "Core", [P(0.3, -26.0), P(1.9, -30.0), P(1.7, -38.0), P(1.1, -46.0), P(0.3, -52.0)], (1.2, 0.7), 2.1)          # the long thorn down the middle
    limbs.append(thorn)
    for j, (s, pts) in enumerate(((0.20, ((11.4, -5.6), (19.6, -15.6), (21.0, -22.0))), (0.34, ((13.0, -16.0), (21.4, -28.0), (22.0, -36.0))), (0.60, ((10.0, -30.0), (17.4, -44.0), (17.0, -51.0))))):
        limbs.append(rib(f"Stub{k}_{j}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in pts], (0.9, 0.5), 2.2, sway=HIND))
    prisms += K.plates(lead, (0.44, 0.72), (0.5, 1.4, 3.2)) + K.plates(side, (0.40, 0.62), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Hair{{k}}_{j}_{i}" for j in range(2) for i in range(8)] + [f"Belt{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "small planets, slow orbit.", grow=[("stream", "Sail{k}", 0.9, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "mind the thorn. Mind the hairs. Mind it.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the hat weighs more than the wearer.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a solar system looking for a sun.", grow=[("thread", "Twig{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Bocydium",
    "premise": "It carries four hairy globes on a stalk and has never explained them. You could ask. Others have.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Globe-bearing treehopper (Bocydium globulare)", "kept": ["hairy globes on branching arms", "a long thorn down the back", "clear folded wings"],
              "changed": ["no up: two faces the same, so the ornament lies flat", "a sting past the thorn"], "vessel": "no hull carries its own planets"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Short hops and long pauses. The globes arrive a moment after you do."},
}


K.solid(SPEC, hoops=4)          # drawn flat, then given its thickness
