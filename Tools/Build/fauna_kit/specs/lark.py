"""Halo Lark: a singing ring of light that flies in short bright bursts and tires quickly.

THE REAL ANIMAL (a skylark): a child draws a small body, two beating wings and a song rising in rings. It climbs in
short fluttering bursts, sings, and must rest.
THE HYPERSEA'S: (1) shapes: a small core, a wide flat HALO ring round it, a short tail. (2) motion: a burst of beats,
then a tired glide. (3) no vessel is a ring. (4) no up: the wing is repeated five times and the five wingtips bend
round the axis until they meet, so the wings BECOME the halo: a ring held on five spokes, banded by a membrane.
PLAN: A HALO. Spokes from the core, each ending in an arc that runs round the axis to the next spoke, with an inner arc
and a membrane band between them; not two edges from the core (Ray), not ribs from the crystal (Nettle).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
STEP = 360.0 / N
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0]], girth=(1.3, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -11.0], [0, 0, -18.0], [0, 0, -26.0]], girth=(0.35, 0.1), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, membranes, prisms = [], [], []
beat = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.4, "pow": 1.2}
song = {"bright": [0.5, 1.0], "waves": 2.0}
R = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)   # d degrees further round the axis
    spoke = K.grown(f"Spoke{k}", "Core", [P(1.2, -4.0), P(8.0, -3.0), P(15.0, -5.5), Q(R, 4.0, -7.0)], girth=(0.6, 0.3),
                    design="spar", sway=beat, step=2.0)
    outer = K.grown(f"Arc{k}", f"Spoke{k}", [Q(R, 4.0, -7.0), Q(R + 1.5, 20.0, -8.5), Q(R + 1.5, 38.0, -9.5), Q(R, 56.0, -9.0), Q(R - 1.0, 66.0, -8.0)],
                    girth=(0.4, 0.15), design="spar", sway=dict(beat, phase=0.2), glow=song, step=2.0)
    inner = K.grown(f"Inner{k}", f"Spoke{k}", [Q(R - 6.0, 2.0, -6.5), Q(R - 5.5, 18.0, -9.5), Q(R - 5.5, 36.0, -11.0), Q(R - 6.0, 52.0, -10.5), Q(R - 6.5, 62.0, -9.5)],
                    girth=(0.3, 0.12), design="spar", sway=dict(beat, phase=0.3), glow=song, step=2.0)
    limbs += [spoke, outer, inner]
    membranes.append({"name": f"Band{k}", "a": f"Arc{k}", "b": f"Inner{k}", "across": 5})
    at, axis = K.along(outer, 0.55)
    prisms.append({"name": f"Arc{k}Plate", "spindle": f"Arc{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 3.2], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -29.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Lark's own anatomy for each element, on the halo above ----
arcs = [K.find(limbs, f"Arc{k}") for k in range(N)]
spokes = [K.find(limbs, f"Spoke{k}") for k in range(N)]


def song():
    """TIME, the song: joy. A ribbon of light is flung out from the far end of every arc and whips away behind the
    ring, as the notes rise off a skylark."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        add.append(K.grown(f"Note{k}", f"Arc{k}", [Q(R - 1.0, 66.0, -8.0), Q(R + 4.0, 76.0, -11.0), Q(R + 9.0, 88.0, -14.5), Q(R + 14.0, 100.0, -18.0), Q(R + 19.0, 112.0, -22.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.8}))
    return {"feeling": "the song: joy. Ribbons of light fling off the ring and rise behind it.", "add": add}


def crown():
    """CHARGE, the crown: beauty with a point. From the middle of every arc a great curved spur sweeps out and hooks
    round the ring like a saw tooth; the arcs bristle outward. A ring of blades, turning."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        add.append(K.grown(f"Spur{k}", f"Arc{k}", [Q(R + 1.5, 30.0, -9.2), Q(R + 8.0, 34.0, -8.0), Q(R + 15.0, 42.0, -6.5), Q(R + 20.0, 54.0, -5.0)],
                           girth=(0.5, 0.04), design="spar", barbs=False, step=2.0))
        change[f"Arc{k}"] = {"barbs": {"count": 7, "length": [2.4, 0.8], "angle": 60.0, "sides": 1, "dir": K.polar(1.0, a + math.radians(30.0), 0.0), "flutter": 0.3}, "step": 3.0}
        change[f"Inner{k}"] = {"step": 3.0}
    return {"feeling": "the crown: beauty with a point. A ring of hooked blades, turning.", "add": add, "change": change}


def bell():
    """MASS, the bell: old and calm. Struts close the gaps so the halo is one solid ring, and a short broad fin
    stands out of every arc like the lip of a bell. It sings low now."""
    add, membranes, change = [], [], {}
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        P = lambda r, z, a=a: K.polar(r, a, z)
        tip = Q(R - 1.0, 66.0, -8.0)
        nxt = Q(R, STEP + 4.0, -7.0)
        mid = Q(R + 9.0, (66.0 + STEP + 4.0) / 2, -9.5)      # the clasp bows out past the ring: a buttress
        brace = K.grown(f"Clasp{k}", f"Arc{k}", [tip, mid, nxt], girth=(0.4, 0.4), design="rib", step=2.0)
        brace["to_limb"] = f"Spoke{(k + 1) % N}"
        add.append(brace)
        for side, d in (("a", 28.0), ("b", 44.0)):          # a short broad fin stands out of every arc
            add.append(K.grown(f"Fin{k}{side}", f"Arc{k}", [Q(R + 1.5, d, -9.2), Q(R + 8.0, d + 1.0, -10.5), Q(R + 15.0, d + 3.0, -12.0)],
                               girth=(0.45, 0.3), design="rib", step=2.0))
        membranes.append({"name": f"Flange{k}", "a": f"Fin{k}a", "b": f"Fin{k}b", "across": 4})
        change[f"Arc{k}"] = {"step": 3.0}
        change[f"Inner{k}"] = {"step": 3.0}
    return {"feeling": "the bell: old and calm. The ring closed and braced; it sings low now.",
            "add": add, "membranes": membranes, "change": change}


def echo():
    """SPACE, the echo: lonely. From every arc two long threads fall away outward and behind, far apart, and drift:
    the song after the singer has gone."""
    add = []
    for k, a in enumerate(K.angles(N)):
        Q = lambda r, d, z, a=a: K.polar(r, a + math.radians(d), z)
        for i, (d, drop) in enumerate(((22.0, 13.0), (50.0, 17.0))):
            z0 = -8.5 if i == 0 else -9.3
            add.append(K.grown(f"Echo{k}{i}", f"Arc{k}", [Q(R + 1.5, d, z0), Q(R + 4.0, d - 7.0, z0 - drop * 0.35), Q(R + 8.0, d - 14.0, z0 - drop * 0.7), Q(R + 12.0, d - 21.0, z0 - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.7 + 0.6 * i}))
    return {"feeling": "the echo: lonely. Threads fall from the ring and drift; the song after the singer.", "add": add}


SPEC = {
    "species": "Halo Lark",
    "premise": "A small singer whose wings have closed into a ring of light. It bursts upward in bright beats and must "
               "glide to rest: it is for the joy of a song that cannot last.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alauda arvensis (skylark)", "kept": ["the bursting fluttering climb", "the song", "a small body under wide wings"],
              "changed": ["five wings bent round until they meet: a halo", "the song is light running round the ring"],
              "vessel": "no hull is a ring"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": song(), "Charge": crown(), "Mass": bell(), "Space": echo()},
    "possession": {"top_speed": 26.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 2.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 2.0, "glide": 0.45, "glide_turn": 8.0},
                   "feel": "It sings in bursts: a bright kick, then a tired glide where it can turn. Time the kicks."},
}
