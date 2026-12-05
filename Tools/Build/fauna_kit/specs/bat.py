"""The Strobe Bat: a celestial bat, GROWN. Two hands of fanned finger spars with membrane between, cupped lobes ahead.

THE REAL ANIMAL (a microbat): a child draws a small body, two scalloped hands spread wide, two big ears. It hunts by
echolocation, hearing everything round it, and turns sharply on what it hears.
THE HYPERSEA'S: (1) shapes: a short body, two scalloped hands, two cupped ear-lobes. (2) motion: a deep beat and a
hairpin turn. (3) no vessel is a bat. (4) no up: a bat is two-sided, so N = 2; each hand is an arm spar ending in a
wrist from which three finger spars fan, with membrane between fingers. The ear-lobes are its sonar, cupped forward and standing
across the plane of the hands, as a bat's ears stand up from its wings.
PLAN: A HAND. An arm spar with three finger spars growing from its tip, membrane woven finger to finger: the sheet
hangs on a jointed skeleton of parent and children, not on two edges from the core (the Ray/Manta), and not on ribs
from the crystal (the Nettle). Three fingers from one arm make its attack a whip.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0]], girth=(1.6, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -11.0], [0, 0, -19.0], [0, 0, -27.0]], girth=(0.4, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.6})
limbs, membranes, prisms = [], [], []
beat = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.35, "pow": 1.3}
strobe = {"bright": [0.4, 1.0], "waves": 3.0}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)   # the ears stand in the other plane, across the hands
    arm = K.grown(f"Arm{k}", "Core", [P(1.2, -3.0), P(6.0, -0.5), P(12.0, -2.0), P(17.0, -5.0)], girth=(0.75, 0.4), design="spar", sway=beat)
    fingers = [
        K.grown(f"Spar{k}A", f"Arm{k}", [P(17.0, -5.0), P(25.0, -3.0), P(33.0, -6.5), P(39.0, -12.0)], girth=(0.4, 0.12), design="spar", sway=beat, glow=strobe),
        K.grown(f"Spar{k}B", f"Arm{k}", [P(17.0, -5.0), P(23.0, -10.0), P(29.0, -16.0), P(32.0, -24.0)], girth=(0.38, 0.11), design="spar", sway=dict(beat, phase=0.3), glow=strobe),
        K.grown(f"Spar{k}C", f"Arm{k}", [P(17.0, -5.0), P(19.5, -12.0), P(20.0, -19.0), P(18.0, -26.0)], girth=(0.36, 0.1), design="spar", sway=dict(beat, phase=0.6), glow=strobe),
    ]
    lobe = K.grown(f"Lobe{k}", None, [Q(1.2, 0.5), Q(6.0, 1.5), Q(12.0, 3.0), Q(14.0, 6.0)], girth=(0.5, 0.15), design="frond",
                   sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
    limbs += [arm] + fingers + [lobe]
    membranes.append({"name": f"Web{k}A", "a": f"Spar{k}A", "b": f"Spar{k}B", "across": 6})
    membranes.append({"name": f"Web{k}B", "a": f"Spar{k}B", "b": f"Spar{k}C", "across": 6})
    for f, t, size in [(fingers[0], 0.7, [0.5, 1.6, 3.0]), (fingers[1], 0.7, [0.5, 1.6, 3.0]), (fingers[2], 0.6, [0.5, 1.4, 2.8])]:
        at, axis = K.along(f, t)
        prisms.append({"name": f"{f['name']}Plate", "spindle": f["name"], "kind": "health", "at": at, "size": size, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -30.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Strobe Bat",
    "premise": "A night hunter on two scalloped hands, strobing light down its fingers as it calls. It hears everything "
               "round it and turns on a coin: it is for the thrill of being found.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Microchiroptera (echolocating bats)", "kept": ["a hand of fingers with membrane between", "big cupped ears", "the hairpin turn"],
              "changed": ["the fingers strobe with light, its call made visible", "two hands round one axis: either face is the bat"],
              "vessel": "no hull is a bat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 28.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 8.0, "aim_cone": 180.0,
                   "feel": "It hears all round: its whip finds a vessel on any side, and it turns on a coin."},
}
