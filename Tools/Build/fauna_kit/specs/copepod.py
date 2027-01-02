"""Copepod: a teardrop drifter of the HyperSea held between two enormous sideways feelers; it escapes in jumps.

THE REAL ANIMAL (Calanus): a child draws a teardrop and two huge feelers held straight out sideways like a
tightrope walker's pole. It hangs still, then JUMPS: a burst of kicks fires it forward many body lengths.
THE HYPERSEA'S: (1) a teardrop, a crossbar of feelers, a little forked tail. (2) hang, then explosive jump (pulse
motion with a huge kick). (3) no hull is a teardrop with a pole. (4) with no up, N=2: the two feelers ARE the
mirror pair, held from the drop's widest point, flung out to radius ~45,
bowed a little forward and twisted ~12 deg across the body's plane (a pole held in a slight screw, unlike any swept wing); the teardrop is two bulging ribs with a membrane each,
and the furca is a pair of short vanes beside the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
# the feeler's way out: (radius, z, turn across the body's plane). Held from the drop's widest point, bowed a little
# FORWARD and twisted ~12 deg like a tightrope pole in a slight screw: end-on the crossbar is a shallow Z and from the
# side a forward bow, never the flat swept line of a wing.
FEEL = [(0.0, -9.0, 0.0), (14.0, -8.0, 2.0), (26.0, -6.5, 4.5), (37.0, -4.5, 7.5), (45.0, -2.0, 10.0)]

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -18.0]], girth=(1.6, 0.5),
               design="core", sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.4})
tail = K.grown("Tail", "Core", [[0, 0, -18.0], [0, 0, -22.0], [0, 0, -26.0], [0, 0, -29.0]], girth=(0.4, 0.12),
               design="spar", sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.8})
limbs, prisms, membranes = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the teardrop: a fat rib bulging out at the front and closing to the tail, and an inner rib to weave against
    rib = K.grown(f"Rib{k}", "Core", [P(1.2, -2.5), P(6.5, -4.5), P(7.5, -9.0), P(5.0, -14.0), P(1.6, -18.0)],
                  girth=(0.8, 0.3), design="spar", sway={"dir": "radial", "amp": 0.6, "waves": 0.5})
    inner = K.grown(f"Inner{k}", "Core", [P(1.0, -3.0), P(3.5, -5.0), P(4.0, -9.0), P(2.8, -13.0), P(1.0, -17.0)],
                    girth=(0.6, 0.25), design="spar", sway={"dir": "radial", "amp": 0.4, "waves": 0.5})
    membranes.append({"name": f"Drop{k}", "a": f"Inner{k}", "b": f"Rib{k}", "across": 6})
    # the feeler: from beside the crystal straight out sideways, enormous, bowed a little ahead and twisted (FEEL)
    feel = K.grown(f"Feeler{k}", "Core", [[P(r, z)[c] + K.polar(t, a + 1.5707963267948966, 0.0)[c] for c in range(3)] for r, z, t in FEEL],
                   girth=(0.5, 0.12), design="rachis", strands=2, section=2, step=1.6,
                   barbs={"count": 9, "length": [2.0, 0.8], "angle": 70.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.4},
                   sway={"dir": [0, 0, 1], "amp": 2.0, "waves": 0.6, "phase": 0.0})
    # the furca: a short forked vane beside the tail
    furca = K.grown(f"Furca{k}", "Core", [P(0.6, -17.5), P(2.5, -22.0), P(4.5, -28.0), P(5.2, -31.0)],
                    girth=(0.5, 0.15), design="frond", sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
    limbs += [rib, inner, feel, furca]
    at, axis = K.along(feel, 0.8)
    prisms.append({"name": f"Tip{k}", "spindle": feel["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
    at, axis = K.along(rib, 0.45)
    prisms.append({"name": f"Shell{k}", "spindle": rib["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Copepod's own anatomy for each element ----
feelers = [K.find(limbs, f"Feeler{k}") for k in range(N)]
ribs = [K.find(limbs, f"Rib{k}") for k in range(N)]
RIGHT = 1.5707963267948966


def off(base, a, out, across, back):
    """A point from `base`: `out` along the feeler's way, `across` the body's plane (the same turn on both twins), `back` in z."""
    o, n = K.polar(1.0, a, 0.0), K.polar(1.0, a + RIGHT, 0.0)
    return [round(base[0] + o[0] * out + n[0] * across, 6), round(base[1] + o[1] * out + n[1] * across, 6), round(base[2] - back, 6)]


def skip():
    """TIME, the skip: glee. A streamer flies back from each feeler tip, writing the jump behind it."""
    add = []
    for k, a in enumerate(K.angles(N)):
        w = feelers[k]["path"][-1]
        add.append(K.grown(f"Stream{k}", feelers[k]["name"], [w, off(w, a, 2.0, 0.0, 6.0), off(w, a, 3.5, 0.0, 13.0), off(w, a, 4.5, 0.0, 20.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the skip: glee. One jump and two streamers write where it was.", "add": add}


def pike():
    """CHARGE, the pike: from the middle of each feeler a great hooked spur stands across the pole and hooks back,
    thorns along it; end-on it is a cross of blades."""
    add = []
    for k, a in enumerate(K.angles(N)):
        w = K.along(feelers[k], 0.55)[0]
        add.append(K.grown(f"Spur{k}", feelers[k]["name"], [w, off(w, a, 1.5, 6.0, 1.0), off(w, a, 3.5, 12.0, 2.5), off(w, a, 5.0, 17.0, 5.0), off(w, a, 5.0, 20.0, 9.0)],
                           girth=(0.45, 0.06), design="spar",
                           barbs={"count": 6, "length": [2.0, 0.6], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2}))
    return {"feeling": "the pike: lovely and sharp. Hooked spurs stand across its pole.", "add": add}


def ballast():
    """MASS, the ballast: braces lock each feeler to the shell, and a short broad fan stands across the drop."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        p, q = K.along(feelers[k], 0.3)[0], K.along(ribs[k], 0.4)[0]
        brace = K.grown(f"Brace{k}", feelers[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        brace["to_limb"] = ribs[k]["name"]
        add.append(brace)
        w = K.along(ribs[k], 0.4)[0]
        add.append(K.grown(f"FanA{k}", ribs[k]["name"], [w, off(w, a, 1.0, 5.0, 0.5), off(w, a, 2.0, 9.0, 1.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", ribs[k]["name"], [w, off(w, a, 0.5, 4.0, 4.0), off(w, a, 1.0, 7.0, 8.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Keel{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 5})
    return {"feeling": "the ballast: calm weight. Braced pole, keel fans; it does not startle.", "add": add, "membranes": webs}


def mote():
    """SPACE, the mote: threads hang from the outer half of each feeler and drift off across its plane, gaps between."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for i, (t, across, back) in enumerate(((0.6, 11.0, 6.0), (0.8, 15.0, 8.0), (1.0, 18.0, 10.0))):
            w = K.along(feelers[k], t)[0] if t < 1.0 else feelers[k]["path"][-1]
            add.append(K.grown(f"Thread{k}{i}", feelers[k]["name"], [w, off(w, a, 0.5, across * 0.5, back * 0.4), off(w, a, 1.0, across, back)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.7 * i}))
    return {"feeling": "the mote: solitude. A speck in the vast, threads drifting from its pole.", "add": add}


K.stout_all(["Feeler#", "Furca#"], limbs, membranes, N, (1.0, 0.7), every=6.0)          # wide enough to see in the game
SPEC = {
    "species": "Copepod",
    "premise": "A teardrop drifter grown round its Etherion, balanced between two enormous feathered feelers held out "
               "sideways. It is for the startle: a still speck that vanishes in one explosive jump.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Copepoda (Calanus)", "kept": ["the teardrop body", "the enormous sideways first feelers",
                                                     "the forked furca", "the escape jump"],
              "changed": ["the furca is a mirrored pair of vanes beside a sting", "the teardrop is woven in two mirrored halves"],
              "vessel": "no hull is a teardrop on a crossbar"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": skip(), "Charge": pike(), "Mass": ballast(), "Space": mote()},
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 2.6, "glide": 0.4, "glide_turn": 10.0},
                   "feel": "Hangs, then JUMPS: each pulse fires it far ahead and it turns in the drift between kicks."},
}
