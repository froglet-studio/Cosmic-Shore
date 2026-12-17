"""LunaMothPanel: one panel of a luna moth's wing: a SECTOR of a fan, a veined vane widening along its spar.

THE REAL ANIMAL: a moth's wing is two sheets of cuticle on a frame of tubular veins that fan out from the wing's root
to its margin, covered in scales; the luna moth's (Actias luna) are pale green, the forewing's leading edge (the
costa) a darker band (from memory, not looked up).
THE HYPERSEA'S: a wing is a fan of rays from one root point, each ray a chain of these panels. A panel is the piece
of a ray's sector from D to D + L out from the fan's root (at scale 1): its spar runs out along the member, and its
two halves of vane (N = 2) widen as they go, T of the distance out either side (0.4: a ray 44 degrees wide). So the next panel of a ray is
(D + L) / D times this one's scale, and two rays T apart in angle meet edge to edge whatever their lengths: the wing
is one surface, and its margin is wherever each ray stops. Deliberately big: the wings are the moth.
"""
from _env import K, member

N = 2
D = 30.0           # where the panel starts, out from the fan's root (scale 1)
L = 60.0           # its length along the ray: the next panel of the ray is (D + L) / D = 3 times this one's scale
T = 0.4            # the vane's half-width over the distance out: the ray's half-angle's tangent (a broad ray: 44 degrees a ray)
NEST = 1.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4}
w = lambda z: T * (D - z)          # the vane's half-width at z (z <= 0)
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -15.0], [0, 0, -32.0], [0, 0, -L]], girth=(1.1, 0.9), design="spar", step=2.6, sway=flap)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    veins = []
    for j, (f, ph) in enumerate(((0.4, 0.25), (0.74, 0.5))):
        veins.append(K.grown(f"Vein{k}{j}", "Spar", [[0, 0, 0.6 + j], P(f * w(0) * 0.6, 1.2 + j), P(f * w(0), 0.6 + 0.5 * j), P(f * w(-L * 0.5), -L * 0.5),
                                                     P(f * w(-L), -L)], girth=(0.5, 0.4), design="vein", step=2.8, sway=dict(flap, phase=ph)))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(w(0) * 0.6, NEST + 1.0), P(w(0), NEST), P(w(-L * 0.5), -L * 0.5), P(w(-L), -L)],
                  girth=(0.45, 0.35), design="vein", step=3.0, sway=dict(flap, phase=0.8))
    limbs += veins + [rim]
    membranes.append({"name": f"Web{k}0", "a": "Spar", "b": f"Vein{k}0", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Vein{k}0", "b": f"Vein{k}1", "across": 2})
    membranes.append({"name": f"Web{k}2", "a": f"Vein{k}1", "b": f"Rim{k}", "across": 2})
    for j, v in enumerate(veins):
        for i, t in enumerate((0.42, 0.6, 0.78, 0.94)):
            at, axis = K.along(v, t)
            prisms.append({"name": f"Scale{k}{j}{i}", "spindle": v["name"], "kind": "health", "at": at, "size": [0.5, 3.6 + 3.6 * t, 8.0], "axis": axis})

PART = member("LunaMothPanel", N, limbs, prisms, membranes,
              premise="A panel of the luna moth's wing: a pale veined sector of a fan, widening outward.",
              feel="A slow beat that runs out to the tip.", rear=L, nest=NEST)
