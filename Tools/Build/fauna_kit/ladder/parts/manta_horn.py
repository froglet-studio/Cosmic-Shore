"""MantaHorn: one reach of the star manta's cephalic horn: a flat paddle that widens toward its root.

THE REAL ANIMAL: mantas carry two cephalic lobes (cephalic fins), forward extensions of the pectoral fins either side
of the mouth; unrolled they are flat paddles that funnel plankton into the gape, rolled up they curl into the two
"horns" that give the devil rays their name (from memory, not looked up).
THE HYPERSEA'S: EXAGGERATED: each horn is three reaches, longer than the mouth is wide, curling forward and in. A
horn reaches AHEAD of the body, so every reach faces the tail: its crystal is at its front, its paddle trails back.
A lash runs along the member; either side (N = 2, in the icon plane) a toothed edge widens from a point at the front
to GROW times its front width at the end, skinned between, so the next reach behind (GROW times the scale) carries the
edge on without a waist: the three read as one horn tapering to its tip.
"""
from _env import K, member

N = 2
L = 40.0
R = 9.0            # half the paddle's width a little behind its front
GROW = 1.25        # its half-width at its end over R: the next reach (toward the root) is GROW times the scale
prisms, membranes, limbs = [], [], []
curl = {"dir": [1, 0, 0], "amp": 1.2, "waves": 0.5, "pow": 1.3}
lash = K.grown("Lash", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -28.0], [0, 0, -L]], girth=(1.0, 0.8), design="spar", step=1.6, sway=curl)
limbs.append(lash)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Lash", [[0, 0, 1.6], P(0.7 * R, -1.0), P(R, -6.0), P(R * (1 + (GROW - 1) * 0.5), -L * 0.5), P(R * GROW, -L)],
                   girth=(0.5, 0.35), design="frond", step=1.6, sway=dict(curl, phase=0.4))
    mid = K.grown(f"Rib{k}", "Lash", [[0, 0, -3.0], P(0.5 * R, -6.0), P(0.55 * R * (1 + (GROW - 1) * 0.5), -L * 0.5), P(0.55 * R * GROW, -L)],
                  girth=(0.4, 0.3), design="vein", step=1.8, sway=dict(curl, phase=0.6))
    limbs += [edge, mid]
    membranes.append({"name": f"Paddle{k}0", "a": "Lash", "b": f"Rib{k}", "across": 2})
    membranes.append({"name": f"Paddle{k}1", "a": f"Rib{k}", "b": f"Edge{k}", "across": 2})
    for i, t in enumerate((0.3, 0.48, 0.66, 0.84)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Horn{k}{i}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.6, 2.2, 4.0], "axis": axis})

PART = member("MantaHorn", N, limbs, prisms, membranes,
              premise="A reach of the star manta's cephalic horn: a flat paddle curling forward beside the mouth.",
              feel="It unrolls to funnel the sea into the gape.", rear=L, nest=2.0)
