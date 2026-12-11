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
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
HOOPS = ((-4.0, 6.0), (-10.0, 18.0), (-17.0, 7.0), (-24.0, 22.0), (-31.0, 7.0), (-38.0, 18.0), (-44.0, 5.0), (-49.0, 11.0))  # (z, radius)
SWEEP = 0.45                                                                      # radians each arc winds round the axis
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


band = {(j, k): K.find(limbs, f"Band{j}{k}") for j in range(len(HOOPS)) for k in range(N)}


def tip_angle(limb):
    end = limb["path"][-1]
    return math.atan2(end[1], end[0])


def rover():
    """TIME, the rover: joy. From the rim of the widest band a long pennant streams out and back on each third,
    so the slow barrel reads as a herd on the move, banners flying."""
    add = []
    for k in range(N):
        lb = band[(3, k)]
        at = K.along(lb, 0.95)[0]
        r, z = K.rz(at)
        b = tip_angle(lb)
        P = lambda rr, zz, d, b=b: K.polar(rr, b + d, zz)
        add.append(K.grown(f"Pennant{k}", lb["name"], [at, P(r + 9.0, z - 3.0, 0.15), P(r + 18.0, z - 8.0, 0.3),
                                                      P(r + 25.0, z - 13.0, 0.4)],
                           girth=(0.3, 0.04), design="whip",
                           sway={"dir": "tangent", "amp": 4.0, "waves": 1.8, "pow": 1.3, "phase": 1.1 * k}))
    return {"feeling": "the rover: joy. Pennants streaming from the widest band.", "add": add}


def ramhorn():
    """CHARGE, the ramhorn: beautiful and dangerous. From the widest band each third grows one great horn that sweeps
    out and curls forward past the front of the shell, and thorns stand out along the flared rims behind it."""
    add, change = [], {}
    for k in range(N):
        lb = band[(3, k)]
        at = K.along(lb, 1.0)[0]
        r, z = K.rz(at)
        b = tip_angle(lb)
        horn = [(r + 6.0, 0.15, z + 4.0), (r + 11.0, 0.3, z + 10.0), (r + 12.0, 0.45, z + 16.0), (r + 9.0, 0.55, z + 20.0)]
        add.append(K.grown(f"Horn{k}", lb["name"], [at] + [K.polar(rr, b + d, zz) for rr, d, zz in horn],
                           girth=(0.9, 0.05), design="spar", barbs=False, step=2.0))
        for j in (5,):
            change[band[(j, k)]["name"]] = {"barbs": {"count": 5, "length": [2.2, 0.8], "angle": 60.0, "sides": 1,
                                                      "dir": K.polar(1.0, tip_angle(band[(j, k)]), 0.0), "flutter": 0.2}}
    for (j, k), lb in band.items():
        change.setdefault(lb["name"], {})["step"] = 2.6          # the 24 arcs are the body's cost: coarser rings here
    return {"feeling": "the ramhorn: do not touch. Great horns curling forward off the shell.", "add": add, "change": change}


def bulwark():
    """MASS, the bulwark: heavy, calm, old. Buttresses brace each band to the next across the open rings, and a broad
    skirt of armour stands out behind the last wide band."""
    add, webs = [], []
    for k in range(N):
        for i, (j0, j1) in enumerate(((1, 3), (3, 5))):
            p, q = K.along(band[(j0, k)], 0.8)[0], K.along(band[(j1, k)], 0.8)[0]
            mid = [(p[c] + q[c]) / 2 * 1.08 if c < 2 else (p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Buttress{k}{i}", band[(j1, k)]["name"], [q, mid, p], girth=(0.5, 0.35), design="rib", step=2.0)
            strut["to_limb"] = band[(j0, k)]["name"]
            add.append(strut)
        lb = band[(5, k)]
        b = tip_angle(lb)
        for i, (t, d) in enumerate(((0.6, -0.12), (0.95, 0.12))):
            at = K.along(lb, t)[0]
            r, z = K.rz(at)
            add.append(K.grown(f"Skirt{k}{i}", lb["name"], [at, K.polar(r + 7.0, b + d, z - 3.0), K.polar(r + 13.0, b + d * 1.6, z - 7.0)],
                               girth=(0.8, 0.5), design="spar", step=2.0))
        webs.append({"name": f"SkirtWeb{k}", "a": f"Skirt{k}0", "b": f"Skirt{k}1", "across": 5})
    return {"feeling": "the bulwark: heavy and calm. Buttressed bands, an armoured skirt.", "add": add, "membranes": webs}


def driftglass():
    """SPACE, the driftglass: vast, thin, lonely. From the outer rims of the wide bands long glass threads hang out
    and drift apart, wide gaps between them, like a shell slowly coming unwound."""
    add = []
    for k in range(N):
        for i, (j, off, reach) in enumerate(((1, -0.3, 28.0), (5, 0.3, 32.0))):
            lb = band[(j, k)]
            b = tip_angle(lb) + off
            P = lambda r, z, b=b: K.polar(r, b, z)
            at = K.along(lb, 0.95)[0]
            r, z = K.rz(at)
            pts = [at, P(r + reach * 0.35, z - 2.0), P(r + reach * 0.7, z - 4.0), P(r + reach, z - 5.0)]
            add.append(K.grown(f"Thread{k}{i}", lb["name"], pts, girth=(0.14, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.8 * i}))
    return {"feeling": "the driftglass: vast and lonely. Glass threads unwinding off the bands.", "add": add}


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
    "forms": {"Time": rover(), "Charge": ramhorn(), "Mass": bulwark(), "Space": driftglass()},
    "possession": {"top_speed": 19.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "suction": {"shape": "ram", "radius": 18.0},
                   "feel": "Heavy and unhurried; it eats a wide swath as it rolls through, and turns like a herd."},
}
