"""PterosaurWing: one panel of the pterosaur's wing: a skinned membrane on a spanwise bone, narrowing along it.

THE REAL ANIMAL: a pterosaur's wing is a membrane of skin (the brachiopatagium) stretched from the body and hind limb
out along the arm to the tip of one enormously long fourth finger; stiffening fibres (actinofibrils) run through it
spanwise toward the trailing edge, and the chord narrows from the body to the pointed tip (Bennett 2000, Lethaia
33:151 on the actinofibrils; Elgin, Hone and Frey 2011, Acta Palaeontol. Pol. 56:99 on the membrane's shape).
THE HYPERSEA'S: a panel is a piece of one wing chain: the bone runs along the member (spanwise), and its two halves of
skin (N = 2) reach forward and back across the chord on ribs (the actinofibrils), skinned to a rim. It is TAPER as
wide at its end as at its front; the colony makes each panel TAPER times the one inside it, so the rims run on as one
straight edge and the leading and trailing edges are clean lines, not steps. Deliberately broad: the wing is skin.
"""
from _env import K, member

N = 2
L = 110.0          # its length along the span (the next panel out joins here)
R = 30.0           # half its width across the chord at its front
TAPER = 0.62       # its width at its end over its width at its front: the next panel's scale over this one's
NEST = 4.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.5, "pow": 1.5}
bone = K.grown("Bone", None, [[0, 0, 2.6], [0, 0, -25.0], [0, 0, -60.0], [0, 0, -L]], girth=(1.5, 1.1), design="spar", step=3.0, sway=flap)
limbs.append(bone)
w = lambda z: R * (1.0 + (1.0 - TAPER) * z / L)   # the skin's half-width at z (z <= 0): R at the front, TAPER R at the end
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ribs = []
    for j, (f, ph) in enumerate(((0.5, 0.3),)):
        ribs.append(K.grown(f"Fibre{k}{j}", "Bone", [[0, 0, 0.6 + j], P(f * R * 0.6, 1.6 + j), P(f * R, 1.0 + 0.5 * j), P(f * w(-L * 0.5), -L * 0.5),
                                                     P(f * w(-L), -L)], girth=(0.45, 0.35), design="vein", step=3.2, sway=dict(flap, phase=ph)))
    rim = K.grown(f"Rim{k}", "Bone", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(w(-L * 0.5), -L * 0.5), P(w(-L), -L)], girth=(0.6, 0.45),
                  design="vein", step=3.2, sway=dict(flap, phase=0.8))
    limbs += ribs + [rim]
    membranes.append({"name": f"Skin{k}0", "a": "Bone", "b": f"Fibre{k}0", "across": 2})
    membranes.append({"name": f"Skin{k}1", "a": f"Fibre{k}0", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.3, 0.48, 0.66, 0.84)):
        at, axis = K.along(ribs[0], t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ribs[0]["name"], "kind": "health", "at": at, "size": [0.6, 5.0, 10.0], "axis": axis})
    for i, t in enumerate((0.4, 0.62, 0.84)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Edge{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.5, 3.0, 9.0], "axis": axis})

PART = member("PterosaurWing", N, limbs, prisms, membranes,
              premise="A panel of the pterosaur's wing: a broad skin on a long bone, narrowing outward, its rims running on.",
              feel="A slow deep beat that runs out to the tip.", rear=L, nest=NEST)
