"""Narwhal: a long woven whale of the HyperSea that carries one long spiral tusk straight ahead of its crystal.

THE REAL ANIMAL (Monodon monoceros): a child draws a plump whale body with a small rounded head, ONE long straight
spiral tusk pointing forward, two small flippers, and a horizontal notched tail fluke. Narwhals have no dorsal fin
(only a low ridge). They swim by up-and-down strokes of the fluke, with a wave running down the rear third of the
body; the short rounded flippers steer; the tusk is held still (Laidre & Heide-Jorgensen; Fish 1998, J. Exp. Biol.
201, on cetacean thunniform swimming).
THE HYPERSEA'S: the tusk is the one feature with no side, so it lies ON the travel axis ahead of the crystal (the
spec's `lead`): a straight shaft wound by two strands twisted round it, the narwhal's left-hand helical groove. The
lead is at most a quarter of the body's length, so the tusk is a quarter of the body (a real one is about half).
The body (r5 rework: about four times longer than deep, small flippers just behind the head, the crescent fluke
the last big shape) is a woven torpedo of eight staves round a core, skinned with membranes, a blunt melon at the front round
the crystal and mottled with short barbs (the animal's spots). With N = 2 the flippers and the fluke's two lobes are
the mirror pair, all in one plane; the notch between the lobes is the axis, and a short stalk behind it carries the
sting. No dorsal fin, true to the animal.
Motion: the fluke lobes stroke across their own plane (the mirror makes it a scissoring), the staves and core carry a
wave that grows over the rear third, the flippers trim slowly, the tusk barely moves.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
deg = K.math.pi / 180.0
R = 11.0           # the body's widest radius: the body is about four times longer than it is deep
LEAD = 20.0       # the tusk's tip, ahead of the crystal (a quarter of the body's length, the lead law)
TAIL = -70.0      # the tail stock, where the fluke begins

stroke = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.6, "pow": 3.0}        # across the fluke's plane, mostly at the rear
core = K.grown("Spine", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -50.0], [0, 0, TAIL], [0, 0, TAIL - 4.5]],
               girth=(1.4, 0.6), design="core", step=4.0, sway=stroke)
stalk = K.grown("Stalk", "Spine", [[0, 0, TAIL - 4.5], [0, 0, -78.0], [0, 0, -81.5]], girth=(0.3, 0.08),
                design="whip", step=2.5, sway=dict(stroke, amp=2.4, phase=0.8))
tusk = K.grown("Tusk", None, [[0, 0, 2.0], [0, 0, 8.0], [0, 0, 14.0], [0, 0, LEAD]], girth=(1.8, 0.6),
               design="spar", step=1.0, sway={"dir": [0, 1, 0], "amp": 0.15, "waves": 0.3, "pow": 2.0})


def helix(a, turns=5.0, n=31):
    """A strand wound round the tusk, starting at angle a: the left-hand groove, radius tapering with the tusk."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        z = 2.4 + t * (LEAD - 2.8)
        r = 1.0 if i == 0 else 1.9 * (1 - t) + 0.8 * t
        pts.append(K.polar(r, a + 2 * K.math.pi * turns * t, z))
    return pts


limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N, phase=0.0)):
    limbs.append(K.grown(f"Groove{k}", "Tusk", helix(a), girth=(0.8, 0.3), design="rib", step=0.8,
                         sway={"dir": [0, 1, 0], "amp": 0.15, "waves": 0.3, "pow": 2.0}))
# the hull: eight staves round the core, a blunt melon round the crystal, deepest a fifth back, a long taper to the stock
OFF = (0.0, 45.0, 90.0, 135.0)
for k, a in enumerate(K.angles(N, phase=0.0)):
    for j, d in enumerate(OFF):
        H = lambda r, z, b=a + d * deg: K.polar(r, b, z)
        limbs.append(K.grown(f"Stave{k}{j}", None, [H(2.8, 1.2), H(R * 0.72, -0.4), H(R * 0.94, -5.0), H(R, -13.0),
                                                     H(R * 0.93, -26.0), H(R * 0.68, -42.0), H(R * 0.3, -57.0), H(1.2, TAIL + 0.5)],
                             girth=(0.35, 0.15), design="rib", section=2, step=2.6, sway=dict(stroke, amp=1.5, pow=3.5)))
        nxt = f"Stave{k}{j + 1}" if j + 1 < len(OFF) else f"Stave{(k + 1) % N}0"
        membranes.append({"name": f"Skin{k}{j}", "a": f"Stave{k}{j}", "b": nxt, "across": 2})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = f"Stave{k}0"
    trim = {"dir": [0, 1, 0], "amp": 0.9, "waves": 0.5, "pow": 1.5, "phase": 0.4}
    flead = K.grown(f"Flipper{k}", rib, [P(R * 0.94, -6.0), P(R + 2.5, -7.5), P(R + 5.2, -10.5), P(R + 6.8, -14.5)],
                    girth=(0.5, 0.18), design="spar", section=2, step=1.2, sway=trim)
    ftrail = K.grown(f"FlipperTrail{k}", rib, [P(R * 0.99, -11.5), P(R + 2.6, -13.4), P(R + 5.0, -14.6), P(R + 6.8, -14.5)],
                     girth=(0.32, 0.12), design="vein", step=1.2, sway=dict(trim, phase=1.0))
    membranes.append({"name": f"FlipperWeb{k}", "a": f"Flipper{k}", "b": f"FlipperTrail{k}", "across": 3})
    beat = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.6, "phase": 1.4}
    # the fluke: a wide crescent at the very end, leading edge swept back, trailing edge curved in to the notch
    llead = K.grown(f"Fluke{k}", "Spine", [P(1.0, TAIL + 2.0), P(6.0, TAIL + 0.5), P(12.0, TAIL - 2.0), P(20.0, TAIL - 5.0), P(25.0, TAIL - 10.0)],
                    girth=(0.65, 0.16), design="spar", section=2, step=1.4, sway=beat)
    ltrail = K.grown(f"FlukeTrail{k}", "Spine", [P(0.6, TAIL - 4.5), P(5.0, TAIL - 3.6), P(10.0, TAIL - 4.2), P(18.0, TAIL - 6.0), P(25.0, TAIL - 10.0)],
                     girth=(0.4, 0.12), design="vein", step=1.4, sway=dict(beat, phase=2.1))
    membranes.append({"name": f"FlukeWeb{k}", "a": f"Fluke{k}", "b": f"FlukeTrail{k}", "across": 3})
    limbs += [flead, ftrail, llead, ltrail]
    for tag, limb, t, size in (("a", flead, 0.6, [0.5, 1.0, 2.4]), ("b", llead, 0.7, [0.5, 1.2, 3.4]),
                               ("c", K.find(limbs, rib), 0.36, [0.5, 1.4, 4.0])):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Plate{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at, "size": size, "axis": axis})
at, axis = K.along(core, 0.55)
prisms.append({"name": "Keel", "spindle": "Spine", "kind": "health", "at": at, "size": [0.6, 1.4, 4.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Stalk", "kind": "danger", "role": "stinger", "at": [0, 0, -81.5],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Narwhal's own anatomy for each element, on the one body above ----
out_of = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def tip(name, t=1.0):
    return K.along(K.find(limbs, name), t)[0]


def wake():
    """TIME, the wake: joy. Long streamers fly out from the fluke tips and the flipper tips, flung wide to the sides,
    so every stroke of the fluke writes a ribbon. Nothing on the body changes."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Streamer{k}", f"Fluke{k}", [tip(f"Fluke{k}"), P(31.0, -80.0), P(37.0, -80.5), P(43.0, -80.8), P(49.0, -81.0)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 5.0, "waves": 2.0, "pow": 1.3, "phase": 1.6}))
        add.append(K.grown(f"Ribbon{k}", f"Flipper{k}", [tip(f"Flipper{k}"), P(R + 11.0, -18.0), P(R + 17.0, -23.0), P(R + 23.0, -27.0), P(R + 29.0, -32.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 2.0, "pow": 1.3, "phase": 0.6}))
    return {"feeling": "the wake: joy. Ribbons stream from its fluke and flippers.", "add": add}


def trident():
    """CHARGE, the trident: beautiful and dangerous. Each flipper runs on into a second tusk sweeping forward and out,
    so with the true tusk it is a trident of lances (bonkers on purpose); the staves bristle with thorns standing
    forward. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Lance{k}", f"Flipper{k}", [tip(f"Flipper{k}"), P(R + 10.0, -8.0), P(R + 13.0, 0.0), P(R + 16.0, 8.0), P(R + 18.0, 15.0)],
                           girth=(0.9, 0.12), design="spar", section=2, barbs=False,
                           sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.4, "pow": 1.4}))
        for j in range(len(OFF)):
            change[f"Stave{k}{j}"] = {"barbs": {"count": 4, "length": [2.2, 1.4], "angle": 55.0, "sides": 1, "dir": [0, 0, 1],
                                                 "flutter": 0.1, "from": 0.3, "to": 0.75}}
        change[f"Fluke{k}"] = {"barbs": {"count": 6, "length": [2.0, 0.8], "angle": 60.0, "sides": 1, "dir": out_of(a), "flutter": 0.2}}
    return {"feeling": "the trident: beautiful and dangerous. Three lances, not one.", "add": add, "change": change}


def berg():
    """MASS, the berg: heavy, calm, old. An arched brace bows out from each flipper to the fluke's leading edge, and a
    broad fan is woven between brace and body, like ice grown along the flank of an old bull. Nothing flutters."""
    add, webs, change = [], [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        p, q = tip(f"Flipper{k}", 0.85), tip(f"Fluke{k}", 0.6)
        strut = K.grown(f"Brace{k}", f"Flipper{k}", [p, P(R + 9.0, -28.0), P(R + 9.0, -48.0), q], girth=(0.5, 0.35), design="rib", step=2.0)
        strut["to_limb"] = f"Fluke{k}"
        add.append(strut)
        add.append(K.grown(f"Keelson{k}", f"Fluke{k}", [tip(f"Fluke{k}", 0.15), P(R * 0.7, -58.0), P(R + 3.0, -42.0), P(R + 7.0, -26.0)],
                           girth=(0.45, 0.3), design="rib", step=2.0))
        webs.append({"name": f"Floe{k}", "a": f"Keelson{k}", "b": f"Brace{k}", "across": 2})
        change[f"Fluke{k}"] = {"step": 2.4}
    change["Spine"] = {"step": 6.0}
    return {"feeling": "the berg: heavy, calm, old. Braced flanks like grown ice.", "add": add, "membranes": webs, "change": change}


def drift():
    """SPACE, the drift: vast, thin, lonely. From the flipper and fluke tips long fine lines hang outward and back,
    far apart, as if the narwhal trailed the threads of a sea it once crossed."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Thread{k}", f"Flipper{k}", [tip(f"Flipper{k}"), P(R + 16.0, -14.0), P(R + 26.0, -20.0), P(R + 34.0, -30.0)],
                           girth=(0.14, 0.02), design="vein", sway={"dir": "radial", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.7}))
        add.append(K.grown(f"Drift{k}", f"Fluke{k}", [tip(f"Fluke{k}"), P(33.0, -80.0), P(41.0, -80.5), P(49.0, -81.0)],
                           girth=(0.14, 0.02), design="vein", sway={"dir": "radial", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 1.4}))
    return {"feeling": "the drift: vast and thin, threads let go from its fins.", "add": add}


SPEC = {
    "species": "Narwhal",
    "premise": "A long woven whale that carries one long spiral tusk straight ahead of its crystal, like a lance "
               "held level. It is for wonder: the unicorn of the sea, slow and sure, pointing where it goes.",
    "role": "omnivore",
    "symmetry": N,
    "lead": LEAD,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Monodon monoceros (the narwhal)",
              "kept": ["the one long spiral tusk, straight ahead", "the long tapering whale body with a blunt melon",
                       "no dorsal fin", "two small rounded flippers", "the notched horizontal fluke",
                       "fluke strokes with a wave down the rear third"],
              "changed": ["the tusk is a quarter of the body, not half (the lead law)",
                          "the Etherion sits in the melon at the tusk's root", "a stalk behind the notch carries a sting"],
              "vessel": "no hull is this; the kit's Whale is a four-fold funnel of a mouth, this is a lance on a torpedo"},
    "spindles": [core, tusk] + limbs + [stalk],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": wake(), "Charge": trident(), "Mass": berg(), "Space": drift()},
    "possession": {"top_speed": 26.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0,
                   "feel": "It points where it goes: line the tusk up and drive through; its attack is the fluke slap."},
}
