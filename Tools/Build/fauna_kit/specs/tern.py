"""Tern: the Lattice Tern, a long-reach watchful grazer of the HyperSea, all wing and fine lattice.

THE REAL ANIMAL: a child draws two long thin swept wings, a short body and a deeply forked tail. It moves with slow,
buoyant wingbeats, hanging and watching, then wheels away at the first alarm.
THE HYPERSEA'S:
1. A child would draw: long swept wings, a forked tail.
2. It moves: a slow buoyant beat from shoulder to tip, a hover and wheel.
3. No hull is a four-wing lattice; the vessels' wings are solid deltas.
4. No up: N = 2, so the body is flat with two faces: two very long swept vanes, each a lead spar and a hind spar
   with a fine lattice sheet between, and the fork of the tail as two splayed streamers, a sting in each tip.
   (Four-fold read as the Manta / QuadFish outline; two-fold clears the silhouette bar. Flat, it read as the Orbit
   Kestrel at 0.29: the vanes twist 15 degrees apart and the fork splays at 45 degrees to the wings, 0.56.)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.1, 0.5), design="core")
limbs, tails, prisms, webs = [], [], [], []
# The outline (2026-12-06 spread from the Orbit Kestrel, 0.29 -> 0.56): the paired vanes twist 15 degrees apart (lead
# up, hind down), so from ahead the wing is a shallow X and not one flat plane, and the fork splays at 45 degrees
# across the wings' plane, long and wide: a flat kestrel-like kite read the same from every side.
FORK_OFF, FORK_R, FORK_Z, LEAD_R, TWIST = 45.0, 18.0, 44.0, 38.0, 15.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Pl = lambda r, z, a=a: K.polar(r, a + math.radians(TWIST), z)
    Ph = lambda r, z, a=a: K.polar(r, a - math.radians(TWIST), z)
    lead = K.grown(f"Lead{k}", None, [Pl(1.8, -1.2), Pl(8.0, -2.0), Pl(19.0, -3.5), Pl(LEAD_R * 0.79, -5.0), Pl(LEAD_R, -9.0)],
                   girth=(0.55, 0.15), design="spar",
                   barbs={"count": 14, "length": [2.5, 1.0], "angle": 75.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2},
                   sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.6})
    hind = K.grown(f"Hind{k}", f"Lead{k}", [Ph(2.5, -1.6), Ph(4.0, -6.0), Ph(10.0, -10.0), Ph(15.0, -12.5), Ph(21.0, -15.5), Ph(26.0, -19.0)],
                   girth=(0.45, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.6})
    F = lambda r, z, a=a + math.radians(FORK_OFF): K.polar(r, a, z)          # the fork splays at 45 degrees across the wings' plane
    fork = K.grown(f"Fork{k}", None, [F(1.4, -2.6), F(FORK_R * 0.23, -FORK_Z * 0.375), F(FORK_R * 0.54, -FORK_Z * 0.69), F(FORK_R, -FORK_Z)],
                   girth=(0.3, 0.08), design="whip", sway={"dir": "radial", "amp": 1.5, "waves": 1.0})
    limbs += [lead, hind]
    tails.append(fork)
    webs.append({"name": f"Lattice{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 6})
    for limb, t, nm, sz in ((lead, 0.85, "TipPlate", [0.5, 1.4, 3.0]), (hind, 0.8, "HindPlate", [0.5, 1.2, 2.5])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Fork{k}", "kind": "danger", "role": "stinger", "at": F(FORK_R, -FORK_Z - 2.5),
                   "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Tern's own anatomy for each element ----
# The attack is a lunge, so no limb may get a third child (L11): what a form adds hangs from Lead (one child, Hind),
# Hind (none) or the Core (none), never from a Fork, which carries a sting.
wings = [(k, a + math.radians(TWIST), K.find(limbs, f"Lead{k}"), K.find(limbs, f"Hind{k}")) for k, a in enumerate(K.angles(N))]  # a: the lead vane's angle


def glide():
    """TIME, the glide: joy. A long streamer flies back from each wingtip and writes the wheel behind it. (Flung far
    OUT past the tip it read as the Worm Colony; trailing back it reads as the tern's own.)"""
    add = []
    for k, a, lead, _hind in wings:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Stream{k}", lead["name"], [P(38.0, -9.0), P(40.0, -15.0), P(41.0, -21.0), P(42.0, -27.0)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.5, "waves": 2.0, "pow": 1.3, "phase": 1.3}))
    return {"feeling": "the glide: joy. Streamers fly from its wingtips as it wheels.", "add": add}


def gale():
    """CHARGE, the gale: lovely and dangerous. Each wingtip runs on into a hooked talon, out, forward and back in
    (about 17 u), the leading edges' thorns turn to face forward, and the hind edges are serrated back."""
    add, change = [], {}
    for k, a, lead, hind in wings:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Talon{k}", lead["name"], [P(38.0, -9.0), P(43.0, -7.0), P(46.0, -3.0), P(45.0, -0.2), P(41.0, -0.5)],
                           girth=(0.45, 0.06), design="spar", barbs=False))
        change[lead["name"]] = {"barbs": {"count": 14, "length": [2.5, 1.0], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.9}}
        change[hind["name"]] = {"barbs": {"count": 10, "length": [1.6, 0.5], "angle": 68.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the gale: lovely and sharp. Hooked talons at its wingtips, thorned edges.",
            "add": add, "change": change}


def anchor():
    """MASS, the anchor: calm and old. Two ribs brace each hind edge to its leading edge, and a broad short fluke
    spreads from the body between the forks. (A fan off the hind tip read as the Shark.)"""
    add = []
    for k, a, lead, hind in wings:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Fluke{k}", "Core", [[0, 0, -11.0], P(5.0, -14.0), P(12.0, -16.0), P(17.0, -17.0)],
                           girth=(0.6, 0.2), design="spar", step=2.0))
        for i, t in enumerate((0.45, 0.75)):
            p, q = K.along(hind, t)[0], K.along(lead, t)[0]
            rib = K.grown(f"Rib{k}{i}", hind["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.35, 0.25), design="rib", step=2.0)
            rib["to_limb"] = lead["name"]
            add.append(rib)
    return {"feeling": "the anchor: calm and old. Ribbed wings and a broad fluke; slow.",
            "add": add, "membranes": [{"name": "FlukeWeb", "a": "Fluke0", "b": "Fluke1", "across": 6}]}


def haunt():
    """SPACE, the haunt: lonely. From each wingtip one long thread drifts off sideways, out of the wing's plane, the
    two going opposite ways round the body. (Threads trailing back read as the Time form's streamers, 0.07 apart; 20 u long they read as the Mass form, 0.16.)"""
    add = []
    for k, a, lead, _hind in wings:
        side = [-math.sin(a), math.cos(a), 0.0]                     # round the axis, out of the wing's plane
        r, z = K.rz(K.along(lead, 1.0)[0])
        pts = [K.polar(r, a, z)]
        for f in (0.35, 0.7, 1.0):
            at = K.polar(r, a, z - 6.0 * f)
            pts.append([round(at[c] + side[c] * 30.0 * f, 6) for c in range(3)])
        add.append(K.grown(f"Thread{k}", lead["name"], pts, girth=(0.1, 0.02), design="vein",
                           sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.9}))
    return {"feeling": "the haunt: lonely. A thread drifts off each wingtip, away from it.", "add": add}


SPEC = {
    "species": "Tern",
    "premise": "The Lattice Tern: two very long swept vanes of fine lattice round a small Etherion, a forked tail behind. "
               "It hangs and watches across a huge reach and wheels away long before a hunter is close.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arctic tern (Sterna paradisaea)", "kept": ["long swept wings", "forked tail", "buoyant hover"],
              "changed": ["no up: two faces, mirror-twin vanes", "fork as two splayed streamers with stings"],
              "vessel": "no hull is a lattice of swept spars"},
    "spindles": [core] + limbs + tails,
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": glide(), "Charge": gale(), "Mass": anchor(), "Space": haunt()},
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 22.0,
                   "feel": "Buoyant and watchful: long glides, wide slow wheels. See the skua early and be gone."},
}
