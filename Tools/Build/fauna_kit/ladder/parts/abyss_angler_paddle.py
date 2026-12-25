"""AbyssAnglerPaddle: the Lantern Maw's two small pectoral paddles, one each side of the body, out of the icon plane,
on a short stalk from the crystal through the flank.

THE REAL ANIMAL (Melanocetus): small rounded pectoral fins on short fleshy stalks behind the gill opening; the fish
hovers by sculling them (Pietsch 2009; from memory, not looked up).
THE HYPERSEA'S: the paddles stand across the icon plane (the member's own x), so from above they are the two small
fins of a fish and from the side they do not cloud the maw.
"""
from _env import K, member, math

N = 2
OUT = 11.0       # where the paddle starts, out from the crystal (the stalk runs through the body wall)
prisms, membranes, limbs = [], [], []
scull = {"dir": [0, 0, 1], "amp": 1.4, "waves": 0.5, "pow": 1.3}
spine = K.grown("Spindle", None, [[0, 0, -1.4], [0, 0, -4.0], [0, 0, -7.0]], girth=(0.7, 0.5), design="core", step=1.6,
                sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
limbs.append(spine)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    stalk = K.grown(f"Stalk{k}", "Spindle", [[0, 0, -2.0], P(OUT * 0.5, -2.6), P(OUT, -3.0)], girth=(0.7, 0.6), design="rib", step=1.4, sway=scull)
    lead = K.grown(f"Lead{k}", f"Stalk{k}", [P(OUT, -3.0), P(OUT + 4.0, -3.4), P(OUT + 8.0, -5.5), P(OUT + 9.5, -9.0)],
                   girth=(0.5, 0.2), design="spar", step=1.4, sway=scull)
    hind = K.grown(f"Hind{k}", f"Stalk{k}", [P(OUT, -3.0), P(OUT + 2.5, -7.0), P(OUT + 6.0, -10.5), P(OUT + 9.5, -9.0)],
                   girth=(0.35, 0.15), design="vein", step=1.4, sway=dict(scull, phase=0.6))
    limbs += [stalk, lead, hind]
    membranes.append({"name": f"Paddle{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 3})
    for i, t in enumerate((0.45, 0.8)):
        at, axis = K.along(lead, t)
        prisms.append({"name": f"Oar{k}{i}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
    at, axis = K.along(hind, 0.6)
    prisms.append({"name": f"Trail{k}", "spindle": hind["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.2], "axis": axis})

PART = member("AbyssAnglerPaddle", N, limbs, prisms, membranes,
              premise="The Lantern Maw's two small paddles, one each side, sculling it where it hangs.",
              feel="A quick scull.", rear=7.0)
