"""Stoop Falcon: a HyperSea predator that folds itself into a dart and drops through a flock, then must climb back.

THE REAL ANIMAL (Falco peregrinus): 1. a child draws, in the stoop, a teardrop body with its long pointed wings
folded tight to it: an arrowhead, a dart. 2. It moves in ONE blistering dive and then a long, slow climb to recover.
3. No vessel is a falcon in the stoop (the Sparrow hull is a flat delta; this is a folded spearhead with fletching).
4. With no up, the folded pair of wings becomes THREE long blades folded flat back along the body, a three-edged
spearhead seen from the side; the tail, spread for braking after the dive, becomes three flared fletching vanes behind.
THE HYPERSEA'S: body plan "a folded spearhead with fletching": long swept blades lie close to a long core and END in
wide flared fletch vanes (a spar and a vein with a membrane), so the outline is a narrow dart that flares at the back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.5, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -24.0], [0, 0, -32.0], [0, 0, -40.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.6})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    tuck = {"dir": "radial", "amp": 1.2, "waves": 0.4, "pow": 1.5}
    blade = K.grown(f"Blade{k}", "Core", [P(1.2, -2.0), P(5.5, -6.0), P(8.0, -13.0), P(9.5, -21.0), P(10.5, -27.0)],
                    girth=(0.8, 0.2), design="spar", sway=tuck)
    fletch = K.grown(f"Fletch{k}", f"Blade{k}", [P(10.5, -27.0), K.polar(17.0, a + 6.0, -28.5), K.polar(26.0, a + 12.0, -31.5), K.polar(34.0, a + 15.0, -35.0)],
                     girth=(0.45, 0.12), design="rachis", section=2, sway=dict(tuck, amp=2.4, phase=0.5),
                     barbs={"count": 5, "length": [2.5, 1.0], "angle": 55.0, "sides": 2, "dir": [0, 0, -1],
                            "flutter": 0.4})
    brace = K.grown(f"Brace{k}", "Core", [P(0.8, -20.0), P(5.0, -26.0), K.polar(14.0, a + 6.0, -32.5), K.polar(26.0, a + 12.0, -36.0), K.polar(34.0, a + 15.0, -35.0)],
                    girth=(0.45, 0.12), design="vein", sway=dict(tuck, amp=2.0, phase=0.7))
    limbs += [blade, fletch, brace]
    webs.append({"name": f"Vane{k}", "a": f"Fletch{k}", "b": f"Brace{k}", "across": 5})
    for tag, limb, t in (("a", fletch, 0.7), ("b", brace, 0.6), ("c", blade, 0.55)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -42.0],
               "size": [0.7, 0.7, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Stoop Falcon's own anatomy for each element ----
# Nothing hangs from the Tail (the sting) or ends behind z -38 (the sting's front is at -39).
D = math.radians                                    # K.polar takes radians; the offsets below are in degrees
wings = [(k, a, K.find(limbs, f"Blade{k}"), K.find(limbs, f"Fletch{k}"), K.find(limbs, f"Brace{k}"))
         for k, a in enumerate(K.angles(N))]
tip_of = lambda limb: K.along(limb, 1.0)[0]
angle_of = lambda p: math.atan2(p[1], p[0])


def streak():
    """TIME, the streak: joy. A streamer is flung out sideways from every fletch tip and whips behind the dive."""
    add = []
    for k, a, _blade, fletch, _brace in wings:
        p = tip_of(fletch)
        r, z = K.rz(p)
        b = angle_of(p)
        add.append(K.grown(f"Stream{k}", fletch["name"], [p, K.polar(r + 6.0, b + D(3.0), z - 1.0), K.polar(r + 12.0, b + D(5.0), z - 2.0), K.polar(r + 18.0, b + D(6.0), z - 3.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": "tangent", "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the streak: joy. Streamers whip off its fletching as it falls.", "add": add}


def talon():
    """CHARGE, the talon: beautiful and dangerous. From the shoulder of every folded blade a long hooked talon
    reaches out and forward, thorned outward; the fletching bristles back."""
    add, change = [], {}
    for k, a, blade, fletch, _brace in wings:
        P = lambda r, z, a=a: K.polar(r, a, z)
        out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
        p = K.along(blade, 0.45)[0]
        r, z = K.rz(p)
        add.append(K.grown(f"Talon{k}", blade["name"], [p, P(r + 6.0, z + 2.0), P(r + 11.0, z + 5.5), P(r + 14.0, z + 9.5), P(r + 13.0, -1.8)],
                           girth=(0.45, 0.06), design="spar",
                           barbs={"count": 5, "length": [1.6, 0.5], "angle": 65.0, "sides": 1, "dir": out, "flutter": 0.9}))
        change[fletch["name"]] = {"barbs": {"count": 5, "length": [2.5, 1.0], "angle": 70.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the talon: lovely and sharp. Hooked talons reach from its folded wings.",
            "add": add, "change": change}


def bastion():
    """MASS, the bastion: calm and old. A strut braces every blade to the brace beside it, and a short broad fan
    spreads from the body between the blades."""
    add, webs = [], []
    change = {"Core": {"step": 1.8}}          # the body is heavy (5,000 vertices): wider rings here keep Mass light
    for k, a, blade, fletch, brace in wings:
        change[blade["name"]] = {"step": 1.8}
        change[fletch["name"]] = {"step": 1.8}
        change[brace["name"]] = {"step": 1.8}
        p, q = K.along(blade, 0.7)[0], K.along(brace, 0.35)[0]
        strut = K.grown(f"Strut{k}", blade["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        strut["to_limb"] = brace["name"]
        add.append(strut)
    for k, a in enumerate(K.angles(N, phase=150.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for side, d in (("A", -14.0), ("B", 14.0)):
            add.append(K.grown(f"Fan{k}{side}", "Core", [P(1.0, -8.0), K.polar(6.0, a + D(d * 0.5), -11.0), K.polar(11.0, a + D(d), -14.0)],
                               girth=(0.5, 0.2), design="spar", step=2.0))
        webs.append({"name": f"FanWeb{k}", "a": f"Fan{k}A", "b": f"Fan{k}B", "across": 3})
    return {"feeling": "the bastion: calm and old. Braced blades, broad fans; it does not hurry.",
            "add": add, "membranes": webs, "change": change}


def drift():
    """SPACE, the drift: lonely. From every fletch tip one long thread drifts off round the body, away from it."""
    add = []
    for k, a, _blade, fletch, _brace in wings:
        p = tip_of(fletch)
        r, z = K.rz(p)
        b = angle_of(p)
        side = [-math.sin(b), math.cos(b), 0.0]
        pts = [p]
        for f in (0.35, 0.7, 1.0):
            at = K.polar(r + 3.0 * f, b, z - 2.5 * f)
            pts.append([round(at[c] + side[c] * 14.0 * f, 6) for c in range(3)])
        add.append(K.grown(f"Thread{k}", fletch["name"], pts, girth=(0.1, 0.02), design="vein",
                           sway={"dir": "tangent", "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.9}))
    return {"feeling": "the drift: lonely. A thread drifts off every vane, away from it.", "add": add}


SPEC = {
    "species": "Stooper",
    "premise": "A Stoop Falcon: three long blades folded tight to a spear of a body, flaring into fletching behind. "
               "It waits high, folds, and falls through a flock faster than anything alive; then it has to climb back.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Falco peregrinus (the peregrine falcon) in its stoop",
              "kept": ["wings folded into a dart", "the fanned braking tail", "one dive, then a long climb"],
              "changed": ["three folded blades round the axis: no up", "the tail fan is three fletch vanes flung wide",
                          "a sting at the point of the tail"],
              "vessel": "the Sparrow hull is a flat delta; this is a folded spearhead with fletching"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": streak(), "Charge": talon(), "Mass": bastion(), "Space": drift()},
    "possession": {"top_speed": 30.0, "mouth_reach": 42.0, "attack": "charge", "turn_rate": 3.5, "speed_ease": 1.4,
                   "aim_cone": 25.0, "charge": {"speed_scale": 5.0, "seconds": 0.6, "rest": 5.0},
                   "feel": "Sluggish while it climbs; RT folds it into a blistering stoop along your aim, then 5 s spent."},
}
