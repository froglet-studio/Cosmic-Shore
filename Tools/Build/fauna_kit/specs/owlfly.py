"""The Owlfly: it looks like a dragonfly until you see the antennae, as long as its body, each with a knob on the end.

THE REAL ANIMAL (Libelloides macaronius): a cousin of the antlion that hunts on the wing at dusk. Its eyes are each split in two.
THE HYPERSEA'S: N = 2, seen from above. The Dragonfly has no antennae to speak of; this one has a pair of drumsticks.

PRISMS: 2 on the fore wing, 2 on the hind wing a side, + 1 sting = 9.
MOTION (science): fore and hind wings beat a little out of step, and the drumsticks do not move at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.2, 1, 0], "amp": 8.0, "waves": 0.2, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.4, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    feel = rib(f"Drumstick{k}", None, [P(1.6, 12.6), P(6.0, 17.0), P(11.0, 23.0), P(15.6, 30.0)], (1.1, 0.7), 1.9, sway=STILL)
    knob = rib(f"Knob{k}", f"Drumstick{k}", [P(15.6, 30.0), P(14.6, 32.0), P(15.8, 34.8), P(18.2, 35.2), P(19.0, 33.0), P(17.6, 30.4), P(15.6, 30.0)], (1.7, 1.7), 1.2, sway=STILL)
    cap = rib(f"Cap{k}", None, [P(1.6, 12.6), P(5.6, 12.0), P(7.6, 8.4), P(6.4, 4.8), P(3.4, 3.4)], (1.8, 1.6), 1.5)
    lampA = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.38)[0]] + [P(*q) for q in loop(5.2, 9.8, 1.5, 1.4, 8)], (1.5, 1.5), 1.0)          # an eye in two halves
    lampB = rib(f"LampLow{k}", f"Cap{k}", [K.along(cap, 0.66)[0]] + [P(*q) for q in loop(5.0, 6.6, 1.4, 1.2, 8)], (1.5, 1.5), 1.0)
    side = rib(f"Side{k}", f"Cap{k}", [P(3.4, 3.4), P(6.4, 0.0), P(6.6, -6.0), P(4.4, -11.0), P(3.2, -18.0), P(3.6, -32.0), P(2.6, -44.0), P(0.8, -50.0)], (1.8, 1.3), 1.9)
    limbs += [feel, knob, cap, lampA, lampB, side]
    for j in range(5):          # bands down the body
        z = -15.0 - 7.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((3.4, 3.4, 3.6, 3.3, 2.8)[j], z - 1.4)], (1.2, 1.0), 1.6, sway=STILL))
    for n, root, lead_, hem_, phase, plates in (
            ("Fore", 0.12, ((14.0, 3.6), (26.0, 5.0), (38.0, 1.0), (45.0, -6.0)), ((13.0, -5.6), (25.0, -9.0), (36.0, -10.6), (45.0, -6.0)), 0.0, (0.46, 0.74)),
            ("Hind", 0.24, ((13.0, -10.4), (23.0, -14.0), (32.0, -22.0), (36.0, -31.0)), ((8.6, -17.0), (15.0, -27.0), (25.0, -34.0), (36.0, -31.0)), 0.7, (0.46, 0.74))):
        sway = dict(BEAT, phase=phase)
        lead = rib(f"{n}{k}", f"Side{k}", [K.along(side, root)[0]] + [P(*q) for q in lead_], (1.7, 1.1), 2.0, sway=sway)
        hem = rib(f"{n}Hem{k}", f"Side{k}", [K.along(side, root + 0.07)[0]] + [P(*q) for q in hem_], (1.0, 0.8), 2.0, sway=sway)
        limbs += [lead, hem]
        for j in range(5):          # veins, slanting out
            s = 0.24 + 0.15 * j
            p, q = K.along(lead, s)[0], K.along(hem, min(1.0, s + 0.10))[0]
            limbs.append(rib(f"{n}Vein{k}_{j}", f"{n}{k}", [p, q], (0.9, 0.7), 2.0, sway=dict(sway, amp=1.0)))
        spot = lead_[2]
        c = K.along(lead, 0.70)[0]
        h = K.along(hem, 0.72)[0]
        limbs.append(rib(f"{n}Patch{k}", f"{n}{k}", [c, [c[i] * 0.72 + h[i] * 0.28 for i in range(3)], [K.along(lead, 0.86)[0][i] * 0.72 + K.along(hem, 0.86)[0][i] * 0.28 for i in range(3)], K.along(lead, 0.88)[0]], (1.0, 1.6), 1.6, sway=dict(sway, amp=0.8)))          # a dark patch near the end
        prisms += K.plates(lead, plates, (0.5, 1.5, 3.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Hind{k}", f"HindHem{k}", 2, every=9.0))
    membranes.append(K.web(f"Fore{k}", f"ForeHem{k}", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "LampLow{k}", "ForePatch{k}", "HindPatch{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "four wings, two of them always a little late.", grow=[("stream", "Fore{k}", 0.8, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "the drumsticks go first. Then the rest of it.", grow=[("blade", "Drumstick{k}", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a dragonfly that took up percussion.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "everything it has, held out sideways.", grow=[("thread", "Hind{k}", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Owlfly",
    "premise": "You thought it was a dragonfly. It gets that a lot.",
    "role": "predator",
    "symmetry": N,
    "lead": 22.2,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Owlfly (Libelloides macaronius)", "kept": ["antennae as long as the body with a knob on each", "eyes split in two", "four veined wings"],
              "changed": ["no up: two faces the same", "a sting at the end of the body"], "vessel": "no hull carries drumsticks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.4, "feel": "Hawk back and forth. The drumsticks point where you are going."},
}


K.solid(SPEC, hoops=4, line=False)          # drawn flat, then given its thickness
