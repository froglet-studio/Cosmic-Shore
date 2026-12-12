"""The Dandelion: a celestial seed on the wind, GROWN. A flat parasol of nine feathered threads round its Etherion,
and one long thin stalk that swings beneath it with the seed (the sting) at its end.

STEP 1. A child draws: a flat umbrella of fine threads, a long thin stalk, a seed at the end (a T).
It moves (science, Cummins et al. 2018, Nature 562:414, "A separated vortex ring underlies the flight of the
dandelion"): the porous pappus holds a stable separated vortex ring behind it, so the seed drifts steadily and does
not tumble; the bristles tremble at their tips in the flow; the beak and achene hang below the disc and swing like a
pendulum. So: filaments with a small, fast, tip-weighted axial tremble, each a little behind its neighbour; the stalk
one slow whole-length swing; the body glides (slow to gain and lose speed, slow to turn).
The vessel of that name: no hull is a dandelion seed.
NO UP: the pappus is already radially symmetric; N = 9 bristles keep it, the stalk and seed sit on the axis.
Real anatomy kept (Taraxacum officinale): the pappus is a disc of pilose bristles (each bristle carries fine side
hairs, longest toward the tip), the disc is far wider than it is deep; the beak is several times the achene's
length; the achene is ribbed and spined at its top. Bonkers on purpose: the seed is a sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 9
hub = K.grown("Hub", None, [[0, 0, -1.6], [0, 0, -2.6], [0, 0, -3.6]], girth=(1.2, 0.5), design="core",
              sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
stalk = K.grown("Stalk", "Hub", [[0, 0, -3.6], [0, 0, -22.0], [0, 0, -42.0], [0, 0, -62.0]], girth=(0.32, 0.1), design="whip",
                barbs={"count": 8, "length": [2.6, 1.0], "angle": 35.0, "sides": 3, "dir": [0, 0, 1], "flutter": 0.1, "from": 0.88, "to": 1.0},
                sway={"dir": [0, 1, 0], "amp": 5.0, "waves": 0.35, "pow": 1.3})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fil = K.grown(f"Thread{k}", "Hub", [P(1.0, -2.6), P(10.0, -3.6), P(20.0, -4.6), P(29.0, -4.9), P(35.0, -4.2)],
                  girth=(0.3, 0.08), design="vein", step=1.4,
                  barbs={"count": 22, "length": [1.0, 8.0], "angle": 42.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.5,
                         "from": 0.25, "to": 1.0},
                  sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 1.2, "pow": 2.0, "phase": 0.7 * k})
    limbs.append(fil)
    for tag, t in (("a", 0.86), ("b", 0.6)):
        at, axis = K.along(fil, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": fil["name"], "kind": "health", "at": at, "size": [0.5, 0.8, 3.0], "axis": axis})
prisms.append({"name": "Seed", "spindle": "Stalk", "kind": "danger", "role": "stinger", "at": [0, 0, -67.0],
               "size": [1.6, 1.6, 10.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Dandelion's own anatomy for each element ----
# The stalk carries the sting, so nothing hangs from it (L5): every addition grows from a thread or from the Hub.
threads = [K.find(limbs, f"Thread{k}") for k in range(N)]
TIP = (35.0, -4.2)                                   # (radius, z) of every thread's tip


def comet():
    """TIME, the comet: joy. A long streamer flies out and round from every thread tip, so the parasol becomes a
    pinwheel: it looks like it spins, as the seed does. (Flown straight back they made a jelly's bell with
    tentacles and read as the Owl, 0.502 under the 0.522 bar.)"""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Stream{k}", threads[k]["name"], [P(*TIP), K.polar(44.0, a + 0.12, -8.0), K.polar(52.0, a + 0.28, -13.0), K.polar(58.0, a + 0.46, -19.0), K.polar(62.0, a + 0.66, -26.0)],
                           girth=(0.16, 0.03), design="whip", step=2.0,
                           sway={"dir": "tangent", "amp": 4.5, "waves": 2.0, "pow": 1.3, "phase": 0.7 * k}))
    return {"feeling": "the comet: joy. A pinwheel of streamers, spinning on the wind.", "add": add}


def storm():
    """CHARGE, the storm: beauty with a hook in it. Every thread tip runs on into a talon that curls back and in
    toward the seed, so the parasol closes into a burr; the hairs stand stiff and forward like thorns."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Talon{k}", threads[k]["name"], [P(*TIP), P(39.0, -10.0), P(38.0, -19.0), P(32.0, -27.0), P(24.0, -30.0)],
                           girth=(0.4, 0.05), design="spar", barbs=False, step=1.6,
                           sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "phase": 0.7 * k}))
        change[f"Thread{k}"] = {"barbs": {"count": 14, "length": [1.0, 4.5], "angle": 30.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.9,
                                          "from": 0.25, "to": 1.0}}
    return {"feeling": "the storm: awe with a hook in it. The parasol closes into a burr.", "add": add, "change": change}


def leviathan():
    """MASS, the leviathan: reverence. Stretchers vault from the Hub down and out to each thread like the frame of an
    old umbrella, and the hairs lie still."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        at = K.along(threads[k], 0.55)[0]
        r, z = K.rz(at)
        strut = K.grown(f"Stretcher{k}", "Hub", [P(0.6, -3.5), P(4.0, -16.0), P(r * 0.6, z - 7.0), at], girth=(0.4, 0.3), design="rib", step=2.0,
                          sway={"dir": [0, 0, 1], "amp": 0.8, "waves": 0.5, "pow": 1.5, "phase": 0.7 * k})
        strut["to_limb"] = threads[k]["name"]
        add.append(strut)
        change[f"Thread{k}"] = {"barbs": {"count": 12, "length": [1.0, 7.0], "angle": 42.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1,
                                          "from": 0.25, "to": 1.0}}
    return {"feeling": "the leviathan: reverence. Framed like an old umbrella, unhurried.", "add": add, "change": change}


def ghost():
    """SPACE, the ghost: longing. Each thread runs on far beyond the disc as gossamer, out and barely back, with a
    dew-bead line hanging from its end: a ring of loose silk twice the parasol's width."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Silk{k}", threads[k]["name"], [P(*TIP), P(46.0, -4.0), P(57.0, -6.5), P(66.0, -10.0), P(72.0, -16.0)],
                           girth=(0.12, 0.02), design="vein", step=2.0,
                           sway={"dir": [0, 0, 1], "amp": 4.5, "waves": 1.2, "pow": 1.4, "phase": 0.9 * k}))
    return {"feeling": "the ghost: longing. Its silk runs out past the edge and lets go.", "add": add}


SPEC = {
    "species": "Dandelion",
    "premise": "A celestial dandelion seed grown round its Etherion: a flat parasol of nine feathered threads and one "
               "long stalk swinging beneath, a seed with a sting at its end. It is for stillness: the thing that drifts "
               "past on no wind you can feel.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 4.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Taraxacum (dandelion achene and pappus)",
              "kept": ["a flat disc of pilose bristles", "one long beak", "the achene at its end", "the steady drift on a vortex ring"],
              "changed": ["the Etherion is the pappus hub", "the achene is a sting"],
              "vessel": "no hull is a dandelion seed"},
    "spindles": [hub] + limbs + [stalk],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": comet(), "Charge": storm(), "Mass": leviathan(), "Space": ghost()},
    "possession": {"top_speed": 20.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 0.9,
                   "suction": {"shape": "all"}, "body_radius": 20.0, "aim_cone": 180.0,
                   "feel": "It drifts: slow to gain speed, slow to lose it, eating all round its parasol; its attack whips all nine threads."},
}
