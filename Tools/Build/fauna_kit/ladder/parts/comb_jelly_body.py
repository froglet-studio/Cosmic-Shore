"""CombJellyBody: the comb jelly's clear, egg-shaped body: eight meridians from the mouth round to the aboral pole,
skinned into a glassy egg, the gut a line of prisms down its axis.

THE REAL ANIMAL: a lobate ctenophore (Mnemiopsis leidyi) has a transparent, gelatinous, oval body, the mouth at
one end (the oral pole), the aboral sense organ at the other; a pharynx (stomodeum) runs in from the mouth to the
stomach, and the gastrovascular canals run out under the eight comb rows (from memory, not looked up: Hyman 1940,
The Invertebrates I; Mayer 1912, Ctenophores of the Atlantic Coast of North America).
THE HYPERSEA'S: the crystal is the mouth, and it leads (a comb jelly swims mouth first). Eight meridians, the
canals that run under the comb rows, close an egg of radius R and length E behind it; skinned, it reads as glass.
The pharynx and stomach are prisms on the axis.
"""
from _env import K, member, staves, skin, math

N = 2
E = 44.0          # the egg's length from the mouth to the aboral pole (body units)
R = 16.0          # its widest radius
MOUTH = 4.0       # the radius of the mouth's rim


def radius(t):
    """The egg's radius a share t of the way from the mouth (0) to the aboral pole (1): widest a little past half way."""
    t = min(1.0, max(0.0, t))
    return max(MOUTH * (1 - t) ** 2, R * math.sin(math.pi * t) ** 0.5 * (1.0 + 0.1 * (t - 0.5)))


def surface(t):
    """(radius, z) of the egg's surface at t."""
    return radius(t), -1.0 - (E - 1.0) * t


ROWS = (-67.5, -22.5, 22.5, 67.5)     # the meridians' offsets from 90 degrees: rows at 22.5, 67.5, 112.5 ... (two in each quadrant)
prisms, membranes = [], []
gut = K.grown("Gut", None, [[0, 0, 1.2], [0, 0, -8.0], [0, 0, -20.0], [0, 0, -32.0], [0, 0, -E + 1.0]], girth=(0.9, 0.5), design="vein",
              step=2.4, sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.3})
for i, (z, size) in enumerate(((-8.0, [2.0, 2.0, 4.6]), (-13.5, [2.4, 2.4, 4.0]), (-20.0, [4.0, 4.0, 4.0]), (-27.0, [2.4, 2.4, 3.6]))):
    prisms.append({"name": f"Gut{i}", "spindle": "Gut", "kind": "health", "at": [0, 0, z], "size": size, "axis": [0, 0, 1]})
MERID = [(0.6, -0.6), (MOUTH, -1.0)] + [surface(t) for t in (0.08, 0.2, 0.36, 0.55, 0.74, 0.9)] + [(1.2, -E + 0.4)]
SHAPES = [(off, MERID, [0.55]) for off in ROWS]
wall = staves(N, "Gut", SHAPES, prisms, plate=(0.6, 1.6, 2.4), design="vein", girth=(0.26, 0.16),
              sway={"dir": "radial", "amp": 0.6, "waves": 0.3}, step=3.0, prefix="Canal")
skin(N, SHAPES, membranes, across=3, prefix="Canal", name="Glass")

PART = member("CombJellyBody", N, [gut] + wall, prisms, membranes,
              premise="The comb jelly's clear egg of a body, mouth first, the gut a line of prisms down its middle.",
              feel="A glass egg that glides, mouth leading.", rear=E)
