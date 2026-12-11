"""The Coral Dart: a celestial reef grazer. A short blunt bolt with two fanned side fins and a deep forked tail.

THE REAL ANIMAL (a reef damsel / chromis): a child draws an oval, two little fan fins and a V of a tail. It hangs
still over the reef, then shoots off in short straight bursts, stops dead and nibbles.
THE HYPERSEA'S, the four questions:
1. Child's drawing: a blunt bolt, two fans at the shoulder, a forked V tail.
2. Motion: a kick-glide burst: dead straight, stop, dart again (a pulse motion, short period).
3. The vessel: no hull is a small reef fish; the Sparrow is a delta, so the Dart keeps notches (its fork) open.
4. No up: the body is two-fold. The pair of pectoral fans are already a mirrored pair; the tail's fork, which is the
   signature, becomes TWO forks, one each side, so seen from either face it is a V and from behind an X. The bolt
   itself sits on the axis. Plan: a "forked bolt" - a stubby core, webbed fans and webbed fork lobes, no long limbs.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

core = K.grown("Bolt", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(1.6, 0.5), design="core")
limbs, membranes, prisms = [], [], []
flick = {"dir": "radial", "amp": 1.6, "waves": 0.6}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    # the pectoral fan: a short leading ray and a hind ray, webbed
    fa = K.grown(f"FanRay{k}", None, [P(1.2, -2.6), P(5.0, -3.4), P(9.5, -5.5), P(12.0, -8.5)], girth=(0.6, 0.18),
                 design="spar", sway=flick)
    fb = K.grown(f"FanHem{k}", f"FanRay{k}", [P(2.2, -3.4), P(4.5, -8.0), P(8.5, -9.4), P(12.0, -8.5)], girth=(0.4, 0.12),
                 design="vein", sway=dict(flick, phase=0.6))
    # the fork: an outer lobe swept wide, an inner lobe, a web between, a deep notch left open between the two sides
    lo = K.grown(f"ForkOut{k}", f"ForkIn{k}", [P(1.8, -18.0), P(5.0, -21.5), P(8.0, -26.0), P(10.5, -32.0), P(11.0, -36.0)],
                 girth=(0.6, 0.15), design="spar", sway={"dir": "radial", "amp": 2.4, "waves": 0.8})
    li = K.grown(f"ForkIn{k}", "Bolt", [P(0.8, -16.0), P(2.5, -20.0), P(4.0, -24.5), P(5.5, -27.5)], girth=(0.4, 0.12),
                 design="vein", sway={"dir": "radial", "amp": 1.8, "waves": 0.8, "phase": 0.4})
    limbs += [fa, fb, li, lo]
    membranes.append({"name": f"FanWeb{k}", "a": f"FanRay{k}", "b": f"FanHem{k}", "across": 5})
    membranes.append({"name": f"ForkWeb{k}", "a": f"ForkOut{k}", "b": f"ForkIn{k}", "across": 5})
    at, axis = K.along(fa, 0.75)
    prisms.append({"name": f"Scale{k}", "spindle": f"FanRay{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.6], "axis": axis})
    at, axis = K.along(li, 0.7)
    prisms.append({"name": f"Plate{k}", "spindle": f"ForkIn{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 2.8], "axis": axis})
    at, axis = K.along(core, 0.7)
    prisms.append({"name": f"Flank{k}", "spindle": "Bolt", "kind": "health", "at": [at[0] + K.polar(1.6, a, 0)[0], at[1] + K.polar(1.6, a, 0)[1], at[2]],
                   "size": [0.5, 1.6, 3.0], "axis": [0, 0, 1]})
    # a sting at the tip of each outer lobe (copies round the axis)
    prisms.append({"name": f"Sting{k}", "spindle": f"ForkOut{k}", "kind": "danger", "role": "stinger",
                   "at": P(11.0, -37.5), "size": [0.5, 0.5, 4.5], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Dart's own anatomy for each element (fauna-maker step 6.5) ----
# Lunge body (law L11): no limb may carry three children, so everything hangs from the fan rays, the fan hems and the
# inner fork lobes, never from the Bolt (it already carries both inner lobes) or an outer lobe (the stings ride them).
fans = [(k, a, K.find(limbs, f"FanRay{k}"), K.find(limbs, f"FanHem{k}"), K.find(limbs, f"ForkIn{k}")) for k, a in enumerate(K.angles(N))]
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def burst():
    """TIME, the burst: glee. A streamer flies from each fan tip, flung wide and back, the wake of the last dart."""
    add = []
    for k, a, ray, hem, fin in fans:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Stream{k}", hem["name"], [P(12.0, -8.5), P(18.0, -11.0), P(24.5, -16.0), P(29.0, -23.0), P(31.0, -30.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
        add.append(K.grown(f"Flick{k}", fin["name"], [P(5.5, -27.5), P(12.0, -27.0), P(18.0, -29.0), P(22.0, -33.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.0, "pow": 1.3, "phase": 1.6}))
    return {"feeling": "the burst: glee. Fan streamers fling wide behind each sudden dart.", "add": add}


def needle():
    """CHARGE, the needle: a bright small thing you should not touch. Each fan ray runs on into a hooked spur swept
    out and forward, the fork lobes bristle backward and the fan hems forward."""
    add, change = [], {}
    for k, a, ray, hem, fin in fans:
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Spur{k}", ray["name"], [P(12.0, -8.5), P(18.0, -9.5), P(25.0, -8.0), P(30.0, -4.5), P(31.5, -1.0)],
                           girth=(0.45, 0.05), design="spar", barbs=False))
        change[hem["name"]] = {"barbs": {"count": 8, "length": [2.2, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.9}}
        change[f"ForkOut{k}"] = {"barbs": {"count": 10, "length": [2.0, 0.6], "angle": 64.0, "sides": 1, "dir": out_of(a), "flutter": 0.9}}
    return {"feeling": "the needle: bright and wicked. Spurred fans, a bristling fork.",
            "add": add, "change": change}


def bulwark():
    """MASS, the bulwark: calm weight. A strut braces each fan to its fork, and a short broad keel stands across the
    flat fish in the other plane: it hangs over the reef and is not moved. (A board in the fans' own plane widened
    the wing and read as the Ray, 0.40; across it, 0.53 from the Nettle. elements.py --silhouette measures it.)"""
    add, webs = [], []
    for k, a, ray, hem, fin in fans:
        p = K.along(hem, 0.85)[0]
        q = K.along(fin, 0.6)[0]
        mid = [(p[c] + q[c]) / 2 + out_of(a)[c] * 1.5 for c in range(3)]
        brace = K.grown(f"Brace{k}", hem["name"], [p, mid, q], girth=(0.4, 0.3), design="rib", step=2.0)
        brace["to_limb"] = fin["name"]
        add.append(brace)
        # the board stands in the OTHER plane, a keel across the flat fish: broad, short, nothing fluttering
        R = lambda r, z, a=a: K.polar(r, a + 1.5707963267948966, z)
        p0, h0 = K.along(ray, 0.05)[0], K.along(hem, 0.08)[0]
        add.append(K.grown(f"BoardA{k}", ray["name"], [p0, R(6.0, -2.5), R(13.0, -4.0), R(12.0, -1.0)],
                           girth=(0.55, 0.35), design="spar", step=2.0))
        add.append(K.grown(f"BoardB{k}", hem["name"], [h0, R(6.0, -9.0), R(12.0, -13.5), R(13.0, -21.0)],
                           girth=(0.55, 0.35), design="spar", step=2.0))
        webs.append({"name": f"Board{k}", "a": f"BoardA{k}", "b": f"BoardB{k}", "across": 4})
    return {"feeling": "the bulwark: calm weight. Braced fork, a broad keel across it.",
            "add": add, "membranes": webs}


def mote():
    """SPACE, the drift: solitude. Thin threads hang from the fan tips and the inner fork lobes, drifting out and
    apart with wide gaps, as if the reef it left were far away."""
    add = []
    for k, a, ray, hem, fin in fans:
        P = lambda r, z, a=a: K.polar(r, a, z)
        # each thread fans off its own plane a little (0.5 rad at its end), the middle one the other way: gaps open
        for i, (limb, t, dr, drop, tw) in enumerate(((ray, 0.95, 16.0, 14.4, 0.5), (hem, 0.6, 22.4, 17.6, -0.5), (fin, 0.95, 25.6, 4.8, 0.5))):
            r, z = K.rz(K.along(limb, t)[0])
            D = lambda r, z, s, a=a, tw=tw: K.polar(r, a + tw * s, z)
            add.append(K.grown(f"Drift{k}{i}", limb["name"], [P(r, z), D(r + dr * 0.4, z - drop * 0.3, 0.3), D(r + dr * 0.75, z - drop * 0.65, 0.7), D(r + dr, z - drop, 1.0)],
                               girth=(0.12, 0.02), design="vein",
                               sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.7 + 0.5 * i}))
    return {"feeling": "the drift: solitude. Lone threads drift from fan and fork, far apart.", "add": add}


SPEC = {
    "species": "Dart",
    "premise": "A small reef grazer grown round its Etherion: a blunt bolt, two fanned fins and a deep twin fork. It is "
               "for the joy of the sudden burst: hang, dart, stop dead, nibble.",
    # the fans are their own roots at the crystal and each web hangs from its own ray, so no limb carries three
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "reef damselfish, chromis", "kept": ["the forked tail", "the fanned pectorals", "the burst-and-stop swim"],
              "changed": ["the fork is twinned: one each face, a V from the side and an X from behind"],
              "vessel": "no hull is a reef fish; the fork keeps its notch so it does not read as the Sparrow delta"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": burst(), "Charge": needle(), "Mass": bulwark(), "Space": mote()},
    "possession": {"top_speed": 28.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0, "speed_ease": 3.5,
                   "motion": {"kind": "pulse", "period": 1.0, "kick": 2.0, "glide": 0.4, "glide_turn": 10.0},
                   "feel": "Short straight bursts: it kicks, stops almost dead, and turns on the spot between darts."},
}
