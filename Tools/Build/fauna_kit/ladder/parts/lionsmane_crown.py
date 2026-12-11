"""LionsmaneCrown: the top of the lion's mane jellyfish's bell: a low wide dome of eight radial canals, skinned.

THE REAL ANIMAL: Cyanea capillata's bell is a flattened, saucer-like dome, thick at its centre and thin at its
margin; radial canals run from the centre to the eight marginal lobes (from memory, not looked up: the classic
descriptions of the Cyaneidae, e.g. Russell 1970, The Medusae of the British Isles II).
THE HYPERSEA'S: the dome leads (the animal swims bell first, so there is no up); eight canal staves run from the
apex out to the rim where the four lobe members join; the skin between them is the bell's jelly.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes = [], []
pulse = {"dir": "radial", "amp": 1.2, "waves": 0.5}
core = K.grown("Core", None, [[0, 0, 2.6], [0, 0, -4.0], [0, 0, -10.0], [0, 0, -16.0]], girth=(1.0, 0.8), design="core", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
apex = K.grown("Apex", "Core", [[0, 0, 2.6], [0, 0, 3.2], [0, 0, 3.8], [0, 0, 4.4]], girth=(0.8, 0.5), design="rib", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
DOME = [(0.8, 4.0), (12.0, 2.8), (20.0, -1.4), (25.5, -6.5), (28.0, -13.0)]
SHAPES = [
    (0.0, DOME, [0.77, 0.96]),
    (45.0, DOME, [0.77, 0.96]),
]
wall = staves(N, "Apex", SHAPES, prisms, plate=(0.8, 4.6, 4.6), step=2.4, sway=pulse)
skin(N, SHAPES, membranes, across=3)

PART = member("LionsmaneCrown", N, [core, apex] + wall, prisms, membranes,
              premise="The crown of the lion's mane's bell: a wide low dome that leads the colony.",
              feel="A slow heave of the whole dome.", rear=16.0, nest=0.0)
RIM = (28.0, -13.0)      # where the lobes join the dome, (radius, z) at scale 1 (colonies/lionsmane.py)
