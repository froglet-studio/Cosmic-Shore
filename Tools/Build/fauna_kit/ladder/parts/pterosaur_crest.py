"""PterosaurCrest: the pterosaur's crest and neck: a great swept blade of bone and skin, and the neck behind it.

THE REAL ANIMAL: Pteranodon longiceps carries a long bony crest sweeping back from the skull, in big males longer than
the skull behind the eye, balancing the beak in front (Bennett 1992, J. Vertebr. Paleontol. 12:422, on crest size and
sex, from memory, not looked up); Nyctosaurus and Tupandactylus carry crests taller than the rest of the head, some
with a skin sail on bony struts (Campos and Kellner 1997, from memory, not looked up). The neck is long and slim.
THE HYPERSEA'S: with no up, the crest stands on both faces (N = 2, in the plane square to the wings): two blades, each
a strong leading spar and a hind edge skinned between, rising back from the nape to a far point. Deliberately bonkers:
each blade reaches about twice the skull's depth from the axis and runs back past the shoulders, so the head is a
spear in front and a swept blade behind, longer together than the body. The keel runs on behind as the slim neck.
"""
from _env import K, member, staves, skin

N = 2
L = 40.0                              # the neck: where the torso joins
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -25.0], [0, 0, -L]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
SHAPES = [
    (90.0, [(1.0, 2.4), (5.0, 0.0), (6.0, -12.0), (4.6, -28.0), (4.4, -L)], [0.5, 0.8]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.2, 3.6), design="rib", step=2.0)
skin(N, SHAPES, membranes, across=2)
rake = {"dir": [0, 0, -1], "amp": 1.6, "waves": 0.35, "pow": 1.5}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    spar = K.grown(f"Crest{k}", "Keel", [[0, 0, 1.0], P(9.0, 4.0), P(24.0, -14.0), P(44.0, -46.0), P(62.0, -96.0)],
                   girth=(1.2, 0.3), design="spar", step=2.4, sway=dict(rake, phase=0.0))
    hind = K.grown(f"CrestHind{k}", "Keel", [[0, 0, -3.0], P(5.0, -10.0), P(18.0, -36.0), P(40.0, -70.0), P(62.0, -96.0)],
                   girth=(0.5, 0.2), design="vein", step=2.6, sway=dict(rake, phase=0.5))
    strut = K.grown(f"Strut{k}", f"Crest{k}", [list(K.along(spar, 0.45)[0]), P(26.0, -40.0), list(K.along(hind, 0.62)[0])],
                    girth=(0.4, 0.2), design="vein", step=2.6, sway=dict(rake, phase=0.3))
    limbs += [spar, hind, strut]
    membranes.append({"name": f"Sail{k}", "a": spar["name"], "b": hind["name"], "across": 4})
    for i, t in enumerate((0.36, 0.5, 0.64, 0.78, 0.9)):
        at, axis = K.along(spar, t)
        prisms.append({"name": f"Crest{k}{i}", "spindle": spar["name"], "kind": "health", "at": at, "size": [0.6, 2.6, 7.0], "axis": axis})
    at, axis = K.along(hind, 0.55)
    prisms.append({"name": f"Hind{k}", "spindle": hind["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 6.0], "axis": axis})

PART = member("PterosaurCrest", N, [keel] + wall + limbs, prisms, membranes,
              premise="The pterosaur's crest: two great swept blades of bone and skin, and the slim neck behind them.",
              feel="A blade that steers.", rear=L, nest=4.0)
