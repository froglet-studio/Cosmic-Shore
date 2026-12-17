"""LeviathanPelvic: the root of the leviathan's tail: the pelvic fins either side and the little fin on its spine.

THE REAL ANIMAL: behind a manta's disc, where the tail begins, a small pair of pelvic fins sits either side of the
tail's root, and a small dorsal fin stands on top of it (Mobula birostris; from memory, not looked up).
THE HYPERSEA'S: no up and no down, so the fins come as two pairs round the root (N = 2): a broad flap either side
(the pelvic fins, lying in the wing's plane) and a smaller blade above and below (the dorsal fin and its twin).
"""
from _env import K, member

N = 2
L = 56.0
prisms, membranes, limbs = [], [], []
lash = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.5, "pow": 1.2}
core = K.grown("Lash", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -38.0], [0, 0, -L]], girth=(2.4, 1.8), design="whip", step=2.4, sway=lash)
limbs.append(core)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 90.0, z)
    flap = K.grown(f"Flap{k}", "Lash", [[0, 0, 0.0], P(6.0, -2.0), P(14.0, -12.0), P(20.0, -28.0), P(18.0, -42.0), P(8.0, -50.0), P(3.0, -L)],
                   girth=(0.6, 0.3), design="frond", step=3.0, sway=dict(lash, phase=0.4))
    blade = K.grown(f"Blade{k}", "Lash", [[0, 0, -6.0], Q(5.0, -10.0), Q(13.0, -22.0), Q(10.0, -34.0), Q(3.0, -44.0)],
                    girth=(0.5, 0.25), design="frond", step=3.0, sway=dict(lash, phase=0.7))
    limbs += [flap, blade]
    membranes.append({"name": f"FlapWeb{k}", "a": "Lash", "b": f"Flap{k}", "across": 3})
    membranes.append({"name": f"BladeWeb{k}", "a": "Lash", "b": f"Blade{k}", "across": 2})
    for i, t in enumerate((0.3, 0.45, 0.6, 0.75)):
        at, axis = K.along(flap, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": flap["name"], "kind": "health", "at": at, "size": [0.6, 4.0, 6.0], "axis": axis})
    for i, t in enumerate((0.4, 0.65)):
        at, axis = K.along(blade, t)
        prisms.append({"name": f"Ridge{k}{i}", "spindle": blade["name"], "kind": "health", "at": at, "size": [0.6, 3.0, 5.0], "axis": axis})

PART = member("LeviathanPelvic", N, limbs, prisms, membranes,
              premise="The root of the leviathan's tail: a pelvic flap either side, a small fin on the spine.",
              feel="It steadies the beat.", rear=L, nest=12.0)
