"""Eel (Feint Eel): a long ribbon of a body that swims in one S-wave and splits a school with a feint.

THE REAL ANIMAL: a child draws an eel as one long wavy line with a fin running all along it and a little pair of fins
behind the head. It moves as an S-wave passing from nose to tail through the whole body.
THE HYPERSEA'S: 1. Draw: a long spine, a fin ribbon the whole length, two small pectoral vanes, a pointed tail.
2. Move: the whole body carries ONE travelling S-wave (every limb sways the same way, in phase down its length).
3. Vessel: no hull is a long ribbon; the Marlin took the straight lance, so this takes the wave. 4. No up: the eel's
fins (dorsal above, anal below) already come as a mirrored pair, so N=2 keeps the animal exactly: a flat ribbon with a
fin on each face, the wave lying across it. The signature shape, the long line, stays on the axis.
Plan: a RIBBON - a long axial spine with a fin edge running its full length on each face, webbed to it (no existing plan).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
WAVE = {"dir": [1, 0, 0], "amp": 4.5, "waves": 1.5, "pow": 1.3}      # the one S-wave, lying across the fins

spine = K.grown("Spine", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -42.0], [0, 0, -54.0]],
                girth=(1.4, 0.4), design="core", sway=WAVE)
tail = K.grown("Tail", "Spine", [[0, 0, -54.0], [0, 0, -58.0], [0, 0, -62.0], [0, 0, -65.0]], girth=(0.35, 0.1),
               design="whip", sway=dict(WAVE, amp=5.5, phase=0.5))
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the fin runs out as a frozen S: it swings across the ribbon's plane (T, the side) as it scallops out and in
    T = lambda r, w, z, a=a: [round(r * math.cos(a) - w * math.sin(a), 6), round(r * math.sin(a) + w * math.cos(a), 6), round(z, 6)]
    fin = K.grown(f"Fin{k}", "Spine", [P(0.0, -6.0), T(10.0, 20.0, -14.0), T(30.0, 4.0, -23.0), T(12.0, -22.0, -32.0), T(32.0, -4.0, -41.0), T(14.0, 20.0, -50.0), T(4.0, 6.0, -57.0)],
                  girth=(0.45, 0.15), design="frond", sway=dict(WAVE, phase=0.05))
    keel = K.grown(f"Keel{k}", "Spine", [P(0.0, -6.5), T(8.0, 17.0, -14.5), T(26.0, 3.5, -23.5), T(10.0, -19.0, -32.5), T(28.0, -3.5, -41.5), T(11.0, 17.0, -50.0), T(3.0, 5.0, -56.5)],
                   girth=(0.3, 0.12), design="vein", sway=WAVE)
    limbs += [fin, keel]
    for t in (0.45, 0.65, 0.85):
        at, axis = K.along(fin, t)
        prisms.append({"name": f"Plate{k}_{int(t * 100)}", "spindle": f"Fin{k}", "kind": "health", "at": at,
                       "size": [0.5, 1.4, 3.5], "axis": axis})
# the pectoral vanes: a small pair behind the head, turned a quarter round from the fins (the feint's hands)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    vane = K.grown(f"Vane{k}", "Spine", [P(0.0, -5.0), P(5.0, -5.5), P(10.0, -8.5), P(12.0, -13.5)],
                   girth=(0.45, 0.12), design="spar", sway={"dir": [0, 0, 1], "amp": 1.5, "waves": 0.5})
    limbs.append(vane)
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -68.0],
               "size": [0.6, 0.6, 6.0], "axis": [0, 0, 1]})
membranes = [{"name": f"Ribbon{k}", "a": f"Fin{k}", "b": f"Keel{k}", "across": 4} for k in range(N)]

# ---- THE FOUR ELEMENT FORMS (elements.py): the Eel's own anatomy for each element (fauna-maker step 6.5) ----
# The fin scallops out twice on each face (its two crests, about 30 u out at z -22 and -41.5: its control points 2
# and 4). The base body is heavy (4,767 vertices), so every form adds little and Mass re-spaces the long scallops.
sides = [(k, a, K.find(limbs, f"Fin{k}"), K.find(limbs, f"Keel{k}"), K.find(limbs, f"Vane{k}")) for k, a in enumerate(K.angles(N))]


def flung(limb, t, out, back, lift=0.0):
    """Points from a share t down `limb` (or from a given point t), flung `out` further from the axis and `back` along
    it (and `lift` round it)."""
    p = K.along(limb, t)[0] if isinstance(t, float) else t
    r = (p[0] ** 2 + p[1] ** 2) ** 0.5
    ux, uy = p[0] / r, p[1] / r
    pts = []
    for f in (0.0, 0.3, 0.6, 1.0):
        px = p[0] + ux * out * f - uy * lift * f * f
        py = p[1] + uy * out * f + ux * lift * f * f
        pts.append([round(px, 6), round(py, 6), round(p[2] - back * f, 6)])
    return pts


def slipstream():
    """TIME, the slipstream: delight. A long streamer flies off each pectoral vane, flung wide and back across the
    ribbon's plane, and whips there. (Streamers off the fin crests filled the scallops in and read as the Clawfish,
    0.45; off the vanes, the outline gains a cross and reaches 0.55. elements.py --silhouette measures it.)"""
    add = []
    for k, a, fin, keel, vane in sides:
        add.append(K.grown(f"Stream{k}", vane["name"], flung(vane, vane["path"][-1], 28.0, 22.0), girth=(0.16, 0.03), design="whip",
                           sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the slipstream: delight. Streamers fly wide off its vanes.", "add": add}


def gaff():
    """CHARGE, the gaff: beauty with a hook in it. Each pectoral vane runs on into a long hooked fang curling forward
    beside the crystal, a pair of jaws the eel never had; the fin crests bristle outward."""
    add, change = [], {}
    for k, a, fin, keel, vane in sides:
        V = lambda r, z, a=a: K.polar(r, a - 1.5707963267948966, z)     # the vanes stand a quarter round from the fins
        add.append(K.grown(f"Fang{k}", vane["name"], [V(12.0, -13.5), V(20.0, -15.0), V(28.0, -12.0), V(33.0, -6.0), V(32.0, -0.5)],
                           girth=(1.2, 0.4), design="spar", barbs=False))
        change[fin["name"]] = {"barbs": {"count": 14, "length": [2.4, 0.8], "angle": 66.0, "sides": 1, "dir": "tangent", "flutter": 0.9,
                                         "from": 0.15, "to": 0.85}}
    return {"feeling": "the gaff: beauty with a hook. Fanged jaws curl forward.",
            "add": add, "change": change}


def anchor():
    """MASS, the anchor: old patience. A strut braces each vane out to the first scallop of the fin across from it, a
    bowed rail vaults the fin's two crests from outside, and the tail spreads into a short broad fluke standing across
    the ribbon. Nothing on it flutters; it waits. (Without the rail its outline was the body's, 0.09 from it, and as
    alike as 0.14 to the Charge form; bowed outside the crests it stands 0.54 from the Nettle.)"""
    add, change = [], {}
    for k, a, fin, keel, vane in sides:
        other = K.find(limbs, f"Fin{1 - k}")              # the vane's tip lies beside the OTHER face's first scallop
        p, q = vane["path"][-1], K.along(other, 0.15)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(3)]
        mid[2] -= 1.0
        brace = K.grown(f"Brace{k}", vane["name"], [p, mid, q], girth=(0.45, 0.35), design="rib", step=2.0)
        brace["to_limb"] = other["name"]
        add.append(brace)
        X = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)
        add.append(K.grown(f"Fluke{k}", "Spine", [[0, 0, -46.0], X(6.0, -49.0), X(14.0, -54.0), X(19.0, -61.0)], girth=(0.6, 0.3),
                           design="spar", step=2.0))
        # a bowed rail vaults each fin's two crests from outside, like the hoop of a cask (c[2] and c[4] are the crests)
        c = fin["path"]
        rail = K.grown(f"Rail{k}", fin["name"], [c[2], [(c[2][0] + c[4][0]) * 0.625, (c[2][1] + c[4][1]) * 0.625, c[3][2]], c[4]],
                       girth=(0.5, 0.4), design="rib", step=2.0)
        rail["to_limb"] = fin["name"]
        add.append(rail)
        for lim in (fin, keel):
            change[lim["name"]] = {"step": 2.2}       # the two long scallops are most of the body: rings further apart
    return {"feeling": "the anchor: old patience. Braced, hooped, fluked; nothing flutters.",
            "add": add, "change": change, "membranes": [{"name": "FlukeWeb", "a": "Fluke0", "b": "Fluke1", "across": 5}]}


def wraith():
    """SPACE, the wraith: far away. Three long threads hang from each fin, from its two crests and its trailing end,
    each leaning a different way, with wide gaps between, like weed lifted off something that sank long ago. (Flung
    far out from the crests they read as the Clawfish, 0.40; hung back and leaning, 0.54 from the Plume.)"""
    add = []
    for k, a, fin, keel, vane in sides:
        # the joint is checked against the fin's control line, so the threads leave from its control points
        c = fin["path"]
        for i, (at, out, back, lift) in enumerate(((c[6], 14.0, 16.0, 8.0), (c[4], 8.0, 20.0, 0.0), (c[2], 6.0, 20.0, -6.0))):
            add.append(K.grown(f"Drift{k}{i}", fin["name"], flung(fin, at, out, back, lift), girth=(0.12, 0.02), design="vein",
                               sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.7 + 0.45 * i}))
    return {"feeling": "the wraith: far away. Lone threads hang from its fins, wide apart.", "add": add}


SPEC = {
    "species": "Eel",
    "premise": "A Feint Eel: a long ribbon grown round its Etherion, a fin on each face the whole length, one S-wave "
               "running through it. It is for the hunt that breaks a school: the feint, then the cut.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "moray and conger eels, ribbon eels", "kept": ["the long line and full-length fin", "the S-wave"],
              "changed": ["the dorsal and anal fins are one mirrored pair round the axis"],
              "vessel": "no hull is a ribbon; the Marlin took the straight lance"},
    "spindles": [spine] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": slipstream(), "Charge": gaff(), "Mass": anchor(), "Space": wraith()},
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.6,
                   "feel": "A long body that wants to wave: build speed, then lash across the school and cut."},
}
