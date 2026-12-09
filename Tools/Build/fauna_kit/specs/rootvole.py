"""The Rootvole: a celestial burrower, GROWN. An auger of three twisted vanes bores ahead of the Etherion, three
spade lobes dig behind it, and a short tail of feelers trails.

THE REAL ANIMAL (a mole, a root vole): a pointed snout, a stubby tube body, two great spade hands, a short tail; it
moves in shoves, digging forward and pushing earth behind.
THE HYPERSEA'S: the pointed snout becomes the AUGER, the shape a child draws for digging: three vanes wound round the
travel axis, woven together into a twisted cone that leads the heart (the relaxed L1, a stated lead). With no up,
the one pair of spade hands is three spade lobes round the body, each a broad fan woven between two short spars. The
tube is the core behind the spades; the tail is three short feelers, each with a sting.
From the burrowing-grazer lab (Tools/Build/fauna_kit/grazer_lab): the Rootvole tunneler, held-out score 0.996.

For a rider: it shoves forward in bores (a kick, then a glide) and bites what the auger meets.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
LEAD = 9.0
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -23.0]], girth=(1.6, 0.6), design="core",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    # The auger vane: from beside the heart it swells forward, then winds a half turn in to the tip ahead of the heart.
    vane = [K.polar(r, a + tw, z) for r, tw, z in ((2.2, 0.0, -1.6), (7.0, 0.6, 0.8), (6.0, 1.3, 3.8), (3.4, 2.0, 6.6))]
    vane.append([0.0, 0.0, LEAD])
    limbs.append(K.grown(f"Auger{k}", None, vane, girth=(0.7, 0.3), design="rib", section=2,
                         sway={"dir": "tangent", "amp": 1.2, "waves": 0.5, "phase": 2.094 * k}))
for k in range(N):
    membranes.append({"name": f"Flute{k}", "a": f"Auger{k}", "b": f"Auger{(k + 1) % N}", "across": 5})
for k, a in enumerate(K.angles(N, phase=150.0)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    # Two short spars from the core, splayed a little round the axis, carry one spade between them.
    fore = K.grown(f"SpadeA{k}", "Core", [P(1.2, -8.0), P(10.0, -8.0, -0.25), P(20.0, -9.5, -0.3), P(29.0, -13.0, -0.25)],
                   girth=(0.7, 0.22), design="spar", sway={"dir": "radial", "amp": 2.2, "waves": 0.6, "phase": 1.3 * k})
    hind = K.grown(f"SpadeB{k}", "Core", [P(1.2, -10.5), P(10.0, -12.5, 0.25), P(19.0, -16.5, 0.3), P(26.0, -22.0, 0.25)],
                   girth=(0.7, 0.22), design="spar", sway={"dir": "radial", "amp": 2.2, "waves": 0.6, "phase": 1.3 * k + 0.4})
    limbs += [fore, hind]
    membranes.append({"name": f"Spade{k}", "a": f"SpadeA{k}", "b": f"SpadeB{k}", "across": 6})
    for tag, lb in (("a", fore), ("b", hind)):
        at, axis = K.along(lb, 0.8)
        prisms.append({"name": f"Claw{k}{tag}", "spindle": lb["name"], "kind": "health", "at": at, "size": [0.6, 1.8, 3.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=30.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    feeler = K.grown(f"Feeler{k}", "Core", [P(0.6, -22.5), P(3.0, -27.0), P(2.0, -32.0), P(4.0, -37.0), P(4.5, -41.0)],
                     girth=(0.3, 0.06), design="tendril", sway={"dir": "tangent", "amp": 2.5, "waves": 1.4, "phase": 0.9 * k})
    limbs.append(feeler)
    prisms.append({"name": f"Sting{k}", "spindle": f"Feeler{k}", "kind": "danger", "role": "stinger", "at": P(4.5, -44.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Rootvole",
    "premise": "A blind burrower that bores through flora beds with a living auger. It is the feeling of tunnelling: "
               "shove, spin, shove, and the meadow opens in front of you.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "lead": LEAD,
    "clade": {"real": "mole, root vole, mole-rat", "kept": ["a pointed digging snout", "spade hands", "a short tail"],
              "changed": ["the snout is a three-vane auger ahead of the heart", "two spade hands are three spade lobes round the body"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.1, "kick": 1.9, "glide": 0.6, "glide_turn": 8.0},
                   "feel": "It bores: a shove, a spin of the auger, a shove. The meadow opens ahead of you."},
}
