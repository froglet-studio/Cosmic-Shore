"""Arc Wasp: a small, fast hunter of the HyperSea that comes in eights and strikes in a crackling swarm.

THE REAL ANIMAL: a child draws a wasp as two narrow wing pairs flung out in an X, a pinched waist, and a striped
pointed rear with a sting. It darts in straight lines and stops dead.
THE HYPERSEA'S: with no up, the two wing pairs become FOUR long swept blades in an X round the axis (N = 4), each a
narrow sail woven between a spar and a trailing vein, flung far out. Behind a pinched waist sits a striped spindle
(rings of plates) ending in the sting. Unlike the Bee (three short vanes round a braid), the Arc Wasp is a wide X of
long blades with a banded rear, four long stinger-lines trailing far out behind it. No hull is this.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4

waist = K.grown("Waist", None, [[0, 0, -1.6], [0, 0, -4.0], [0, 0, -7.0]], girth=(0.9, 0.35), design="core")
gaster = K.grown("Gaster", "Waist", [[0, 0, -7.0], [0, 0, -12.0], [0, 0, -18.0], [0, 0, -24.0]], girth=(1.4, 0.4),
                 design="core", sway={"dir": [0, 1, 0], "amp": 1.2, "waves": 0.8})
limbs, membranes, prisms = [], [], []
buzz = {"dir": "tangent", "amp": 2.2, "waves": 0.6}
for k, a in enumerate(K.angles(N, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    blade = K.grown(f"Blade{k}", None, [P(1.4, -1.8), P(7.0, -2.6), P(14.0, -5.0), P(20.0, -9.0), P(23.0, -13.0)],
                    girth=(0.55, 0.12), design="spar", sway=buzz)
    vein = K.grown(f"Vein{k}", None, [P(1.6, -2.6), P(5.5, -5.0), P(10.0, -8.5), P(15.0, -11.5), P(19.0, -14.0)],
                   girth=(0.35, 0.1), design="vein", sway=dict(buzz, phase=0.5))
    trail = K.grown(f"Trail{k}", None, [P(0.9, -3.0), P(6.0, -10.0), K.polar(14.0, a + 8.0, -17.0),
                    K.polar(22.0, a + 14.0, -24.0), K.polar(28.0, a + 15.0, -30.0)], girth=(0.3, 0.1), design="vein",
                    sway=dict(buzz, amp=1.4, phase=0.3))
    limbs += [blade, vein, trail]
    membranes.append({"name": f"Sail{k}", "a": f"Blade{k}", "b": f"Vein{k}", "across": 3})
    at, axis = K.along(blade, 0.78)
    prisms.append({"name": f"Tip{k}", "spindle": f"Blade{k}", "kind": "health", "at": at, "size": [0.5, 1.2, 2.6], "axis": axis})
# the gaster's stripes: four plates in a ring round the banded rear
for k, a in enumerate(K.angles(N, phase=0.0)):
    at = K.polar(1.9, a, -14.0)
    prisms.append({"name": f"Band{k}", "spindle": "Gaster", "kind": "health", "at": at, "size": [0.5, 1.0, 2.4], "axis": [0, 0, 1]})
sting_line = K.grown("Lance", "Gaster", [[0, 0, -24.0], [0, 0, -27.0], [0, 0, -30.0]], girth=(0.35, 0.1), design="spar")
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -32.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Arc Wasp's own anatomy for each element ----
# The attack is a lunge, so no limb may get a third child (L11): what a form adds hangs from a Blade, a Vein or a
# Trail (none has a child), never from the Lance (the sting) and never from the Waist. Nothing ends behind z -29.
D = math.radians                                    # K.polar takes radians; the offsets below are in degrees
arms = [(k, a, K.find(limbs, f"Blade{k}"), K.find(limbs, f"Vein{k}"), K.find(limbs, f"Trail{k}"))
        for k, a in enumerate(K.angles(N, phase=45.0))]


def dart():
    """TIME, the dart: joy. A streamer is flung out from every blade tip and snaps behind each turn."""
    add = []
    for k, a, blade, _vein, _trail in arms:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Stream{k}", blade["name"], [P(23.0, -13.0), K.polar(29.0, a - D(3.0), -15.0), K.polar(35.0, a - D(5.0), -18.0), K.polar(40.0, a - D(6.0), -21.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": "tangent", "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the dart: joy. Streamers snap off its blade tips as it turns on a pin.", "add": add}


def arc():
    """CHARGE, the arc: beautiful and dangerous. Every blade tip runs on into a long claw hooked forward, thorned
    outward, and the trailing lines bristle back."""
    add, change = [], {}
    for k, a, blade, _vein, trail in arms:
        P = lambda r, z, a=a: K.polar(r, a, z)
        out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
        add.append(K.grown(f"Claw{k}", blade["name"], [P(23.0, -13.0), P(27.0, -10.0), P(29.0, -5.0), P(28.0, -1.0), P(25.0, -0.5)],
                           girth=(0.4, 0.06), design="spar",
                           barbs={"count": 5, "length": [1.6, 0.5], "angle": 65.0, "sides": 1, "dir": out, "flutter": 0.9}))
        change[trail["name"]] = {"barbs": {"count": 8, "length": [1.4, 0.4], "angle": 70.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.9}}
    return {"feeling": "the arc: lovely and sharp. Every blade hooks forward into a claw.",
            "add": add, "change": change}


def hive():
    """MASS, the hive: calm and old. Each blade is braced to its vein by a strut across the sail, and a short broad
    fan spreads from each vein's tip. (Braced to the trailing line instead, the strut filled the X in and read as
    the QuadFish, 0.50.)"""
    add, webs = [], []
    for k, a, blade, vein, _trail in arms:
        P = lambda r, z, a=a: K.polar(r, a, z)
        p, q = K.along(blade, 0.6)[0], K.along(vein, 0.6)[0]
        strut = K.grown(f"Strut{k}", blade["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        strut["to_limb"] = vein["name"]
        add.append(strut)
        r, z = K.rz(K.along(vein, 1.0)[0])
        for side, d in (("A", -10.0), ("B", 10.0)):
            add.append(K.grown(f"Fan{k}{side}", vein["name"], [P(r, z), K.polar(r + 2.5, a + D(d * 0.5), z - 3.0), K.polar(r + 5.0, a + D(d), z - 6.0)],
                               girth=(0.45, 0.2), design="spar", step=2.0))
        webs.append({"name": f"FanWeb{k}", "a": f"Fan{k}A", "b": f"Fan{k}B", "across": 3})
    return {"feeling": "the hive: calm and old. Braced blades, broad fans, unhurried.",
            "add": add, "membranes": webs}


def drone():
    """SPACE, the drone: lonely. From each blade tip one long thread drifts off round the body, away from it."""
    add = []
    for k, a, blade, _vein, _trail in arms:
        side = [-math.sin(a), math.cos(a), 0.0]
        r, z = K.rz(K.along(blade, 1.0)[0])
        pts = [K.polar(r, a, z)]
        for f in (0.35, 0.7, 1.0):
            at = K.polar(r + 4.0 * f, a, z - 5.0 * f)
            pts.append([round(at[c] + side[c] * 14.0 * f, 6) for c in range(3)])
        add.append(K.grown(f"Thread{k}", blade["name"], pts, girth=(0.1, 0.02), design="vein",
                           sway={"dir": "tangent", "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.9}))
    return {"feeling": "the drone: lonely. A thread drifts off every blade, away from it.", "add": add}


SPEC = {
    "species": "Wasp",
    "premise": "The Arc Wasp: a small hunter with four long blades in an X and a striped, stinging rear. It is for "
               "alarm: they come in eights, dart fast and close in from every side.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "wasps (Vespidae)", "kept": ["two wing pairs in an X", "pinched waist and striped sting"],
              "changed": ["the wing pairs become four blades round the axis", "no legs, head or eyes", "the dangling hind limbs become four long trailing stinger-lines"],
              "vessel": "no hull is this"},
    "spindles": [waist] + limbs + [gaster, sting_line],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": dart(), "Charge": arc(), "Mass": hive(), "Space": drone()},
    "possession": {"top_speed": 33.0, "mouth_reach": 30.0, "attack": "lunge", "turn_rate": 8.0, "speed_ease": 3.5,
                   "feel": "Small and twitchy: darts to speed, turns on a pin, and has to get close to bite."},
}
