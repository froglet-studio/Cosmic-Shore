"""Waxwing: the crested berry-flocker of the murmuration, sealing-wax droplets on its wingtips.

THE REAL ANIMAL: a child draws a plump little bird, a swept-back crest like a quiff, wings tipped with bright red
waxy drops, a short square tail with a yellow band. It flies in tight, chattering, undulating flocks.
STEP 1:
1. Child draws: a plump drop, a swept quiff, red dots on the wingtips.
2. Moves: an undulating bounce - a few beats, a swoop down, a few beats.
3. Vessel: no hull is a waxwing.
4. No up: the one crest becomes TWO swept quiffs (a mirrored pair, like a jester's points) set at right angles to
   the two broad wings, so the body reads as a plus: crest-wing-crest-wing. The red wax drops are the health prisms
   themselves, hung at the very tip of each wing's feathered edge. The square tail is a short two-spar fan with a
   woven band; the sting stays on the axis.
PLAN: QUIFF-AND-DROPLET - a plump core, two swept crest tufts (feathered), two rounded webbed wings whose tips carry
the prisms as drops, a banded square tail.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -8.5], [0, 0, -11.0]], girth=(1.4, 0.45), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -11.0], [0, 0, -14.0], [0, 0, -17.0], [0, 0, -19.0]], girth=(0.5, 0.15), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)       # the crest sits between the wings
    beat = {"dir": "tangent", "amp": 2.8, "waves": 0.6, "pow": 1.4}
    crest = K.grown(f"Quiff{k}", "Core", [Q(1.3, -2.2), Q(4.0, -2.6), Q(6.8, -4.6), Q(8.4, -7.8), Q(8.8, -11.0)],
                    girth=(0.5, 0.12), design="rachis", sway={"dir": "tangent", "amp": 0.6, "waves": 0.5},
                    barbs={"count": 12, "length": [2.6, 0.8], "angle": 50.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.3})
    lead = K.grown(f"Lead{k}", "Core", [P(1.2, -3.0), P(6.0, -3.6), P(11.0, -5.5), P(15.0, -8.5), P(16.5, -11.5)],
                   girth=(0.6, 0.15), design="spar", sway=beat)
    trail = K.grown(f"Trail{k}", "Core", [P(1.0, -7.0), P(5.0, -9.0), P(9.5, -11.0), P(13.5, -12.5), P(16.5, -11.5)],
                    girth=(0.35, 0.12), design="vein", sway=dict(beat, phase=0.5))
    fan = K.grown(f"Fan{k}", "Core", [Q(0.8, -9.5), Q(2.0, -12.0), Q(3.6, -15.0), Q(5.0, -17.5)],
                  girth=(0.35, 0.1), design="vein", sway={"dir": "tangent", "amp": 0.5, "waves": 0.5})
    limbs += [crest, lead, trail, fan]
    membranes.append({"name": f"Web{k}", "a": f"Lead{k}", "b": f"Trail{k}", "across": 5})
    at, axis = K.along(lead, 0.93)                          # the red wax drop at the wingtip
    prisms.append({"name": f"Wax{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.9, 1.1, 1.6], "axis": axis})
    at, axis = K.along(crest, 0.8)
    prisms.append({"name": f"Tuft{k}", "spindle": crest["name"], "kind": "health", "at": at, "size": [0.5, 0.8, 1.8], "axis": axis})
membranes.append({"name": "Band", "a": "Fan0", "b": "Fan1", "across": 3})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -21.0],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Waxwing",
    "premise": "A plump little light with two swept quiffs and red drops of wax on its wingtips. It comes in "
               "chattering bands that strip a field bare and bounce away together.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bombycilla garrulus (Bohemian waxwing)", "kept": ["swept crest", "red waxy wingtip drops",
                                                                        "short banded square tail", "undulating flight"],
              "changed": ["two crests at right angles to the wings: no up", "the wax drops are the prisms"],
              "vessel": "no hull is a waxwing"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 27.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 1.3, "glide": 0.75, "glide_turn": 8.0},
                   "feel": "Bouncy and sociable: a few quick beats, a swoop, a few beats; it darts at what it wants."},
}
