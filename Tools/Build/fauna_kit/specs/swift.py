"""Swift: the scythe-winged sprinter of a murmuration, three crescent blades and a forked tail.

THE REAL ANIMAL: a child draws a tiny cigar, two long thin crescent blades swept far back like a sickle, and a
forked tail. It flies by fast, stiff, flickering beats and long scything glides.
THE HYPERSEA'S: with no up the two sickles become THREE crescent blades round a short cigar core (a shuriken that
flies point-first); each blade is ONE long thin limb that curves out then sweeps far back, feathered along its hind
side with short swept primaries, no membrane: a blade, not a sail. The fork of the tail cannot sit on one axis, so
it is three long thin tines, each carrying its own sting.
Step 1: (1) a cigar, sickles, a fork. (2) a flicker and a long scything glide. (3) no hull is a swift. (4) sickles
and fork repeat three times round the axis; the cigar stays on it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -7.0], [0, 0, -9.0]], girth=(1.0, 0.45), design="core")
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    blade = K.grown(f"Blade{k}", "Core", [P(1.0, -2.2), P(8.0, -2.0), P(15.0, -5.5), P(20.0, -12.0), P(22.0, -20.0), P(21.0, -27.0)],
                    girth=(0.6, 0.06), design="spar",
                    sway={"dir": "tangent", "amp": 2.0, "waves": 0.6, "pow": 1.6},
                    barbs={"count": 20, "length": [5.0, 1.2], "angle": 24.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.3})
    tine = K.grown(f"Tine{k}", "Core", [P(0.6, -8.5), P(2.2, -13.0), P(4.0, -19.0), P(5.6, -25.0), P(6.5, -30.0)],
                   girth=(0.3, 0.08), design="whip", sway={"dir": "radial", "amp": 1.0, "waves": 0.8})
    limbs += [blade, tine]
    for tag, t in (("a", 0.55), ("b", 0.85)):
        at, axis = K.along(blade, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": blade["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 2.6], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": tine["name"], "kind": "danger", "role": "stinger", "at": P(6.5, -32.0),
                   "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})


blades = [K.find(limbs, f"Blade{k}") for k in range(N)]


def reaper():
    """Charge: a long hooked scythe flung out from the elbow of every blade, swept back past its tip."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        at = K.along(blades[k], 0.4)[0]
        r, z = K.rz(at)
        add.append(K.grown(f"Scythe{k}", f"Blade{k}", [at, P(r + 6.0, z + 1.0), P(r + 14.0, z - 3.0), P(r + 19.0, z - 10.0)],
                           girth=(0.35, 0.05), design="spar", step=2.0))
    return {"feeling": "the reaper: danger. A hooked scythe flung out from every blade.", "add": add}

SPEC = {
    "species": "Swift",
    "premise": "The sprinter of the flock: a short cigar of light with three long crescent blades swept back like "
               "sickles and a three-pronged fork of a tail. It never lands; it scythes.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Apus apus (common swift)", "kept": ["crescent sickle wings", "forked tail", "stiff flicker and glide"],
              "changed": ["three sickles and three tines: no up", "each tine carries a sting"],
              "vessel": "no hull is a swift"},
    "spindles": [core] + limbs,
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Charge": reaper()},
    "possession": {"top_speed": 34.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.6,
                   "feel": "Fast and committed: it scythes in long arcs and bleeds little speed in the turn."},
}
