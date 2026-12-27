"""DRAGONFLY: a tandem-winged darter of the murmuration flocks, four long glassy vanes on a short hub and a very long tail.

THE REAL ANIMAL: a child draws a long stick with two pairs of long thin wings crossing it near the front (a cross
                 doubled), and maybe a round blob at the front. It moves by darting: hover, then a straight fast dash.
THE HYPERSEA'S:  the long stick is the travel axis itself (a short bright hub, then a long thin segmented tail straight
                 behind, the sting at its end). The wings are already two-sided in the animal, so N = 2 costs nothing:
                 each side carries a forewing and a hindwing in tandem, each a membrane woven between its own spar and
                 vein, the hind pair set just behind the fore pair. No hull is a dragonfly ("Dragonfly" vessel absent).
NO UP:           a dragonfly is already flat and mirror-symmetric; with N = 2 the two faces are the same, and the cross
                 of four long vanes on a long rod reads as the animal from any side.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Hub", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0], [0, 0, -11.0]], girth=(1.4, 0.6), design="core")
tail = K.grown("Tail", "Hub", [[0, 0, -11.0], [0, 0, -20.0], [0, 0, -34.0], [0, 0, -52.0], [0, 0, -66.0]],
               girth=(0.45, 0.14), design="rib", ties=2,
               sway={"dir": [0, 1, 0], "amp": 1.4, "waves": 0.6})
limbs, membranes, prisms = [], [], []
beat = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.35, "pow": 1.6}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # forewing: spar (leading edge) and vein (hind edge), both root to tip
    fl = K.grown(f"ForeSpar{k}", "Hub", [P(0.6, -2.4), P(6.0, -1.9), P(15.0, -2.4), P(26.0, -3.6), P(32.0, -4.8)],
                 girth=(0.5, 0.12), design="spar", sway=beat)
    ft = K.grown(f"ForeVein{k}", "Hub", [P(0.6, -4.0), P(6.0, -5.8), P(15.0, -6.2), P(26.0, -5.6), P(32.0, -5.0)],
                 girth=(0.32, 0.08), design="vein", sway=dict(beat, phase=0.15))
    # hindwing: a little shorter and broader at the root, set behind
    hl = K.grown(f"HindSpar{k}", "Hub", [P(0.6, -6.0), P(6.0, -5.9), P(14.0, -6.9), P(24.0, -8.3), P(30.0, -9.4)],
                 girth=(0.5, 0.12), design="spar", sway=dict(beat, phase=0.5))
    ht = K.grown(f"HindVein{k}", "Hub", [P(0.6, -8.2), P(5.0, -11.0), P(13.0, -11.6), P(24.0, -10.6), P(30.0, -9.8)],
                 girth=(0.32, 0.08), design="vein", sway=dict(beat, phase=0.65))
    limbs += [fl, ft, hl, ht]
    membranes.append({"name": f"ForeWeb{k}", "a": f"ForeSpar{k}", "b": f"ForeVein{k}", "across": 5})
    membranes.append({"name": f"HindWeb{k}", "a": f"HindSpar{k}", "b": f"HindVein{k}", "across": 5})
    for nm, lb in (("Fore", fl), ("Hind", hl)):
        at, axis = K.along(lb, 0.72)
        prisms.append({"name": f"{nm}Plate{k}", "spindle": lb["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 3.2], "axis": axis})
# two segment plates along the tail, copies round the axis
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    prisms.append({"name": f"Segment{k}", "spindle": "Tail", "kind": "health", "at": P(0.9, -32.0),
                   "size": [0.5, 0.6, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -68.5],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})



# ---- THE ELEMENT FORMS: the dragonfly's own anatomy where the element's style alone read as another body ----
def hawker():
    """CHARGE: two swept thorax blades rise off the hub at right angles to the wings, the hawker's raptorial edge."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        Q = lambda r, z, a=a: K.polar(r, a + 1.5708, z)
        add.append(K.grown(f"Blade{k}", "Hub", [Q(1.0, -8.5), Q(5.0, -12.0), Q(9.5, -18.0), Q(12.0, -26.0)],
                           girth=(0.35, 0.05), design="spar", step=2.0))
    return {"feeling": "the hawker: danger. Two blades rise off its back, swept like knives.", "add": add}

SPEC = {
    "thin": True,
    "species": "Dragonfly",
    "premise": "A tandem-winged darter: four long glassy vanes cross a short bright hub, and a long segmented tail "
               "trails straight behind. It is for precision: it hangs, then dashes.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "dragonflies and damselflies (Odonata)",
              "kept": ["two pairs of long wings in tandem", "a very long straight tail", "the hover-and-dash"],
              "changed": ["no head or legs: the crystal leads", "wings are membranes woven spar to vein"],
              "vessel": "no hull is a dragonfly"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Charge": hawker()},
    "possession": {"top_speed": 32.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 4.0,
                   "feel": "Nimble and exact: it gets to speed at once and stops on a point."},
}
