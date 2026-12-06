"""Grapnel Osprey: a plunging hunter of the HyperSea that drops on a flock and snatches with great hooked talons.

THE REAL ANIMAL (Pandion haliaetus): 1. a child draws a long crooked wing (an M, bent at the wrist), a hooked beak
and big hooked talons thrust forward. 2. It moves by the PLUNGE: a hover, then a dive with talons flung ahead.
3. No vessel is an osprey; the Shrike creature is a closed teardrop of folded blades, this is wide open and crooked.
4. With no up, the crooked span repeats three times (shoulder swept back, hand flung out at the wrist), and the
talons, which a real osprey swings down from below, sit between the spans: three grapnel arms, each ending in two
curled hooks that reach out and curl forward, so end-on it is a six-point star of span and hooks.
THE HYPERSEA'S: body plan "crooked span and grapnels": a long core, each span a shoulder spar bent at the wrist into a
swept hand with a hind vein and membrane, three grapnel arms each ending in two curled hooks, and a lance behind.
"""
import os
import math
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.5, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -24.0], [0, 0, -34.0], [0, 0, -44.0]], girth=(0.35, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.8, "waves": 1.2})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": [0, 0, 1], "amp": 2.5, "waves": 0.5, "pow": 1.5, "phase": 0.0}
    arm = K.grown(f"Arm{k}", "Core", [P(1.4, -3.0), P(6.0, -8.0), P(11.0, -14.0), P(16.0, -20.0)],
                  girth=(1.0, 0.45), design="spar", sway=dict(beat, amp=1.2))
    hand = K.grown(f"Hand{k}", f"Arm{k}", [P(16.0, -20.0), P(24.0, -17.0), P(32.0, -12.5), P(40.0, -9.0), P(46.0, -9.5)],
                   girth=(0.5, 0.12), design="spar", sway=beat)
    vein = K.grown(f"Vein{k}", "Core", [P(1.3, -16.0), P(12.0, -23.0), P(24.0, -22.0), P(34.0, -17.0), P(42.0, -14.0)],
                   girth=(0.4, 0.12), design="vein", sway=dict(beat, amp=2.0))
    limbs += [arm, hand, vein]
    membranes.append({"name": f"Span{k}", "a": f"Hand{k}", "b": f"Vein{k}", "across": 5})
    for tag, limb, t in (("a", hand, 0.6), ("b", hand, 0.9), ("c", vein, 0.75)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 3.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=180.0 / N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    grip = {"dir": "radial", "amp": 1.0, "waves": 0.4, "pow": 1.4, "phase": 0.5}
    grap = K.grown(f"Grapnel{k}", "Core", [P(1.4, -6.0), P(10.0, -11.0), P(20.0, -13.0), P(30.0, -10.0)],
                   girth=(0.8, 0.35), design="spar", sway=grip)
    limbs.append(grap)
    for h, (dr, dz) in enumerate(((-2.5, 0.8), (2.5, 0.8))):
        hook = K.grown(f"Hook{k}{h}", f"Grapnel{k}",
                       [P(30.0, -10.0), P(34.0 + dr, -6.5 + dz), P(39.0 + dr, -4.5 + dz), P(42.0 + dr, -7.5), P(40.0 + dr, -11.5)],
                       girth=(0.4, 0.08), design="spar", section=2, sway=dict(grip, amp=0.8, phase=0.3 * h))
        limbs.append(hook)
    at, axis = K.along(grap, 0.7)
    prisms.append({"name": f"Knuckle{k}", "spindle": grap["name"], "kind": "health", "at": at,
                   "size": [0.6, 1.4, 2.8], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -48.0],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Osprey's own anatomy for each element, on the one body above ----
# The body is heavy (its base is near the vertex bar), so every form adds few, thin things; the Lance carries the
# sting, so nothing hangs from it and nothing reaches behind z -44.
hands = [K.find(limbs, f"Hand{k}") for k in range(N)]
arms = [K.find(limbs, f"Arm{k}") for k in range(N)]
grapnels = [K.find(limbs, f"Grapnel{k}") for k in range(N)]
STEP = 60.0                                        # half the step between spans: a grapnel sits this far round


def off(limb, t, dr, dz, turn=0.0):
    """A point dr further out and dz along from the point a share t down `limb`, turned `turn` degrees round the axis."""
    p = K.along(limb, t)[0]
    r, z = K.rz(p)
    return K.polar(r + dr, math.atan2(p[1], p[0]) + math.radians(turn), z + dz)


def stoop():
    """TIME, the stoop: joy. A streamer flies from every hand tip and whips behind it, so the plunge leaves three
    long lines in the water. Nothing else: a Time body is the base body going faster."""
    add = []
    for k in range(N):
        h = hands[k]
        add.append(K.grown(f"Stream{k}", h["name"], [off(h, 1.0, 0, 0), off(h, 1.0, 1.5, -8, 3), off(h, 1.0, 1.0, -17, 6), off(h, 1.0, 2.0, -26, 9), off(h, 1.0, 1.5, -33, 12)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 1.3}))
    return {"feeling": "the stoop: joy. It plunges and three streamers write the dive behind it.", "add": add}


def strike():
    """CHARGE, the strike: terrible and beautiful. From every wrist a great spur sweeps out between the span and the
    grapnel and hooks forward, the hands are thorned along their leading edge, and every prism is danger."""
    add, change = [], {"Core": {"barbs": False}}       # no sparks on the core: the vertices go to the spurs
    for k in range(N):
        w = arms[k]
        add.append(K.grown(f"Spur{k}", w["name"], [off(w, 1.0, 0, 0), off(w, 1.0, 5, 5, 12), off(w, 1.0, 9, 11, 22), off(w, 1.0, 11, 16, 30), off(w, 1.0, 10, 19.5, 34)],
                           girth=(0.42, 0.05), design="spar", barbs=False))
        change[hands[k]["name"]] = {"barbs": {"count": 10, "length": [2.8, 1.0], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.8}}
        change[arms[k]["name"]] = {"barbs": False}
        change[f"Vein{k}"] = {"barbs": False}
        change[grapnels[k]["name"]] = {"barbs": False}
    return {"feeling": "the strike: terrible and beautiful. Spurred at every wrist, thorned; do not be below it.",
            "add": add, "change": change}


def elder():
    """MASS, the elder: reverence. A strut braces every wrist to the grapnel beside it, and the lance's root spreads
    a broad short fan. It is armoured, it is slow, and it hangs over the flock like a cathedral."""
    add, webs = [], []
    # the body is near the bar and Mass thickens every wire into tubes: its long limbs get rings further apart here
    heavy = {n: {"step": 1.6} for n in ["Core"] + [f"{p}{k}" for p in ("Hand", "Grapnel", "Vein") for k in range(N)]}
    for k in range(N):
        g = grapnels[k]
        brace = K.grown(f"Brace{k}", arms[k]["name"], [K.along(arms[k], 0.85)[0], off(g, 0.55, 1.0, -2.5, -6), K.along(g, 0.55)[0]],
                        girth=(0.36, 0.26), design="rib", step=2.0)
        brace["to_limb"] = g["name"]
        add.append(brace)
    for k, a in enumerate(K.angles(N, phase=90.0 + STEP)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Fluke{k}", "Core", [[0, 0, -22.0], P(4.0, -26.0), P(9.0, -31.0), P(13.0, -35.0)], girth=(0.6, 0.18), design="spar", step=1.5))
    for k in range(N):
        webs.append({"name": f"FlukeWeb{k}", "a": f"Fluke{k}", "b": f"Fluke{(k + 1) % N}", "across": 4})
    return {"feeling": "the elder: reverence. Braced wrists, a fluked lance; it hangs over the flock unhurried.",
            "add": add, "membranes": webs, "change": heavy}


def drift():
    """SPACE, the drift: longing. Long threads hang from every hand tip and every hook, with gaps between them, and
    trail far behind the thinned span. It is the one you watch climb away."""
    add = []
    for k in range(N):
        h = hands[k]
        sw = {"dir": [0, 0, 1], "amp": 4.0, "waves": 1.4, "pow": 1.2}
        for i, (t, drop) in enumerate(((0.7, 22.0), (1.0, 30.0))):
            add.append(K.grown(f"Thread{k}{i}", h["name"], [off(h, t, 0, 0), off(h, t, 1.0, -drop * 0.33), off(h, t, -0.5, -drop * 0.68), off(h, t, 0.5, -drop)],
                               girth=(0.12, 0.02), design="vein", sway=dict(sw, phase=0.9 + 0.6 * i)))
    return {"feeling": "the drift: longing. Thin, vast, threads trailing from its hands; the one that climbs away.", "add": add}


SPEC = {
    "species": "Osprey",
    "premise": "A Grapnel Osprey: a long crooked span grown round its Etherion and three great grappling arms set "
               "between its spans. It hangs, it plunges, it snatches from below and climbs away.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pandion haliaetus (the osprey) and its feet-first plunge",
              "kept": ["the long crooked wing bent at the wrist", "great hooked talons thrust out", "the plunge"],
              "changed": ["three crooked spans and three grapnels between: no up",
                          "each talon is two curled hooks on a grapnel arm", "a lance sting behind"],
              "vessel": "no hull is an osprey; the Shrike creature is a closed teardrop of folded blades"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": stoop(), "Charge": strike(), "Mass": elder(), "Space": drift()},
    "possession": {"top_speed": 38.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8,
                   "aim_cone": 40.0,
                   "feel": "Long, heavy and crooked: hang above a flock, then plunge and rake it with the grapnels."},
}
