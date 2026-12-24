"""MantaSlat: a radial of the star manta's wing: a slim sector laid over a seam of the fan, a bright rib.

THE REAL ANIMAL: a manta's pectoral fin is stiffened by many radial cartilages side by side, fanning from the
shoulder girdle to the margin, jointed so the fin can bend in its deep strokes (from memory, not looked up).
THE HYPERSEA'S: the same sector as parts/manta_vane.py (ending where a broad ray ends, starting twice as far out
from the fan's root, so its crystal stands clear of theirs) but 3 degrees either side, laid OVER a seam between two broad rays (and along the wing's leading edge and its root), so the fan's radials
show as bright ribs; its health beads ride its spar, on the seam, where the broad rays carry none. The slats wither
first, and the wing under them stays whole.
"""
from manta_vane import D as D_VANE, L as L_VANE, sector

HALF = 3.0
D = 2.0 * D_VANE    # it starts twice as far out as a broad ray (its crystal clear of theirs) ...
L = D_VANE + L_VANE - D   # ... and ends where they end
PART = sector("MantaSlat", D, L, HALF, veins=(0.6,), plates=(), plate=(0.5, 1.6, 3.4), spar_plates=(0.3, 0.45, 0.6, 0.75, 0.9),
              premise="A radial of the star manta's wing: a slim bright rib over a seam of the fan.",
              feel="It carries the stroke out to the edge.")
