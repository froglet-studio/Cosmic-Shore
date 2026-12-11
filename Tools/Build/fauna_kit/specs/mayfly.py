"""Mayfly: a dancing swarm-flyer of the HyperSea, a slender rod trailing three long filaments.

THE REAL ANIMAL: a thin curved body, upright glassy wings, and two or three very long tail filaments (cerci); it
rises and falls in a swarm dance at dusk.
THE HYPERSEA'S: the signature (the long trailing filaments) goes straight behind, and as no up allows no one-sided
feature it becomes a triskelion: three filaments round one slender rod, each carrying its own sting at the tip.
Three small woven sails near the crystal are the glassy wings, repeated three times.
Step 1: child draws a thin stick, small sail wings, three long hairs behind. Moves: rise and fall, filaments trailing.
No up: three filaments and three sails round the rod; a real mayfly already trails three cerci, so it stays a mayfly.
Plan: a SLENDER ROD with small sails up front and three very long trailing filaments, each its own sting;
distinct from the Ray (broad wing), the Nettle (bell + tendrils) and the Moth (double wings).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -24.0]], girth=(0.9, 0.3), design="core")
limbs, membranes, prisms, cerci = [], [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    beat = {"dir": "radial", "amp": 2.5, "waves": 0.6, "pow": 1.4}
    sl = K.grown(f"SailLead{k}", "Core", [P(0.8, -2.5), P(6.0, -2.8), P(13.0, -6.0), P(16.0, -11.0)],
                 girth=(0.4, 0.1), design="spar", sway=beat)
    st = K.grown(f"SailTrail{k}", "Core", [P(0.8, -9.0), P(6.0, -12.5), P(12.0, -13.0), P(16.0, -11.0)],
                 girth=(0.3, 0.08), design="vein", sway=dict(beat, phase=0.4))
    cercus = K.grown(f"Line{k}", "Core", [P(0.4, -24.0), P(3.5, -36.0), P(7.0, -50.0), P(10.0, -64.0), P(12.5, -76.0)],
                     girth=(0.24, 0.06), design="whip",
                     sway={"dir": "tangent", "amp": 4.0, "waves": 1.4, "pow": 1.3, "phase": 0.3 * k})
    limbs += [sl, st]
    cerci.append(cercus)
    membranes.append({"name": f"Sail{k}", "a": f"SailLead{k}", "b": f"SailTrail{k}", "across": 6})
    for tag, limb, t in (("a", cercus, 0.45), ("b", sl, 0.75)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Bead{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 3.0], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Line{k}", "kind": "danger", "role": "stinger", "at": P(12.6, -78.5),
                   "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS: the mayfly's own anatomy for each element ----
def dun():
    """TIME: a second, finer filament streams from each sail tip, flung out wide, showing its speed."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Streamer{k}", f"SailLead{k}", [P(16.0, -11.0), P(19.0, -22.0), P(21.0, -34.0), P(22.0, -46.0)],
                           girth=(0.16, 0.03), design="whip", sway={"dir": "tangent", "amp": 3.5, "waves": 1.8, "phase": 0.9}))
    return {"feeling": "the dun: joy. Fine streamers fly from its sails as it dances.", "add": add}


def lance():
    """CHARGE: a great forward-hooked horn runs from each sail tip, the outline turned into a blade."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Horn{k}", f"SailLead{k}", [P(16.0, -11.0), P(21.0, -10.0), P(25.0, -6.0), P(27.0, -0.5)],
                           girth=(0.3, 0.05), design="spar", step=2.0))
    return {"feeling": "the lance: danger. Hooked horns sweep forward from its sails.", "add": add}


def nymph():
    """MASS: struts brace each sail to the next filament root, and a short fan spreads between sail edges."""
    add = []
    for k, a in enumerate(K.angles(N)):
        sl, st = K.find(limbs, f"SailLead{k}"), K.find(limbs, f"SailTrail{k}")
        p, q = K.along(sl, 0.6)[0], K.along(st, 0.6)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(3)]
        rib = K.grown(f"Brace{k}", sl["name"], [p, mid, q], girth=(0.32, 0.22), design="rib", step=2.0)
        rib["to_limb"] = st["name"]
        add.append(rib)
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Gill{k}", "Core", [P(0.6, -14.0), P(4.0, -16.0), P(8.0, -19.0), P(10.0, -23.0)],
                           girth=(0.5, 0.15), design="spar", step=2.0))
    return {"feeling": "the nymph: calm. Braced sails and gill-fans, heavy in the water.", "add": add}


def spinner():
    """SPACE: the spent spinner: threads hang from each sail edge and drift, with gaps between."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        st = K.find(limbs, f"SailTrail{k}")
        for i, (t, drop) in enumerate(((0.6, 14.0), (0.95, 24.0))):
            r, z = K.rz(K.along(st, t)[0])
            add.append(K.grown(f"Thread{k}{i}", st["name"], [P(r, z), P(r + 2.0, z - drop * 0.4), P(r + 4.0, z - drop * 0.75), P(r + 5.0, z - drop)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.0, "waves": 1.4, "phase": 0.6 * i}))
    return {"feeling": "the spinner: longing. Spent and drifting, threads trailing.", "add": add}


SPEC = {
    "species": "Mayfly",
    "premise": "A slender dancer grown round its crystal: three small glassy sails and three filaments trailing far "
               "behind, each with a sting at its tip. It is for the brief joy of a dusk swarm rising and falling.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ephemeroptera (mayflies)",
              "kept": ["a slender body", "small upright glassy wings", "very long trailing tail filaments", "the rise-and-fall dance"],
              "changed": ["three-fold: three sails, three filaments, no up", "each filament ends in a sting"],
              "vessel": "no hull is a mayfly"},
    "spindles": [core] + limbs + cerci,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": dun(), "Charge": lance(), "Mass": nymph(), "Space": spinner()},
    "possession": {"top_speed": 28.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 1.6, "glide": 0.7, "glide_turn": 8.0},
                   "feel": "A dancer: it bobs up in bursts and drifts, filaments trailing long behind."},
}
