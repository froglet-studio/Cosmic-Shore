"""The Glasscud: a celestial herd grazer, GROWN. Four flared bands of glass, each woven from three
staves, stack behind the Etherion like nested shells, and a short rudder trails.

THE REAL ANIMAL (an armadillo, a pill bug, a ruminant herd): a barrel body banded in overlapping plates, head down,
drifting slowly across a meadow with the rest of the herd.
THE HYPERSEA'S: the banded shell is the animal, so it IS the body: eight hoops round the travel axis, each made of
three arcs (one per third of a turn, with open slots between them). The hoops are woven in pairs, arc to matching arc,
so the shell is four bands of glass, each a cone flaring backward like nested shells, with open rings between the
bands where the light shows. (A closed four-fold barrel read as the Clawfish and the Urchin to the silhouette gate;
the flared three-fold bands stand clear of every other body.) The cud-plates (health prisms) ride the flared rims.
No legs: a herd that grazes as it drifts.
From the burrowing-grazer lab (Tools/Build/fauna_kit/grazer_lab): the Glasscud herd, held-out 0.872, herd cohesion 0.894.

For a rider: slow and steady; it grazes a wide swath as it passes (ram suction) and rolls rather than turns.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
HOOPS = ((-4.0, 6.0), (-10.0, 18.0), (-17.0, 7.0), (-24.0, 22.0), (-31.0, 7.0), (-38.0, 18.0), (-44.0, 5.0), (-49.0, 11.0))  # (z, radius)
SWEEP = 0.85                                                                      # radians each arc winds round the axis
core = K.grown("Keel", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -50.0]], girth=(1.2, 0.5), design="core")
limbs, membranes, prisms = [], [], []
for j, (z, r) in enumerate(HOOPS):
    for k, a in enumerate(K.angles(N)):
        P = lambda rr, zz, d=0.0, a=a: K.polar(rr, a + d, zz)
        arc = K.grown(f"Band{j}{k}", "Keel", [P(0.8, z), P(r * 0.85, z + 0.4, 0.05), P(r, z, SWEEP * 0.35),
                                              P(r, z - 0.4, SWEEP * 0.7), P(r * 0.95, z, SWEEP)],
                      girth=(0.45, 0.3), design="rib", section=2, step=1.5,
                      sway={"dir": "radial", "amp": 0.7, "waves": 0.4, "phase": 0.6 * j})
        limbs.append(arc)
        if j % 2:
            membranes.append({"name": f"Plate{j}{k}", "a": f"Band{j - 1}{k}", "b": f"Band{j}{k}", "across": 4})
        if j in (1, 3, 5):
            at, axis = K.along(arc, 0.7)
            prisms.append({"name": f"Cud{j}{k}", "spindle": arc["name"], "kind": "health", "at": at,
                           "size": [0.6, 2.0, 3.2], "axis": axis})
rudder = K.grown("Rudder", "Keel", [[0, 0, -50.0], [0, 0, -54.0], [0, 0, -58.0], [0, 0, -61.0]], girth=(0.4, 0.12),
                 design="whip", sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
prisms.append({"name": "Sting", "spindle": "Rudder", "kind": "danger", "role": "stinger", "at": [0, 0, -64.5],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Glasscud",
    "premise": "A herd grazer whose whole body is a barrel of glass bands. It is the feeling of being the herd: slow, "
               "heavy, unhurried, eating the meadow as it rolls through.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "armadillo, pill bug, a grazing herd", "kept": ["a banded barrel of plates", "a slow drifting graze"],
              "changed": ["the bands are open glass hoops with light between them", "no legs: it drifts"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [rudder],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 19.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "suction": {"shape": "ram", "radius": 18.0},
                   "feel": "Heavy and unhurried; it eats a wide swath as it rolls through, and turns like a herd."},
}
