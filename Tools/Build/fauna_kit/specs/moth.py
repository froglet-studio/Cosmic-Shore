"""The Flicker Moth: a celestial moth, GROWN. Two pairs of looped vanes round a furred spine, two feathered plumes ahead.

THE REAL ANIMAL (a night moth): a child draws a fat furry body, four rounded lobes in an X and two feathery plumes.
It flutters, all but blind, in an erratic jinking flight: short beats and a sideways skip.
THE HYPERSEA'S: (1) shapes: a furred spine, four looped vanes, two plumes. (2) motion: a quick flutter and a jink.
(3) no vessel is a moth (the Sparrow and Manta hulls are deltas; this is four round lobes). (4) no up: a moth is
already two-sided, so N = 2; each side carries a fore vane and a hind vane, so from either face it is a moth.
PLAN: LOOPED VANES, the fore pair swung 15 deg one way round the spine and the hind pair 15 deg the other, so seen
end-on the four lobes make an X. Each vane is ONE limb whose path runs out and comes back toward the spine, an outline like a
stained-glass lobe, its veins and scale-dust laid as barbs inside the loop. No membrane, no two edges (unlike the
Ray/Manta), no ribs from the crystal (unlike the Nettle).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Spine", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(1.5, 0.45), design="core",
               barbs={"count": 14, "length": [1.6, 0.6], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.6})
tail = K.grown("Tail", "Spine", [[0, 0, -19.0], [0, 0, -23.0], [0, 0, -27.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, prisms = [], []
flutter = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.4, "pow": 1.4}
scale = {"count": 12, "length": [3.2, 1.2], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.9}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    P = lambda r, z, a=a: K.polar(r, a + 15, z * 1.0 if z < -2.7 else z)
    fore = K.grown(f"ForeVane{k}", None, [P(1.0, -2.6), P(12.0, -0.3), P(25.0, -2.0), P(30.0, -10.0), P(20.0, -15.0), P(5.0, -9.0)],
                   girth=(0.55, 0.18), design="frond", barbs=scale, sway=flutter)
    P = lambda r, z, a=a: K.polar(r, a + -15, z * 1.0)
    hind = K.grown(f"HindVane{k}", f"ForeVane{k}", [list(K.along(fore, 1.0)[0]), P(9.0, -11.5), P(19.0, -17.0), P(17.0, -26.0), P(8.0, -26.0), P(2.5, -17.0)],
                   girth=(0.5, 0.16), design="frond", barbs=dict(scale, count=10), sway=dict(flutter, phase=0.7))
    P = lambda r, z, a=a: K.polar(r, a, z)
    plume = K.grown(f"Plume{k}", None, [P(1.2, 0.8), P(3.0, 3.0), P(5.5, 4.6), P(8.5, 5.2)], girth=(0.3, 0.08), design="rachis",
                    sway={"dir": "radial", "amp": 0.8, "waves": 0.6})
    limbs += [fore, hind, plume]
    at, axis = K.along(fore, 0.5)
    prisms.append({"name": f"ForeDust{k}", "spindle": fore["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 3.2], "axis": axis})
    at, axis = K.along(hind, 0.5)
    prisms.append({"name": f"HindDust{k}", "spindle": hind["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 2.8], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -30.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Flicker Moth",
    "premise": "A soft furred thing of four looped lobes that blunders through the dark, all but blind. "
               "It is for tenderness and a laugh: it never flies straight, and you root for it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.5,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepidoptera (night moths)", "kept": ["four rounded lobes in an X", "a furred body", "feathered plumes", "the flutter"],
              "changed": ["each lobe is one looped wire with scale-dust inside", "plumes are the forward lead"],
              "vessel": "no hull is a moth"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 0.8, "kick": 1.6, "glide": 0.7, "glide_turn": 14.0},
                   "feel": "It flutters in quick beats and skips sideways between them; it never holds a line."},
}
