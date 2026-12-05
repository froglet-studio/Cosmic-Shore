"""The Coral Dart: a celestial reef grazer. A short blunt bolt with two fanned side fins and a deep forked tail.

THE REAL ANIMAL (a reef damsel / chromis): a child draws an oval, two little fan fins and a V of a tail. It hangs
still over the reef, then shoots off in short straight bursts, stops dead and nibbles.
THE HYPERSEA'S, the four questions:
1. Child's drawing: a blunt bolt, two fans at the shoulder, a forked V tail.
2. Motion: a kick-glide burst: dead straight, stop, dart again (a pulse motion, short period).
3. The vessel: no hull is a small reef fish; the Sparrow is a delta, so the Dart keeps notches (its fork) open.
4. No up: the body is two-fold. The pair of pectoral fans are already a mirrored pair; the tail's fork, which is the
   signature, becomes TWO forks, one each side, so seen from either face it is a V and from behind an X. The bolt
   itself sits on the axis. Plan: a "forked bolt" - a stubby core, webbed fans and webbed fork lobes, no long limbs.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Bolt", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(1.6, 0.5), design="core")
limbs, membranes, prisms = [], [], []
flick = {"dir": "radial", "amp": 1.6, "waves": 0.6}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the pectoral fan: a short leading ray and a hind ray, webbed
    fa = K.grown(f"FanRay{k}", None, [P(1.2, -2.6), P(5.0, -3.4), P(9.5, -5.5), P(12.0, -8.5)], girth=(0.6, 0.18),
                 design="spar", sway=flick)
    fb = K.grown(f"FanHem{k}", f"FanRay{k}", [P(2.2, -3.4), P(4.5, -8.0), P(8.5, -9.4), P(12.0, -8.5)], girth=(0.4, 0.12),
                 design="vein", sway=dict(flick, phase=0.6))
    # the fork: an outer lobe swept wide, an inner lobe, a web between, a deep notch left open between the two sides
    lo = K.grown(f"ForkOut{k}", f"ForkIn{k}", [P(1.8, -18.0), P(5.0, -21.5), P(8.0, -26.0), P(10.5, -32.0), P(11.0, -36.0)],
                 girth=(0.6, 0.15), design="spar", sway={"dir": "radial", "amp": 2.4, "waves": 0.8})
    li = K.grown(f"ForkIn{k}", "Bolt", [P(0.8, -16.0), P(2.5, -20.0), P(4.0, -24.5), P(5.5, -27.5)], girth=(0.4, 0.12),
                 design="vein", sway={"dir": "radial", "amp": 1.8, "waves": 0.8, "phase": 0.4})
    limbs += [fa, fb, li, lo]
    membranes.append({"name": f"FanWeb{k}", "a": f"FanRay{k}", "b": f"FanHem{k}", "across": 5})
    membranes.append({"name": f"ForkWeb{k}", "a": f"ForkOut{k}", "b": f"ForkIn{k}", "across": 5})
    at, axis = K.along(fa, 0.75)
    prisms.append({"name": f"Scale{k}", "spindle": f"FanRay{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
    at, axis = K.along(li, 0.7)
    prisms.append({"name": f"Plate{k}", "spindle": f"ForkIn{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.8], "axis": axis})
    at, axis = K.along(core, 0.7)
    prisms.append({"name": f"Flank{k}", "spindle": "Bolt", "kind": "health", "at": [at[0] + K.polar(1.6, a, 0)[0], at[1] + K.polar(1.6, a, 0)[1], at[2]],
                   "size": [0.5, 1.6, 3.0], "axis": [0, 0, 1]})
    # a sting at the tip of each outer lobe (copies round the axis)
    prisms.append({"name": f"Sting{k}", "spindle": f"ForkOut{k}", "kind": "danger", "role": "stinger",
                   "at": P(11.0, -37.5), "size": [0.5, 0.5, 4.5], "axis": [0, 0, 1]})

SPEC = {
    "species": "Dart",
    "premise": "A small reef grazer grown round its Etherion: a blunt bolt, two fanned fins and a deep twin fork. It is "
               "for the joy of the sudden burst: hang, dart, stop dead, nibble.",
    # the fans are their own roots at the crystal and each web hangs from its own ray, so no limb carries three
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "reef damselfish, chromis", "kept": ["the forked tail", "the fanned pectorals", "the burst-and-stop swim"],
              "changed": ["the fork is twinned: one each face, a V from the side and an X from behind"],
              "vessel": "no hull is a reef fish; the fork keeps its notch so it does not read as the Sparrow delta"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0, "speed_ease": 3.5,
                   "motion": {"kind": "pulse", "period": 1.0, "kick": 2.0, "glide": 0.4, "glide_turn": 10.0},
                   "feel": "Short straight bursts: it kicks, stops almost dead, and turns on the spot between darts."},
}
