"""The Badger: a narrow face with a bold stripe down each side of it, a low broad body in a long coat, and great digging hooks in front.

THE REAL ANIMAL (Meles meles): a white face with a dark band through each lamp from the nose to behind the lobe, a flat wide body, short strong limbs with claws longest in front.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; each stripe is a closed blade with a darker one inside it.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a bustling low trot.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(2.0, 1.1), design="core", step=3.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 11.4), P(1.7, 11.2), P(2.4, 8.0), P(4.2, 4.0), P(6.6, -1.0), P(7.4, -6.0), P(6.0, -10.0)], (1.2, 0.9))
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.47)[0], P(1.6, 9.4), P(0.3, 8.8)], (1.4, 1.2), 0.9)
    stripe = rib(f"Stripe{k}", f"Mask{k}", [P(1.9, 8.2), P(1.5, 4.0), P(1.7, -2.0), P(2.6, -10.4), P(5.4, -9.6), P(4.8, -4.0), P(3.6, 1.6), P(2.5, 6.0), P(1.9, 8.2)], (1.5, 1.5), 1.4)
    dark = rib(f"Dark{k}", f"Stripe{k}", [P(2.6, 4.2), P(3.1, 0.0), P(4.0, -5.0), P(4.1, -9.6), P(3.4, -5.0), P(2.6, 0.0), P(2.2, 4.0)], (1.3, 1.3), 1.2)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(8.6, -3.6), P(9.4, -6.0), P(8.0, -7.6), K.along(face, 0.92)[0]], (1.1, 0.9), 1.1)
    side = rib(f"Side{k}", "Core", [P(0.6, -10.6), P(8.6, -11.6), P(13.2, -16.6), P(14.4, -24.0), P(14.2, -32.0), P(10.8, -38.6), P(0.5, -LONG - 0.4)], (1.4, 1.0), 2.4)
    limbs += [face, nib, stripe, dark, lobe, side]
    for j in range(5):                                                             # the long grey coat, hanging over its sides
        t = 0.36 + 0.085 * j
        r, z = K.rz(K.along(side, t)[0])
        limbs.append(rib(f"Hair{k}_{j}", f"Side{k}", [P(r, z), P(r + 2.0, z - 2.6), P(r + 1.6, z - 5.0), P(r + 0.2, z - 3.4)], (0.8, 0.4), 1.4))
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.33), [(17.4, -13.0), (20.4, -8.0), (20.4, -2.6)], a, widths=(3.0, 2.2, 2.9), claws=5, reach=5.6, step=2.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.74, 0.84), [(15.4, -41.0), (18.0, -45.6), (18.0, -50.0)], a, widths=(2.6, 1.9, 2.2), claws=5, reach=2.0, step=2.4, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.16, 0.40, 0.54, 0.68), (0.6, 1.9, 3.8)) + K.plates(fore[0], (0.18,), (0.6, 1.7, 3.2)) + K.plates(hind[0], (0.18,), (0.6, 1.6, 3.0))
    limbs.append(rib(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(2.6, -LONG - 2.0), P(2.2, -LONG - 7.0), P(0.3, -LONG - 9.6)], (0.7, 0.4), 1.6))
membranes += [K.web("Side0", "Side1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Stripe{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 9.4, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Nib{k}", "Stripe{k}", "Dark{k}", "Tuft{k}"] + [f"Hair{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the bustle home before light: ribbons off its shoulders.", grow=[("stream", "Side{k}", 0.24, (0.8, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "backed into its own front door: hooks and barbs.", grow=[("blade", "Hind{k}", 0.40, (0.9, 0.0, -0.7), 8.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old digger: low, broad and braced.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "out under the moon alone: threads trail from its coat.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Badger",
    "premise": "A narrow face with a bold stripe down each side of it, a low broad body in a long coat, and great digging hooks in front. It is for not moving out of the way.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Meles meles (European badger)", "kept": ["the striped face", "a low broad body", "very long digging claws in front", "a short brush of a tail"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a badger"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.2, "speed_ease": 1.6, "feel": "Low, broad and stubborn. It turns slowly and pushes hard."},
}
