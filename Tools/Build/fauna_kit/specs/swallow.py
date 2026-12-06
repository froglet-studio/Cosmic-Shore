"""Swallow: the quick forked-tail flyer of the murmuration, two sickle wings and two streamers.

THE REAL ANIMAL: a child draws a slim dart, two long backswept sickle wings, and a deep forked tail with two long
streamers; it flies in fast swoops, wings flicking back and gliding.
THE HYPERSEA'S: STEP 1 answers.
1. Child draws: a slim dart, two swept sickles, a forked V tail.
2. Moves: a flick-and-glide swoop, the wings sweeping back at the bottom of each stroke.
3. Vessel: the Sparrow hull is a delta; this is all notches - sickles and a fork - so it takes the opposite outline.
4. No up: a swallow is flat and mirrored already; the two sickles and the two tail streamers are the N=2 copies in
   one plane, so the fork reads exactly as the animal's and it rolls freely. The slim dart is the axis core.
PLAN: SICKLE-AND-FORK - a slim axial core, a feathered sickle per side (a `rachis` with primaries combed back),
and a forked tail of two streamers off the core's end, each streamer carrying its own sting (copies round the axis).
No membranes: its wings are feathers, not skin.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.1, 0.4), design="core")
limbs, prisms = [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 1, 0], "amp": 4.5, "waves": 0.7, "pow": 1.5}
    sickle = K.grown(f"Sickle{k}", "Core", [P(1.0, -3.0), P(7.0, -2.5), P(14.0, -5.5), P(20.0, -11.0), P(23.5, -18.0)],
                     girth=(0.6, 0.12), design="rachis", sway=beat,
                     barbs={"count": 20, "length": [6.5, 3.0], "angle": 35.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.3})
    streamer = K.grown(f"Streamer{k}", "Core", [[0, 0, -15.0], P(2.0, -20.0), P(4.0, -27.0), P(5.2, -34.0), P(6.0, -40.0)],
                       girth=(0.35, 0.08), design="whip", sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.2, "phase": 0.6})
    limbs += [sickle, streamer]
    for tag, t in (("a", 0.62), ("b", 0.88)):
        at, axis = K.along(sickle, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": sickle["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.0, 2.2], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": streamer["name"], "kind": "danger", "role": "stinger",
                   "at": P(6.0, -42.5), "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Swallow",
    "premise": "The quick forked-tail flyer of the murmuration: two feathered sickles swept back from a slim dart and a "
               "deep forked tail of two streamers. It swoops, flicks and glides, never still.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "swallows (Hirundinidae)", "kept": ["swept sickle wings", "deep forked tail streamers", "flick-and-glide"],
              "changed": ["no head: the crystal leads", "each streamer ends in a sting", "two-fold, no up: it rolls"],
              "vessel": "the Sparrow hull is a delta; this is its notched opposite"},
    "spindles": [core] + limbs,
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 32.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6,
                   "feel": "Swooping: quick to turn, it carries its speed through a glide. Snap it round and the streamers follow."},
}
