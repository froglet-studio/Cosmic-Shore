"""TrilobiteLimb: one biramous appendage of a trilobite: a jointed walking branch and a feathered gill branch.

THE REAL ANIMAL: under every segment a trilobite carried a pair of biramous limbs (Triarthrus, Olenoides, preserved
in pyrite and in the Burgess Shale): an inner walking branch (the endopod, seven podomeres) and an outer gill branch
(the exopod, a shaft fringed with long filaments), both from one base (the coxa). They beat in a metachronal wave.
THE HYPERSEA'S: the coxa runs along the member's axis (the colony turns it outward under the pleura, past its rim);
the walking branch is a jointed spar and the gill branch a comb, each twice by the N = 2 turn (no up, no down).
"""
from _env import K, member

N = 2
L = 120.0
prisms, limbs = [], []
beat = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.6, "pow": 1.2}
coxa = K.grown("Coxa", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.4, 1.2), design="spar", step=3.0, sway=beat)
limbs.append(coxa)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    walk = K.grown(f"Podomere{k}", "Coxa", [[0, 0, -20.0], P(3.0, -40.0), P(5.0, -62.0), P(4.0, -84.0), P(1.0, -104.0), P(-2.0, -L)],
                   girth=(1.1, 0.4), design="spar", step=4.0, sway=dict(beat, phase=0.2))
    limbs.append(walk)
    for i, t in enumerate((0.15, 0.35, 0.55, 0.75)):
        at, axis = K.along(walk, t)
        prisms.append({"name": f"Joint{k}{i}", "spindle": walk["name"], "kind": "health", "at": at, "size": [2.6, 2.6, 6.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    gill = K.grown(f"Gill{k}", "Coxa", [[0, 0, -16.0], P(6.0, -30.0), P(9.0, -50.0), P(9.0, -70.0), P(6.0, -88.0)],
                   girth=(0.6, 0.3), design="comb", step=5.0, sway=dict(beat, phase=0.5))
    limbs.append(gill)
    for i, t in enumerate((0.4, 0.8)):
        at, axis = K.along(gill, t)
        prisms.append({"name": f"Lamella{k}{i}", "spindle": gill["name"], "kind": "health", "at": at, "size": [0.8, 4.0, 6.0], "axis": axis})

PART = member("TrilobiteLimb", N, limbs, prisms,
              premise="A trilobite limb: a jointed walking branch and a feathered gill branch from one base.",
              feel="A fringe of oars beating in a wave.", rear=L)
