"""Ember Swarm: a flickering spark of the HyperSea that lives in hot swarms, a crown of flame tongues round its Etherion.

THE REAL ANIMAL (a spark thrown off a fire, a flame's licking tongues): 1. a child draws a bright dot with wavy
pointed tongues of flame flaring off it. 2. It moves in ONE motion: a flicker, quick darting jinks, tongues lashing.
3. No vessel is an ember; the Nettle is a bell with hanging lines, the Lantern a lit woven body.
4. With no up, the flame repeats: four S-curved tongues flare wide off the Etherion like a crown, each a pair of
wavering edges with a sheet of fire between, licking out and back. A short wisp of smoke trails on the axis with the sting.
THE HYPERSEA'S: body plan "flared crown of flame tongues": a stub core, four woven tongues (an outer and an inner
wavering edge, a membrane between) flaring wide and curling at the tip, a flicker spark off each tip, a smoke wisp.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.1, 0.4), design="core")
wisp = K.grown("Wisp", "Core", [[0, 0, -9.0], [0, 0, -15.0], [0, 0, -22.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 1.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a, k=k: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 16.0, z)
    outer = K.grown(f"Tongue{k}", "Core", [P(1.2, -2.0), P(7.0, -2.5), P(14.0, -4.0), Q(22.0, -5.0), Q(28.0, -9.0)],
                    girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 2.0, "waves": 1.1, "phase": 0.3 * k})
    inner = K.grown(f"Lick{k}", "Core", [P(1.1, -5.0), P(6.0, -7.5), P(12.0, -11.0), Q(20.0, -11.0), Q(27.0, -12.0)],
                    girth=(0.45, 0.15), design="vein", sway={"dir": "radial", "amp": 2.0, "waves": 1.1, "phase": 0.3 * k})
    spark = K.grown(f"Spark{k}", f"Tongue{k}", [Q(28.0, -9.0), Q(31.0, -12.0), K.polar(32.0, a + 28.0, -16.0),
                    K.polar(31.0, a + 40.0, -21.0)], girth=(0.25, 0.05), design="tendril",
                    sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 2.0, "phase": 0.5 + 0.3 * k})
    limbs += [outer, inner, spark]
    membranes.append({"name": f"Flame{k}", "a": f"Tongue{k}", "b": f"Lick{k}", "across": 4})
    for tag, limb, t in (("a", spark, 0.5), ("b", outer, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Coal{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wisp", "kind": "danger", "role": "stinger", "at": [0, 0, -26.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Ember",
    "premise": "An Ember Swarm spark: a crown of flame tongues round its Etherion, flickering through hot swarms. "
               "It is for the joy of speed in a crowd: dart, jink, scatter like sparks off a fire.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "a spark thrown off a fire and a flame's licking tongues",
              "kept": ["the bright core", "wavy pointed tongues of flame", "a quick flicker"],
              "changed": ["four tongues round the axis: no up", "each tongue a woven sheet between two edges",
                          "a smoke wisp and sting on the axis"],
              "vessel": "no hull is an ember"},
    "spindles": [core] + limbs + [wisp],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 32.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 4.0,
                   "feel": "Quick and jittery: snaps to full speed and jinks hard. Flicker through the swarm, never stop."},
}
