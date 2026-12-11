"""Skua: the Glint Skua, a heavy hooked pirate that hunts in pairs and corners its prey.

THE REAL ANIMAL: a child draws a stout dark body, broad angled wings with a bright flash, and a big hooked beak. It
moves in hard, heavy wingbeats and sudden chases, two birds cutting the prey off from both sides.
THE HYPERSEA'S:
1. A child would draw: a hooked beak, broad crooked wings, a stout wedge tail.
2. It moves: heavy, driving strokes; a sharp cut across the prey's path.
3. No hull is a hooked crown; the vessels' prows are blunt or flat.
4. No up: the BEAK goes on the axis ahead as three hooks curling in to a point; the broad crooked wings repeat three
   times, each a heavy sickle spar bent out at the wrist and hooked back in at the tip with a sheet to a short hind
   spar; the wedge tail stays on the axis with the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.7, 0.7), design="core")
tail = K.grown("Wedge", "Core", [[0, 0, -15.0], [0, 0, -22.0], [0, 0, -29.0], [0, 0, -35.0]], girth=(0.7, 0.2),
               design="rachis",
               barbs={"count": 12, "length": [5.0, 2.0], "angle": 40.0, "sides": 2, "dir": "tangent", "flutter": 0.15},
               sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.6})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 1.0471975511965976, z)
    hook = K.grown(f"Hook{k}", None, [Q(1.9, 0.0), Q(3.8, 2.5), Q(3.4, 5.5), Q(1.2, 7.5), Q(0.4, 6.0)],
                   girth=(0.9, 0.25), design="spar")
    sickle = K.grown(f"Sickle{k}", None, [P(2.0, -1.5), P(10.0, -3.0), P(20.0, -9.0), P(27.0, -6.0), P(30.0, -1.0)],
                     girth=(1.0, 0.3), design="spar",
                     barbs={"count": 8, "length": [3.0, 1.5], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.1},
                     sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.5})
    hind = K.grown(f"Brace{k}", f"Sickle{k}", [P(3.0, -1.7), P(6.0, -8.0), P(12.0, -13.0), P(18.0, -12.0), P(20.5, -9.5)],
                   girth=(0.7, 0.2), design="spar", sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.5})
    limbs += [hook, sickle, hind]
    webs.append({"name": f"Vane{k}", "a": f"Sickle{k}", "b": f"Brace{k}", "across": 6})
    for limb, t, nm, sz in ((sickle, 0.85, "TalonPlate", [0.8, 2.0, 4.0]), (hind, 0.75, "BracePlate", [0.7, 1.6, 3.0])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wedge", "kind": "danger", "role": "stinger", "at": [0, 0, -37.0],
               "size": [0.7, 0.7, 5.0], "axis": [0, 0, 1]})


def _at(name, t):
    return K.rz(K.along(K.find(limbs, name), t)[0])


# The skua lunges (law L11: no limb with three children). Each Sickle already carries its Brace, so a form hangs at
# most ONE more limb from a Sickle and at most two from a Brace.

def corsair():
    """TIME, the corsair: swagger. A long pennant streams from every wrist-tip, flung out and back, so the chase
    leaves three bright banners behind it."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Sickle{k}", 1.0)
        add.append(K.grown(f"Banner{k}", f"Sickle{k}", [P(r, z), P(r + 7.0, z - 5.0, 0.05), P(r + 13.0, z - 12.0, 0.10),
                                                       P(r + 17.0, z - 20.0, 0.15), P(r + 19.0, z - 28.0, 0.20)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.5 * k}))
    return {"feeling": "the corsair: swagger. Three bright banners streaming from the chase.", "add": add}


def cutlass():
    """CHARGE, the cutlass: a beautiful danger. Every sickle runs on into one great hooked claw swept forward, and
    the braces bristle with thorns turned out."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Sickle{k}", 1.0)
        add.append(K.grown(f"Claw{k}", f"Sickle{k}", [P(r, z), P(r + 6.0, z + 1.5, -0.04), P(r + 11.0, z + 4.0, -0.09),
                                                     P(r + 14.5, z + 6.5, -0.16), P(r + 15.0, z + 8.0, -0.24)],
                           girth=(0.55, 0.05), design="spar", step=1.5, barbs=False))
        change[f"Brace{k}"] = {"barbs": {"count": 6, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.1}}
    return {"feeling": "the cutlass: beautiful and dangerous. Three hooked claws drawn.", "add": add, "change": change}


def galleon():
    """MASS, the galleon: weight. The three sickles are braced to one another by heavy beams, and every brace
    spreads a short broad fan, sail-like; it no longer chases, it arrives."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        nxt = (k + 1) % N
        p, q = K.along(K.find(limbs, f"Sickle{k}"), 0.6)[0], K.along(K.find(limbs, f"Sickle{nxt}"), 0.6)[0]
        r, z = K.rz(p)
        beam = K.grown(f"Beam{k}", f"Sickle{k}", [p, P(r * 0.6, z - 2.0, 1.0471975511965976), q], girth=(0.55, 0.45), design="rib", step=2.0)
        beam["to_limb"] = f"Sickle{nxt}"
        add.append(beam)
        r, z = _at(f"Brace{k}", 1.0)
        add.append(K.grown(f"SailA{k}", f"Brace{k}", [P(r, z), P(r + 3.0, z - 4.0, 0.1), P(r + 5.0, z - 7.0, 0.16)], girth=(0.45, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"SailB{k}", f"Brace{k}", [P(r, z), P(r - 2.0, z - 5.0, -0.1), P(r - 4.0, z - 8.0, -0.16)], girth=(0.45, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Sail{k}", "a": f"SailA{k}", "b": f"SailB{k}", "across": 4})
    return {"feeling": "the galleon: weight. Beamed and sailed, it does not chase; it arrives.", "add": add, "membranes": webs}


def outcast():
    """SPACE, the outcast: loneliness. Threads hang from the outer end of every sickle and brace and fall away
    behind, wide apart, a pirate drifting far from any prey."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        for i, (limb, t, out, drop) in enumerate(((f"Sickle{k}", 1.0, 8.0, 26.0), (f"Brace{k}", 1.0, 6.0, 20.0), (f"Brace{k}", 0.6, 4.0, 16.0))):
            r, z = _at(limb, t)
            add.append(K.grown(f"Shroud{k}{i}", limb, [P(r, z), P(r + out * 0.4, z - drop * 0.35, 0.03), P(r + out * 0.75, z - drop * 0.7, 0.06),
                                                       P(r + out, z - drop, 0.09)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.6 * i + k}))
    return {"feeling": "the outcast: loneliness. A pirate drifting far from any prey.", "add": add}


SPEC = {
    "species": "Skua",
    "premise": "The Glint Skua: a heavy pirate grown round its Etherion, a crown of three hooks ahead and three broad "
               "crooked sickle vanes. It hunts in pairs, one driving, one cutting across, and rams what it corners.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.55,
    "lead": 8.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "great skua (Stercorarius skua), jaegers", "kept": ["hooked beak", "broad crooked wings", "piracy in pairs"],
              "changed": ["beak as three closing hooks", "wings three-fold sickles round the axis"],
              "vessel": "no hull is a hooked crown"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": corsair(), "Charge": cutlass(), "Mass": galleon(), "Space": outcast()},
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "lunge", "turn_rate": 6.0, "speed_ease": 3.0,
                   "feel": "Heavy and driving: hard acceleration, sharp cuts. Work with a partner to pin the tern, then lunge."},
}
