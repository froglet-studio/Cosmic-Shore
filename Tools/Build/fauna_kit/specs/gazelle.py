"""Gazelle: the Prism Gazelle, a celestial springer. Two lyre horns and four sprung dog-leg limbs round a slim spine.

THE REAL ANIMAL: a child draws a slim body, two ringed horns curving back like a lyre, and four long thin legs bent
at the hock. It moves in stotting bounds: a hard spring, then a hang in the air. It is faster than anything in a burst
and tires before the pack does.
THE HYPERSEA'S:
1. A child would draw: two lyre horns, four zigzag legs, a flicked tail.
2. It moves: spring and hang (a pulse: kick, then glide).
3. The vessels take hulls and wings; no hull is a horned springer.
4. No up: the body is TWO-fold, so the lyre horns stay a pair (they read as horns from either face) and each face
   carries a fore and a hind sprung limb, a dog-leg zigzag (the hock) flung out wide. The flicked tail and the sting
   ride the axis behind. It keeps the horns and the bent legs; it loses the head (the crystal is the face).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -21.0]], girth=(1.1, 0.4),
               design="core")
tail = K.grown("Tail", "Core", [[0, 0, -21.0], [0, 0, -25.0], [0, 0, -29.0], [0, 0, -32.0]], girth=(0.3, 0.08),
               design="whip", sway={"dir": [1, 0, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the lyre horn: out, back, in, then flared out again at the tip (an S), ringed by short barbs
    H = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)   # the horns stand in the other plane, crossing the limbs
    horn = K.grown(f"Lyre{k}", "Core", [H(0.0, -2.5), H(6.0, -1.5), H(12.0, -6.5), H(9.5, -13.0), H(14.0, -19.0)],
                   girth=(0.7, 0.15), design="spar",
                   barbs={"count": 10, "length": [1.6, 0.5], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.05})
    # fore limb: a long dog-leg spring, knee forward, hock back, the cannon flung wide and reaching ahead
    fore = K.grown(f"Fore{k}", "Core", [P(0.0, -7.0), P(11.0, -4.0), P(18.0, -12.0), P(28.0, -2.0), P(36.0, -6.0)],
                   girth=(0.55, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 0.6})
    # hind limb: the same spring, set further back and swept harder
    hind = K.grown(f"Hind{k}", "Core", [P(0.0, -14.0), P(10.0, -12.0), P(17.0, -20.0), P(27.0, -14.0), P(34.0, -20.0)],
                   girth=(0.55, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 0.6})
    limbs += [horn, fore, hind]
    for limb, t, nm, sz in ((fore, 0.72, "ForePlate", [0.5, 1.2, 3.5]), (hind, 0.72, "HindPlate", [0.5, 1.2, 3.5]),
                            (horn, 0.75, "LyrePlate", [0.5, 1.0, 2.8])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -35.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Gazelle",
    "premise": "The Prism Gazelle: a slim springer grown round its Etherion, two lyre horns and four sprung limbs. "
               "It is for the burst: faster than anything for a heartbeat, then it has to hang and breathe.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "gazelles (Gazella, Eudorcas), springbok", "kept": ["lyre horns", "dog-leg hocks", "stotting bound"],
              "changed": ["two-fold: each face a fore and hind spring", "no head: the crystal is the face"],
              "vessel": "no hull is a horned springer"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 8.0,
                   "motion": {"kind": "pulse", "period": 1.1, "kick": 1.9, "glide": 0.6, "glide_turn": 12.0},
                   "feel": "Nimble springer: every bound is a burst faster than the wolf, then a hang. Jink in the hang."},
}
