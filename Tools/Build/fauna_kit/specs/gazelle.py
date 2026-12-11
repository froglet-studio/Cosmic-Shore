"""Gazelle: the Prism Gazelle, a celestial springer. Two lyre horns and four sprung dog-leg limbs round a slim spine.

THE REAL ANIMAL: a child draws a slim body, two ringed horns curving back like a lyre, and four long thin legs bent
at the hock. It moves in stotting bounds: a hard spring, then a hang in the air. It is faster than anything in a burst
and tires before the pack does.
THE HYPERSEA'S:
1. A child would draw: two lyre horns, four zigzag legs, a flicked tail.
2. It moves: spring and hang (a pulse: kick, then glide).
3. The vessels take hulls and wings; no hull is a horned springer.
4. No up: the body is TWO-fold, so the lyre horns stay a pair (they read as horns from either face) and each face
   carries a fore and a hind sprung limb, a dog-leg zigzag (the hock) flung out wide. The flicked tail and the sting
   ride the axis behind. It keeps the horns and the bent legs; it loses the head (the crystal is the face).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -21.0]], girth=(1.1, 0.4),
               design="core")
tail = K.grown("Tail", "Core", [[0, 0, -21.0], [0, 0, -25.0], [0, 0, -29.0], [0, 0, -32.0]], girth=(0.3, 0.08),
               design="whip", sway={"dir": [1, 0, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the lyre horn: out, back, in, then flared out again at the tip (an S), ringed by short barbs
    H = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)   # the horns stand in the other plane, crossing the limbs
    horn = K.grown(f"Lyre{k}", "Core", [H(0.0, -2.5), H(6.0, -1.5), H(12.0, -6.5), H(9.5, -13.0), H(14.0, -19.0)],
                   girth=(0.7, 0.15), design="spar",
                   barbs={"count": 10, "length": [1.6, 0.5], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.05})
    # fore limb: a long dog-leg spring, knee forward, hock back, the cannon flung wide and reaching ahead
    fore = K.grown(f"Fore{k}", "Core", [P(0.0, -7.0), P(11.0, -4.0), P(18.0, -12.0), P(28.0, -2.0), P(36.0, -6.0)],
                   girth=(0.55, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 0.6})
    # hind limb: the same spring, set further back and swept harder
    hind = K.grown(f"Hind{k}", "Core", [P(0.0, -14.0), P(10.0, -12.0), P(17.0, -20.0), P(27.0, -14.0), P(34.0, -20.0)],
                   girth=(0.55, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 0.6})
    limbs += [horn, fore, hind]
    for limb, t, nm, sz in ((fore, 0.72, "ForePlate", [0.5, 1.2, 3.5]), (hind, 0.72, "HindPlate", [0.5, 1.2, 3.5]),
                            (horn, 0.75, "LyrePlate", [0.5, 1.0, 2.8])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"{nm}{k}", "spindle": limb["name"], "kind": "health", "at": at, "size": sz, "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -35.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Gazelle's own anatomy for each element (fauna-maker step 6.5) ----
# The legs stand in the angles' plane, the lyre horns a quarter round from them. Nothing reaches behind z -32 (the
# sting's front); the fore cannon (36 u out) is the widest part.
legs = [(k, a, K.find(limbs, f"Fore{k}"), K.find(limbs, f"Hind{k}"), K.find(limbs, f"Lyre{k}")) for k, a in enumerate(K.angles(N))]
QUARTER = 1.5707963267948966


def bound():
    """TIME, the bound: glee. A streamer flies off each fore and hind hoof and sweeps round the axis, fore one way and
    hind the other, the arc of the leap drawn behind it. (Flung straight out in the legs' plane they read as the Worm
    Colony, 0.41; swept round, 0.56 from the Clawfish.)"""
    add = []
    for k, a, fore, hind, lyre in legs:
        P = lambda r, z, a=a: K.polar(r, a, z)
        D = lambda r, z, tw, a=a: K.polar(r, a + tw, z)
        add.append(K.grown(f"StreamF{k}", fore["name"], [P(36.0, -6.0), D(38.0, -10.0, 0.25), D(38.0, -16.0, 0.55), D(36.0, -22.0, 0.85)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
        add.append(K.grown(f"StreamH{k}", hind["name"], [P(34.0, -20.0), D(36.0, -23.0, -0.25), D(36.0, -27.0, -0.55), D(34.0, -31.0, -0.85)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.5}))
    return {"feeling": "the bound: glee. Streamers off every hoof draw the leap behind it.", "add": add}


def gore():
    """CHARGE, the gore: lovely and it will hurt you. Each lyre horn runs on into a long scimitar swept out and
    forward, and the legs bristle outward along the cannon."""
    add, change = [], {}
    for k, a, fore, hind, lyre in legs:
        H = lambda r, z, a=a: K.polar(r, a + QUARTER, z)
        add.append(K.grown(f"Scimitar{k}", lyre["name"], [H(14.0, -19.0), H(21.0, -21.0), H(28.0, -18.0), H(32.0, -11.0), H(32.5, -4.0)],
                           girth=(0.5, 0.05), design="spar", barbs=False))
        out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
        for leg in (fore, hind):
            change[leg["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.7], "angle": 62.0, "sides": 1, "dir": out, "flutter": 0.9,
                                             "from": 0.45, "to": 0.95}}
    return {"feeling": "the gore: lovely and it will hurt you. Scimitar horns, thorned legs.",
            "add": add, "change": change}


def stag():
    """MASS, the old stag: calm weight. A strut braces each fore hock to the hind hock behind it, and the rump spreads
    into a broad short fan across the horns' plane; it stands its ground. (Broad hooves at the fore feet stretched
    the leg plane and read as the Worm Colony, 0.48; the rump fan stands 0.53 from the QuadFish.)"""
    add, webs = [], []
    for k, a, fore, hind, lyre in legs:
        P = lambda r, z, a=a: K.polar(r, a, z)
        brace = K.grown(f"Brace{k}", fore["name"], [P(18.0, -12.0), P(19.0, -16.0), P(17.0, -20.0)], girth=(0.45, 0.35), design="rib", step=2.0)
        brace["to_limb"] = hind["name"]
        add.append(brace)
        H = lambda r, z, a=a: K.polar(r, a + QUARTER, z)
        add.append(K.grown(f"FanA{k}", "Core", [[0, 0, -13.0], H(8.0, -14.0), H(17.0, -16.0)], girth=(0.55, 0.35), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", "Core", [[0, 0, -20.0], H(8.0, -25.0), H(15.0, -29.0)], girth=(0.55, 0.35), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
    return {"feeling": "the old stag: calm weight. Braced hocks, a broad rump fan; it stands.",
            "add": add, "membranes": webs}


def mirage():
    """SPACE, the mirage: far off. Thin threads hang from the horn tips and the hooves, each leaning its own way,
    wide apart, like heat over a plain it crossed long ago."""
    add = []
    for k, a, fore, hind, lyre in legs:
        P = lambda r, z, a=a: K.polar(r, a, z)
        D = lambda r, z, tw, a=a: K.polar(r, a + tw, z)
        H = lambda r, z, tw=0.0, a=a: K.polar(r, a + QUARTER + tw, z)
        add.append(K.grown(f"DriftF{k}", fore["name"], [P(36.0, -6.0), D(39.0, -11.0, 0.1), D(41.0, -17.0, 0.2), D(42.0, -24.0, 0.3)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 0.7}))
        add.append(K.grown(f"DriftH{k}", hind["name"], [P(34.0, -20.0), D(38.0, -23.0, -0.1), D(41.0, -27.0, -0.2), D(43.0, -31.0, -0.3)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 1.2}))
        add.append(K.grown(f"DriftL{k}", lyre["name"], [H(14.0, -19.0), H(17.0, -22.0, 0.1), H(20.0, -26.0, 0.2), H(22.0, -31.0, 0.3)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 1.7}))
    return {"feeling": "the mirage: far off. Lone threads lean off horn and hoof, wide apart.", "add": add}


SPEC = {
    "species": "Gazelle",
    "premise": "The Prism Gazelle: a slim springer grown round its Etherion, two lyre horns and four sprung limbs. "
               "It is for the burst: faster than anything for a heartbeat, then it has to hang and breathe.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "gazelles (Gazella, Eudorcas), springbok", "kept": ["lyre horns", "dog-leg hocks", "stotting bound"],
              "changed": ["two-fold: each face a fore and hind spring", "no head: the crystal is the face"],
              "vessel": "no hull is a horned springer"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": bound(), "Charge": gore(), "Mass": stag(), "Space": mirage()},
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 8.0,
                   "motion": {"kind": "pulse", "period": 1.1, "kick": 1.9, "glide": 0.6, "glide_turn": 12.0},
                   "feel": "Nimble springer: every bound is a burst faster than the wolf, then a hang. Jink in the hang."},
}
