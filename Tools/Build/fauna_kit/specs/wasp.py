"""Arc Wasp: a small, fast hunter of the HyperSea that comes in eights and strikes in a crackling swarm.

THE REAL ANIMAL: a child draws a wasp as two narrow wing pairs flung out in an X, a pinched waist, and a striped
pointed rear with a sting. It darts in straight lines and stops dead.
THE HYPERSEA'S: with no up, the two wing pairs become FOUR long swept blades in an X round the axis (N = 4), each a
narrow sail woven between a spar and a trailing vein, flung far out. Behind a pinched waist sits a striped spindle
(rings of plates) ending in the sting. Unlike the Bee (three short vanes round a braid), the Arc Wasp is a wide X of
long blades with a banded rear, four long stinger-lines trailing far out behind it. No hull is this.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4

waist = K.grown("Waist", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -7.0]], girth=(0.9, 0.35), design="core")
gaster = K.grown("Gaster", "Waist", [[0, 0, -7.0], [0, 0, -12.0], [0, 0, -18.0], [0, 0, -24.0]], girth=(1.4, 0.4),
                 design="core", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
buzz = {"dir": "tangent", "amp": 2.2, "waves": 0.6}
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    blade = K.grown(f"Blade{k}", None, [P(1.4, -1.8), P(7.0, -2.6), P(14.0, -5.0), P(20.0, -9.0), P(23.0, -13.0)],
                    girth=(0.55, 0.12), design="spar", sway=buzz)
    vein = K.grown(f"Vein{k}", None, [P(1.6, -2.6), P(5.5, -5.0), P(10.0, -8.5), P(15.0, -11.5), P(19.0, -14.0)],
                   girth=(0.35, 0.1), design="vein", sway=dict(buzz, phase=0.5))
    trail = K.grown(f"Trail{k}", None, [P(0.9, -3.0), P(6.0, -10.0), K.polar(14.0, a + 8.0, -17.0),
                    K.polar(22.0, a + 14.0, -24.0), K.polar(28.0, a + 15.0, -30.0)], girth=(0.3, 0.1), design="vein",
                    sway=dict(buzz, amp=1.4, phase=0.3))
    limbs += [blade, vein, trail]
    membranes.append({"name": f"Sail{k}", "a": f"Blade{k}", "b": f"Vein{k}", "across": 3})
    at, axis = K.along(blade, 0.78)
    prisms.append({"name": f"Tip{k}", "spindle": f"Blade{k}", "kind": "health", "at": at, "size": [0.5, 1.2, 2.6], "axis": axis})
# the gaster's stripes: four plates in a ring round the banded rear
for k, a in enumerate(K.angles(N, phase=0.0)):
    at = K.polar(1.9, a, -14.0)
    prisms.append({"name": f"Band{k}", "spindle": "Gaster", "kind": "health", "at": at, "size": [0.5, 1.0, 2.4], "axis": [0, 0, 1]})
sting_line = K.grown("Lance", "Gaster", [[0, 0, -24.0], [0, 0, -27.0], [0, 0, -30.0]], girth=(0.35, 0.1), design="spar")
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -32.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Wasp",
    "premise": "The Arc Wasp: a small hunter with four long blades in an X and a striped, stinging rear. It is for "
               "alarm: they come in eights, dart fast and close in from every side.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "wasps (Vespidae)", "kept": ["two wing pairs in an X", "pinched waist and striped sting"],
              "changed": ["the wing pairs become four blades round the axis", "no legs, head or eyes", "the dangling hind limbs become four long trailing stinger-lines"],
              "vessel": "no hull is this"},
    "spindles": [waist] + limbs + [gaster, sting_line],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 33.0, "mouth_reach": 30.0, "attack": "lunge", "turn_rate": 8.0, "speed_ease": 3.5,
                   "feel": "Small and twitchy: darts to speed, turns on a pin, and has to get close to bite."},
}
