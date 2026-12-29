"""GiantAxolotlFore: the axolotl's shoulders: a body segment with two short splayed limbs, kinked at the elbow, each with
four (fore) or five (hind) small fingers.

THE REAL ANIMAL: an axolotl's limbs are short and slender, splayed out to the sides, four fingers in front and five
toes behind (any herpetology text); it walks on the lake bed and tucks them back to swim.
THE HYPERSEA'S: the limbs lie in the ICON PLANE with the gill plumes and the tail fin, so one view shows the whole
animal; they splay forward (fore) or back (hind) at about 50 degrees, so they show from the side as well.
"""
from _env import K, member, staves, skin

N = 2
SPLAY = 1            # +1: the fore limbs reach forward at the elbow; -1: the hind limbs reach back
FINGERS = 4
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -5.0], [0, 0, -11.0], [0, 0, -17.0]], girth=(0.8, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.9, "waves": 0.4})
SHAPES = [
    (-90.0, [(1.0, 2.2), (9.0, 1.0), (11.8, -3.0), (12.0, -10.0), (11.6, -17.0)], [0.92]),             # the root of each limb
    (0.0, [(1.0, 2.2), (9.0, 1.0), (11.8, -3.0), (12.0, -10.0), (11.6, -17.0)], [0.6, 0.8, 0.96]),
    (-45.0, [(1.0, 1.4), (8.4, 0.0), (11.2, -4.0), (11.4, -11.0), (11.2, -17.0)], [0.7]),
    (45.0, [(1.0, 1.4), (8.4, 0.0), (11.2, -4.0), (11.4, -11.0), (11.2, -17.0)], [0.7]),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.4))
skin(N, SHAPES, membranes, across=3)
paddle = {"dir": [0, 0, -1], "amp": 2.0, "waves": 0.3, "pow": 1.3}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    root = K.find(wall, f"Stave0_{k}")
    p0 = K.along(root, 0.68)[0]
    r0, z0 = K.rz(p0)
    elbow = P(r0 + 18.0, z0 + 2.0 * SPLAY - 1.0)
    wrist = P(r0 + 30.0, z0 + 1.0 * SPLAY - 6.0)
    strut = K.grown(f"Strut{k}", root["name"], [p0, P(r0 + 8.0, z0 + 1.0 * SPLAY - 0.6), elbow, wrist], girth=(1.1, 0.7), design="spar", step=1.2, sway=paddle)
    limbs.append(strut)
    for f in range(FINGERS):
        d = (f - (FINGERS - 1) / 2) * 0.16
        tip = K.polar(r0 + 37.0, a + d * 0.6, z0 + 1.0 * SPLAY - 6.0 + 7.0 * d * 6)
        limbs.append(K.grown(f"Digit{k}_{f}", strut["name"], [wrist, K.lerp(wrist, tip, 0.5), tip], girth=(0.45, 0.2), design="whip", step=1.0,
                             sway=dict(paddle, amp=0.6)))
    for i, t in enumerate((0.45, 0.75, 0.95)):
        at, axis = K.along(strut, t)
        prisms.append({"name": f"Strut{k}_{i}", "spindle": strut["name"], "kind": "health", "at": at, "size": [0.8, 2.4, 3.2], "axis": axis})

PART = member("GiantAxolotlFore", N, [keel] + wall + limbs, prisms, membranes,
              premise="The giant axolotl's shoulders: two short splayed limbs with little fingers.",
              feel="A slow paddle.", rear=17.0, nest=3.0)
