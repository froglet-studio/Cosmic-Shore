"""Stoop Falcon: a HyperSea predator that folds itself into a dart and drops through a flock, then must climb back.

THE REAL ANIMAL (Falco peregrinus): 1. a child draws, in the stoop, a teardrop body with its long pointed wings
folded tight to it: an arrowhead, a dart. 2. It moves in ONE blistering dive and then a long, slow climb to recover.
3. No vessel is a falcon in the stoop (the Sparrow hull is a flat delta; this is a folded spearhead with fletching).
4. With no up, the folded pair of wings becomes THREE long blades folded flat back along the body, a three-edged
spearhead seen from the side; the tail, spread for braking after the dive, becomes three flared fletching vanes behind.
THE HYPERSEA'S: body plan "a folded spearhead with fletching": long swept blades lie close to a long core and END in
wide flared fletch vanes (a spar and a vein with a membrane), so the outline is a narrow dart that flares at the back.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.5, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -24.0], [0, 0, -32.0], [0, 0, -40.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    tuck = {"dir": "radial", "amp": 1.2, "waves": 0.4, "pow": 1.5}
    blade = K.grown(f"Blade{k}", "Core", [P(1.2, -2.0), P(5.5, -6.0), P(8.0, -13.0), P(9.5, -21.0), P(10.5, -27.0)],
                    girth=(0.8, 0.2), design="spar", sway=tuck)
    fletch = K.grown(f"Fletch{k}", f"Blade{k}", [P(10.5, -27.0), K.polar(17.0, a + 6.0, -28.5), K.polar(26.0, a + 12.0, -31.5), K.polar(34.0, a + 15.0, -35.0)],
                     girth=(0.45, 0.12), design="rachis", section=2, sway=dict(tuck, amp=2.4, phase=0.5),
                     barbs={"count": 5, "length": [2.5, 1.0], "angle": 55.0, "sides": 2, "dir": [0, 0, -1],
                            "flutter": 0.4})
    brace = K.grown(f"Brace{k}", "Core", [P(0.8, -20.0), P(5.0, -26.0), K.polar(14.0, a + 6.0, -32.5), K.polar(26.0, a + 12.0, -36.0), K.polar(34.0, a + 15.0, -35.0)],
                    girth=(0.45, 0.12), design="vein", sway=dict(tuck, amp=2.0, phase=0.7))
    limbs += [blade, fletch, brace]
    webs.append({"name": f"Vane{k}", "a": f"Fletch{k}", "b": f"Brace{k}", "across": 5})
    for tag, limb, t in (("a", fletch, 0.7), ("b", brace, 0.6), ("c", blade, 0.55)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -42.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Stooper",
    "premise": "A Stoop Falcon: three long blades folded tight to a spear of a body, flaring into fletching behind. "
               "It waits high, folds, and falls through a flock faster than anything alive; then it has to climb back.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Falco peregrinus (the peregrine falcon) in its stoop",
              "kept": ["wings folded into a dart", "the fanned braking tail", "one dive, then a long climb"],
              "changed": ["three folded blades round the axis: no up", "the tail fan is three fletch vanes flung wide",
                          "a sting at the point of the tail"],
              "vessel": "the Sparrow hull is a flat delta; this is a folded spearhead with fletching"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 30.0, "mouth_reach": 42.0, "attack": "charge", "turn_rate": 3.5, "speed_ease": 1.4,
                   "aim_cone": 25.0, "charge": {"speed_scale": 5.0, "seconds": 0.6, "rest": 5.0},
                   "feel": "Sluggish while it climbs; RT folds it into a blistering stoop along your aim, then 5 s spent."},
}
