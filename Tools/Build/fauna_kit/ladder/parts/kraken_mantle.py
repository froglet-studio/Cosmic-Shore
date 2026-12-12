"""KrakenMantle: one band of the kraken's mantle: eight muscle staves round a pen, skinned, spotted with colour plates.

THE REAL ANIMAL: a squid's mantle is a muscular tube round a stiff pen (the gladius): rings of muscle squeeze it and
the water leaves as a jet. Its skin is covered in chromatophores, spots of colour it opens and closes.
THE HYPERSEA'S: a band of the tube with the same eight staves all round (no up), the colour spots its plates. The
colony stacks bands from the tip back to the collar; each band squeezes a beat after the one ahead.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
squeeze = {"dir": "radial", "amp": 1.6, "waves": 0.5}
pen = K.grown("Pen", None, [[0, 0, 2.6], [0, 0, -7.0], [0, 0, -17.0], [0, 0, -27.0]], girth=(0.8, 0.6), design="core", step=1.6,
              sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
SHAPES = [
    (0.0, [(1.0, 2.4), (15.0, 1.8), (24.6, -4.0), (25.6, -15.0), (24.6, -27.0)], [0.6, 0.75, 0.9]),
    (45.0, [(1.0, 1.6), (14.4, 0.6), (23.8, -5.0), (25.0, -16.0), (24.4, -27.0)], [0.6, 0.84]),
]
wall = staves(N, "Pen", SHAPES, prisms, plate=(0.8, 4.6, 6.0), step=2.0, sway=squeeze)
skin(N, SHAPES, membranes, across=3)

PART = member("KrakenMantle", N, [pen] + wall, prisms, membranes,
              premise="A band of the kraken's mantle: a ring of muscle that squeezes water out as a jet.",
              feel="A slow squeeze, then a surge.", rear=27.0, nest=6.6)
