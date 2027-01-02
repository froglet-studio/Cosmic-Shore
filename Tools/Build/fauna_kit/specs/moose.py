"""The Moose: a long drooping face between two great open palms, each cut into points round its rim, on a tall narrow body.

THE REAL ANIMAL (Alces alces): antlers that are blades and not branches, as wide across as it is long in the body, a swollen drooping lip, a high shoulder hump and limbs like stilts.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; each palm is one closed line with skin in it. The Stag's are branches.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): long easy strides, the palms held dead level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(2.0, 1.1), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 7.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.12 * r)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 14.4), P(3.2, 14.0), P(4.4, 11.0), P(3.0, 6.6), P(3.4, 2.0), P(5.2, -3.0), P(4.4, -8.0), P(3.0, -11.0)], (1.3, 1.0))
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.46)[0], P(3.0, 11.8), P(1.6, 11.6), P(2.0, 13.2)], (1.1, 0.9), 0.9)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(3.4, -1.4, 0.8, 1.0, 8)], (1.0, 1.0), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.88)[0], P(8.4, -8.0), P(11.4, -11.6), P(7.6, -11.4), P(4.2, -8.6)], (1.0, 0.7), 1.4)
    palm = [K.along(face, 0.80)[0], U(9.0, -3.6), U(13.0, -1.0), U(16.0, 5.0), U(18.0, 11.6), U(19.6, 5.6)]       # one broad blade each side, cut into points round its rim
    for j, (r, z) in enumerate(((25.0, 9.6), (30.0, 5.0), (33.0, -1.0), (33.0, -7.6), (29.6, -13.0))):
        s, c = math.sin(-0.5 + 0.55 * j), math.cos(-0.5 + 0.55 * j)
        palm += [U(r - 1.4 * s, z + 1.4 * c - 1.2), U(r + 4.8 * c, z - 4.8 * s + 3.0), U(r - 1.6 + 0.6 * c, z - 3.4)]
    palm += [U(21.0, -12.4), U(13.0, -7.4), K.along(face, 0.84)[0]]
    palm = rib(f"Palm{k}", f"Mask{k}", palm, (1.6, 1.0), 2.0)
    vein = rib(f"Vein{k}", f"Palm{k}", [K.along(palm, 0.03)[0], U(13.0, -4.2), U(20.0, -2.4), U(27.0, -2.0), U(20.0, -5.6), U(13.0, -5.6)], (0.9, 0.7), 2.2)
    neck = rib(f"Neck{k}", "Core", [P(0.6, -8.8), P(5.0, -14.0), P(8.0, -19.6)], (1.2, 1.0), 2.2)
    side = rib(f"Side{k}", "Core", [P(0.6, -17.0), P(8.6, -18.6), P(13.6, -24.0), P(13.0, -32.0), P(10.6, -42.0), P(10.0, -50.0), P(6.4, -55.4), P(0.5, -LONG - 0.4)], (1.4, 1.0), 2.6)
    hump = rib(f"Hump{k}", "Core", [P(0.5, -18.4), P(5.4, -20.4), P(7.6, -25.6), P(5.0, -31.0), P(0.5, -34.0)], (0.8, 0.6), 2.4)
    limbs += [face, nib, lamp, lobe, palm, vein, neck, side, hump]
    fore = K.pawed(f"Fore{k}", side, (0.24, 0.34), [(19.6, -27.0), (24.6, -23.0), (29.4, -20.4)], a, widths=(2.5, 1.4, 1.8), claws=2, reach=2.2, step=2.8, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.72, 0.82), [(16.4, -55.0), (19.4, -65.0), (18.6, -75.0)], a, widths=(2.8, 1.4, 1.8), claws=2, reach=2.2, step=2.8, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.18, 0.42, 0.56, 0.68), (0.6, 1.9, 4.0)) + K.plates(fore[0], (0.18,), (0.6, 1.6, 3.4)) + K.plates(hind[0], (0.18,), (0.6, 1.6, 3.6))
    limbs.append(rib(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(2.0, -LONG - 1.6), P(1.6, -LONG - 5.0), P(0.3, -LONG - 6.4)], (0.6, 0.4), 1.5))
membranes += [K.web("Hump0", "Hump1", 4), K.web("Palm0", "Vein0", 2), K.web("Palm1", "Vein1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 7.4, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Hump{k}", "Palm{k}", "Vein{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "through the shallows without slowing: ribbons off its flanks.", grow=[("stream", "Side{k}", 0.30, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the season for arguments.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 9.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the bull in the lake: weed on its palms and nothing to prove.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a call across the water: threads trail from its coat.", grow=[("thread", "Side{k}", 0.74, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Moose",
    "premise": "A long drooping face between two great open palms, each cut into points round its rim, on a tall narrow body. It is for the size of the thing you just met in the mist.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alces alces (moose)", "kept": ["two broad palms with points round the rim", "a long drooping lip", "the hump of the shoulder", "very long limbs"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a moose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 31.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.6, "feel": "Tall, calm and wide in front. Mind the palms when you turn."},
}
