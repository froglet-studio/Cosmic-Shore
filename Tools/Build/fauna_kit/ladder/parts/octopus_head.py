"""OctopusCrown: the veil octopus's crown between the mantle and the web: a short neck and two great ringed lenses.

THE REAL ANIMAL: an octopus's eyes sit high on the head, up and out to each side,, each in a raised socket, so they stand out of the outline
(from memory, not looked up: Wells 1978, Octopus).
THE HYPERSEA'S: eight staves from the neck out and in again; two, opposite and half-way between the side and the top
of the icon (so each shows its face and stands out of the outline), bulge into sockets, each with a
lens and a ring of wire round it, so the crown carries its own noun: the two eyes of the icon.
"""
import math

from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -28.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
NECK = [(1.0, 2.0), (19.0, 0.5), (24.5, -8.0), (23.5, -19.0), (16.0, -28.0)]
SHAPES = [(off, NECK, [0.7]) for off in (0.0, 90.0, 135.0)]
SHAPES.insert(0, (45.0, [(1.0, 2.4), (18.0, 1.0), (30.0, -4.0), (33.0, -14.0), (28.0, -22.0), (16.0, -28.0)], []))       # the socket stave: bulges out round the lens
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.8, 3.6, 4.4), step=2.0, sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
EYE_R, EYE_Z, RING = 32.4, -12.0, 11.5      # where each lens stands (radius, z) and the socket ring's half-height
for k, a in enumerate(K.angles(N, phase=135.0)):
    side = K.find(wall, f"Stave0_{k}")
    tan = (-math.sin(a), math.cos(a), 0.0)
    # the socket's rim: a ring on the cylinder through the lens, its width across the lens by angle
    span = RING / (EYE_R + 0.6)
    pts = [K.polar(EYE_R + 0.6, a + span * math.cos(math.pi / 2 + 2 * math.pi * i / 12), EYE_Z + RING * math.sin(math.pi / 2 + 2 * math.pi * i / 12))
           for i in range(13)]
    rim = K.grown(f"Rim{k}", side["name"], [K.along(side, 0.36)[0]] + pts, girth=(0.6, 0.5), design="rib", step=1.4,
                  sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
    # the pupil: an octopus's slit, running fore and aft across the lens from the top of the ring to its foot
    slit = K.grown(f"Slit{k}", rim["name"], [K.polar(EYE_R + 1.0, a, EYE_Z + RING - 0.4), K.polar(EYE_R + 1.2, a, EYE_Z + 4.0),
                                             K.polar(EYE_R + 1.2, a, EYE_Z - 4.0), K.polar(EYE_R + 1.0, a, EYE_Z - RING + 0.4)],
                   girth=(0.9, 0.9), design="rib", step=1.2, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    limbs += [rim, slit]
    # the lens: four tiles flush round the slit, facing out
    for i, (u, v) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        c = K.polar(EYE_R, a, EYE_Z + 4.6 * v)
        at = [round(c[0] + tan[0] * 4.6 * u, 6), round(c[1] + tan[1] * 4.6 * u, 6), c[2]]
        prisms.append({"name": f"Lens{k}_{i}", "spindle": slit["name"], "kind": "health", "at": at, "size": [9.0, 9.0, 1.0], "axis": K.polar(1.0, a, 0.0)})

PART = member("OctopusCrown", N, [stem] + wall + limbs, prisms, membranes,
              premise="The veil octopus's crown: a short neck and two great lenses in raised sockets.",
              feel="It watches, unblinking.", rear=28.0, nest=4.0)
