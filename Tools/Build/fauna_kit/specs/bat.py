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

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Strobe Bat's own anatomy for each element ----
arms = [K.find(limbs, f"Arm{k}") for k in range(N)]
fingers = [[K.find(limbs, f"Spar{k}{f}") for f in "ABC"] for k in range(N)]
lobes = [K.find(limbs, f"Lobe{k}") for k in range(N)]


def flicker():
    """TIME, the flicker: delight. A long streamer flies straight back from each outer fingertip."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r, z = K.rz(fingers[k][0]["path"][-1])
        add.append(K.grown(f"Stream{k}", fingers[k][0]["name"], [P(r, z), P(r + 1.5, z - 4.5), P(r + 2.5, z - 9.0), P(r + 3.0, z - 14.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the flicker: delight. A blink of hands, streamers strobing behind.", "add": add}


def thumbclaw():
    """CHARGE, the thumb: from each wrist a great hooked thumb-claw stands out across the plane of the hands and hooks
    forward, thorns along it; end-on the bat becomes a cross of blades."""
    add = []
    for k, a in enumerate(K.angles(N)):
        w = arms[k]["path"][-1]
        n = K.polar(1.0, a - 1.5707963267948966, 0.0)            # across the hand, the same turn on both hands
        o = K.polar(1.0, a, 0.0)
        pt = lambda d, s, z: [round(w[0] + n[0] * d + o[0] * s, 6), round(w[1] + n[1] * d + o[1] * s, 6), round(z, 6)]
        add.append(K.grown(f"Thumb{k}", arms[k]["name"], [w, pt(6.0, 1.0, -4.5), pt(12.0, 2.0, -3.0), pt(17.0, 2.5, 0.0), pt(19.0, 2.0, 3.5)],
                           girth=(0.5, 0.06), design="spar",
                           barbs={"count": 6, "length": [2.0, 0.6], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2}))
    return {"feeling": "the thumb: beauty that bites. Hooked thumb-claws stand across its hands.", "add": add}


def roost():
    """MASS, the roost: each ear is braced to its hand like a buttress and spreads into a short broad paddle."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)
        p, q = lobes[k]["path"][-1], K.along(arms[k], 0.7)[0]
        brace = K.grown(f"Buttress{k}", lobes[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        brace["to_limb"] = arms[k]["name"]
        add.append(brace)
        r, z = K.rz(lobes[k]["path"][-1])
        add.append(K.grown(f"PadA{k}", lobes[k]["name"], [Q(r, z), Q(r + 5.0, z - 0.5), Q(r + 9.0, z - 2.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"PadB{k}", lobes[k]["name"], [Q(r, z), Q(r + 3.0, z - 4.0), Q(r + 5.0, z - 8.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Paddle{k}", "a": f"PadA{k}", "b": f"PadB{k}", "across": 5})
    return {"feeling": "the roost: calm. Buttressed ears spread into paddles; it hangs and waits.", "add": add, "membranes": webs}


def nightfall():
    """SPACE, nightfall: from each fingertip a long thread drifts off across the plane of the hands, gaps between."""
    add = []
    for k, a in enumerate(K.angles(N)):
        n = K.polar(1.0, a + 1.5707963267948966, 0.0)
        o = K.polar(1.0, a, 0.0)
        for j, (d, dz) in enumerate(((20.0, -3.0), (16.0, -1.5), (11.0, -0.5))):
            w = fingers[k][j]["path"][-1]
            pt = lambda t, w=w, d=d, dz=dz: [round(w[0] + n[0] * d * t + o[0] * 2.0 * t, 6), round(w[1] + n[1] * d * t + o[1] * 2.0 * t, 6), round(w[2] + dz * t, 6)]
            add.append(K.grown(f"Thread{k}{j}", fingers[k][j]["name"], [w, pt(0.5), pt(1.0)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.7 * j}))
    return {"feeling": "nightfall: loneliness. Threads drifting off each fingertip into the dark.", "add": add}

SPEC = {
    "thin": True,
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
    "forms": {"Time": flicker(), "Charge": thumbclaw(), "Mass": roost(), "Space": nightfall()},
    "possession": {"top_speed": 28.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 8.0, "aim_cone": 180.0,
                   "feel": "It hears all round: its whip finds a vessel on any side, and it turns on a coin."},
}
