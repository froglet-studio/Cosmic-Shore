"""DragonAntler: one of the dragon's two antlers: a forked beam, each fork branching into tines.

THE REAL ANIMAL: none (deliberately bonkers). A lung wears a stag's antlers; a child draws them as two branching
sticks rising off the brow.
THE HYPERSEA'S: the member travels along its beam, so N = 4 splits the beam into a four-armed crown; each arm
throws two tines. The colony stands one on each side of the skull, up and a little out and back, turned so one pair
of arms spreads fore and aft (a stag's fork from the side) and the other out to the sides (a fork from above): an
antler from every view, never a feeler. (Round 3: N was 2, a flat Y that read as an antenna from above.)
"""
from _env import K, member

N = 4
prisms, tines = [], []
quiver = {"dir": [1, 0, 0], "amp": 0.8, "waves": 0.4}
beam = K.grown("Beam", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -13.0]], girth=(1.4, 1.0), design="spar", step=1.6, sway=quiver)
prisms.append({"name": f"Burr", "spindle": "Beam", "kind": "health", "at": [0, 0, -8.0], "size": [2.2, 2.2, 3.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    arm = K.grown(f"Fork{k}", "Beam", [P(0.4, -13.0), P(5.0, -20.0), P(12.0, -28.0), P(16.0, -38.0), P(15.0, -48.0)],
                  girth=(1.0, 0.3), design="spar", step=1.6, sway=dict(quiver, phase=0.3 * k))
    t1 = K.grown(f"Tine{k}a", f"Fork{k}", [P(5.0, -20.0), P(11.0, -21.0), P(17.0, -24.0)], girth=(0.6, 0.2), design="spar", step=1.6, sway=quiver)
    t2 = K.grown(f"Tine{k}b", f"Fork{k}", [P(12.0, -28.0), P(20.0, -30.0), P(25.0, -35.0)], girth=(0.6, 0.2), design="spar", step=1.6, sway=quiver)
    tines += [arm, t1, t2]
    for i, (lim, t) in enumerate(((arm, 0.55), (arm, 0.92), (t1, 0.8), (t2, 0.8))):
        at, axis = K.along(lim, t)
        prisms.append({"name": f"Knob{k}_{i}", "spindle": lim["name"], "kind": "health", "at": at, "size": [0.9, 1.8, 3.0], "axis": axis})

PART = member("DragonAntler", N, [beam] + tines, prisms,
              premise="One of the dragon's antlers: a forked beam that branches into tines.",
              feel="It rakes the water.", rear=13.0)
