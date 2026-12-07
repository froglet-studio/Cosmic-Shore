"""Shrike Comet: a lone stooping hunter of the HyperSea that drops through a murmuration like a thrown blade.

THE REAL ANIMAL (a falcon in its stoop, and the shrike's hooked beak): 1. a child draws a hooked beak, a narrow
teardrop of wings folded tight to the body, and (for the comet) a long bright streak behind. 2. It moves in ONE
motion: the stoop, a straight committed dive with the wings swept back and closed, then a hard pull-out.
3. The Shrike VESSEL exists (a hull), so this creature is named the Comet; the Marlin creature is a three-keeled spear with no hook and no streak, the Ray is open wings.
4. With no up, the beak goes ON the axis as a closed hook: three short lobes curl forward and inward round the
Etherion into one cone. The folded wings repeat three times as narrow swept blades hugging the body (a teardrop from
every side), and each blade tip runs on into a comet streamer. The streak and the sting stay on the axis.
THE HYPERSEA'S: body plan "folded stoop with a hooked prow": a heavy core, four woven blades (a spar and an inner vein
with a narrow membrane between) folded back along it, a hooked prow ahead, a comet tail of streamers and one lance.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0]], girth=(1.5, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -32.0], [0, 0, -46.0], [0, 0, -60.0]], girth=(0.35, 0.07), design="whip",
                sway={"dir": [0, 1, 0], "amp": 2.0, "waves": 1.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hook = K.grown(f"Hook{k}", "Core", [P(1.4, -1.8), P(3.2, 1.2), P(2.8, 4.2), P(1.2, 6.0)], girth=(0.7, 0.15),
                   design="spar", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    blade = K.grown(f"Blade{k}", "Core", [P(1.3, -3.0), P(10.0, -6.0), P(19.0, -12.0), P(25.0, -21.0), P(27.0, -31.0)],
                    girth=(0.8, 0.2), design="spar", sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "pow": 1.5})
    inner = K.grown(f"Fold{k}", "Core", [P(1.2, -9.0), P(7.0, -15.0), P(15.0, -23.0), P(22.0, -31.0)],
                    girth=(0.4, 0.15), design="vein", sway={"dir": "radial", "amp": 1.0, "waves": 0.5, "pow": 1.5})
    streak = K.grown(f"Streak{k}", f"Blade{k}", [P(27.0, -31.0), P(33.0, -37.0), P(38.0, -44.0), P(42.0, -52.0)],
                     girth=(0.25, 0.04), design="tendril", sway={"dir": [0, 1, 0], "amp": 3.0, "waves": 1.8, "phase": 0.6 + 0.4 * k})
    limbs += [hook, blade, inner, streak]
    membranes.append({"name": f"Web{k}", "a": f"Blade{k}", "b": f"Fold{k}", "across": 5})
    for tag, limb, t in (("a", streak, 0.55), ("b", blade, 0.55), ("c", blade, 0.85)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -64.0],
               "size": [0.6, 0.6, 8.0], "axis": [0, 0, 1]})


def _at(name, t):
    return K.rz(K.along(K.find(limbs, name), t)[0])


def bolide():
    """TIME, the bolide: glee. Two more streamers peel off every blade, flung wide of the folded line, so the dive
    trails a fan of fire."""
    add = []
    for k, a in enumerate(K.angles(N, phase=30.0)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Blade{k}", 0.6)
        add.append(K.grown(f"Flare{k}", f"Blade{k}", [P(r, z), P(r + 8.0, z - 6.0, 0.06), P(r + 16.0, z - 14.0, 0.12), P(r + 22.0, z - 24.0, 0.16)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 0.4 * k}))
        add.append(K.grown(f"Spark{k}", f"Streak{k}", [P(42.0, -52.0), P(49.0, -54.0, -0.05), P(55.0, -56.5, -0.1), P(60.0, -58.5, -0.14)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.5, "waves": 2.0, "pow": 1.3, "phase": 0.9 + 0.4 * k}))
    return {"feeling": "the bolide: glee. A fan of fire torn off the dive.", "add": add}


def scythe():
    """CHARGE, the scythe: a beautiful danger. Each blade's leading edge throws out one great talon hooked forward
    past the prow, and the blades bristle with forward thorns."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=30.0)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        r, z = _at(f"Blade{k}", 0.25)
        add.append(K.grown(f"Talon{k}", f"Blade{k}", [P(r, z), P(r + 7.0, z + 2.0), P(r + 14.0, z + 5.5), P(r + 18.0, z + 9.0, -0.06), P(r + 18.5, z + 11.5, -0.12)],
                           girth=(0.45, 0.05), design="spar", step=1.5, barbs=False))
        change[f"Blade{k}"] = {"barbs": {"count": 8, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1}}
    return {"feeling": "the scythe: beautiful and dangerous. Talons hooked past the prow.", "add": add, "change": change}


def keel():
    """MASS, the keel: patience. The three blades are braced to one another like a hull's frames, and a short broad
    fan spreads where the body meets the lance."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=30.0)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        nxt = (k + 1) % N
        p, q = K.along(K.find(limbs, f"Blade{k}"), 0.65)[0], K.along(K.find(limbs, f"Blade{nxt}"), 0.65)[0]
        r, z = K.rz(p)
        frame = K.grown(f"Frame{k}", f"Blade{k}", [p, P(r * 0.62, z - 2.0, 1.0471975511965976), q], girth=(0.5, 0.4), design="rib", step=2.0)
        frame["to_limb"] = f"Blade{nxt}"
        add.append(frame)
        add.append(K.grown(f"FanA{k}", "Core", [[0, 0, -30.0], P(6.0, -33.0, -0.3), P(11.0, -35.0, -0.36)], girth=(0.45, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", "Core", [[0, 0, -30.0], P(6.0, -33.0, 0.3), P(11.0, -35.0, 0.36)], girth=(0.45, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
    return {"feeling": "the keel: patience. Framed like a hull, it no longer needs to dive.", "add": add, "membranes": webs}


def wake():
    """SPACE, the wake: loneliness. Threads hang from the outer half of every blade and fall away behind, a gap
    between each, a dive that never ends."""
    add = []
    for k, a in enumerate(K.angles(N, phase=30.0)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        for i, (t, drop) in enumerate(((0.55, 16.0), (0.8, 20.0), (1.0, 24.0))):
            r, z = _at(f"Blade{k}", t)
            add.append(K.grown(f"Wake{k}{i}", f"Blade{k}", [P(r, z), P(r + 3.0, z - drop * 0.35, -0.04), P(r + 5.0, z - drop * 0.7, -0.08),
                                                           P(r + 6.0, z - drop, -0.12)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.6 * i + k}))
    return {"feeling": "the wake: loneliness. Threads falling from a dive that never ends.", "add": add}


SPEC = {
    "species": "Comet",
    "premise": "A Shrike Comet: a lone hunter grown round its Etherion, a hooked prow, three blades folded tight for the "
               "stoop and a comet's streak behind. It is for the thrill of the dive: one line, one strike, gone.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.5,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "the peregrine's stoop and the shrike's hooked beak",
              "kept": ["the hooked beak", "wings folded back for the dive", "a single committed stoop"],
              "changed": ["three folded blades round the axis: no up", "the hook is a closed cone round the Etherion",
                          "a comet streak of streamers and a lance behind"],
              "vessel": "the Shrike hull took the name, so this body is the Comet; the Marlin creature is a keeled spear with no hook or streak"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": bolide(), "Charge": scythe(), "Mass": keel(), "Space": wake()},
    "possession": {"top_speed": 44.0, "mouth_reach": 38.0, "attack": "charge", "turn_rate": 4.0, "speed_ease": 2.0,
                   "aim_cone": 30.0, "charge": {"speed_scale": 2.6, "seconds": 0.7},
                   "feel": "Fast, heavy, committed. Climb, line up on a flock, RT to stoop through it; then come round."},
}
