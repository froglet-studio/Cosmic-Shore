"""Twin Harrier: a low quartering glider on two long cranked pinions, two hooked claws held out ahead, a long barred tail behind.

THE REAL ANIMAL (Circus, a harrier hawk): a round owlish face, a slim body, long wings held in a shallow V, bent at the joint and ending in five open fingers, and
a long narrow tail crossed by dark bars. It tilts low over the ground, then drops with its claws out. Pairs hunt together, one flushing, one striking.
THE HYPERSEA'S: N = 2, seen from above: the pair is the two faces of one body, and the claws are always out. The Albatross has the endless wings and no fingers,
the Crane the long front and trailing rods. (Until 2026-12-24 the wings were bare rods with a hook on each, which nobody could name.)

PRISMS: 1 on each pinion, 1 on each trailing hem, 1 at the root of each claw (6) + 1 sting = 7.
MOTION (science): a slow tilt from one wing to the other, the fingers bending last; the claws close as it tips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 23.0
TILT = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.35, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(1.3, 0.6), design="core", step=2.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 19.0]], girth=(0.5, 0.12), design="spar", step=2.8, sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.6), P(2.7, -2.8), P(3.2, -0.2), P(2.5, 2.4), P(1.3, 4.0), P(0.8, 6.0), P(0.2, 8.2)], girth=(0.7, 0.4), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -3.0), P(3.4, -5.4), P(4.2, -10.0), P(3.2, -17.0), P(2.2, -LONG + 0.4)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    limbs += [face, side]
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -5.6), U(8.0, -3.0), U(15.0, -2.6), U(22.0, -7.0), U(27.0, -11.0)], girth=(1.2, 0.5), design="rib", section=2, step=2.4, sway=TILT)
    hem = [P(0.6, -15.0)]
    for j in range(4):
        hem += [U(5.0 + 5.4 * j, -15.6 - 0.7 * j), U(8.8 + 5.4 * j, -14.8 - 0.8 * j)]
    rear = K.grown(f"Strake{k}", "Core", hem, girth=(0.7, 0.4), design="rib", section=2, step=2.4, sway=TILT)
    limbs += [lead, rear]
    membranes.append(K.web(lead, rear, 4))
    for j, (r, z) in enumerate(((34.0, -15.0), (36.4, -20.0), (35.6, -24.6), (32.0, -27.0), (27.6, -26.6))):         # five open fingers
        at = U(27.0 - 0.5 * j, -11.0 - 1.6 * j)
        n = math.hypot(at[0], at[1])
        limbs.append(K.grown(f"Plume{k}_{j}", f"Pinion{k}", [K.along(lead, 1.0)[0], at, U(0.5 * (n + r) + 0.5, 0.5 * (at[2] + z) + 0.7), U(r, z)], girth=(0.7, 0.35), design="rib", section=2, step=2.4, sway=TILT))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (n + r) - 0.7, 0.5 * (at[2] + z) - 1.0), U(r, z)], girth=(0.35, 0.25), design="rib", section=2, step=2.6, sway=TILT))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 3.0), P(2.6, -LONG - 1.0), P(3.8, -LONG - 9.0), P(4.6, -LONG - 18.0), P(1.4, -LONG - 19.6)], girth=(0.7, 0.4), design="rib", section=2, step=2.4)
    limbs.append(fan)
    for j in range(3):                                                                           # the bars across the tail
        z = -LONG - 5.0 - 4.6 * j
        limbs.append(K.grown(f"Bar{k}_{j}", f"Fan{k}", [P(3.3 + 0.4 * j, z), P(1.6, z + 0.4), P(0.1, z)], girth=(1.3, 1.1), design="rib", section=2, step=1.8))
    hook = K.grown(f"Hook{k}", "Core", [P(0.6, -8.6), P(5.6, -6.6), P(8.8, -2.0), P(8.6, 3.0), P(5.8, 5.8)], girth=(1.3, 0.2), design="spar", section=2, step=2.2, sway={"dir": "radial", "amp": 1.5, "waves": 0.4})
    limbs.append(hook)
    for j, (r, z) in enumerate(((10.4, 6.6), (7.6, 8.4))):
        limbs.append(K.grown(f"Talon{k}_{j}", f"Hook{k}", [K.along(hook, 0.74)[0], P(r, z)], girth=(0.9, 0.12), design="spar", section=2, step=1.8))
    prisms += K.plates(lead, (0.80,), (0.5, 1.6, 3.2)) + K.plates(rear, (0.62,), (0.5, 1.4, 2.8)) + K.plates(hook, (0.24,), (0.5, 1.4, 2.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3)]
prisms.append(K.sting(tail, -LONG - 20.6, 6.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the long low pass, written in the air.", grow=[("stream", "Pinion{k}", 0.97, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the drop, claws first.", grow=[("blade", "Fan{k}", 0.55, (1.0, 0.0, -0.6), 7.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old hunter on its post.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.6), 7.0)]),
    "Space": K.form(limbs, N, "alone over the marsh.", grow=[("thread", "Plume{k}_1", 0.97, (1.0, 0.0, -0.2), 22.0)]),
}
SPEC = {
    "species": "Twin Harrier",
    "premise": "A low quartering glider on two long cranked pinions, two hooked claws held out ahead and a long barred tail. "
               "It is for the patience of the hunt and the snap at the end of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Circus (harriers)", "kept": ["long fingered wings in a shallow V", "the long barred tail", "the round owlish face", "low quartering glide", "a pair that hunts together"],
              "changed": ["the claws are always out, one each side of the face", "the pair is the two faces of one body"],
              "vessel": "no hull is a harrier"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.5, "speed_ease": 0.9,
                   "feel": "It glides low and slow to answer, then the two claws snap shut on whatever it quartered."},
}
