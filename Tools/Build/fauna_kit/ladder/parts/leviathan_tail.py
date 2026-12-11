"""LeviathanTail: one reach of the leviathan's whip: a thin lash with two fine fins down it.

THE REAL ANIMAL: a manta's tail is a thin whip about as long as its disc is deep, with no working spine (Mobula
birostris; from memory, not looked up). It trails; it does not drive.
THE HYPERSEA'S: deliberately bonkers: the whip is longer than two cells. Each reach is a wound lash with a fine
frond either side (N = 2) and a row of small plates; the colony strings them end to end, each finer than the last.
"""
from _env import K, member

N = 2
L = 60.0
prisms, membranes, limbs = [], [], []
lash = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.6, "pow": 1.2}
core = K.grown("Lash", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -L]], girth=(1.6, 1.3), design="whip", step=1.6, sway=lash)
limbs.append(core)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fin = K.grown(f"Fin{k}", "Lash", [[0, 0, 0.4], P(3.0, -2.0), P(6.0, -14.0), P(5.4, -40.0), P(3.6, -L)], girth=(0.4, 0.25), design="frond",
                  step=1.8, sway=dict(lash, phase=0.5))
    limbs.append(fin)
    membranes.append({"name": f"Web{k}", "a": "Lash", "b": f"Fin{k}", "across": 2})
    for i, t in enumerate((0.3, 0.52, 0.74, 0.94)):
        at, axis = K.along(fin, t)
        prisms.append({"name": f"Bead{k}{i}", "spindle": fin["name"], "kind": "health", "at": at, "size": [0.6, 3.0, 5.0], "axis": axis})

PART = member("LeviathanTail", N, limbs, prisms, membranes,
              premise="A reach of the leviathan's whip tail, finned thinly down both sides.",
              feel="It trails, and the beat runs out along it.", rear=L, nest=2.0)
