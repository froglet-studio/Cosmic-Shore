"""The Bear: a broad wedge of a face with round lobes, a great hump of shoulder, and paws with five long claws.

THE REAL ANIMAL (Ursus arctos): a dished face with a long square muzzle, small round lobes far apart, shoulders higher and wider than the hips, five claws that never pull in, and hardly
any tail.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide, which is how too many people have met one.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a rolling walk, both limbs of one side together, toes turned in.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -35.0], [0, 0, -LONG]], girth=(2.2, 1.2), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 13.0), P(2.8, 12.4), P(3.5, 7.0), P(6.4, 3.4), P(8.8, -2.0), P(9.0, -7.0), P(6.0, -11.0), P(0.5, -12.4)], girth=(1.3, 0.9), design="rib", section=2, step=1.9)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(3.7, 1.0, 0.9, 0.9, 7)], girth=(1.0, 1.0), design="rib", section=2, step=0.8)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.36)[0], P(2.0, 10.4), P(0.3, 9.0)], girth=(1.2, 0.8), design="rib", section=2, step=0.9)
    brow = K.grown(f"Muzzle{k}", f"Mask{k}", [K.along(face, 0.47)[0], P(2.4, 5.0), P(0.3, 4.2)], girth=(0.6, 0.5), design="rib", section=2, step=1.2)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.66)[0], P(11.4, -2.6), P(13.2, -5.6), P(12.0, -8.8), P(8.4, -8.6)], girth=(1.0, 0.8), design="rib", section=2, step=1.4)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -13.0), P(9.0, -14.6), P(14.4, -20.0), P(14.6, -27.0), P(12.0, -36.0), P(12.6, -44.0), P(8.6, -50.4), P(0.5, -LONG - 0.4)], girth=(1.4, 1.0), design="rib", section=2, step=2.6)
    limbs += [face, lamp, nib, brow, lobe, side]
    hump = K.grown(f"Hump{k}", "Core", [P(0.5, -15.4), P(6.0, -17.0), P(9.4, -21.6), P(8.0, -27.0), P(0.5, -31.0)], girth=(0.8, 0.6), design="rib", section=2, step=2.4)
    limbs.append(hump)
    fore = K.pawed(f"Fore{k}", side, (0.22, 0.34), [(20.4, -17.6), (24.6, -10.0), (25.0, -3.4)], a, widths=(3.2, 2.5, 3.2), claws=5, reach=3.4, step=2.8, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.68, 0.79), [(18.4, -48.6), (21.6, -55.6), (22.0, -62.0)], a, widths=(3.2, 2.4, 2.9), claws=5, reach=2.2, step=2.8, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.18, 0.40, 0.54, 0.70), (0.6, 2.0, 4.0)) + K.plates(fore[0], (0.20,), (0.6, 1.8, 3.6)) + K.plates(hind[0], (0.20,), (0.6, 1.8, 3.6))
    scut = K.grown(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(2.4, -LONG - 1.6), P(2.0, -LONG - 5.0), P(0.3, -LONG - 6.4)], girth=(0.6, 0.4), design="rib", section=2, step=1.5)
    limbs.append(scut)
for k in range(N):
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}"):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 5, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 8.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the long amble before winter: ribbons off its shoulders.", grow=[("stream", "Side{k}", 0.24, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "on its hind limbs: barbed arms and hooks.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Hump{k}"]),
    "Mass": K.form(limbs, N, "the sleeper: braced, round and very heavy.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "a dark shape across the valley: threads trail from its coat.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Bear",
    "premise": "A broad wedge of a face with round lobes, a great hump of shoulder and paws with five long claws. It is for giving something plenty of room.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ursus arctos (brown bear)", "kept": ["the square muzzle on a broad face", "small round lobes far apart", "the hump of the shoulder", "five long claws"],
              "changed": ["spread flat, so both sides are its top", "a sting where the tail would be"], "vessel": "no hull is a bear"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 30.0, 'mouth_reach': 34.0, 'attack': 'whip', 'turn_rate': 4.4, 'speed_ease': 1.3, 'feel': 'Unhurried and very strong. When it does run, it is faster than you hoped.'},
}
