"""The Flicker Moth: a celestial moth, GROWN. Two pairs of looped vanes round a furred spine, two feathered plumes ahead.

THE REAL ANIMAL (a night moth): a child draws a fat furry body, four rounded lobes in an X and two feathery plumes.
It flutters, all but blind, in an erratic jinking flight: short beats and a sideways skip.
THE HYPERSEA'S: (1) shapes: a furred spine, four looped vanes, two plumes. (2) motion: a quick flutter and a jink.
(3) no vessel is a moth (the Sparrow and Manta hulls are deltas; this is four round lobes). (4) no up: a moth is
already two-sided, so N = 2; each side carries a fore vane and a hind vane, so from either face it is a moth.
PLAN: LOOPED VANES, the fore pair swung 15 deg one way round the spine and the hind pair 15 deg the other, so seen
end-on the four lobes make an X. Each vane is ONE limb whose path runs out and comes back toward the spine, an outline like a
stained-glass lobe, its veins and scale-dust laid as barbs inside the loop. No membrane, no two edges (unlike the
Ray/Manta), no ribs from the crystal (unlike the Nettle).
"""
import os
import math
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Spine", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(1.5, 0.45), design="core",
               barbs={"count": 14, "length": [1.6, 0.6], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.6})
tail = K.grown("Tail", "Spine", [[0, 0, -19.0], [0, 0, -23.0], [0, 0, -27.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, prisms = [], []
flutter = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.4, "pow": 1.4}
scale = {"count": 12, "length": [3.2, 1.2], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.9}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    P = lambda r, z, a=a: K.polar(r, a + 15, z * 1.0 if z < -2.7 else z)
    fore = K.grown(f"ForeVane{k}", None, [P(1.0, -2.6), P(12.0, -0.3), P(25.0, -2.0), P(30.0, -10.0), P(20.0, -15.0), P(5.0, -9.0)],
                   girth=(0.55, 0.18), design="frond", barbs=scale, sway=flutter)
    P = lambda r, z, a=a: K.polar(r, a + -15, z * 1.0)
    hind = K.grown(f"HindVane{k}", f"ForeVane{k}", [list(K.along(fore, 1.0)[0]), P(9.0, -11.5), P(19.0, -17.0), P(17.0, -26.0), P(8.0, -26.0), P(2.5, -17.0)],
                   girth=(0.5, 0.16), design="frond", barbs=dict(scale, count=10), sway=dict(flutter, phase=0.7))
    P = lambda r, z, a=a: K.polar(r, a, z)
    plume = K.grown(f"Plume{k}", None, [P(1.2, 0.8), P(3.0, 3.0), P(5.5, 4.6), P(8.5, 5.2)], girth=(0.3, 0.08), design="rachis",
                    sway={"dir": "radial", "amp": 0.8, "waves": 0.6})
    limbs += [fore, hind, plume]
    at, axis = K.along(fore, 0.5)
    prisms.append({"name": f"ForeDust{k}", "spindle": fore["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 3.2], "axis": axis})
    at, axis = K.along(hind, 0.5)
    prisms.append({"name": f"HindDust{k}", "spindle": hind["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 2.8], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -30.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Moth's own anatomy for each element, on the one body above ----
# The body is "lunge": no limb may end with three children (law L11), so what a form adds hangs from the vanes and
# plumes (a fore vane carries its hind vane already: one more there at most). The vanes are swung round the spine, so
# every point is taken from the vane itself and pushed out along its own radius.
fores = [K.find(limbs, f"ForeVane{k}") for k in range(N)]
hinds = [K.find(limbs, f"HindVane{k}") for k in range(N)]


def off(limb, t, dr, dz, turn=0.0):
    """A point dr further out and dz along from the point a share t down `limb`, turned `turn` degrees round the axis."""
    p = K.along(limb, t)[0]
    r, z = K.rz(p)
    return K.polar(r + dr, math.atan2(p[1], p[0]) + math.radians(turn), z + dz)


def skitter():
    """TIME, the skitter: delight. A streamer flies from the outer rim of every vane and tumbles behind it, curling
    back in behind the lobes, so the blundering flight writes loops in the dark. (Flung straight out they read as
    the QuadFish, 0.49 under the 0.522 bar; curled back in behind the vanes they clear it.)"""
    add = []
    for k in range(N):
        sw = {"dir": [0, 0, 1], "amp": 4.5, "waves": 2.0, "pow": 1.3, "phase": 1.1}
        add.append(K.grown(f"StreamF{k}", fores[k]["name"], [off(fores[k], 0.5, 0, 0), off(fores[k], 0.5, 1, -6, -10), off(fores[k], 0.5, 1, -12, -20), off(fores[k], 0.5, 0, -18, -30)],
                           girth=(0.2, 0.03), design="whip", sway=sw))
        add.append(K.grown(f"StreamH{k}", hinds[k]["name"], [off(hinds[k], 0.45, 0, 0), off(hinds[k], 0.45, 4, -3, -4), off(hinds[k], 0.45, 7, -5.5, -8), off(hinds[k], 0.45, 9, -8, -12)],
                           girth=(0.2, 0.03), design="whip", sway=dict(sw, phase=1.8)))
    return {"feeling": "the skitter: delight. Its streamers tumble after it and write loops in the dark.", "add": add}


def singe():
    """CHARGE, the singe: lovely and burning. A long hooked horn sweeps forward from the rim of each fore vane, the
    scale-dust stands forward as thorns, and the moth is a flame you should not touch."""
    add, change = [], {}
    for k in range(N):
        add.append(K.grown(f"Horn{k}", fores[k]["name"], [off(fores[k], 0.5, 0, 0), off(fores[k], 0.5, 5, 3, -3), off(fores[k], 0.5, 8, 7.5, -8), off(fores[k], 0.5, 7, 10.5, -14), off(fores[k], 0.5, 4, 11.5, -18)],
                           girth=(0.42, 0.05), design="spar", barbs=False))
        change[fores[k]["name"]] = {"barbs": {"count": 12, "length": [3.4, 1.2], "angle": 58.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.8}}
        change[hinds[k]["name"]] = {"barbs": {"count": 10, "length": [3.0, 1.0], "angle": 62.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.8}}
    return {"feeling": "the singe: lovely and burning. Horned, its dust turned to thorns; a flame not to touch.",
            "add": add, "change": change}


def elder():
    """MASS, the elder: calm. A strut braces each fore vane to its hind vane, and a broad short fan spreads from the rim
    of each hind vane like an old moth's heavy skirts. It is armoured and unhurried."""
    add, webs = [], []
    for k in range(N):
        brace = K.grown(f"Brace{k}", fores[k]["name"], [K.along(fores[k], 0.7)[0], off(hinds[k], 0.3, 1.5, 1.0), K.along(hinds[k], 0.3)[0]],
                        girth=(0.36, 0.26), design="rib", step=2.0)
        brace["to_limb"] = hinds[k]["name"]
        add.append(brace)
        for h, turn in enumerate((-16.0, 16.0)):
            add.append(K.grown(f"Skirt{k}{h}", hinds[k]["name"], [off(hinds[k], 0.55, 0, 0), off(hinds[k], 0.55, 5, 1, turn * 0.5), off(hinds[k], 0.55, 10, 2, turn)],
                               girth=(0.5, 0.22), design="spar", step=1.5))
        webs.append({"name": f"SkirtWeb{k}", "a": f"Skirt{k}0", "b": f"Skirt{k}1", "across": 5})
    return {"feeling": "the elder: calm. Braced vanes, heavy skirts; it blunders slowly and fears nothing.",
            "add": add, "membranes": webs}


def lost():
    """SPACE, the lost: loneliness. Long threads drift from the rims of the vanes with wide gaps between them, the
    fore ones curling back behind the lobes, and the moth hangs in the dark like a seed blown off course. (All flung
    straight out they read as the Clawfish, 0.49 under the bar.)"""
    add = []
    for k in range(N):
        sw = {"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2}
        add.append(K.grown(f"DriftF{k}", fores[k]["name"], [off(fores[k], 0.5, 0, 0), off(fores[k], 0.5, 2, -6, -10), off(fores[k], 0.5, 3, -12, -20), off(fores[k], 0.5, 3, -18, -30)],
                           girth=(0.12, 0.02), design="vein", sway=sw))
        for h, t in enumerate((0.45, 0.62)):
            add.append(K.grown(f"DriftH{k}{h}", hinds[k]["name"], [off(hinds[k], t, 0, 0), off(hinds[k], t, 7, -2), off(hinds[k], t, 14, -4), off(hinds[k], t, 21, -5)],
                               girth=(0.12, 0.02), design="vein", sway=dict(sw, phase=0.6 + 0.5 * h)))
    return {"feeling": "the lost: loneliness. Threads drifting wide from its vanes; a seed blown off course.", "add": add}


SPEC = {
    "species": "Flicker Moth",
    "premise": "A soft furred thing of four looped lobes that blunders through the dark, all but blind. "
               "It is for tenderness and a laugh: it never flies straight, and you root for it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.5,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lepidoptera (night moths)", "kept": ["four rounded lobes in an X", "a furred body", "feathered plumes", "the flutter"],
              "changed": ["each lobe is one looped wire with scale-dust inside", "plumes are the forward lead"],
              "vessel": "no hull is a moth"},
    "spindles": [core] + limbs + [tail],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": skitter(), "Charge": singe(), "Mass": elder(), "Space": lost()},
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 0.8, "kick": 1.6, "glide": 0.7, "glide_turn": 14.0},
                   "feel": "It flutters in quick beats and skips sideways between them; it never holds a line."},
}
