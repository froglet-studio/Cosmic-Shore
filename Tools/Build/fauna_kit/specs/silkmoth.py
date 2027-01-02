"""Silkmoth (moth-like): a dusty night-flyer of the HyperSea, the single flyer of a gyre-moth flock.

THE REAL ANIMAL: two broad soft wings a side (a big rounded forewing over a smaller hindwing), a short furred body,
two feathery plume antennae; it flutters in loose spirals round a light.
THE HYPERSEA'S: no up, so it is two-fold: the two faces are the moth's two sides, each with a forewing and a hindwing
woven as membranes. The feathery antennae lead the crystal as two barbed plumes (the crystal is the lamp it circles).
The short body ends in a stub that carries the sting. No hull is a moth.
Step 1: child draws two big ovals a side, a dot, two feathers. Moves: a soft, stuttering flutter.
No up: the plumes and wings are mirrored pairs, which is how a moth already looks from above, so it stays a moth.
Plan: DOUBLE wings (fore + hind membrane pairs) with forward feathered plumes; distinct from the Ray's single wing
and whip, and from the Plume's arms round a cup.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -15.0]], girth=(1.5, 0.6), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -15.0], [0, 0, -21.0], [0, 0, -27.0]], girth=(0.6, 0.18), design="spar",
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.6, "pow": 1.4}
    fl = K.grown(f"ForeLead{k}", "Core", [P(1.2, -2.2), P(9.0, -1.8), P(18.0, -3.5), P(25.0, -8.0), P(26.0, -12.0)],
                 girth=(0.7, 0.16), design="spar", sway=beat)
    ft = K.grown(f"ForeTrail{k}", "Core", [P(1.0, -7.0), P(8.0, -10.5), P(16.0, -12.5), P(23.0, -13.5), P(26.0, -12.0)],
                 girth=(0.45, 0.12), design="vein", sway=dict(beat, phase=0.5))
    hl = K.grown(f"HindLead{k}", "Core", [P(1.0, -8.5), P(8.0, -12.0), P(14.0, -15.0), P(17.0, -19.5)],
                 girth=(0.5, 0.14), design="spar", sway=dict(beat, phase=0.8))
    ht = K.grown(f"HindTrail{k}", "Core", [P(1.0, -13.0), P(4.5, -18.0), P(10.0, -21.5), P(15.0, -22.0), P(17.0, -19.5)],
                 girth=(0.4, 0.1), design="vein", sway=dict(beat, phase=1.1))
    plume = K.grown(f"Plume{k}", "Core", [P(1.3, -1.6), P(3.8, 1.2), P(7.5, 3.6), P(12.0, 4.8)], girth=(0.35, 0.1), design="spar",
                    sway={"dir": "radial", "amp": 0.8, "waves": 0.5},
                    barbs={"count": 14, "length": [1.8, 0.6], "angle": 60.0, "sides": 2, "dir": "tangent", "flutter": 0.4})
    limbs += [fl, ft, hl, ht, plume]
    membranes.append({"name": f"ForeWeb{k}", "a": f"ForeLead{k}", "b": f"ForeTrail{k}", "across": 8})
    membranes.append({"name": f"HindWeb{k}", "a": f"HindLead{k}", "b": f"HindTrail{k}", "across": 6})
    for tag, limb, t in (("a", fl, 0.72), ("b", ft, 0.62), ("c", ht, 0.7)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Scale{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -30.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS: the moth's own anatomy for each element ----
def _w(k):
    return [K.find(limbs, f"{n}{k}") for n in ("ForeLead", "ForeTrail", "HindLead", "HindTrail")]


def luna():
    """TIME: the luna moth's long hindwing tails stream behind, flung out from the hindwing tips."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Streamer{k}", f"HindTrail{k}", [P(17.0, -19.5), P(19.5, -23.0), P(20.5, -26.0), P(21.0, -28.5)],
                           girth=(0.2, 0.04), design="whip", sway={"dir": [0, 1, 0], "amp": 3.5, "waves": 1.6, "phase": 1.3}))
    return {"feeling": "the luna: joy. Long tails stream from its hindwings as it spirals.", "add": add}


def hawk():
    """CHARGE: two swept blades rise off the body at right angles to the wings, the hawk-moth's knife-back."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        Q = lambda r, z, a=a: K.polar(r, a + 1.5708, z)
        add.append(K.grown(f"Spur{k}", "Core", [Q(1.2, -9.0), Q(5.0, -12.0), Q(9.5, -17.0), Q(12.0, -24.0)],
                           girth=(0.35, 0.05), design="spar", step=2.0))
    return {"feeling": "the hawk: danger. Two swept blades rise off its back like knives.", "add": add, "change": change}


def atlas():
    """MASS: ribs vault each forewing from leading to hind edge, the atlas moth's heavy veins."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        fl, ft = K.find(limbs, f"ForeLead{k}"), K.find(limbs, f"ForeTrail{k}")
        for i, t in enumerate((0.35, 0.7)):
            p, q = K.along(fl, t)[0], K.along(ft, t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            rib = K.grown(f"Vault{k}{i}", fl["name"], [p, mid, q], girth=(0.34, 0.24), design="rib", step=2.0)
            rib["to_limb"] = ft["name"]
            add.append(rib)
    return {"feeling": "the atlas: calm. Heavy-veined wings, slow and old.", "add": add}


def dust():
    """SPACE: threads of dust stream from the outer forewing edge and drift far out and back, with gaps between."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        ft = K.find(limbs, f"ForeTrail{k}")
        for i, (t, drop) in enumerate(((0.7, 10.0), (0.95, 18.0))):
            r, z = K.rz(K.along(ft, t)[0])
            add.append(K.grown(f"Dust{k}{i}", ft["name"], [P(r, z), P(r + 5.0, z - drop * 0.25), P(r + 10.0, z - drop * 0.6), P(r + 13.0, z - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 1, 0], "amp": 3.5, "waves": 1.4, "phase": 0.6 * i}))
    return {"feeling": "the dust: longing. Thin threads of scale-dust drift behind it.", "add": add}


SPEC = {
    "thin": True,
    "species": "Silkmoth",
    "premise": "A dusty night-flyer grown round its crystal: two broad woven wings a side and two feathered plumes held "
               "out ahead toward the light it carries. It is for the hush of a flock spiralling round a lamp.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepidoptera: moths (Saturniidae, the plume-antennaed silk moths)",
              "kept": ["broad fore and hind wings", "feathery antennae", "a fluttering, stuttering beat"],
              "changed": ["two identical faces: no up", "the antennae lead the crystal, the lamp it circles", "a sting on the body's stub"],
              "vessel": "no hull is a moth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": luna(), "Charge": hawk(), "Mass": atlas(), "Space": dust()},
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6,
                   "feel": "Soft and fluttering: it stutters and spirals, quick to turn, slow to settle."},
}
