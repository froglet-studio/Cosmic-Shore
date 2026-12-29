"""The Hummingbird: a needle of a bill, a bead of a body, and two blurs where wings should be.

THE REAL ANIMAL (Trochilidae): the only bird that hovers and flies backward. Its wing turns over at the shoulder, so it lifts on both strokes and the
tip draws a figure of eight, fifty times a second; the bill is as long as the head and body need it to be.
THE HYPERSEA'S: N = 2, seen from above in the hover. The wings are narrow blades swept a little forward, each drawn THREE times, the stroke
before and after beside it, so that it stands still and still looks too fast to see. The tail is a notched fan.

PRISMS: 3 down the first blade of each wing (6) + 3 down each flank (6) + 2 on each half of the tail (4) + 1 sting = 17.
MOTION (science): the body hangs still; the blades sweep in a figure of eight, a beat apart.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -31.0]], girth=(1.6, 0.7), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -31.0], [0, 0, -52.0], [0, 0, -76.0]], girth=(0.4, 0.12), design="whip", step=4.0, sway={"dir": [1, 0, 0], "amp": 1.0, "waves": 0.4})
tails = [tail]
bill = K.grown("Bill", None, [[0, 0, 1.4], [0, 0, 8.0], [0, 0, 14.0], [0, 0, 19.0]], girth=(1.1, 0.15), design="spar", step=2.4)
limbs, membranes, prisms = [bill], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    crown = K.grown(f"Crown{k}", None, [P(1.2, 1.6), P(4.4, 0.6), P(5.4, -3.0), P(3.6, -6.4)], girth=(0.7, 0.5), design="rib", section=2, step=2.0)
    line = [(0.8, -5.6), (4.4, -8.0), (6.6, -13.0), (5.6, -21.0), (2.6, -28.0), (0.8, -31.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.7, 0.35), design="rib", section=2, step=2.4)
    limbs += [crown, flank, K.keel(k, a, "Core", line, 0.9)]
    for j, (ahead, up, girth) in enumerate(((0.0, 0.0, 1.0), (9.0, 6.5, 0.55), (-9.0, -6.5, 0.55))):       # the blade, and the strokes beside it
        W = lambda r, z, ahead=ahead, up=up, a=a: K.lifted(r, a, z + ahead * ((r - 5.0) / 38.0) ** 1.2 if r > 5 else z, up * ((r - 5.0) / 38.0) ** 1.2 if r > 5 else 0.0)
        beat = {"dir": [1, 0, 0], "amp": 11.0, "waves": 0.2, "pow": 1.3, "phase": -0.5 * j}
        fore = K.grown(f"Plume{k}{j}", f"Flank{k}", [K.along(flank, 0.20)[0], W(13.0, -5.0), W(28.0, -3.6), W(43.0, -7.0)], girth=(1.4 * girth, 0.4 * girth), design="spar", section=2, step=3.4, sway=beat)
        hind = K.grown(f"Vane{k}{j}", f"Flank{k}", [K.along(flank, 0.36)[0], W(14.0, -13.4), W(28.0, -11.8), W(43.0, -7.0)], girth=(0.6 * girth, 0.3 * girth), design="spar", section=2, step=3.8, sway=beat)
        limbs += [fore, hind]
        if j == 0:
            membranes.append(K.web(fore, hind, 5))
            prisms += K.plates(fore, (0.34, 0.56, 0.78), (0.6, 1.8, 4.0))
        else:
            membranes.append(K.web(fore, hind, 2))
    prisms += K.plates(flank, (0.36, 0.54, 0.72), (0.6, 1.7, 3.6))
    fan = [K.grown(f"Fan{k}{j}", "Core", [P(0.9, -29.0), P(2.0 + 2.2 * j, -38.0), P(3.0 + 5.4 * j, -50.0 - 1.6 * j)], girth=(0.7, 0.35), design="spar", section=2, step=3.2, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3}) for j in range(3)]
    limbs += fan
    membranes += [K.web(fan[0], fan[1], 3), K.web(fan[1], fan[2], 3)]
    prisms += K.plates(fan[1], (0.50, 0.84), (0.5, 1.8, 3.8))
membranes += [K.web("Crown0", "Crown1", 4), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms.append(K.sting(tail, -75.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "gone already: ribbons off its wing tips.", grow=[("stream", "Plume{k}0", 0.98, (0.5, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the smallest duelist: a blade under each wing.", grow=[("blade", "Plume{k}0", 0.30, (0.5, 0.5, 1.0), 28.0)], thorns=["Vane{k}0"]),
    "Mass": K.form(limbs, N, "the jewel: wings braced to the tail.", grow=[("prop", "Vane{k}0", 0.8, (0.8, -0.5, 0.0), 18.0)], struts=[("Vane{k}0", 0.5, "Fan{k}2", 0.6)]),
    "Space": K.form(limbs, N, "a thread to every flower it has met.", grow=[("thread", "Plume{k}0", 0.98, (1.0, 0.2, 0.6), 42.0), ("thread", "Fan{k}2", 0.97, (0.7, 0.0, -1.0), 40.0)]),
}


SPEC = {
    "species": "Hummingbird",
    "premise": "A needle of a bill, a bead of a body and wings too quick to see, hung in one place in the air. It is the only thing here that can stop.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 3.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trochilidae (the hummingbirds)", "kept": ["a needle bill", "narrow blade wings that blur", "a bead of a body", "a notched fan of a tail"],
              "changed": ["two identical faces", "a sting beyond the fan"], "vessel": "no hull hovers"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 33.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 2.4, "feel": "Stop anywhere. Then be anywhere else."},
}
