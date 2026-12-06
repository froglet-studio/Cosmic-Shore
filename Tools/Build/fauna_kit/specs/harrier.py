"""Twin Harrier: a low quartering glider whose two cranked pinions end in hooked pincers that close on prey.

THE REAL ANIMAL (a harrier hawk, hunting in pairs): a child draws long raised wings in a shallow V and a long tail,
gliding low and tilting, then dropping onto prey. Pairs hunt together, one flushing, one striking.
THE HYPERSEA'S: (1) shapes: two long cranked pinions, a hooked pincer at each tip, a long tail. (2) motion: a slow
tilting quarter, then the pincers snap. (3) no vessel is a harrier. (4) no up: N = 2, so the bird's pair of wings is
the body's two faces; the pair-hunting is the body itself: the two pinion tips hook inward and forward so the outline
is a wide open pincer, a C with its mouth ahead of the crystal.
PLAN: CRANKED PINCER. A spar out to an elbow, a long pinion swept back from the elbow, and a hook curling forward and
inward off the elbow (the jaw), with a narrow vane between pinion and a short trailing strake; not a ray's wing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0]], girth=(1.4, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -15.0], [0, 0, -25.0], [0, 0, -36.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.5})
limbs, membranes, prisms = [], [], []
tilt = {"dir": [0, 0, 1], "amp": 2.5, "waves": 0.3, "pow": 1.2}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
    arm = K.grown(f"Arm{k}", "Core", [P(1.2, -4.0), P(7.0, -3.0), P(13.0, -4.5), P(18.0, -6.0)], girth=(0.8, 0.45), design="spar", sway=tilt)
    pinion = K.grown(f"Pinion{k}", f"Arm{k}", [P(18.0, -6.0), Q(25.0, 0.10, -9.0), Q(32.0, 0.18, -14.0), Q(36.0, 0.22, -21.0)],
                     girth=(0.5, 0.14), design="spar", sway=dict(tilt, phase=0.2))
    strake = K.grown(f"Strake{k}", f"Arm{k}", [P(14.0, -5.0), Q(17.0, 0.05, -11.0), Q(21.0, 0.10, -17.0), Q(24.0, 0.14, -24.0)],
                     girth=(0.4, 0.12), design="spar", sway=dict(tilt, phase=0.35))
    hook = K.grown(f"Hook{k}", f"Arm{k}", [P(18.0, -6.0), Q(25.0, -0.10, -3.5), Q(27.0, -0.25, -0.5), Q(23.0, -0.42, 0.0)],
                   girth=(0.55, 0.15), design="spar", sway={"dir": "tangent", "amp": 1.5, "waves": 0.4})
    limbs += [arm, pinion, strake, hook]
    membranes.append({"name": f"Vane{k}", "a": f"Pinion{k}", "b": f"Strake{k}", "across": 5})
    for limb, t, size in [(pinion, 0.75, [0.5, 1.6, 3.2]), (strake, 0.7, [0.5, 1.4, 2.8]), (hook, 0.25, [0.5, 1.4, 2.4])]:
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{limb['name']}Plate", "spindle": limb["name"], "kind": "health", "at": at, "size": size, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -39.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Harrier's own anatomy for each element (fauna-maker step 6.5) ----
# The pinion tips (36 u out at z -21) are the widest part; nothing reaches behind z -35 (the sting's front).
wings = [(k, a, K.find(limbs, f"Arm{k}"), K.find(limbs, f"Pinion{k}"), K.find(limbs, f"Strake{k}"), K.find(limbs, f"Hook{k}"))
         for k, a in enumerate(K.angles(N))]
QUARTER = 1.5707963267948966


def sweep():
    """TIME, the sweep: exhilaration. A streamer flies off each pinion tip and sweeps round behind it, the long low
    pass written in the air."""
    add = []
    for k, a, arm, pinion, strake, hook in wings:
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        add.append(K.grown(f"Stream{k}", pinion["name"], [Q(36.0, 0.22, -21.0), Q(39.0, 0.42, -25.0), Q(40.0, 0.66, -29.0), Q(39.0, 0.92, -33.5)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the sweep: exhilaration. Streamers swing off it on the low pass.", "add": add}


def scythe():
    """CHARGE, the scythe: beautiful, and it closes on you. Each pinion tip runs on into a long scythe swept out and
    forward, so the jaw has two blades; the strakes bristle backward."""
    add, change = [], {}
    for k, a, arm, pinion, strake, hook in wings:
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        add.append(K.grown(f"Scythe{k}", pinion["name"], [Q(36.0, 0.22, -21.0), Q(42.0, 0.20, -17.0), Q(45.5, 0.14, -10.0), Q(45.0, 0.06, -3.0), Q(42.0, 0.0, -0.5)],
                           girth=(0.5, 0.05), design="spar", barbs=False))
        change[strake["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.7], "angle": 62.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the scythe: beautiful, and it closes. Twin blades at each pinion.",
            "add": add, "change": change}


def stoop():
    """MASS, the old hunter: unhurried weight. A strut runs from each hook's tip back to the arm's root, closing the
    jaw into a ring, and the rump spreads into a short broad fan across the wings' plane. (Twice as wide, the fan
    read as the QuadFish, 0.50; kept short, 0.54 from it.)"""
    add, webs = [], []
    for k, a, arm, pinion, strake, hook in wings:
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        X = lambda r, z, a=a: K.polar(r, a + QUARTER, z)
        tip, root = hook["path"][-1], arm["path"][1]
        brace = K.grown(f"Brace{k}", hook["name"], [tip, Q(16.0, -0.45, -1.5), root], girth=(0.45, 0.35), design="rib", step=2.0)
        brace["to_limb"] = arm["name"]
        add.append(brace)
        add.append(K.grown(f"FanA{k}", "Core", [[0, 0, -8.0], X(5.0, -9.0), X(10.0, -11.0)], girth=(0.55, 0.35), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", "Core", [[0, 0, -14.0], X(3.5, -19.0), X(7.0, -23.0)], girth=(0.55, 0.35), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
    return {"feeling": "the old hunter: unhurried weight. A ringed jaw, a broad fan; it waits.",
            "add": add, "membranes": webs}


def vigil():
    """SPACE, the vigil: alone over the marsh. Thin threads hang from the pinion tips and the hook tips, each leaning
    its own way, wide apart."""
    add = []
    for k, a, arm, pinion, strake, hook in wings:
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        for i, (lim, start, pts) in enumerate(((pinion, Q(36.0, 0.22, -21.0), [Q(38.0, 0.30, -25.0), Q(40.0, 0.40, -29.0), Q(41.0, 0.52, -33.5)]),
                                                (pinion, Q(36.0, 0.22, -21.0), [Q(40.0, 0.16, -23.0), Q(44.0, 0.08, -26.0), Q(46.0, 0.0, -30.0)]),
                                                (hook, hook["path"][-1], [Q(24.0, -0.55, -4.0), Q(25.0, -0.68, -9.0), Q(25.5, -0.82, -15.0)]))):
            add.append(K.grown(f"Drift{k}{i}", lim["name"], [start] + pts, girth=(0.12, 0.02), design="vein",
                               sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 0.7 + 0.45 * i}))
    return {"feeling": "the vigil: alone over the marsh. Threads lean off pinion and hook.", "add": add}


SPEC = {
    "species": "Twin Harrier",
    "premise": "A low quartering glider on two cranked pinions, each tip hooked into a pincer: its outline is a jaw. "
               "It is for the patience of the hunt and the snap at the end of it.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Circus (harriers)", "kept": ["long raised wings in a shallow V", "low quartering glide", "a pair that hunts together"],
              "changed": ["the wingtips hook forward into a pincer", "the pair is the two faces of one body"],
              "vessel": "no hull is a harrier"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": sweep(), "Charge": scythe(), "Mass": stoop(), "Space": vigil()},
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.5, "speed_ease": 0.9,
                   "feel": "It glides low and slow to answer, then the two hooks snap shut on whatever it quartered."},
}
