"""PterosaurHip: the pterosaur's hips, its two slim hind limbs holding the wing's trailing edge, and a short tail.

THE REAL ANIMAL: a pterosaur's hind limbs are slim; the wing membrane runs to the ankle, and a smaller membrane
(the uropatagium) may run between the legs; Pteranodon's tail is short (Witton 2013, Pterosaurs; Elgin, Hone and Frey
2011, Acta Palaeontol. Pol. 56:99, from memory, not looked up).
THE HYPERSEA'S: a short keel running on into a short tail, and two hind limbs (N = 2, in the wing's plane) trailing
back and out, each ending in a small splayed foot of three toes, so the trailing edge of each wing ends at an ankle.
"""
from _env import K, member

N = 2
L = 26.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -L]], girth=(0.9, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
tail = K.grown("Tail", "Keel", [[0, 0, -L], [0, 0, -40.0], [0, 0, -52.0]], girth=(0.5, 0.15), design="whip", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5, "pow": 1.4})
limbs += [keel, tail]
kick = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    thigh = K.grown(f"Limb{k}", "Keel", [[0, 0, -4.0], P(6.0, -8.0), P(14.0, -22.0), P(20.0, -40.0)], girth=(0.9, 0.5), design="spar", step=2.0, sway=kick)
    limbs.append(thigh)
    for j, (dr, dz) in enumerate(((-2.0, -9.0), (3.0, -9.0), (7.0, -6.0))):
        limbs.append(K.grown(f"Toe{k}{j}", thigh["name"], [P(20.0, -40.0), P(20.0 + dr, -40.0 + dz)], girth=(0.4, 0.1), design="vein", step=1.6,
                             sway=dict(kick, phase=0.3)))
    for i, t in enumerate((0.92,)):
        at, axis = K.along(thigh, t)
        prisms.append({"name": f"Limb{k}{i}", "spindle": thigh["name"], "kind": "health", "at": at, "size": [0.8, 1.4, 4.4], "axis": axis})
for i, t in enumerate((0.3, 0.7)):
    at, axis = K.along(tail, t)
    prisms.append({"name": f"Tail{i}", "spindle": "Tail", "kind": "health", "at": at, "size": [0.8, 0.8, 4.0], "axis": axis})

PART = member("PterosaurHip", N, limbs, prisms, membranes,
              premise="The pterosaur's hips: two slim hind limbs that hold the wings' trailing edges, and a short tail.",
              feel="Light, trailing.", rear=L, nest=3.0)
