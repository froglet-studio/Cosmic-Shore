"""Pterosaur: the long-winged soarer of the murmuration, a spearing beak and a crest on the axis, one finger per wing.

THE REAL ANIMAL: a child draws a long pointed beak with a crest swept back off the skull, and two long narrow
wings each held out by ONE enormous finger, skin running from the fingertip back to the hip; it soars, rarely beating.
THE HYPERSEA'S: STEP 1 answers.
1. Child draws: a spear beak with a backswept crest, two long narrow sails each on one finger bone, a stub tail.
2. Moves: a slow soaring glide, an occasional deep single beat from the shoulder, the finger flexing late.
3. Vessel: no hull is a pterosaur; it is not the Bat's fan of fingers nor the Ray's two-edge sheet.
4. No up: the beak goes ON the axis ahead (a small lead), and the crest goes on the axis too as a raised spine
   right behind the crystal; what cannot go on the axis (the real crest's one-sided blade) is the pair of crest
   vanes, mirrored like a hammer's two heads. The wings are already two-fold. It rolls with no top.
PLAN: ONE-FINGER SAIL - a short arm out to a wrist, ONE long finger spar from the wrist to a far tip, a hip line from
the core's rear, and a single long narrow membrane from finger to hip line per side; on the axis a spear beak ahead
and a short tail with the sting behind.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
beak = K.grown("Beak", None, [[0, 0, 1.6], [0, 0, 3.5], [0, 0, 5.5], [0, 0, 7.2]], girth=(0.6, 0.12), design="spar")
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -13.0]], girth=(1.2, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -13.0], [0, 0, -18.0], [0, 0, -24.0], [0, 0, -30.0]], girth=(0.3, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 1.5708, z)        # the crest vanes stand at right angles to the wings
    beat = {"dir": [0, 1, 0], "amp": 3.5, "waves": 0.6, "pow": 1.6}
    crest = K.grown(f"Crest{k}", "Core", [Q(0.9, -2.5), Q(3.5, -4.0), Q(6.0, -7.5), Q(7.0, -11.0)],
                    girth=(0.5, 0.12), design="spar")
    arm = K.grown(f"Arm{k}", "Core", [P(1.0, -3.0), P(4.5, -2.4), P(8.0, -3.4), P(10.0, -5.0)],
                  girth=(0.7, 0.4), design="spar", sway=beat)
    finger = K.grown(f"Finger{k}", f"Arm{k}", [P(10.0, -5.0), P(19.0, -4.2), P(29.0, -5.8), P(38.0, -9.0), P(45.0, -13.5)],
                     girth=(0.45, 0.1), design="spar", sway=dict(beat, phase=0.25))
    hip = K.grown(f"Hip{k}", "Core", [P(0.9, -11.0), P(5.0, -12.5), P(12.0, -14.5), P(20.0, -15.5), P(28.0, -16.0)],
                  girth=(0.3, 0.1), design="vein", sway=dict(beat, phase=0.35))
    limbs += [crest, arm, finger, hip]
    membranes.append({"name": f"Sail{k}", "a": finger["name"], "b": hip["name"], "across": 6})
    for tag, t in (("a", 0.6), ("b", 0.9)):
        at, axis = K.along(finger, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": finger["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.0, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})



# ---- THE ELEMENT FORMS: the pterosaur's own anatomy where the element's style alone read as another body ----
def raptor():
    """CHARGE: each crest vane runs on into a long swept blade, the dimorphodon's war-crest."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        Q = lambda r, z, a=a: K.polar(r, a + 1.5708, z)
        add.append(K.grown(f"Blade{k}", f"Crest{k}", [Q(7.0, -11.0), Q(11.0, -14.0), Q(15.0, -18.5), Q(18.0, -24.0)],
                           girth=(0.35, 0.05), design="spar", step=2.0))
    return {"feeling": "the war-crest: danger. Each crest vane runs on into a blade.", "add": add}


SPEC = {
    "species": "Pterosaur",
    "premise": "The long-winged soarer of the murmuration: a spear beak ahead, a crest standing off the crystal, and two "
               "long narrow sails each held out on one great finger. It soars over the flock and rarely beats.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.45,
    "lead": 7.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "pterosaurs (Pteranodon)", "kept": ["spear beak", "backswept crest", "one-finger wing membrane", "soaring"],
              "changed": ["the crest is two mirrored vanes", "the stub tail carries the sting", "two-fold, no up: it rolls"],
              "vessel": "no hull is a pterosaur"},
    "spindles": [beak, core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Charge": raptor()},
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "feel": "Soaring: slow to answer, it holds its line on long sails, then the long fingers whip in."},
}
