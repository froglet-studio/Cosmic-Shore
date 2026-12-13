"""SailfishBill: the sailfish's head and its rapier: a skull tapering to a long spear-bill, the sting at its point.

THE REAL ANIMAL: a sailfish's upper jaw is drawn out into a round, rough bill about a fifth of its length; the lower
jaw is short. It does not spear prey: it swipes the bill sideways through a bait ball, slashing and tapping fish out
of it (Domenici et al. 2014, Proc. R. Soc. B 281:20140444; the slash takes about 0.1 s). Long pectorals sweep back.
THE HYPERSEA'S: this member is set in the colony FACING THE TAIL, so its crystal sits at the nape and everything it
grows "behind" its heart (the skull, then the bill) points the way the colony swims. So the bill can carry prisms, and
its last one is the colony's sting: the slash. Exaggerated: the bill is longer than the skull is twice over (a real
one is about as long as the head). The short jaws are N = 2 (two, either side of the bill), the pectorals sweep back
toward the colony's tail, which in this member's frame is ahead of its heart (within the half-length a member may lead).
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -17.0], [0, 0, -28.0]], girth=(0.9, 0.6), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})
nape = K.grown("Nape", "Keel", [[0, 0, 2.4], [0, 0, 6.0], [0, 0, 9.0]], girth=(0.7, 0.5), design="vein", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})      # the nape: where the trunk's first segment nests
# the skull: widest at the nape (where the trunk's first segment nests), tapering to the bill's root
SHAPES = [
    (0.0, [(1.0, 9.0), (9.0, 7.0), (12.4, 1.0), (11.0, -10.0), (6.6, -20.0), (2.0, -28.0)], [0.5, 0.68]),
    (90.0, [(1.0, 9.0), (5.6, 7.0), (7.6, 1.0), (6.8, -10.0), (4.4, -20.0), (1.6, -28.0)], [0.5]),
    (45.0, [(1.0, 8.6), (7.0, 6.6), (10.0, 1.0), (8.8, -10.0), (5.4, -20.0), (1.8, -28.0)], [0.56]),
    (135.0, [(1.0, 8.6), (7.0, 6.6), (10.0, 1.0), (8.8, -10.0), (5.4, -20.0), (1.8, -28.0)], [0.56]),
]
wall = staves(N, "Nape", SHAPES, prisms, plate=(0.6, 2.4, 3.6), design="rib", step=1.8)
skin(N, SHAPES, membranes, across=2)
# the bill: the keel drawn out, round and tapering, swaying side to side: the slash
slash = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.25, "pow": 1.6}
bill = K.grown("Bill", "Keel", [[0, 0, -28.0], [0, 0, -50.0], [0, 0, -72.0], [0, 0, -92.0]], girth=(0.9, 0.2), design="spar", step=1.8, sway=slash)
limbs.append(bill)
for i, t in enumerate((0.12, 0.34, 0.56, 0.78)):
    at, axis = K.along(bill, t)
    prisms.append({"name": f"Bill{i}", "spindle": "Bill", "kind": "health", "at": at, "size": [1.1, 1.1, 5.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Bill", "kind": "danger", "role": "stinger", "at": [0, 0, -95.0], "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the short jaw, either side of the bill (a real lower jaw is about the head's length)
    limbs.append(K.grown(f"Jaw{k}", f"Stave0_{k}", [list(K.along(K.find(wall, f"Stave0_{k}"), 0.85)[0]), P(2.6, -32.0), P(1.2, -38.0)],
                         girth=(0.4, 0.15), design="vein", step=2.0, sway={"dir": "radial", "amp": 0.8, "waves": 0.3}))
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave1_{k}")
    r0, z0 = K.rz(K.along(flank, 0.3)[0])
    # the pectoral: a long sickle swept back along the flank toward the tail (this member's +z)
    beat = {"dir": "radial", "amp": 2.0, "waves": 0.4, "pow": 1.4}
    lead = K.grown(f"Pec{k}", flank["name"], [P(r0, z0), P(12.0, 4.0), P(17.0, 14.0), P(19.0, 24.0)], girth=(0.5, 0.14), design="spar", step=2.0, sway=beat)
    hind = K.grown(f"PecHind{k}", flank["name"], [P(r0, z0 - 3.0), P(10.0, 6.0), P(15.0, 15.0), P(19.0, 24.0)], girth=(0.25, 0.08), design="vein",
                   step=2.0, sway=dict(beat, phase=0.8))
    limbs += [lead, hind]
    membranes.append({"name": f"PecWeb{k}", "a": f"Pec{k}", "b": f"PecHind{k}", "across": 3})

PART = member("SailfishBill", N, [keel, nape] + wall + limbs, prisms, membranes,
              premise="The sailfish's head and its rapier bill: the slash that stuns a bait ball, its sting at the point.",
              feel="A rapier drawn.", rear=28.0, nest=0.0)
