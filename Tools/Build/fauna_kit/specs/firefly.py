"""FIREFLY: a lamp-bearer of the pulsing murmurations, a small winged hub towing a caged lantern of light.

THE REAL ANIMAL: a child draws a little bug with a big glowing yellow bulb for a back end, two short wings, and light
                 lines round the bulb. It moves by drifting slowly and blinking.
THE HYPERSEA'S:  the signature is the LANTERN, and it goes on the axis: behind a short hub, six light bars bow out from
                 the axis and close again round a bright core, an open cage of light (no skin: a lantern you see through,
                 unlike the Nettle's woven bell, which leads). The wings cannot go on the axis, so they repeat three times
                 round the hub as short flared vanes ahead of the lamp. The cage pulses (glow waves), so a flock blinks.
                 No hull is a firefly.
NO UP:           the bulb is round anyway; the wings become a three-vaned collar, which still reads as small wings
                 over a glowing lamp from any side.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
STEP = 360.0 / N

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -24.0]], girth=(1.2, 0.5), design="core",
               glow={"bright": [1.0, 1.0], "waves": 1.0})
tail = K.grown("Tail", "Core", [[0, 0, -24.0], [0, 0, -27.0], [0, 0, -30.0]], girth=(0.3, 0.1), design="whip")
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    vane = K.grown(f"Vane{k}", "Core", [P(0.8, -2.4), P(4.5, -2.6), P(8.5, -4.2), P(10.5, -7.0)], girth=(0.5, 0.14),
                   design="frond", sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.4})
    limbs.append(vane)
    at, axis = K.along(vane, 0.65)
    prisms.append({"name": f"VanePlate{k}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.5, 0.9, 2.6], "axis": axis})
# the lantern: two light bars per copy, offset half a gap, bowing out and closing toward the axis
for k, a in enumerate(K.angles(N, phase=90.0 + STEP / 4)):
    for j, off in enumerate((0.0, STEP / 2)):
        b = a + off * 3.141592653589793 / 180.0
        P = lambda r, z, b=b: K.polar(r, b, z)
        bar = K.grown(f"Bar{k}{j}", "Core", [P(0.8, -9.0), P(5.5, -11.5), P(7.5, -16.0), P(5.5, -20.5), P(1.2, -23.0)],
                      girth=(0.4, 0.2), design="comb", step=1.4,
                      barbs={"count": 10, "length": [1.4, 1.0], "angle": 88.0, "sides": 2, "dir": "tangent", "flutter": 0.6},
                      glow={"bright": [1.0, 1.0], "waves": 2.0, "phase": 0.5 * j})
        limbs.append(bar)
        if j == 0:
            at, axis = K.along(bar, 0.5)
            prisms.append({"name": f"Lamp{k}", "spindle": bar["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -32.5],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Firefly",
    "premise": "A lamp-bearer: three short vanes over a caged lantern of six pulsing light bars round a bright core. "
               "It is for wonder: a flock of them blinking together in the dark.",
    "role": "pollinator",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "fireflies (Lampyridae)",
              "kept": ["a glowing lantern behind short wings", "slow drifting flight", "the blink"],
              "changed": ["the lantern is an open cage of light bars on the axis", "the wings are a three-vane collar"],
              "vessel": "no hull is a firefly"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 20.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6,
                   "feel": "A slow drifting lamp: easy to turn, gentle to speed up."},
}
