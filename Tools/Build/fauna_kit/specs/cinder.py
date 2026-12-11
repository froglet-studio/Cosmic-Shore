"""Cinder Hawk: a soot-dark broad hunter of the HyperSea that hunts the Ember Swarms in trios, hooked talons first.

THE REAL ANIMAL (a hawk or buzzard soaring, and its raking talons): 1. a child draws a very wide flat span of wings,
a fanned tail, and hooked talons reaching forward. 2. It moves in ONE motion: a broad soaring glide, then a rake.
3. No vessel is a hawk; the Ray creature is a diamond of woven wings with no hooks, the Comet creature's blades fold tight.
4. With no up, the span opens THREE ways (N = 3): three broad woven sails round the axis, a soaring span the same from
either face. The talons cannot hang below, so each sail root grows a hooked talon-spar curling FORWARD past the
Etherion, three raking hooks like a grapple. The fanned tail opens as two splayed vanes per sail round the axis lance.
THE HYPERSEA'S: body plan "broad soaring span with forward talon hooks": a heavy core, three broad woven sails
(leading spar, hind spar, a wide membrane), a forward-hooked talon-spar on each wing root, a splayed fan tail, a lance.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0]], girth=(1.6, 0.5), design="core")
lance = K.grown("Lance", "Core", [[0, 0, -24.0], [0, 0, -32.0], [0, 0, -40.0]], girth=(0.35, 0.08), design="whip",
                sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lead = K.grown(f"Lead{k}", "Core", [P(1.4, -3.0), P(10.0, -4.0), P(20.0, -6.5), P(30.0, -11.0), P(36.0, -17.0)],
                   girth=(0.9, 0.25), design="spar", section=2, step=1.6, sway={"dir": "radial", "amp": 1.5, "waves": 0.4, "pow": 1.5})
    hind = K.grown(f"Hind{k}", "Core", [P(1.4, -10.0), P(10.0, -14.0), P(19.0, -17.0), P(28.0, -19.0), P(35.0, -20.0)],
                   girth=(0.6, 0.2), design="vein", section=2, step=1.6, sway={"dir": "radial", "amp": 1.5, "waves": 0.4, "pow": 1.5})
    talon = K.grown(f"Talon{k}", f"Lead{k}", [P(6.0, -3.6), K.polar(12.0, a + 30.0, -3.0), K.polar(15.0, a + 50.0, 0.5),
                    K.polar(12.0, a + 68.0, 3.5), K.polar(7.0, a + 72.0, 4.5)], girth=(0.6, 0.15), design="spar", section=2, step=1.6,
                    sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
    fan = K.grown(f"Fan{k}", "Core", [P(1.2, -20.0), K.polar(5.0, a + 20.0, -25.0), K.polar(12.0, a + 45.0, -31.0),
                  K.polar(20.0, a + 65.0, -36.0)], girth=(0.45, 0.12), design="vane",
                  sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8, "phase": 0.5 * k})
    fan2 = K.grown(f"Fen{k}", "Core", [P(1.2, -21.0), K.polar(5.0, a - 20.0, -26.0), K.polar(12.0, a - 45.0, -32.0),
                   K.polar(20.0, a - 65.0, -37.0)], girth=(0.45, 0.12), design="vane",
                   sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8, "phase": 0.5 * k + 0.3})
    limbs += [lead, hind, talon, fan, fan2]
    membranes.append({"name": f"Span{k}", "a": f"Lead{k}", "b": f"Hind{k}", "across": 5})
    for tag, limb, t in (("a", lead, 0.9), ("b", hind, 0.85), ("c", fan, 0.75), ("d", fan2, 0.75)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Soot{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.6, 1.6, 3.4], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lance", "kind": "danger", "role": "stinger", "at": [0, 0, -44.0],
               "size": [0.6, 0.6, 7.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the Cinder Hawk's own anatomy for each element ----
leads = [K.find(limbs, f"Lead{k}") for k in range(N)]
hinds = [K.find(limbs, f"Hind{k}") for k in range(N)]


def updraft():
    """TIME, the updraft: exhilaration. A long streamer flies back from each sail tip like a primary feather's smoke."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r, z = K.rz(leads[k]["path"][-1])
        add.append(K.grown(f"Stream{k}", leads[k]["name"], [P(r, z), P(r + 3.0, z - 6.5), P(r + 5.5, z - 13.0), P(r + 8.0, z - 20.0)],
                           girth=(0.18, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the updraft: exhilaration. Three sails trailing smoke as it climbs.", "add": add}


def rake():
    """CHARGE, the rake: a great spur juts from each sail tip, hooked forward, thorns along it; the sails go stiff."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        r, z = K.rz(leads[k]["path"][-1])
        add.append(K.grown(f"Spur{k}", leads[k]["name"], [P(r, z), K.polar(r + 7.0, a + 0.02, z - 2.0), K.polar(r + 14.0, a + 0.06, z - 3.0),
                                                          K.polar(r + 20.0, a + 0.14, z - 2.0), K.polar(r + 23.0, a + 0.24, z + 1.0)],
                           girth=(0.4, 0.05), design="spar", step=2.0,
                           barbs={"count": 4, "length": [2.0, 0.6], "angle": 60.0, "sides": 1, "dir": "tangent", "flutter": 0.2}))
        for name in (leads[k]["name"], hinds[k]["name"], f"Talon{k}"):
            change[name] = {"step": 2.4}
    return {"feeling": "the rake: fierce grace. Spurred sails, every edge a hook.", "add": add, "change": change}


def anvil():
    """MASS, the anvil: ribs vault each sail from leading spar to hind spar, and a short broad fan spreads at its tip."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, t in enumerate((0.4, 0.75)):
            p, q = K.along(leads[k], t)[0], K.along(hinds[k], t)[0]
            rib = K.grown(f"Rib{k}{i}", leads[k]["name"], [p, [(p[c] + q[c]) / 2 for c in range(3)], q], girth=(0.4, 0.3), design="rib", step=2.0)
            rib["to_limb"] = hinds[k]["name"]
            add.append(rib)
        r, z = K.rz(hinds[k]["path"][-1])
        add.append(K.grown(f"FanA{k}", hinds[k]["name"], [P(r, z), K.polar(r + 5.0, a + 0.16, z - 1.0), K.polar(r + 9.0, a + 0.24, z - 2.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", hinds[k]["name"], [P(r, z), K.polar(r + 5.0, a - 0.16, z - 1.0), K.polar(r + 9.0, a - 0.24, z - 2.0)], girth=(0.5, 0.25), design="spar", step=2.0))
        webs.append({"name": f"Tipfan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 5})
    return {"feeling": "the anvil: old weight. Vaulted sails, broad tips; it does not hurry.", "add": add, "membranes": webs}


def ashfall():
    """SPACE, the ashfall: threads of ash hang from the outer sail and drift far behind, a gap between each."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        for i, (limb, t, out, drop, turn) in enumerate(((leads[k], 1.0, 23.0, 6.0, 0.35), (hinds[k], 1.0, 19.0, 9.0, -0.35), (leads[k], 0.6, 15.0, 3.0, 0.3))):
            r, z = K.rz(K.along(limb, t)[0] if t < 1.0 else limb["path"][-1])
            Pt = lambda f, r=r, z=z, out=out, drop=drop, turn=turn: K.polar(r + out * f, a + turn * f, z - drop * f)
            add.append(K.grown(f"Ash{k}{i}", limb["name"], [Pt(0.0), Pt(0.35), Pt(0.7), Pt(1.0)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.6 * i}))
        webs.append({"name": f"Pennant{k}", "a": f"Ash{k}0", "b": f"Ash{k}1", "across": 4})
    return {"feeling": "the ashfall: solitude. Threads of ash drifting from vast thin sails.", "add": add, "membranes": webs}


SPEC = {
    "species": "Cinder",
    "premise": "A Cinder Hawk: a soot-dark broad span grown round its Etherion, three hooked talon-spars raking forward. "
               "It hunts the Ember Swarms in trios: circle wide, rake one spark, then sit heavy while it digests.",
    "role": "predator",
    "symmetry": N,
    "lead": 4.5,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "a soaring hawk or buzzard and its raking talons",
              "kept": ["a very broad span", "a fanned tail", "hooked talons", "the soar then the rake"],
              "changed": ["three broad sails, N = 3: no up, the span reads the same from any side",
                          "talons curl forward past the Etherion as a pair of hooks", "a lance on the axis"],
              "vessel": "no hull is a hawk; the Ray creature is a woven diamond with no hooks"},
    "spindles": [core] + limbs + [lance],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": updraft(), "Charge": rake(), "Mass": anvil(), "Space": ashfall()},
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "charge", "turn_rate": 5.0, "speed_ease": 1.8,
                   "for": "brawl", "charge": {"speed_scale": 2.8, "seconds": 0.6, "rest": 2.5},
                   "feel": "Broad and soaring: circle wide with your trio, RT to rake through the swarm, then 2.5 s heavy digesting."},
}
