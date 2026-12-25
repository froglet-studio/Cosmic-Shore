"""SeaAngelTip: the round outer end of a halo angel's wing: a broad cap that runs the paddle on past its own end, so
the two wings together span more than five trunk widths.

THE REAL ANIMAL (Clione limacina): the parapodia are rounded lobes, broadest toward their ends (from memory, not
looked up).
THE HYPERSEA'S: deliberately exaggerated: a second broad lobe beyond the wing. Its crystal sits where the wing's end
meets the wing's spar, and its rim first runs back along the wing's own round end (wire leading the crystal, as a
member may) before it swells out: the cap closes over the wing's end on the wing's own line, so the two read as ONE
paddle with no seam. It lies in the same plane (the member's x).
"""
from _env import K, member

N = 2
L = 33.0
prisms, membranes, limbs = [], [], []
row = {"dir": [1, 0, 0], "amp": 2.2, "waves": 0.5, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.0], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -L]], girth=(0.9, 0.5), design="spar", step=3.0, sway=row)
limbs.append(spar)
RIM = [(1.0, 0.2), (8.0, 0.6), (15.0, 2.8), (20.0, 5.6), (24.0, 10.5), (25.4, 4.0), (25.6, -4.0), (23.6, -15.0), (17.5, -25.0), (8.0, -31.5), (0.0, -L)]
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", "Spar", [P(r, z) for r, z in RIM], girth=(0.6, 0.4), design="spar", step=3.0, sway=dict(row, phase=0.7))
    limbs += [rim]
    membranes += [{"name": f"Web{k}0", "a": "Spar", "b": rim["name"], "across": 3}]
    for i, t in enumerate((0.5, 0.6, 0.7, 0.8, 0.9)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.6, 2.4, 3.6], "axis": axis})

PART = member("SeaAngelTip", N, limbs, prisms, membranes,
              premise="The round outer end of a halo angel's wing: the paddle run on to a broad round tip.",
              feel="The fastest part of every stroke.", rear=L, nest=0.0)
