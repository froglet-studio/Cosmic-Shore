"""GreatHammerheadHammer: the great hammerhead's head: a short blunt snout barrel and the cephalofoil, a hammer far
wider than the body, its two ends swelling into the bulbs that carry the senses.

THE REAL ANIMAL (Sphyrna mokarran): the cephalofoil is 23 to 27% of the body length across in the great hammerhead
and up to half the body in the winghead (Eusphyra blochii) (from memory, not looked up); its underside and front edge
are lined with ampullae of Lorenzini, the electrosensors that find a ray buried in sand (Kajiura and Holland 2002,
J. Exp. Biol. 205:3609). A child draws: a T, a wide bar for a head on a long body.
THE HYPERSEA'S (exaggerated, Garrett 2026-12-13: "exaggerated in just the right places like a hammerhead's hammer
head"): the hammer here is wider than the colony's whole trunk is long at three crystals; its leading edge is a
gently bowed spar plated with electrosense plates; each end swells into a deep bulb with a knob standing out of the
plane (the eye). The hammer lies in the colony's ICON PLANE (angle 0), the same plane as the pectorals and the tail.
"""
from _env import K, member, staves, skin

N = 2
HW = 80.0        # the hammer's half-span (chosen: exaggerated)
prisms, membranes, foil = [], [], []
keel = K.grown("Keel", None, [[0, 0, 3.0], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -22.0]], girth=(0.9, 0.7), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
SHAPES = [
    (-90.0, [(1.0, 1.4), (9.0, 0.0), (11.6, -7.0), (12.4, -15.0), (12.2, -22.0)], [0.6, 0.85]),       # the snout's flank, in the hammer's plane
    (0.0, [(1.0, 1.8), (8.0, 0.6), (10.8, -7.0), (12.0, -15.0), (12.2, -22.0)], [0.55, 0.8]),     # the crown and the jaw, across it
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 2.6, 3.6))
skin(N, SHAPES, membranes, across=3)
yaw = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.35, "pow": 1.3}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(flank, 0.18)[0])
    r1, z1 = K.rz(K.along(flank, 0.55)[0])
    lead = K.grown(f"Lead{k}", flank["name"], [P(r0, z0), P(26.0, -2.6), P(46.0, -3.2), P(64.0, -4.8), P(HW, -6.0)],
                   girth=(0.7, 0.4), design="spar", step=1.3, sway=yaw)
    hind = K.grown(f"Hind{k}", flank["name"], [P(r1, z1), P(26.0, -12.0), P(46.0, -12.6), P(64.0, -14.6), P(HW, -19.0)],
                   girth=(0.4, 0.3), design="vein", step=1.4, sway=dict(yaw, phase=0.4))
    bulb = K.grown(f"Bulb{k}", f"Lead{k}", [P(HW, -6.0), P(HW + 4.0, -9.0), P(HW + 4.6, -13.5), P(HW, -19.0)],
                   girth=(0.6, 0.5), design="rib", step=1.2, sway=dict(yaw, amp=0.6))
    o = K.polar(1.0, a + 1.5707963, 0.0)
    b0 = P(HW + 3.6, -12.0)
    knob = K.grown(f"Knob{k}", f"Bulb{k}", [b0, [b0[0] + 3.0 * o[0], b0[1] + 3.0 * o[1], b0[2]], [b0[0] + 6.0 * o[0], b0[1] + 6.0 * o[1], b0[2] - 0.5]],
                   girth=(0.9, 0.6), design="core", step=1.0, sway=dict(yaw, amp=0.3))
    foil += [lead, hind, bulb, knob]
    membranes.append({"name": f"Foil{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 4})
    for i, t in enumerate((0.4, 0.56, 0.72, 0.88)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Sense{k}_{i}", "spindle": f"Lead{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.4], "axis": axis})
    at, axis = K.along(bulb, 0.5)
    prisms.append({"name": f"Bulb{k}", "spindle": f"Bulb{k}", "kind": "health", "at": at, "size": [0.7, 2.6, 3.4], "axis": axis})
    at, axis = K.along(hind, 0.7)
    prisms.append({"name": f"Trail{k}", "spindle": f"Hind{k}", "kind": "health", "at": at, "size": [0.5, 2.0, 3.0], "axis": axis})

PART = member("GreatHammerheadHammer", N, [keel] + wall + foil, prisms, membranes,
              premise="The great hammerhead's head: a hammer wider than the body, its edge lined with electrosense, bulbs at its ends.",
              feel="A wide slow sweep.", rear=22.0)
