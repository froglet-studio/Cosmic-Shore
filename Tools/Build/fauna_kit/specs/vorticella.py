"""Vorticella: the bell animalcule of the HyperSea, a woven tulip on a three-strand spring.

STEP 1. A child draws: a bell (a tulip) with a fringe on its lip, on a long coiled spring of a stalk.
It moves (science): the stalk's spasmoneme, a calcium-driven contractile fibre, coils the stalk shut in a few
milliseconds (among the fastest movements in biology), then it re-extends slowly over seconds (Upadhyaya et al. 2008,
PNAS 105:8, "Power-limited contraction dynamics of Vorticella convallaria"; Moriyama et al. 1998, J. Exp. Biol.
201). The oral cilia round the peristome beat in a metachronal wave that runs round the lip and draws water in.
The vessel of that name: no hull is a bell animalcule.
NO UP: the bell is already round (N = 3 ribs); ONE coiled stalk on the axis is impossible (an off-axis coil must
repeat), so the spring is three intertwined helices round the axial spasmoneme: a three-strand spring (bonkers on
purpose: the real stalk is one helix). The holdfast at the stalk's end is the sting.
THE HYPERSEA'S BELL: six ribs from the crystal make a cup that flares into a wide lip; the membranes weave only three
of the six bays, so the bell is three petals with slits between (a tulip), and each petal's lip bulges. Cilia (short
barbs, pointing forward) fringe the whole lip and beat as a wave round it. Outline: a closed round cup sat 0.50 from
the Ammon and Nettle; the petals with slits and the wide flare took it to 0.554 (Firefly), bar 0.522.
Motion: the three coils and the spasmoneme sway along the axis together (the spring closes and opens), the ribs pulse
radially, each lip's cilia wave runs a sixth of a cycle behind the last; the ride is a pulse (a sharp kick, a long glide).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
DEG = math.pi / 180.0
limbs, membranes, prisms = [], [], []
pulse = {"dir": "radial", "amp": 1.6, "waves": 0.3, "pow": 1.2}
Z0, Z1, R, TURNS = -10.0, -50.0, 8.0, 2.0
R_END = 4.0           # the coil's radius at the holdfast end (a cone spring when it differs from R)
LIP_R, LIP_Z, LIP_BULGE, CILIA = 34.0, 13.0, 8.0, 3.0

LIP_PINCH = 0.0
GAPS = 1              # 1: the bell is three petals with slits between (a tulip); 0: one closed cup
TAIL = -64.0          # where the spasmoneme ends and the holdfast begins


def helix(a):
    pts = []
    n = 28
    for i in range(n + 1):
        t = i / n
        z = Z0 + (Z1 - Z0) * t
        r = (R + (R_END - R) * t) * min(1.0, t / 0.08, (1 - t) / 0.06) if 0 < t < 1 else 0.6
        r = max(r, 0.6)
        pts.append(K.polar(r, a + 2 * math.pi * TURNS * t, z))
    return pts


calyx = K.grown("Calyx", None, [[0, 0, -1.6], [0, 0, -4.5], [0, 0, -8.0]], girth=(1.0, 0.5), design="core")
spas = K.grown("Spasmoneme", "Calyx", [[0, 0, -8.0], [0, 0, -8.0 + (TAIL + 8.0) / 3], [0, 0, -8.0 + 2 * (TAIL + 8.0) / 3], [0, 0, TAIL]], girth=(0.5, 0.25), design="whip",
               sway={"dir": [0, 0, 1], "amp": 2.5, "waves": 0.4, "pow": 1.2})
hold = K.grown("Holdfast", "Spasmoneme", [[0, 0, TAIL], [0, 0, TAIL - 3.0], [0, 0, TAIL - 6.0]], girth=(0.4, 0.15), design="whip",
               sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5})
RIBS = 6                                         # the bell's ribs: a multiple of N, so the bell reads round
CUP = [(1.2, -2.6), (5.0, -7.0), (12.0, -4.5), (16.5, 1.5), (17.0, 7.0)]   # the cup, (radius, z), to its waist
for j, a in enumerate(K.angles(RIBS)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = K.grown(f"Rib{j}", None, [P(*q) for q in CUP] + [P(LIP_R, LIP_Z)], girth=(0.4, 0.2), design="vein", section=2, sway=pulse)
    step = 360.0 / RIBS
    lip = K.grown(f"Lip{j}", f"Rib{j}", [K.polar(LIP_R + (LIP_BULGE if j % 2 == 0 else -LIP_PINCH) * math.sin(math.pi * i / 4), a + step * i / 4 * DEG, LIP_Z + 1.2 * math.sin(math.pi * i / 4)) for i in range(5)],
                  girth=(0.3, 0.2), design="vein",
                  barbs={"count": 8, "length": [CILIA, CILIA], "angle": 80.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.6},
                  sway={"dir": [0, 0, 1], "amp": 1.2, "waves": 1.0, "phase": 2 * math.pi * j / RIBS})
    limbs += [rib, lip]
    if GAPS == 0 or j % 2 == 0:
        membranes.append({"name": f"Bell{j}", "a": f"Rib{j}", "b": f"Rib{(j + 1) % RIBS}", "across": 4})
for k, a in enumerate(K.angles(N)):
    coil = K.grown(f"Coil{k}", "Spasmoneme", helix(a), girth=(0.45, 0.25), design="vein", step=2.0,
                   sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.5, "pow": 1.2})
    limbs.append(coil)
    at, axis = K.along(coil, 0.8)
    prisms.append({"name": f"Coilplate{k}", "spindle": coil["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
for tag, t in (("a", 0.3), ("b", 0.62)):
    at, axis = K.along(spas, t)
    prisms.append({"name": f"Corde{tag}", "spindle": "Spasmoneme", "kind": "health", "at": at, "size": [0.6, 0.6, 3.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Holdfast", "kind": "danger", "role": "stinger", "at": [0, 0, TAIL - 9.5],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Vorticella's own anatomy for each element ----
# The Holdfast carries the sting, so nothing hangs from it (L5); additions grow from the petals' lips, the ribs and the
# Spasmoneme, and end ahead of the sting.
lips = [K.find(limbs, f"Lip{j}") for j in range(RIBS)]
coils = [K.find(limbs, f"Coil{k}") for k in range(N)]
PETAL = [j for j in range(RIBS) if j % 2 == 0]       # the three petals' lips
outward = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def vortex():
    """TIME, the vortex: joy. A real Vorticella's cilia drive a feeding vortex, a ring of water rolling in at the
    mouth. Here it is drawn: a ribbon flies off each petal's crest and spirals out and back round the spring, so the
    whole animal looks like it spins in its own current. Nothing on the body changes."""
    add = []
    for i, j in enumerate(PETAL):
        r, z = K.rz(K.along(lips[j], 0.5)[0])
        a0 = K.angles(RIBS)[j] + (360.0 / RIBS) / 2 * DEG
        add.append(K.grown(f"Eddy{i}", lips[j]["name"], [K.polar(r, a0, z), K.polar(r + 8.0, a0 + 0.35, z - 8.0), K.polar(r + 12.0, a0 + 0.8, z - 22.0),
                                                         K.polar(r + 10.0, a0 + 1.3, z - 38.0), K.polar(r + 4.0, a0 + 1.8, z - 52.0)],
                           girth=(0.22, 0.03), design="whip", step=2.0,
                           sway={"dir": "tangent", "amp": 4.5, "waves": 1.8, "pow": 1.3, "phase": 2.1 * i}))
    return {"feeling": "the vortex: joy. Ribbons spiral off its petals in its own current.", "add": add}


def snare():
    """CHARGE, the snare: beautiful and dangerous. Each petal's crest runs on into one great recurved claw that
    sweeps out and hooks back toward the stalk, so the tulip becomes a trap; the spring bristles with thorns."""
    add, change = [], {}
    for i, j in enumerate(PETAL):
        r, z = K.rz(K.along(lips[j], 0.5)[0])
        a0 = K.angles(RIBS)[j] + (360.0 / RIBS) / 2 * DEG
        P = lambda rr, zz, a=a0: K.polar(rr, a, zz)
        add.append(K.grown(f"Claw{i}", lips[j]["name"], [P(r, z), P(r + 8.0, z - 2.0), P(r + 13.0, z - 10.0), P(r + 11.0, z - 20.0), P(r + 4.0, z - 26.0)],
                           girth=(0.6, 0.06), design="spar", barbs=False, step=1.6,
                           sway={"dir": outward(a0), "amp": 1.2, "waves": 0.6, "pow": 1.4}))
    for k, a in enumerate(K.angles(N)):
        change[f"Coil{k}"] = {"barbs": {"count": 10, "length": [2.4, 1.2], "angle": 70.0, "sides": 1, "dir": outward(a), "flutter": 0.2}}
    return {"feeling": "the snare: beauty with a hook. Its petals end in claws; the spring has thorns.", "add": add, "change": change}


def colony():
    """MASS, the colony: heavy, calm, old. True science: Zoothamnium, a colonial cousin, grows a branched stalk with
    a bell on every branch. Here three boughs leave the spasmoneme between the coils and reach out and forward, each
    bearing a small woven cup (a broad fan between two short limbs): a slow, old tree of bells."""
    add, webs = [], []
    p = K.along(spas, MASS_AT)[0]
    for i, a0 in enumerate(K.angles(N, phase=MASS_PHASE)):
        P = lambda rr, zz, a=a0: K.polar(rr, a, zz)
        z0 = p[2]
        add.append(K.grown(f"Bough{i}", "Spasmoneme", [p, P(8.0, z0 + 1.0), P(16.0, z0 + MASS_DZ * 0.4), P(MASS_R, z0 + MASS_DZ)],
                           girth=(0.6, 0.35), design="rib", step=2.0,
                           sway={"dir": "radial", "amp": 1.0, "waves": 0.4, "pow": 1.2, "phase": 2.1 * i}))
        for side, d in (("A", -1), ("B", 1)):
            add.append(K.grown(f"Cup{i}{side}", f"Bough{i}", [P(MASS_R, z0 + MASS_DZ), K.polar(MASS_R + 3.0 * MASS_CUP, a0 + d * 0.14 * MASS_CUP, z0 + MASS_DZ + 3.0 * MASS_CUP),
                                                              K.polar(MASS_R + 7.0 * MASS_CUP, a0 + d * 0.3 * MASS_CUP, z0 + MASS_DZ + 7.0 * MASS_CUP)],
                               girth=(0.4, 0.2), design="rib", step=2.0,
                               sway={"dir": "radial", "amp": 0.8, "waves": 0.5, "phase": 2.1 * i}))
        webs.append({"name": f"Cup{i}", "a": f"Cup{i}A", "b": f"Cup{i}B", "across": 3})
    change = {f"Lip{j}": {"step": 2.0} for j in range(RIBS)}
    return {"feeling": "the colony: calm and old. A tree of bells on one stalk.", "add": add, "membranes": webs, "change": change}


MASS_AT, MASS_R, MASS_PHASE, MASS_DZ, MASS_CUP = 0.6, 30.0, 90.0, -10.0, 1.0
SPACE_OUT, SPACE_DOWN = [6.0, 10.0, 12.0, 11.0], [-10.0, -25.0, -40.0, -55.0]


def drift():
    """SPACE, the drift: vast, thin, lonely. From the crest of each slit between the petals one long gossamer line
    hangs and drifts back outside the spring, far apart from the next: the cilia let go into the dark."""
    add = []
    for i, j in enumerate([j for j in range(RIBS) if j % 2]):
        r, z = K.rz(K.along(lips[j], 0.5)[0])
        a0 = K.angles(RIBS)[j] + (360.0 / RIBS) / 2 * DEG
        Q = lambda dr, dz, da, a=a0: K.polar(r + dr, a + da, z + dz)
        add.append(K.grown(f"Gossamer{i}", lips[j]["name"], [Q(0, 0, 0)] + [Q(SPACE_OUT[m], SPACE_DOWN[m], 0.12 * (m + 1)) for m in range(len(SPACE_OUT))],
                           girth=(0.12, 0.02), design="vein", step=2.0,
                           sway={"dir": "tangent", "amp": 5.0, "waves": 1.4, "pow": 1.3, "phase": 2.1 * i}))
    return {"feeling": "the drift: lonely. Three threads let go from its rim into the dark.", "add": add}


SPEC = {
    "species": "Vorticella",
    "premise": "A bell animalcule grown round its Etherion: a woven tulip with a beating fringe on its lip, on a long "
               "three-strand spring that snaps shut and slowly lets go. It is for surprise: the flower that flinches.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vorticella (peritrich ciliates)", "kept": ["the bell with its ciliated peristome", "the contractile stalk", "the holdfast"],
              "changed": ["the stalk is three intertwined helices round the axis: no up", "the holdfast is a sting"],
              "vessel": "no hull is a bell animalcule"},
    "spindles": [calyx] + limbs + [spas, hold],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": vortex(), "Charge": snare(), "Mass": colony(), "Space": drift()},
    "possession": {"top_speed": 22.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 6.0,
                   "motion": {"kind": "pulse", "period": 2.2, "kick": 2.2, "glide": 0.5, "glide_turn": 9.0},
                   "feel": "It snaps: a sudden kick as the spring coils shut, then a slow glide while it lets go."},
}
