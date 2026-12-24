"""PterosaurSkull: the pterosaur's head and its spear: a deep narrow skull drawn out into a long toothless beak.

THE REAL ANIMAL: Pteranodon's skull is longer than its body: a long, straight, toothless, pointed beak (the name means
"winged and toothless"), the skull deep and narrow, the crest rising back from it (Bennett 2001, Palaeontographica A
260:1, from memory, not looked up). A child draws a pterosaur as a long pointed beak and a crest in one line.
THE HYPERSEA'S: this member is set in the colony FACING THE TAIL, so its crystal sits at the nape and everything it
grows "behind" its heart (the skull, then the beak) points the way the colony flies, and the beak can carry prisms: its
last one is the colony's sting. The beak is two jaw spars (N = 2, above and below the travel axis, in the plane the
crest stands in) skinned to a core bone, so it reads as one solid dagger. Exaggerated: the beak is three skulls long.
"""
from _env import K, member, staves, skin

N = 2
SKULL = 34.0                          # where the skull ends and the beak begins (in front of the nape)
TIP = 140.0                           # the beak's point
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -8.0], [0, 0, -20.0], [0, 0, -SKULL]], girth=(1.0, 0.8), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
nape = K.grown("Nape", "Keel", [[0, 0, 2.4], [0, 0, 6.0], [0, 0, 10.0]], girth=(0.8, 0.6), design="vein", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})        # the nape: where the crest member nests
# the skull: deep in the crest's plane (+-y), narrow across it (+-x), tapering into the beak
SHAPES = [
    (0.0, [(1.0, 10.0), (11.0, 8.0), (15.0, 0.0), (13.0, -14.0), (9.0, -26.0), (6.0, -SKULL)], [0.45, 0.65]),
    (90.0, [(1.0, 10.0), (7.6, 8.0), (10.6, 0.0), (9.6, -14.0), (7.0, -26.0), (4.4, -SKULL)], [0.5]),
]
wall = staves(N, "Nape", SHAPES, prisms, plate=(0.6, 2.6, 4.0), design="rib", step=1.8)
skin(N, SHAPES, membranes, across=2)
spear = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.25, "pow": 1.6}
bill = K.grown("Bill", "Keel", [[0, 0, -SKULL], [0, 0, -70.0], [0, 0, -105.0], [0, 0, -TIP]], girth=(0.9, 0.25), design="spar", step=2.2, sway=spear)
limbs.append(bill)
for j, (off, deep) in enumerate(((0.0, 1.0), (90.0, 0.9))):     # four jaws: the dagger seen from the side and from above
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        root = K.along(K.find(wall, f"Stave{j}_{k}"), 0.96)[0]
        jaw = K.grown(f"Jaw{j}{k}", f"Stave{j}_{k}", [root, P(5.2 * deep + 1.0, -SKULL - 6.0), P(4.0 * deep, -70.0), P(2.2 * deep, -108.0), P(0.0, -TIP)],
                      girth=(0.7, 0.2), design="spar" if j == 0 else "vein", step=2.4, sway=dict(spear, phase=0.2))
        limbs.append(jaw)
        membranes.append({"name": f"Beak{j}{k}", "a": "Bill", "b": jaw["name"], "across": 2})
        for i, t in enumerate((0.25, 0.5, 0.72) if j == 0 else (0.4,)):
            at, axis = K.along(jaw, t)
            prisms.append({"name": f"Beak{j}{k}{i}", "spindle": jaw["name"], "kind": "health", "at": at, "size": [0.8, 1.4, 6.0], "axis": axis})
for i, t in enumerate((0.3, 0.62)):
    at, axis = K.along(bill, t)
    prisms.append({"name": f"Bill{i}", "spindle": "Bill", "kind": "health", "at": at, "size": [1.0, 1.0, 5.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Bill", "kind": "danger", "role": "stinger", "at": [0, 0, -TIP - 3.0], "size": [0.5, 0.5, 8.0], "axis": [0, 0, 1]})

PART = member("PterosaurSkull", N, [keel, nape] + wall + limbs, prisms, membranes,
              premise="The pterosaur's head: a deep narrow skull and a toothless spear of a beak, its sting at the point.",
              feel="A spear thrown.", rear=SKULL, nest=0.0)
