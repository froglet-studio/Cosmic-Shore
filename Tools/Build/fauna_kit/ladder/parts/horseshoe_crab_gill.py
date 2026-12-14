"""HorseshoeCrabGill: the book gills: five pairs of flat flaps laid one behind the other like the leaves of a book,
beating together.

THE REAL ANIMAL: under the opisthosoma Limulus carries five pairs of flattened appendages, each bearing about a
hundred thin gill lamellae (the "book"); it swims upside down by beating them, front pair to back in a metachronal
wave, about one stroke a second (Shuster, Barlow and Brockmann 2003; the figures from memory, not looked up).
THE HYPERSEA'S: one member is one book: five flaps each side of a keel, each a leading spar and a fine hind edge
with a membrane between, raked back like shingles. The colony hangs one book under each face of the abdomen (no up:
it swims either way over).
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -24.0]], girth=(0.7, 0.5), design="vein", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
for k, sx in enumerate((1, -1)):
    for i in range(5):
        z = -2.0 - 4.6 * i
        span = 11.0 - 0.9 * i
        beat = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.4, "pow": 1.4, "phase": 0.2 * i}       # front pair first: a metachronal wave
        P = lambda x, y, zz, sx=sx: [sx * x, sx * y, zz]
        lead = K.grown(f"Flap{k}_{i}", "Keel", [P(0, 0, z), P(span * 0.5, 0.5, z - 1.4), P(span, 1.2, z - 4.0)], girth=(0.34, 0.12),
                       design="vein", step=1.6, sway=beat)
        hind = K.grown(f"Leaf{k}_{i}", "Keel", [P(0, 0, z - 3.0), P(span * 0.5, 0.5, z - 4.4), P(span, 1.2, z - 4.0)], girth=(0.2, 0.08),
                       design="vein", step=1.8, sway=dict(beat, phase=0.2 * i + 0.1))
        limbs += [lead, hind]
        membranes.append({"name": f"Lamella{k}_{i}", "a": lead["name"], "b": hind["name"], "across": 3})
        at, axis = K.along(lead, 0.6)
        prisms.append({"name": f"Page{k}_{i}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})

PART = member("HorseshoeCrabGill", N, [keel] + limbs, prisms, membranes,
              premise="The book gills: five pairs of flat flaps like a book's leaves, beating front to back.",
              feel="Pages riffling.", rear=24.0, nest=0.0)
