"""The Gypaetus: a bearded vulture, on its way up with a bone.

THE REAL ANIMAL (Gypaetus barbatus): it waits until the others have finished, because it does not want the meat. It
lives on bones. One too big to swallow is carried up and dropped on a rock, from as high as it takes, and the bird
comes down in spirals to see how that went. Long narrow wings, a long tail like a diamond, a black beard under the bill.

THE HYPERSEA'S: N = 2, seen from above: long narrow wings that come to a point, a long diamond of a tail, a small head
with a dark mask and two tufts of beard, and a whole bone, knobs and all, carried crosswise behind.

PRISMS: 4 down each wing (8) + 1 on each half of the tail (2) + 1 on each end of the bone (2) + 1 sting = 13.
MOTION (science): soar, and hardly beat.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.14 * r)          # the wings are held in a shallow V
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 12.4), P(2.0, 11.0), P(2.6, 7.6), P(4.6, 3.6), P(5.2, -1.6), P(5.0, -8.0), P(7.0, -13.0)], (1.2, 1.0), 2.0)
    limbs.append(crown)
    for j, (t, r, z) in enumerate(((0.40, 5.0, 8.4), (0.47, 6.6, 4.6))):          # the beard, two short tufts swept back beside the bill
        limbs.append(rib(f"Tuft{k}_{j}", f"Crown{k}", [K.along(crown, t)[0], P(0.7 * r + 0.6, z - 0.4), P(r, z - 2.0), P(0.7 * r + 1.2, z - 2.6), K.along(crown, t + 0.07)[0]], (0.9, 0.7), 1.6))
    side = rib(f"Side{k}", "Core", [P(0.6, -9.0), P(6.4, -13.0), P(7.6, -20.0), P(6.0, -28.0), P(2.6, -35.0)], (1.2, 0.9), 2.4)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -10.0), U(9.0, -8.0), U(20.0, -4.0), U(31.0, -4.4), U(44.0, -11.0), U(58.0, -22.0), U(70.0, -35.0)], (1.9, 0.8), 3.4, sway=FLAP)
    hind = rib(f"Hind{k}", "Core", [P(0.6, -25.0), U(9.0, -25.0), U(20.0, -21.6), U(31.0, -21.6), U(44.0, -25.0), U(57.0, -30.6), U(69.6, -36.0)], (1.4, 0.7), 3.4, sway=FLAP)
    limbs += [side, lead, hind]
    membranes.append(K.web(lead, hind, 4, every=2.6))
    inner = rib(f"Band{k}", f"Lead{k}", [K.along(lead, 0.10)[0], U(18.0, -10.0), U(31.0, -11.0), U(44.0, -17.0), U(58.0, -26.6)], (1.0, 0.6), 4.0, sway=FLAP)          # the darker front half of the wing
    limbs.append(inner)
    membranes.append(K.web(lead, inner, 2, every=3.4))
    fan = rib(f"Fan{k}", "Core", [P(0.5, -32.0), P(4.0, -36.0), P(9.6, -47.0), P(5.4, -55.0), P(0.4, -61.0)], (1.4, 0.9), 2.4)
    limbs.append(fan)
    bone = rib(f"Bone{k}", "Core", [P(0.5, -62.6), P(8.0, -62.8), P(16.0, -62.4), P(19.0, -58.6), P(23.0, -58.8), P(23.8, -62.6), P(22.0, -65.0), P(23.8, -67.4), P(23.0, -71.2), P(19.0, -71.4), P(16.0, -67.6), P(8.0, -67.2), P(0.5, -67.4)], (1.4, 1.2), 2.0)
    limbs.append(bone)
    limbs.append(rib(f"Stride{k}", f"Side{k}", [near(side, P(3.4, -33.0)), P(9.6, -38.0), P(13.4, -47.0), P(12.6, -57.0), P(15.6, -65.0), P(12.0, -70.0), P(9.4, -65.0), P(10.4, -57.0), P(10.8, -48.0), P(7.4, -41.0), near(side, P(2.6, -35.0))], (1.2, 1.0), 2.4))          # a leg, and the foot closed round the bone
    prisms += K.plates(lead, (0.24, 0.44, 0.62, 0.80), (0.6, 1.8, 4.0)) + K.plates(fan, (0.42,), (0.5, 1.6, 3.6)) + K.plates(bone, (0.42,), (0.5, 1.5, 3.2))
for k in range(N):
    for outline in (f"Tuft{k}_0", f"Tuft{k}_1", f"Bone{k}", f"Stride{k}"):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 3, every=2.6), K.web("Fan0", "Fan1", 4, every=2.6), K.web("Crown0", "Crown1", 3, every=2.0)]
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Crown{k}", "Tuft{k}_0", "Tuft{k}_1", "Hind{k}", "Band{k}", "Fan{k}", "Bone{k}", "Stride{k}"]
FORMS = {
    "Time": K.form(limbs, N, "round once more, and no hurry.", grow=[("stream", "Hind{k}", 0.80, (0.4, 0.0, -1.0), 28.0)]),
    "Charge": K.form(limbs, N, "lets go.", grow=[("blade", "Hind{k}", 0.46, (0.2, 0.0, -1.0), 12.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bone the size of its own leg, swallowed.", grow=[("prop", "Hind{k}", 0.30, (0.1, 0.0, -1.0), 9.0)]),
    "Space": K.form(limbs, N, "higher than the rock needs.", grow=[("thread", "Lead{k}", 0.86, (1.0, 0.0, -0.3), 32.0)]),
}


SPEC = {
    "species": "Gypaetus",
    "premise": "A bearded vulture seen from above, a whole bone carried behind it. It is for letting go at the right moment.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gypaetus barbatus (bearded vulture, lammergeier)", "kept": ["long narrow wings that come to a point", "a long diamond of a tail", "a beard of two dark tufts", "the bone"],
              "changed": ["the bone crosswise behind the tail, so that it shows", "a sting behind the bone"], "vessel": "no hull carries its dinner"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.8, "feel": "It soars. You steer it by leaning."},
}
