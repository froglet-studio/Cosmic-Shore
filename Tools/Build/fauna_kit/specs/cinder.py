"""Cinder Hawk: a soot-dark broad hunter of the HyperSea that hunts the Ember Swarms in trios, hooked talons first.

THE REAL ANIMAL (a hawk or buzzard soaring, and its raking talons): 1. a child draws a very wide flat span of wings,
a fanned tail, and hooked talons reaching forward. 2. It moves in ONE motion: a broad soaring glide, then a rake.
3. No vessel is a hawk; the Ray creature is a diamond of woven wings with no hooks, the Shrike blades fold tight.
4. With no up, the span opens THREE ways (N = 3): three broad woven sails round the axis, a soaring span the same from
either face. The talons cannot hang below, so each sail root grows a hooked talon-spar curling FORWARD past the
Etherion, three raking hooks like a grapple. The fanned tail opens as two splayed vanes per sail round the axis lance.
THE HYPERSEA'S: body plan "broad soaring span with forward talon hooks": a heavy core, three broad woven sails
(leading spar, hind spar, a wide membrane), a forward-hooked talon-spar on each wing root, a splayed fan tail, a lance.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.6, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -24.0], [0, 0, -32.0], [0, 0, -40.0]], girth=(0.35, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", "Core", [P(1.4, -3.0), P(10.0, -4.0), P(20.0, -6.5), P(30.0, -11.0), P(36.0, -17.0)],
                   girth=(0.9, 0.25), design="spar", section=2, step=1.6, sway={"dir": "radial", "amp": 1.5, "waves": 0.4, "pow": 1.5})
    hind = K.grown(f"Hind{k}", "Core", [P(1.4, -10.0), P(10.0, -14.0), P(19.0, -17.0), P(28.0, -19.0), P(35.0, -20.0)],
                   girth=(0.6, 0.2), design="vein", section=2, step=1.6, sway={"dir": "radial", "amp": 1.5, "waves": 0.4, "pow": 1.5})
    talon = K.grown(f"Talon{k}", f"Lead{k}", [P(6.0, -3.6), K.polar(12.0, a + 30.0, -3.0), K.polar(15.0, a + 50.0, 0.5),
                    K.polar(12.0, a + 68.0, 3.5), K.polar(7.0, a + 72.0, 4.5)], girth=(0.6, 0.15), design="spar", section=2, step=1.6,
                    sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
    fan = K.grown(f"Fan{k}", "Core", [P(1.2, -20.0), K.polar(5.0, a + 20.0, -25.0), K.polar(12.0, a + 45.0, -31.0),
                  K.polar(20.0, a + 65.0, -36.0)], girth=(0.45, 0.12), design="vane",
                  sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8, "phase": 0.5 * k})
    fan2 = K.grown(f"Fen{k}", "Core", [P(1.2, -21.0), K.polar(5.0, a - 20.0, -26.0), K.polar(12.0, a - 45.0, -32.0),
                   K.polar(20.0, a - 65.0, -37.0)], girth=(0.45, 0.12), design="vane",
                   sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8, "phase": 0.5 * k + 0.3})
    limbs += [lead, hind, talon, fan, fan2]
    membranes.append({"name": f"Span{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 5})
    for tag, limb, t in (("a", lead, 0.9), ("b", hind, 0.85), ("c", fan, 0.75), ("d", fan2, 0.75)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Soot{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.6, 1.6, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -44.0],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Cinder",
    "premise": "A Cinder Hawk: a soot-dark broad span grown round its Etherion, three hooked talon-spars raking forward. "
               "It hunts the Ember Swarms in trios: circle wide, rake one spark, then sit heavy while it digests.",
    "role": "predator",
    "symmetry": N,
    "lead": 4.5,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "a soaring hawk or buzzard and its raking talons",
              "kept": ["a very broad span", "a fanned tail", "hooked talons", "the soar then the rake"],
              "changed": ["three broad sails, N = 3: no up, the span reads the same from any side",
                          "talons curl forward past the Etherion as a pair of hooks", "a lance on the axis"],
              "vessel": "no hull is a hawk; the Ray creature is a woven diamond with no hooks"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "charge", "turn_rate": 5.0, "speed_ease": 1.8,
                   "for": "brawl", "charge": {"speed_scale": 2.8, "seconds": 0.6, "rest": 2.5},
                   "feel": "Broad and soaring: circle wide with your trio, RT to rake through the swarm, then 2.5 s heavy digesting."},
}
