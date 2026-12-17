"""Lion's mane jellyfish (Giant: 20 to 30 crystals): a wide scalloped dome, a ragged mane of frilled oral arms under
it, and eight clusters of fine tentacles trailing several bell-widths behind.

THE REAL ANIMAL: Cyanea capillata, the largest known jellyfish: a broad, flattened bell cut into eight lobes, four
much-folded oral arms (the "mane") hanging from its centre, and eight clusters of very long, fine tentacles under
the margin that can trail tens of metres behind the biggest bells (from memory, not looked up: Russell 1970, The
Medusae of the British Isles II). A child draws: a wide dome, a ragged mane under it, a huge curtain of long hair.
THE HYPERSEA'S: one member a crystal, 30 at its top: the crown (the dome's top), four lobe members ringing it (each
two scallops: eight lobes), the mane on the axis close behind the crown, and eight tentacle clusters of three
reaches, one hung under each lobe and curving away behind. There is no up, so the curtain hangs behind the bell,
the way it trails when the animal swims.

WHAT WITHERS: the tentacle clusters shorten from their tips, round and round, opposite clusters first (30 -> 6);
then the lobes, then the mane; the crown is the last. At 20 it is a dome with a mane and a curtain of eight
clusters two or one reaches long; at 11 a dome with its mane and five stubs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

S = 4.0                    # a Giant's member scale (chosen): about two thirds of a cell from the crown to the tentacle tips
MANE = 1.3                 # the mane over a member: a big ragged mass under the dome (chosen)
LOBES = 4                  # members round the crown; each carries two scallops (parts/lionsmane_lobe.py): eight lobes
LOBE_AT = [22.5 + 90.0 * j for j in range(LOBES)]      # between the crown's canal staves
LOBE_FLARE = 50.0          # degrees out from straight back: the bell margin flares wide (chosen)
LOBE_IN = 0.92             # the lobe's crystal sits this share of the way out to the crown's rim, inside its skin
REACHES = 3
TENT_TAPER = 0.94          # each reach of a cluster is this share of the one before: fine at the tip
SCALLOP = 13.0             # where a cluster hangs: the middle of a scallop, out from the lobe's own axis (scale 1)
SCALLOP_Z = -18.0
TENT_TILT = [9.0, 1.0, -3.0]      # degrees out from straight back, by reach: the curtain flares a little, then hangs and gathers
TENT_SPIN = 9.0            # degrees each reach winds round the axis: the curtain twists a little as it trails
ROUND = [0, 4, 2, 6, 1, 5, 3, 7]


def _order():
    """Every member but the crown, in the order it withers (first to go first)."""
    o = [f"t{k}_{i}" for i in (3, 2, 1) for k in ROUND]          # 30 -> 6: the clusters shorten from their tips
    o += ["lobe1", "lobe3", "lobe2", "lobe0", "mane"]             # 6 -> 1: the rim, then the mane; the crown last
    return o


ORDER = _order()
assert len(ORDER) == 29 and len(set(ORDER)) == 29

# How it moves (science). A jellyfish swims by bell pulses: the ring (coronal) muscle of the subumbrella squeezes the
# bell, the lobed margin folds in and water is pushed out behind; the jelly springs the bell open again. Villanueva
# and Priya (2014) measured Cyanea capillata in situ (a bell about 50 cm across): a cycle of 5.4 s, 0.19 Hz;
# contraction about 2 s, a 1 s coast, relaxation about 2.4 s (so the squeeze is 0.37 of the cycle); the margin
# segments turn the most (the circular muscle's segment by 42 degrees on contraction). Our numbers (chosen, not
# measured): the crown squeezes to 0.9 of its width, the lobes to 0.8 and fold in by 0.3 rad, the rim a twentieth
# of a cycle after the crown; the mane follows a tenth of a cycle later; each pulse sends a wave down every
# tentacle cluster: its reaches swing by 0.06, 0.10 and 0.14 rad, each a quarter cycle or so after the one ahead.
MOTION = {"kind": "pulse", "frequency_hz": 0.19, "squeeze_share": 0.37,
          "bell": {"chain": "bell", "crown": [1.0, 0.9], "lobes": [1.0, 0.8], "lobe_fold_rad": 0.3, "lobe_lag": 0.05,
                   "formula": "crown and lobes scaled across by r(phase), r falling over the first 0.37 of the cycle; each lobe also tilts in about its tangent by 0.3 cos(2 pi x)"},
          "mane": {"sq": [1.0, 0.92], "lag": 0.1},
          "tentacles": {"chains": "cluster*", "tilts": [0.06, 0.1, 0.14], "lag_cycles": 0.2,
                        "formula": "reach i turns about the cluster's hinge by tilts[i] cos(2 pi x_i); the root reach starts 0.2 cycles after the bell; each next reach's crystal rides the tail of the one before (its a and lag solved joint by joint), so the wave runs to the tips with a lag and the reaches never part"},
          "source": "Villanueva and Priya 2014, Cyanea capillata bell kinematics analysis through corrected in situ imaging and modeling using strategic discretization techniques, PLoS ONE 9(12): e115220"}

COLONY = {"name": "Lion's mane jellyfish", "tier": "Giant", "crystals": (20, 30), "hurt_to": 10, "symmetry": 2, "becomes": "siphonophore",
          "premise": "The largest jellyfish: a wide scalloped dome, a ragged mane of frilled arms, and a curtain of fine stinging hair trailing several bell-widths behind.",
          "science": "Cyanea capillata: an eight-lobed bell, four folded oral arms, eight clusters of long fine tentacles; it swims by bell pulses, rowing with its flexible margin.",
          "motion": MOTION}


def _rot(v, axis, deg):
    """v turned by deg about the unit axis (Rodrigues)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    d = sum(v[i] * axis[i] for i in range(3))
    x = CO._cross(axis, v)
    return tuple(v[i] * c + x[i] * s + axis[i] * d * (1 - c) for i in range(3))


def _local(st, pt):
    """A point of a station's member (its own frame, scale 1) in the colony's frame."""
    m = CO.quat_matrix(st["q"])
    return [st["p"][i] + sum(m[i][j] * pt[j] for j in range(3)) * st["s"] for i in range(3)]


def layout(c):
    have = set(ORDER[29 - (c - 1):]) if c > 1 else set()
    crown = {"id": "crown", "part": "lionsmane_crown", "role": "head", "p": [0.0, 0.0, 0.0], "q": [0.0, 0.0, 0.0, 1.0], "s": S,
             "chain": "bell", "u": 0.0}
    out = [crown]
    if "mane" in have:
        out += [st for st in CO.chain([("crown", "lionsmane_crown", "head", S), ("mane", "lionsmane_mane", "body", S * MANE)], name="mane") if st["id"] == "mane"]
    rim_r, rim_z = 28.0, -13.0
    lobes = {}
    for j, at in enumerate(LOBE_AT):
        a = math.radians(at)
        rad = (math.cos(a), math.sin(a), 0.0)
        tan = (-math.sin(a), math.cos(a), 0.0)
        t = math.radians(LOBE_FLARE)
        back = (rad[0] * math.sin(t), rad[1] * math.sin(t), -math.cos(t))
        p = [rad[0] * rim_r * LOBE_IN * S, rad[1] * rim_r * LOBE_IN * S, rim_z * LOBE_IN * S]
        st = {"id": f"lobe{j}", "part": "lionsmane_lobe", "role": "body", "p": [round(v, 2) for v in p],
              "q": CO.quat_facing([-v for v in back], tan), "s": S, "chain": "bell", "u": round((j + 1) / LOBES, 4)}
        lobes[j] = (st, rad, tan)
        if st["id"] in have:
            out.append(st)
    for j in range(LOBES):
        lst, rad0, tan0 = lobes[j]
        for m in (0, 1):
            k = 2 * j + m
            n = sum(1 for i in range(1, REACHES + 1) if f"t{k}_{i}" in have)
            if not n:
                continue
            x = SCALLOP if m == 0 else -SCALLOP
            start = _local(lst, (x, 0.0, SCALLOP_Z))
            # the cluster's own outward way: from the axis to where it hangs
            r = math.hypot(start[0], start[1]) or 1.0
            out_dir = (start[0] / r, start[1] / r, 0.0)

            def back(i, out_dir=out_dir):
                o = _rot(out_dir, (0.0, 0.0, 1.0), TENT_SPIN * i)
                tt = math.radians(TENT_TILT[min(i, len(TENT_TILT) - 1)])
                return (o[0] * math.sin(tt), o[1] * math.sin(tt), -math.cos(tt))
            items = [(f"t{k}_{i}", "lionsmane_tent", "tail" if i == n else "limb", round(S * TENT_TAPER ** (i - 1), 4)) for i in range(1, n + 1)]
            out += CO.chain(items, start=start, back=back, side=out_dir, name=f"cluster{k}", first_at_start=False)
    return out


def motion(c, sts):
    """Each station's share of the pulse (colony.MOTION_FORMULA): the crown and the lobes squeeze together, the lobes
    folding in about their tangent; the mane a beat later; a wave runs down every tentacle cluster with a lag."""
    out, M, clusters = {}, MOTION, {}
    tent = M["tentacles"]
    for st in sts:
        if st["id"] == "crown":
            out["crown"] = {"sq": tuple(M["bell"]["crown"]), "lag": 0.0}
        elif st["id"].startswith("lobe"):
            m = CO.quat_matrix(st["q"])
            hinge = (m[0][0], m[1][0], m[2][0])          # the lobe's own x: the bell's tangent there
            out[st["id"]] = {"sq": tuple(M["bell"]["lobes"]), "lag": M["bell"]["lobe_lag"], "tilt": M["bell"]["lobe_fold_rad"], "hinge": hinge}
        elif st["id"] == "mane":
            out["mane"] = {"sq": tuple(M["mane"]["sq"]), "lag": M["mane"]["lag"]}
        elif st["chain"].startswith("cluster"):
            clusters.setdefault(st["chain"], []).append(st)
    # a cluster is a chain of rigid reaches, so its wave is built joint by joint: each reach turns about the cluster's
    # own hinge by tilt_i cos(2 pi x_i), and the next reach's crystal follows the tail exactly: a_i sin(X_i) =
    # a_(i-1) sin(X_(i-1)) - tilt_(i-1) L_(i-1) cos(X_(i-1)), which is one sinusoid: its amplitude and phase give a_i and lag_i
    rear = CO.load_part("lionsmane_tent")["rear"]
    for name, ch in clusters.items():
        ch.sort(key=lambda st: int(st["id"].split("_")[1]))
        m = CO.quat_matrix(ch[0]["q"])
        across, hinge = (m[0][0], m[1][0], m[2][0]), (m[0][1], m[1][1], m[2][1])
        a, lag = 0.0, tent["lag_cycles"]
        for i, st in enumerate(ch):
            idx = int(st["id"].split("_")[1])
            if i:
                prev = ch[i - 1]
                pt = tent["tilts"][int(prev["id"].split("_")[1]) - 1]
                b = pt * rear * prev["s"]
                amp, delta = math.hypot(a, b), math.atan2(b, a)
                a, lag = amp, lag + delta / (2 * math.pi)
            out[st["id"]] = {"a": tuple(v * a for v in across), "lag": round(lag, 4), "tilt": tent["tilts"][idx - 1], "hinge": hinge}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Charge", "Ruby")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "lionsmane_crown"}, "Mass", "Gold"),   # the bell's thick crown
    ({"part": "lionsmane_mane"}, "Space", "Ruby"),   # the oral-arm mane: a curtain, Space
    ({"part": "lionsmane_lobe"}, "Space", "Gold"),   # the bell's lobes: a dome, Space
    ({"part": "lionsmane_tent"}, "Charge", "Ruby"),  # the tentacle curtain: the sting
]
