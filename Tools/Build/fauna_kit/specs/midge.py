"""Ripple Midge: a jittery hovering gnat-cloud, a puff of short sprigs round a small heart that never holds still.

THE REAL ANIMAL (a swarm of midges): a child draws a fuzzy ball of dots over water, buzzing in place.
THE HYPERSEA'S: (1) shapes: a small heart, a wide ring of forked sprigs, a puff. (2) motion: a fast shiver, darting
in short kicks and hanging. (3) no vessel is a gnat cloud. (4) no up: the cloud is round already; five arms splay out
from a short core, each forking into two sprigs fanned forward and back, so the body is a wide open starburst disc.
PLAN: A FORKED STARBURST. Short spokes from the core, each ending in a Y of two splayed sprigs with a small web in the
fork: a flat wide cloud, not a bell, not edges, not a cup.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -8.0], [0, 0, -13.0], [0, 0, -19.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.6})
limbs, membranes, prisms = [], [], []
shiver = {"dir": "radial", "amp": 1.6, "waves": 2.2}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
    spoke = K.grown(f"Spoke{k}", "Core", [P(1.0, -3.0), P(5.0, -2.5), P(9.0, -4.0), P(13.0, -4.5)], girth=(0.55, 0.25),
                    design="spar", sway=shiver)
    sa = K.grown(f"Sprig{k}A", f"Spoke{k}", [P(13.0, -4.5), Q(17.0, 0.12, -2.5), Q(21.0, 0.25, -1.5), Q(24.0, 0.36, -2.5)],
                 girth=(0.35, 0.1), design="frond", sway=dict(shiver, phase=0.2))
    sb = K.grown(f"Sprig{k}B", f"Spoke{k}", [P(13.0, -4.5), Q(17.0, -0.12, -7.0), Q(21.0, -0.25, -9.5), Q(23.0, -0.36, -12.5)],
                 girth=(0.35, 0.1), design="frond", sway=dict(shiver, phase=0.5))
    limbs += [spoke, sa, sb]
    membranes.append({"name": f"Fork{k}", "a": f"Sprig{k}A", "b": f"Sprig{k}B", "across": 4})
    at, axis = K.along(sb, 0.65)
    prisms.append({"name": f"Speck{k}", "spindle": sb["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -22.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Midge's own anatomy for each element, on the starburst above ----
sprigs_b = [K.find(limbs, f"Sprig{k}B") for k in range(N)]
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def buzz():
    """TIME, the buzz: giddy joy. From every forward sprig a streamer is flung far out and curls back, so the cloud
    becomes a spinning spark when it darts."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        add.append(K.grown(f"Zip{k}", f"Sprig{k}A", [Q(24.0, 0.36, -2.5), Q(30.0, 0.46, -5.0), Q(36.0, 0.42, -8.5), Q(42.0, 0.52, -12.5), Q(47.0, 0.48, -17.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.4, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the buzz: giddy joy. A spinning spark, its streamers curling as it darts.", "add": add}


def stinger():
    """CHARGE, the biting swarm: pretty and sharp. Every spoke runs on past its fork into one long needle, straight
    out, and the sprigs bristle. A star of needles that shivers."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Needle{k}", f"Spoke{k}", [P(13.0, -4.5), P(23.0, -4.8), P(33.0, -5.0), P(44.0, -5.2)],
                           girth=(0.5, 0.04), design="spar", barbs=False, step=2.0))
        for half in "AB":
            change[f"Sprig{k}{half}"] = {"barbs": {"count": 6, "length": [1.6, 0.5], "angle": 60.0, "sides": 2, "dir": out_of(a), "flutter": 0.6}}
    return {"feeling": "the biting swarm: pretty and sharp. A shivering star of needles.", "add": add, "change": change}


def hive():
    """MASS, the hive: old and calm. Struts join every fork to the next, so the starburst closes into a rimmed wheel,
    and a short broad fan spreads behind the heart. It hangs over the water, heavy and still."""
    add, membranes = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        p = K.along(K.find(limbs, f"Sprig{k}A"), 0.7)[0]
        q = K.along(sprigs_b[(k + 1) % N], 0.7)[0]
        mid = [(p[c] + q[c]) / 2 * 1.06 for c in range(2)] + [(p[2] + q[2]) / 2]
        bar = K.grown(f"Rim{k}", f"Sprig{k}A", [p, mid, q], girth=(0.4, 0.4), design="rib", step=2.0)
        bar["to_limb"] = f"Sprig{(k + 1) % N}B"
        add.append(bar)
        add.append(K.grown(f"Vane{k}", "Core", [Q(1.0, 0.63, -6.0), Q(5.0, 0.63, -8.5), Q(9.0, 0.63, -11.5), Q(12.0, 0.63, -13.5)], girth=(0.45, 0.25), design="rib", step=2.0))
        membranes.append({"name": f"Comb{k}", "a": f"Vane{k}", "b": f"Vane{(k + 1) % N}", "across": 4})
    return {"feeling": "the hive: old and calm. A closed, rimmed wheel hanging heavy over the water.",
            "add": add, "membranes": membranes}


def haze():
    """SPACE, the haze: thin and lonely. From the tip of every sprig one long thread falls away outward and drifts,
    far apart from the next: the swarm thinning out over open water."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, da, z, a=a: K.polar(r, a + da, z)
        for i, (half, da, z0) in enumerate((("A", 0.36, -2.5), ("B", -0.36, -12.5))):
            drop = 15.0 if i == 0 else 5.5
            add.append(K.grown(f"Drift{k}{half}", f"Sprig{k}{half}", [Q(24.0 - i, da, z0), Q(29.0, da * 1.1, z0 - drop * 0.35), Q(34.0, da * 0.95, z0 - drop * 0.7), Q(39.0, da * 1.15, z0 - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 0.6 + 0.7 * i}))
    return {"feeling": "the haze: thin and lonely. Threads drift off the cloud over open water.", "add": add}


SPEC = {
    "species": "Ripple Midge",
    "premise": "A gnat-cloud made one creature: a wide shivering starburst that hangs over the water and darts in "
               "short kicks. It is for the nervous joy of never sitting still.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chironomidae (swarming midges)", "kept": ["a fuzzy cloud of points", "hovering in place, darting"],
              "changed": ["the swarm is one body: forked sprigs round a heart", "five-fold, round the travel axis"],
              "vessel": "no hull is a gnat cloud"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": buzz(), "Charge": stinger(), "Mass": hive(), "Space": haze()},
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 0.7, "kick": 1.7, "glide": 0.5, "glide_turn": 12.0},
                   "feel": "It jitters: short darting kicks, a hang in between where it turns on a pin."},
}
