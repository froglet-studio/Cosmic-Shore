"""Tern: the Lattice Tern, a long-reach watchful grazer of the HyperSea, all wing and fine lattice.

THE REAL ANIMAL: a child draws two long thin swept wings, a short body and a deeply forked tail. It moves with slow,
buoyant wingbeats, hanging and watching, then wheels away at the first alarm.
THE HYPERSEA'S:
1. A child would draw: long swept wings, a forked tail.
2. It moves: a slow buoyant beat from shoulder to tip, a hover and wheel.
3. No hull is a four-wing lattice; the vessels' wings are solid deltas.
4. No up: N = 2, so the body is flat with two faces: two very long swept vanes, each a lead spar and a hind spar
   with a fine lattice sheet between, and the fork of the tail as two splayed streamers, a sting in each tip.
   (Four-fold read as the Manta / QuadFish outline; two-fold clears the silhouette bar.)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.1, 0.5), design="core")
limbs, tails, prisms, webs = [], [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", None, [P(1.8, -1.2), P(8.0, -2.0), P(19.0, -3.5), P(30.0, -5.0), P(38.0, -9.0)],
                   girth=(0.55, 0.15), design="spar",
                   barbs={"count": 14, "length": [2.5, 1.0], "angle": 75.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2},
                   sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.6})
    hind = K.grown(f"Hind{k}", f"Lead{k}", [P(2.5, -1.6), P(4.0, -6.0), P(10.0, -10.0), P(15.0, -12.5), P(21.0, -15.5), P(26.0, -19.0)],
                   girth=(0.45, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.6})
    fork = K.grown(f"Fork{k}", None, [P(1.4, -2.6), P(3.0, -12.0), P(7.0, -22.0), P(13.0, -32.0)],
                   girth=(0.3, 0.08), design="whip", sway={"dir": "radial", "amp": 1.5, "waves": 1.0})
    limbs += [lead, hind]
    tails.append(fork)
    webs.append({"name": f"Lattice{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 6})
    for limb, t, nm, sz in ((lead, 0.85, "TipPlate", [0.5, 1.4, 3.0]), (hind, 0.8, "HindPlate", [0.5, 1.2, 2.5])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Fork{k}", "kind": "danger", "role": "stinger", "at": P(13.0, -34.5),
                   "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Tern",
    "premise": "The Lattice Tern: two very long swept vanes of fine lattice round a small Etherion, a forked tail behind. "
               "It hangs and watches across a huge reach and wheels away long before a hunter is close.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arctic tern (Sterna paradisaea)", "kept": ["long swept wings", "forked tail", "buoyant hover"],
              "changed": ["no up: two faces, mirror-twin vanes", "fork as two splayed streamers with stings"],
              "vessel": "no hull is a lattice of swept spars"},
    "spindles": [core] + limbs + tails,
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 22.0,
                   "feel": "Buoyant and watchful: long glides, wide slow wheels. See the skua early and be gone."},
}
