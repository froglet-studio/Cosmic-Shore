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
import math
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


SPADE_PHASE = 150.0
spadeA = [K.find(limbs, f"SpadeA{k}") for k in range(N)]
spadeB = [K.find(limbs, f"SpadeB{k}") for k in range(N)]


def sprinter():
    """TIME, the sprinter: joy. From the trailing tip of every spade a long streamer is flung out and back, so the
    dig reads as speed: earth thrown behind it in three bright arcs."""
    add = []
    for k, a in enumerate(K.angles(N, phase=SPADE_PHASE)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        at = K.along(spadeB[k], 0.95)[0]
        r, z = K.rz(at)
        add.append(K.grown(f"Spoil{k}", spadeB[k]["name"], [at, P(r + 9.0, z - 3.0, 0.25), P(r + 18.0, z - 7.0, 0.4),
                                                           P(r + 26.0, z - 10.0, 0.5)],
                           girth=(0.3, 0.04), design="whip",
                           sway={"dir": "tangent", "amp": 4.0, "waves": 1.8, "pow": 1.3, "phase": 0.9 * k}))
    return {"feeling": "the sprinter: joy. Spoil flung out behind it in three bright arcs.", "add": add}


def gouger():
    """CHARGE, the gouger: beautiful and dangerous. The fore spar of every spade runs on into one great hooked claw
    that curls a quarter turn round the body and forward, like a mole's nail grown into a sickle; thorns stand out
    along the spar."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=SPADE_PHASE)):
        at = K.along(spadeA[k], 1.0)[0]
        r, z = K.rz(at)
        b = math.atan2(at[1], at[0])
        hook = [(r + 5.0, 12.0, z + 2.0), (r + 9.0, 32.0, z + 4.0), (r + 9.0, 55.0, z + 3.0), (r + 5.0, 75.0, z + 0.5)]
        add.append(K.grown(f"Sickle{k}", spadeA[k]["name"],
                           [at] + [K.polar(rr, b + math.radians(d), zz) for rr, d, zz in hook],
                           girth=(0.8, 0.05), design="spar", barbs=False))
        change[spadeA[k]["name"]] = {"barbs": {"count": 9, "length": [2.4, 0.8], "angle": 62.0, "sides": 1,
                                               "dir": K.polar(1.0, a, 0.0), "flutter": 0.2}}
    return {"feeling": "the gouger: do not touch. Sickle claws hooked round the auger.", "add": add, "change": change}


def excavator():
    """MASS, the excavator: heavy, calm, old. Two struts brace every spade from fore spar to hind spar, and a broad
    flange of armour fans out from the hind spar's root."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N, phase=SPADE_PHASE)):
        for i, t in enumerate((0.45, 0.8)):
            p, q = K.along(spadeA[k], t)[0], K.along(spadeB[k], t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            strut = K.grown(f"Brace{k}{i}", spadeB[k]["name"], [q, mid, p], girth=(0.45, 0.32), design="rib", step=2.0)
            strut["to_limb"] = spadeA[k]["name"]
            add.append(strut)
        for i, (t, fan, dz) in enumerate(((0.35, -0.55, -2.0), (0.55, -0.9, -8.0))):
            at = K.along(spadeB[k], t)[0]
            r, z = K.rz(at)
            Q = lambda rr, zz, f, a=a: K.polar(rr, a + f, zz)
            add.append(K.grown(f"Flange{k}{i}", spadeB[k]["name"], [at, Q(r + 8.0, z + dz * 0.5, fan * 0.5),
                                                                    Q(r + 16.0, z + dz, fan)],
                               girth=(0.8, 0.5), design="spar", step=2.0))
        webs.append({"name": f"FlangeWeb{k}", "a": f"Flange{k}0", "b": f"Flange{k}1", "across": 5})
    return {"feeling": "the excavator: heavy and calm. Braced spades, flanged armour.", "add": add, "membranes": webs}


def rootling():
    """SPACE, the rootling: vast, thin, lonely. From the outer ends of every spade fine root hairs hang out and
    drift apart, with wide gaps between them, like a burrower that has been underground too long."""
    add = []
    for k, a in enumerate(K.angles(N, phase=SPADE_PHASE)):
        for i, (lb, t, off, reach) in enumerate(((spadeA[k], 0.9, -0.35, 30.0), (spadeB[k], 0.9, 0.35, 26.0))):
            b = a + off
            P = lambda r, z, b=b: K.polar(r, b, z)
            at = K.along(lb, t)[0]
            r, z = K.rz(at)
            pts = [at, P(r + reach * 0.35, z - 2.0), P(r + reach * 0.7, z - 4.0), P(r + reach, z - 5.0)]
            add.append(K.grown(f"RootHair{k}{i}", lb["name"], pts, girth=(0.14, 0.02), design="vein",
                               sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.8 * i}))
    return {"feeling": "the rootling: vast and lonely. Root hairs drifting off the spades.", "add": add}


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
    "forms": {"Time": sprinter(), "Charge": gouger(), "Mass": excavator(), "Space": rootling()},
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.1, "kick": 1.9, "glide": 0.6, "glide_turn": 8.0},
                   "feel": "It bores: a shove, a spin of the auger, a shove. The meadow opens ahead of you."},
}
