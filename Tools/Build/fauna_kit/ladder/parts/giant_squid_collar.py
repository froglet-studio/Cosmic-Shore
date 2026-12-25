"""GiantSquidCollar: the last band of the Giant Squid's mantle, its open collar round the head's neck.

THE REAL ANIMAL: a squid's mantle is a muscular tube round a stiff pen (the gladius): its ring muscles squeeze it and
the water leaves through the funnel as a jet. Its skin is set with chromatophores that open and close.
THE HYPERSEA'S: a band of the tube with the same staves all round (no up), the colour spots its plates. So the mantle
reads as ONE smooth torpedo and never a chain of rings, each band's wall starts well behind its crystal (a thin spoke
runs out to it from the pen) and runs on past its rear, over the next band's spokes: the walls overlap like the
bands of a telescope, with no seam on the outline. The spots of neighbouring staves sit at different places, never in rings.
"""
from _env import K, member, skin

N = 4
L = 36.0                      # the next band joins here
WALL = (-14.0, -40.0)         # the collar: its wall ends just over the head's neck, open like a sleeve
R = 22.6
prisms, membranes, spokes, wall = [], [], [], []
squeeze = {"dir": "radial", "amp": 1.4, "waves": 0.5}
pen = K.grown("Pen", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -23.0], [0, 0, -L]], girth=(0.8, 0.6), design="core", step=3.0,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [(0.0, [(R, WALL[0]), (R, -22.0), (R, -31.0), (R + 0.6, WALL[1])], [0.2, 0.62]),
          (45.0, [(R, WALL[0]), (R, -23.0), (R, -32.0), (R + 0.6, WALL[1])], [0.42, 0.85])]
for j, (off, pts, plates) in enumerate(SHAPES):
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        sp = K.grown(f"Spoke{j}_{k}", "Pen", [P(1.0, 1.6), P(10.0, -3.0), P(17.0, -8.0), P(R - 0.4, WALL[0])], girth=(0.2, 0.2), design="vein",
                     step=3.0, sway=squeeze)
        st = K.grown(f"Stave{j}_{k}", sp["name"], [P(r, z) for r, z in pts], girth=(0.34, 0.2), design="rib", step=3.0,
                     sway=dict(squeeze, phase=0.6 * j))
        spokes.append(sp)
        wall.append(st)
        for i, t in enumerate(plates):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Spot{j}_{k}_{i}", "spindle": st["name"], "kind": "health", "at": at, "size": [0.6, 3.0, 4.0], "axis": axis})
skin(N, SHAPES, membranes, across=2)

PART = member("GiantSquidCollar", N, [pen] + spokes + wall, prisms, membranes,
              premise="The collar of the Giant Squid's mantle, open round the neck: the water enters here and leaves by the funnel.",
              feel="A squeeze, then a surge.", rear=L, nest=0.0)
