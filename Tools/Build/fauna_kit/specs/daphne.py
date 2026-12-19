"""The Daphne: a water flea of the HyperSea, a round clear shell that rows with two huge branched oar-arms.

THE REAL ANIMAL (Daphnia): a child draws a bean-shaped shell, two big forked arms sticking up from the front, and a
little spine behind. It ROWS: one hard stroke of the antennae, a hop, a sink, another stroke - jerky, never smooth.
THE HYPERSEA'S: (1) a bean, two forked oars, a spine. (2) a jerky hop-and-sink: pulse motion. (3) no hull is a
water flea. (4) with no up, N = 2: the two antennae already come as a pair, so they are flung out on opposite sides
(an end-on bar), each forking into two feathered rami; the bean shell is two woven valves round the axis; the
tail spine goes straight behind on the axis and carries the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -18.0]], girth=(1.6, 0.6),
               design="core", sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.4})
spine = K.grown("Spine", "Core", [[0, 0, -18.0], [0, 0, -22.0], [0, 0, -27.0], [0, 0, -31.0]], girth=(0.4, 0.1),
                design="spar", sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, prisms, membranes = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 90.0, z)          # the shell valves sit across the oars
    # the shell: two ribs per valve, bowed out to a bean and back to the axis
    fore = K.grown(f"Valve{k}", "Core", [Q(1.2, -2.5), Q(7.0, -4.5), Q(9.5, -10.0), Q(7.5, -15.5), Q(1.4, -17.5)],
                   girth=(0.6, 0.3), design="rib", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    hind = K.grown(f"Rim{k}", "Core", [Q(1.2, -3.0), Q(5.0, -5.5), Q(6.5, -10.5), Q(5.0, -14.5), Q(1.2, -17.0)],
                   girth=(0.5, 0.25), design="rib", sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
    limbs += [fore, hind]
    membranes.append({"name": f"Shell{k}", "a": fore["name"], "b": hind["name"], "across": 6})
    # the great oar: out from beside the crystal, flung wide, the stroke sweeping it back
    oar = K.grown(f"Oar{k}", "Core", [P(1.4, -2.0), P(9.0, -2.5), P(17.0, -5.0), P(22.0, -8.0)], girth=(0.8, 0.4),
                  design="spar", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 0.5})
    limbs.append(oar)
    # two rami fork from its end, feathered with setae
    for j, (dr, dz) in enumerate([(14.0, 3.0), (11.0, -11.0)]):
        ram = K.grown(f"Ramus{k}_{j}", oar["name"],
                      [P(22.0, -8.0), P(22.0 + dr * 0.4, -8.0 + dz * 0.3 - 1.5), P(22.0 + dr * 0.8, -8.0 + dz * 0.75 - 2.0),
                       P(22.0 + dr, -8.0 + dz - 4.0)],
                      girth=(0.5, 0.12), design="rachis", strands=2, section=2, step=1.4,
                      barbs={"count": 8, "length": [3.0, 1.0], "angle": 60.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.6},
                      sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.6, "phase": 0.4 * j})
        limbs.append(ram)
        at, axis = K.along(ram, 0.6)
        prisms.append({"name": f"Seta{k}_{j}", "spindle": ram["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.4, 3.0], "axis": axis})
    at, axis = K.along(fore, 0.55)
    prisms.append({"name": f"Carapace{k}", "spindle": fore["name"], "kind": "health", "at": at, "size": [0.5, 2.0, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Spine", "kind": "danger", "role": "stinger", "at": [0, 0, -34.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Daphne's own anatomy for each element ----
oars = [K.find(limbs, f"Oar{k}") for k in range(N)]
rami = [[K.find(limbs, f"Ramus{k}_{j}") for j in range(2)] for k in range(N)]
valves = [K.find(limbs, f"Valve{k}") for k in range(N)]
RIGHT = 1.5707963267948966


def off(base, a, out, across, back):
    """A point from `base`: `out` along the oar's way, `across` the oars' plane (the same turn on both twins), `back` in z."""
    o, n = K.polar(1.0, a, 0.0), K.polar(1.0, a + RIGHT, 0.0)
    return [round(base[0] + o[0] * out + n[0] * across, 6), round(base[1] + o[1] * out + n[1] * across, 6), round(base[2] - back, 6)]


def outward(base, d, back):
    """A point `d` further out from the axis than `base`, on the same bearing, `back` in z."""
    r = (base[0] ** 2 + base[1] ** 2) ** 0.5
    return [round(base[0] * (r + d) / r, 6), round(base[1] * (r + d) / r, 6), round(base[2] - back, 6)]


def hop():
    """TIME, the hop: glee. A streamer flies back from the upper ramus of each oar, writing every stroke."""
    add = []
    for k, a in enumerate(K.angles(N)):
        w = rami[k][0]["path"][-1]
        add.append(K.grown(f"Stream{k}", rami[k][0]["name"], [w, off(w, a, 2.0, 0.0, 6.5), off(w, a, 3.5, 0.0, 13.5), off(w, a, 4.5, 0.0, 20.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.0}))
    return {"feeling": "the hop: glee. Every stroke flings two streamers behind it.", "add": add}


def helmet():
    """CHARGE, the helmet: as a real water flea grows a spined helmet when hunted, each valve throws out one great
    spike, swept back, thorns along it."""
    add = []
    for k, a in enumerate(K.angles(N)):
        w = K.along(valves[k], 0.3)[0]
        add.append(K.grown(f"Helm{k}", valves[k]["name"], [w, outward(w, 6.0, 1.0), outward(w, 12.0, 3.0), outward(w, 17.0, 6.0), outward(w, 20.0, 10.0)],
                           girth=(0.5, 0.06), design="spar",
                           barbs={"count": 6, "length": [2.0, 0.6], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.2}))
    return {"feeling": "the helmet: lovely and armed. Each valve throws out one great spike.", "add": add}


def keel():
    """MASS, the keel: braces lock each oar to its valve, and each oar's elbow spreads a short broad paddle."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        p, q = K.along(oars[k], 0.45)[0], K.along(valves[k], 0.45)[0]
        brace = K.grown(f"Brace{k}", oars[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
        brace["to_limb"] = valves[k]["name"]
        add.append(brace)
        w = K.along(oars[k], 0.7)[0]
        add.append(K.grown(f"PadA{k}", oars[k]["name"], [w, off(w, a, 0.5, 5.0, 3.0), off(w, a, 1.0, 12.0, 7.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"PadB{k}", oars[k]["name"], [w, off(w, a, 0.5, -5.0, 3.0), off(w, a, 1.0, -12.0, 7.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Paddle{k}", "a": f"PadA{k}", "b": f"PadB{k}", "across": 5})
    return {"feeling": "the keel: old calm. Braced oars with broad paddles; it rows, unhurried.", "add": add, "membranes": webs}


def mote():
    """SPACE, the mote: threads hang from the outer half of each ramus and drift off across its plane, gaps between."""
    add = []
    for k, a in enumerate(K.angles(N)):
        for j in range(2):
            for i, (t, across, back) in enumerate(((0.7, 12.0, 4.0), (1.0, 16.0, 5.0))):
                w = K.along(rami[k][j], t)[0] if t < 1.0 else rami[k][j]["path"][-1]
                side = 1.0 if j == 0 else -1.0
                add.append(K.grown(f"Thread{k}{j}{i}", rami[k][j]["name"], [w, off(w, a, 1.0, side * across * 0.5, back * 0.4), off(w, a, 2.0, side * across, back)],
                                   girth=(0.12, 0.02), design="vein", sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.3, "pow": 1.2, "phase": 0.7 * i + 0.4 * j}))
    return {"feeling": "the mote: solitude. A speck in the vast, threads drifting from its oars.", "add": add}


SPEC = {
    "species": "Daphne",
    "premise": "A Daphne: a water flea grown round its Etherion, a clear bean of a shell and two enormous forked oars "
               "that row it in hops. It is for the jerky, hopping life of the very small.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Daphnia (water flea)", "kept": ["the bean shell", "two big branched antennae", "the hop-and-sink stroke",
                                                    "the tail spine"],
              "changed": ["the oars flung to opposite sides round the axis: no up", "the spine carries a sting"],
              "vessel": "no hull is a water flea"},
    "spindles": [core] + limbs + [spine],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": hop(), "Charge": helmet(), "Mass": keel(), "Space": mote()},
    "possession": {"top_speed": 22.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 2.0, "glide": 0.45, "glide_turn": 10.0},
                   "feel": "Hop, sink, hop: every stroke of the great oars throws it forward, then it drifts and turns."},
}
