"""PangolinClaw: a whorl of the pangolin's armour with its two limbs, each ending in three great hooked digging claws.

THE REAL ANIMAL: a pangolin digs into termite mounds with enormous curved fore claws (the middle one the longest,
in the giant pangolin some 6 to 8 cm); it walks on its knuckles with them folded under, and the hind feet are short
and stout (Kingdon field guide; Gaudin, Emry and Wible 2009, J. Mammal. Evol. 16:235, on the forelimb as a digger).
THE HYPERSEA'S (exaggerated): two limbs, the body's N = 2, short and thick, and three claws on each as long as the
limb itself, hooked forward like the pangolin's digging stroke. The whorl they grow from is the same cone of
shingles as every body member, so the claws come out from under the scales.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
SHAPES = [(0.0, [(1.0, 2.2), (7.0, 0.4), (11.5, -5.0), (15.5, -11.0), (19.6, -18.8)], [0.9]),
          (30.0, [(1.0, 1.6), (6.4, -0.4), (10.0, -5.6), (13.6, -11.0), (16.8, -16.4)], [0.76]),
          (60.0, [(1.0, 2.2), (7.0, 0.4), (11.5, -5.0), (15.5, -11.0), (19.6, -18.8)], [0.9]),
          (90.0, [(1.0, 1.6), (6.4, -0.4), (10.0, -5.6), (13.6, -11.0), (16.8, -16.4)], [0.76]),
          (120.0, [(1.0, 2.2), (7.0, 0.4), (11.5, -5.0), (15.5, -11.0), (19.6, -18.8)], [0.9]),
          (150.0, [(1.0, 1.6), (6.4, -0.4), (10.0, -5.6), (13.6, -11.0), (16.8, -16.4)], [0.76])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(9.8, 0.8, 9.8), design="rib", step=1.7,
              sway={"dir": "radial", "amp": 0.8, "waves": 0.4})
skin(N, SHAPES, membranes, across=3)
for p in prisms:
    if p["name"].startswith(("Plate1_", "Plate3_", "Plate5_")):
        p["size"] = [8.6, 0.7, 8.6]
dig = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.4, "pow": 1.3}
for k, a in enumerate(K.angles(N, phase=90.0 + 15.0)):         # between a rim scale and the row below it: the limb comes from under the shingles
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Limb{k}", "Keel", [P(0.8, -6.0), P(12.0, -13.0), P(24.0, -19.0), P(33.0, -18.0), P(38.0, -13.0)],
                  girth=(1.3, 0.9), design="spar", step=1.5, sway=dig)
    limbs.append(arm)
    for j, (da, reach, hook) in enumerate(((-0.2, 16.0, 15.0), (0.0, 22.0, 21.0), (0.2, 16.0, 15.0))):     # the middle claw the longest
        Q = lambda r, z, b=a + da: K.polar(r, b, z)
        claw = K.grown(f"Claw{k}_{j}", f"Limb{k}", [P(38.0, -13.0), Q(40.0 + 0.3 * reach, -10.0), Q(41.0 + 0.5 * reach, -9.0 + 0.5 * hook),
                                                    Q(38.0 + 0.4 * reach, -9.0 + hook), Q(34.0 + 0.2 * reach, -10.0 + hook)],
                       girth=(0.8, 0.12), design="spar", step=1.7, sway=dict(dig, amp=1.2, phase=0.3 * j))
        limbs.append(claw)
    # the claws' prisms sit on the limb behind the crystal's back face: the knuckle pads the pangolin walks on
    for i, t in enumerate((0.66, 0.9)):
        at, axis = K.along(arm, t)
        prisms.append({"name": f"Knuckle{k}_{i}", "spindle": f"Limb{k}", "kind": "health", "at": at, "size": [4.0, 2.2, 4.4], "axis": axis})

# the claws lead the crystal, so the member's front is the claws' tips: nest by that lead, so the whorl itself sits
# inside the one ahead exactly as every other whorl does (its staves start 2.6 ahead, nested 3.0)
NEST = 3.0 + max(p[2] for limb in limbs for p in limb["path"]) - 2.6
PART = member("PangolinClaw", N, [keel] + wall + limbs, prisms, membranes,
              premise="A whorl of the pangolin's scales with two stout limbs and three great hooked digging claws on each.",
              feel="It digs as it swims, claws raking forward.", rear=13.0, nest=NEST)
