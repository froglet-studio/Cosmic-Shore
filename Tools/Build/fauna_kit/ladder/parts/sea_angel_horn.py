"""SeaAngelHorn: one of the halo angel's two horns (the head's upper tentacles): a short tapering lens with a knob at
its end.

THE REAL ANIMAL (Clione limacina): two pairs of small tentacles on the head, the front pair short horns (from memory,
not looked up).
THE HYPERSEA'S: the front pair only, made bigger, set facing the tail by the colony so it reaches ahead and out from
the head's crown, either side of the feeding cones: the angel's horns.
"""
from _env import K, member

N = 2
L = 18.0
prisms, membranes, limbs = [], [], []
sway = {"dir": [1, 0, 0], "amp": 0.8, "waves": 0.4, "pow": 1.3}
spine = K.grown("Spine", None, [[0, 0, 0.0], [0, 0, -8.0], [0, 0, -L]], girth=(0.7, 0.4), design="spar", step=1.6, sway=sway)
limbs.append(spine)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Spine", [P(0.6, 0.4), P(3.4, -1.5), P(3.6, -6.0), P(2.4, -12.0), P(1.6, -L + 1.0), [0, 0, -L - 0.5]],
                   girth=(0.5, 0.3), design="spar", step=1.4, sway=dict(sway, phase=0.2))
    limbs.append(edge)
    membranes.append({"name": f"Skin{k}", "a": "Spine", "b": edge["name"], "across": 2})
    at, axis = K.along(edge, 0.55)
    prisms.append({"name": f"Edge{k}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 2.6], "axis": axis})
knob = K.grown("Knob", "Spine", [[0, 0, -L], [0, 0, -L - 2.0], [0, 0, -L - 3.6]], girth=(1.4, 1.0), design="core", step=0.8, sway=sway)
limbs.append(knob)

PART = member("SeaAngelHorn", N, limbs, prisms, membranes,
              premise="A horn of the halo angel: a short tapering tentacle with a knob at its end.",
              feel="Twitches toward prey.", rear=L, nest=0.0)
