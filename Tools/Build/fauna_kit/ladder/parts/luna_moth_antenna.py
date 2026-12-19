"""LunaMothAntenna: one of the luna moth's feathered antennae: a broad comb like a fern leaf.

THE REAL ANIMAL: a male luna moth's antennae are bipectinate: a shaft with long side branches both ways, so each is a
broad feather that combs the air for the female's pheromone (from memory, not looked up).
THE HYPERSEA'S: deliberately big: each antenna is two of these reaches, longer together than the body is. A shaft
runs out along the member; either side (N = 2) a toothed rim swells out from a narrow root and narrows again to END
(a share of its widest), combs of barbs between, skinned thin; the colony sets the outer reach on at a smaller scale,
so the two read as one long feather tapering to its tip.
"""
from _env import K, member

N = 2
L = 80.0
W = 20.0           # half the feather's width at its widest
END = 0.55         # its half-width at its end over W: the next reach (at 0.75 the scale) starts near it
prisms, membranes, limbs = [], [], []
comb = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.3}
shaft = K.grown("Shaft", None, [[0, 0, 2.6], [0, 0, -20.0], [0, 0, -50.0], [0, 0, -L]], girth=(0.9, 0.4), design="spar", step=2.4, sway=comb)
limbs.append(shaft)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Vane{k}", "Shaft", [[0, 0, 0.0], P(5.0, -3.0), P(14.0, -14.0), P(W, -32.0), P(18.0, -52.0), P(14.0, -68.0), P(END * W, -L + 1.0)],
                  girth=(0.4, 0.25), design="frond", step=1.8, sway=dict(comb, phase=0.4))
    limbs.append(rim)
    barbs = []
    for j, (z0, r1, z1) in enumerate(((-12.0, 14.0, -24.0), (-30.0, 17.0, -42.0), (-48.0, 12.0, -60.0))):
        barbs.append(K.grown(f"Barb{k}{j}", "Shaft", [[0, 0, z0], P(r1 * 0.5, z0 - 0.5 * (z0 - z1)), P(r1, z1)], girth=(0.35, 0.25),
                             design="vein", step=2.0, sway=dict(comb, phase=0.6)))
    limbs += barbs
    membranes.append({"name": f"Comb{k}", "a": "Shaft", "b": f"Vane{k}", "across": 2})
    for i, t in enumerate((0.25, 0.4, 0.55, 0.7, 0.85)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Plume{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.6, 3.0, 6.0], "axis": axis})
    for i, b in enumerate(barbs):
        at, axis = K.along(b, 0.7)
        prisms.append({"name": f"Barb{k}{i}", "spindle": b["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 4.0], "axis": axis})

PART = member("LunaMothAntenna", N, limbs, prisms, membranes,
              premise="A feathered antenna of the luna moth: a broad comb that tastes the sea.",
              feel="It combs for a scent.", rear=L, nest=2.0)
