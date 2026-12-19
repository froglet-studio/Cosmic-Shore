"""Phoenix (Kaiju: 50 to 100 crystals): a firebird longer than three cells: a bird's head with a sharp bill and a tall
crest of plumes, broad wings that are fans of flame-tipped feathers, and five enormously long tail streamers that
trail in a travelling wave, each ending in a burning eye.

THE REAL ANIMAL: none, on purpose (the studio's rule: true science or strikingly bonkers; this one is BONKERS). It
borrows two real things: the resplendent quetzal's tail streamers (upper tail coverts far longer than the bird,
trailing and rippling behind it in flight) and a peacock's train feathers, each ending in an ocellus (from memory,
not looked up). A child draws: a bird with spread wings whose feathers end in flames, a crest of plumes on its head,
and a tail of long curling ribbons that is most of its length.
THE HYPERSEA'S: one member a crystal, 100 at its top: the head (phoenix_head), six body rings scaled by place,
deepest at the breast (phoenix_body), a crest of five plumes rising off the crown and streaming back (a streamer
reach and a flame eye each), two wings of six spokes fanned from the shoulder (two flight feathers a spoke,
phoenix_feather, the leading spokes longest), and five tail streamers (9, 11, 14, 11 and 9 reaches of
phoenix_streamer, each ending in a phoenix_eye) fanned out behind the body.
LAID OUT SO NOTHING CROSSES (2026-12-19 look pass): the crest is a crown fanned ROUND the travel axis (its five plumes
on rays 0, 32 and 60 degrees each side of the crown's middle, each eye leaning back by its own amount), so from ahead
the five flame-eyes stand apart as a crown and from the side they step back one behind another. The tail is a flat
fan of straight rays (the outer pair a little above the wing plane, the inner pair a little below, the middle one
straight behind), each streamer's lazy S swinging IN THE PLANE OF ITS OWN RAY and all five in one phase: from ahead
every streamer is a straight spoke (none droops into an arm) and from the side and above no two ever cross.

THREE SHAPES A CHILD DRAWS, AND WHO CARRIES THEM: spread wings of flame-tipped feathers (phoenix_feather); a bird's
head with a crest of plumes (phoenix_head, crest chains of phoenix_streamer + phoenix_eye); a tail of long streamers
ending in flame eyes (phoenix_streamer, phoenix_eye).
EXAGGERATED: the tail streamers (the middle one is 9,270 u, 3.5 times the bird from bill to tail root, 2,625 u; a
quetzal's are about twice its body, from memory), the crest (five plumes of about 2,200 u each, standing up off the
crown), the wings (3,700 u semispan, 1.4 times the bird) and the flames at every feather's end.

WHAT WITHERS (ORDER): from 100 to 50 the streamers shorten (each loses the reach next to its eye, so the eye stays at
its end), in step with the trailing spokes 5, 4 and 3 losing their outer feathers (long primaries, short
secondaries: a bird's wing) and the crest its two outer plumes; at 50 it is a bird with broad wings, a three-plume
crest, a full body and five streamers (2, 3, 4, 3, 2 reaches and their eyes). To 31: the inner feathers of spokes 5
and 4, the two outer streamers (eye first), spokes 3 and 2, and a reach off each of the other three: at 31 it has a
three-plume crest, two-spoke wings and three streamers with eyes. Then: the streamers to one reach, the outer
feathers, the side streamers, the side plumes, the inner feathers, the body from behind, the last streamer, the
last plume; the head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
HEAD = 2.6
BODY = [2.2, 2.5, 2.4, 2.15, 1.85, 1.55]             # body rings' scales over K by place: deepest at the breast
NB = len(BODY)
SHOULDER = 3                                         # the ring the wings root on
SPOKES = 6
SPOKE_ANGLE = [14.0, 0.0, -14.0, -28.0, -42.0, -56.0]   # degrees from straight out (+x), toward the tail (negative)
SPOKE_SCALE = [(2.8, 3.8), (2.7, 3.5), (2.6, 3.1), (2.5, 2.7), (2.4, 2.3), (2.3, 1.9)]   # (inner, outer) over K
DIHEDRAL = 16.0                                      # degrees the wings stand above level (chosen: a raised, heraldic V)
ARM = 30.0                                           # the arm the flight feathers root along, in the shoulder ring's units
SWEEP_BACK = 3.0                                     # each spoke behind roots this much further back along the arm
STAGGER_Y = 9.0                                      # feathers lie in alternate layers, this many feather units apart
CREST = 5
CREST_ROLL = [-60.0, -32.0, 0.0, 32.0, 60.0]           # degrees round the travel axis from the crown's middle: a fanned crown
CREST_LEAN = [0.92, 0.72, 0.5]                        # how far back each eye streams, middle plume to outer: staggered from the side
CREST_FLARE = 1.25                                   # the eye-end of each plume leans out this much further than its root
CREST_SCALE = (3.1, 3.0)                             # (streamer, eye) over K
TAILS = 5
TAIL_N = [9, 11, 14, 11, 9]                          # reaches per streamer, outer to outer: the middle longest
TAIL_ROLL = [-80.0, -100.0, 90.0, 100.0, 80.0]       # degrees round the travel axis each streamer's ray lies on: a flat fan, the
                                                     # outer pair a little above the wing plane's level and the inner pair a little below
TAIL_SPREAD = [44.0, 22.0, 0.0, 22.0, 44.0]         # degrees each streamer opens away from straight behind
TAIL_ROOT_R = [18.0, 9.0, 0.0, 9.0, 18.0]               # how far out from the tail root each streamer leaves, in the ring's units
TAIL_CURL = 0.7                                      # the fan opens this much more by each streamer's end (a peacock's train)
TAIL_WAVE = 12.0                                     # reaches in one wave of a streamer's rest S (chosen)
TAIL_RISE = 10.0                                     # degrees a streamer's S swings in and out of its own ray (chosen)
TAIL_ROOT, TAIL_TAPER = 2.2, 0.975                   # a streamer reach's scale over K at its root, and per reach
EYE = 3.4                                            # a streamer's eye over K


def _u(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _ray(roll, spread):
    """A way spread degrees off straight behind, leaning out along the ray roll degrees round the travel axis (0 = the
    colony's +y, positive toward +x)."""
    r, sp = math.radians(roll), math.radians(spread)
    return (math.sin(sp) * math.sin(r), math.sin(sp) * math.cos(r), -math.cos(sp))


def tail_way(i, j):
    """The way reach j (1-based; the eye is reach TAIL_N[i] + 1) of streamer i trails: back and out along its own ray of
    the star (TAIL_ROLL), opening further toward the end, its lazy S swinging IN THE PLANE OF THAT RAY, every streamer in
    one phase: from ahead each streamer is a straight spoke and no two ever cross. By PLACE (i, j), so a survivor keeps
    its way when a reach withers."""
    u = (j - 1) / max(TAIL_N)
    wave = TAIL_RISE * math.sin(2 * math.pi * (j - 1) / TAIL_WAVE) * (1.0 if TAIL_SPREAD[i] else 0.0)
    return _ray(TAIL_ROLL[i], TAIL_SPREAD[i] * (1.0 + TAIL_CURL * u) + wave)


ALL_IDS = (["head"] + [f"b{j}" for j in range(1, NB + 1)]
           + [f"c{i}{p}" for i in range(CREST) for p in ("s", "e")]
           + [f"w{sd}{k}_{f}" for sd in "rl" for k in range(SPOKES) for f in (1, 2)]
           + [f"t{i}_{j}" for i in range(TAILS) for j in range(1, TAIL_N[i] + 1)] + [f"t{i}_e" for i in range(TAILS)])
assert len(ALL_IDS) == 100, len(ALL_IDS)


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("head")
    return _build(have)


def _build(have):
    items = [("head", "phoenix_head", "head", round(K * HEAD, 4))]
    items += [(f"b{j}", "phoenix_body", "body", round(K * BODY[j - 1], 4)) for j in range(1, NB + 1) if f"b{j}" in have]
    out = CO.chain(items, name="body")
    by = {st["id"]: st for st in out}
    head = by["head"]
    hs = head["s"]
    # the crest: five plumes off the crown, up and streaming back, fanned across
    for i in range(CREST):
        its = []
        if f"c{i}s" in have:
            its.append((f"c{i}s", "phoenix_streamer", "crest", round(K * CREST_SCALE[0], 4)))
        if f"c{i}e" in have:
            its.append((f"c{i}e", "phoenix_eye", "crest", round(K * CREST_SCALE[1], 4)))
        if not its:
            continue
        r = math.radians(CREST_ROLL[i])
        up = math.sqrt(1.0 - CREST_LEAN[abs(i - 2)] ** 2)
        ways = [_u((0.95 * math.sin(r), 0.95 * math.cos(r), -0.3)),
                _u((up * math.sin(CREST_FLARE * r), up * math.cos(CREST_FLARE * r), -CREST_LEAN[abs(i - 2)]))]
        start = (15.0 * hs * math.sin(r), 15.0 * hs * math.cos(r), -8.0 * hs - abs(i - 2) * 8.0 * hs)
        out += CO.chain(its, start=start, back=lambda n, ways=ways: ways[n], side=(math.cos(r), -math.sin(r), 0.0), name=f"crest{i}", first_at_start=False)
    # the wings: six spokes a side off the shoulder ring, two feathers each
    sh = by.get(f"b{SHOULDER}") or by.get("b1") or head
    ss = sh["s"]
    for sd, sx in (("r", 1.0), ("l", -1.0)):
        for k in range(SPOKES):
            its = [(f"w{sd}{k}_{f}", "phoenix_feather", "wing", round(K * SPOKE_SCALE[k][f - 1], 4)) for f in (1, 2) if f"w{sd}{k}_{f}" in have]
            if not its:
                continue
            a = math.radians(SPOKE_ANGLE[k])
            e = math.radians(DIHEDRAL)
            way = _u((sx * math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
            lay = STAGGER_Y * ((k % 3) - 1) * ss
            arm = 24.0 + ARM * (SPOKES - 1 - k) / (SPOKES - 1)      # the leading spokes root out along the arm (the hand)
            start = (sh["p"][0] + sx * arm * ss, sh["p"][1] + lay + arm * ss * math.tan(e), sh["p"][2] - 6.0 * ss - SWEEP_BACK * k * ss)
            side = _u((-way[2] * sx, 0.0, way[0] * sx))         # in the wing's plane, square to the spoke
            side = _u((side[0], 0.0, side[2]))
            out += CO.chain(its, start=start, back=way, side=side, name=f"wing{sd}{k}", first_at_start=False)
    # the tail: five streamers off the last body ring, each ending in its eye
    last = [st for st in out if st["chain"] == "body"][-1]
    root = CO.tail_point(last)
    for i in range(TAILS):
        js = [j for j in range(1, TAIL_N[i] + 1) if f"t{i}_{j}" in have]
        its = [(f"t{i}_{j}", "phoenix_streamer", "tail", round(K * TAIL_ROOT * TAIL_TAPER ** (j - 1), 4)) for j in js]
        ways = [tail_way(i, j) for j in js]
        if f"t{i}_e" in have:
            its.append((f"t{i}_e", "phoenix_eye", "tail", round(K * EYE, 4)))
            ways.append(tail_way(i, TAIL_N[i] + 1))
        if not its:
            continue
        r = math.radians(TAIL_ROLL[i])
        rr = TAIL_ROOT_R[i] * last["s"]
        start = (root[0] + rr * math.sin(r), root[1] + rr * math.cos(r), root[2] + abs(i - 2) * 4.0 * last["s"])
        out += CO.chain(its, start=start, back=lambda n, ways=ways: ways[n], side=(math.cos(r), -math.sin(r), 0.0), name=f"tail{i}", first_at_start=False)
    return out


def _order():
    o = []
    segs = {i: list(range(TAIL_N[i], 0, -1)) for i in range(TAILS)}   # each streamer's reaches, the one by the eye first

    def shorten(keep):
        out = []
        while any(len(segs[i]) > keep[i] for i in range(TAILS)):
            for i in sorted(range(TAILS), key=lambda i: (-(len(segs[i]) - keep[i]), abs(i - 2))):
                if len(segs[i]) > keep[i]:
                    out.append(f"t{i}_{segs[i].pop(0)}")
                    break
        return out

    # 100 -> 50: the streamers shorten next to their eyes, in step with the wings losing the outer feathers of their trailing
    # spokes 5, 4 and 3 (long primaries, short secondaries: a bird's wing) and the crest its outer two plumes
    tail_a = shorten([2, 3, 4, 3, 2])
    other = ["c0e", "c4e", "c0s", "c4s"] + [f"w{sd}{k}_{f}" for k in (5, 4, 3) for f in (2,) for sd in "rl"]
    step = len(tail_a) / len(other)
    wi = 0
    for n, t in enumerate(tail_a):
        o.append(t)
        while wi < len(other) and n + 1 >= (wi + 1) * step - 1e-9:
            o.append(other[wi])
            wi += 1
    o += other[wi:]
    # 50 -> 31: the outer streamers (eye first), wing spoke 2, and the other three streamers shorten
    o += [f"w{sd}{k}_1" for k in (5, 4) for sd in "rl"]
    o += ["t0_e", "t4_e"] + shorten([0, 3, 4, 3, 0])
    o += [f"w{sd}3_1" for sd in "rl"] + [f"w{sd}2_{f}" for f in (2, 1) for sd in "rl"]
    o += shorten([0, 2, 3, 2, 0])
    # 31 -> 1: the streamers to one reach, the outer feathers, the side streamers, the side crest plumes, the inner
    # feathers, the body from behind, the last streamer, the last plume; the head is the last
    o += shorten([0, 1, 1, 1, 0])
    o += [f"w{sd}{k}_2" for k in (1, 0) for sd in "rl"]
    o += ["t1_e", "t3_e"] + shorten([0, 0, 1, 0, 0])
    o += ["c1e", "c3e", "c1s", "c3s"]
    o += [f"w{sd}{k}_1" for k in (1, 0) for sd in "rl"]
    o += ["b6", "b5", "b4", "b3"]
    o += shorten([0, 0, 0, 0, 0]) + ["t2_e"]
    o += ["c2e", "c2s", "b2", "b1"]
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99 and set(ORDER) == set(ALL_IDS) - {"head"}, (len(ORDER), len(set(ORDER)), set(ALL_IDS) - set(ORDER) - {"head"})

# How it moves. The wings: a bird flaps by rotating its wing about the shoulder, the downstroke the power stroke; a
# large bird beats about 1 to 3 times a second (from memory, not looked up). A kaiju beats far slower: 0.12 Hz
# (CHOSEN). One station gets one sine, tilt a quarter cycle from heave, so the wing cannot rotate rigidly about the
# shoulder: it is drawn as a wave running out along each spoke (the tip lags the root, as in a bird's flexible wing
# and the leviathan's beat), the heave growing out along the span (amplitude 0.16 of the semispan at the tip, CHOSEN).
# The streamers: a quetzal's long coverts trail behind it and ripple in a travelling wave running root to tip (from
# memory, not looked up); here each streamer carries a wave down it (amplitude 0.035 of its length at the eye, growing
# as u^1.3, one wave over 0.8 of its length, CHOSEN), each reach tilting, solved joint by joint, so its tail point rides the next crystal. The crest rides the head and
# streams a little; the body heaves with the downstroke (CHOSEN, small).
MOTION = {"kind": "flap", "frequency_hz": 0.12, "squeeze_share": 0.4,
          "wings": {"chains": "wing*", "amplitude_tip": 0.16, "amplitude_pow": 1.6, "span_lag": 0.25,
                    "formula": "a feather at share u of its spoke's reach heaves (up, in the colony's y) by amplitude_tip * wing reach * u^1.6 * sin(2 pi (f t - 0.25 u)), tilting about its own across axis, solved joint by joint as the tail is (worst joint gap moving 8.3 member units)"},
          "tail": {"chains": "tail*", "amplitude_of_length": 0.035, "amplitude_pow": 1.3, "wavelength_share": 0.8,
                   "formula": "a reach at share u of its streamer heaves by 0.035 * streamer length * u^1.3 * sin(2 pi (f t - 0.15 - u / 0.8)), tilting by atan(A_next sin(2 pi dlag) / its length), solved joint by joint so its tail point rides the next crystal (worst joint gap moving 5.7 member units, 0 at rest)"},
          "crest": {"chains": "crest*", "amplitude_tip": 0.06, "formula": "a plume's reaches sway across by 0.06 of the plume's length at the eye, a little behind the head"},
          "body": {"amplitude_share": 0.01, "formula": "the head and rings heave by 0.01 of the wing's reach with the downstroke"},
          "source": "bird flapping 1 to 3 Hz for a large bird (from memory, not looked up), slowed to 0.12 Hz for a kaiju (chosen); "
                    "quetzal tail coverts trailing in a travelling wave (from memory, not looked up); amplitudes and wavelengths chosen"}

COLONY = {"name": "Phoenix", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "kraken",
          "premise": "A firebird longer than three cells: a crested bird's head, wings that are fans of burning feathers, and five tail streamers far longer than the bird, each ending in a burning eye.",
          "science": "Deliberately bonkers, borrowing the quetzal's streaming tail coverts (a travelling wave down each) and a bird's flapping, slowed to a kaiju's 0.12 Hz (chosen).",
          "motion": MOTION}


def _frame(st):
    m = CO.quat_matrix(st["q"])
    return [m[i][0] for i in range(3)], [m[i][1] for i in range(3)], [m[i][2] for i in range(3)]


def _solve_chain(ch, amps, lags, out, extra=None):
    """Joint by joint: each member heaves (colony y) by its amplitude at its lag and tilts so its tail point rides the
    next member's crystal: with the next one dA ahead in amplitude and dphi behind in phase, the tilt is the
    quarter-cycle part of that heave over the member's length (atan(A_next sin dphi / length))."""
    for n, st in enumerate(ch):
        ln = CO.load_part(st["part"])["rear"] * st["s"]
        if n + 1 < len(ch):
            dphi = 2 * math.pi * (lags[n + 1] - lags[n])
            tilt = math.atan2(amps[n + 1] * math.sin(dphi), ln)
        else:
            tilt = out[ch[n - 1]["id"]]["tilt"] if n else 0.0
        x, y, fw = _frame(st)
        m = {"a": (0.0, amps[n], 0.0), "lag": lags[n], "tilt": TILT_SIGN * tilt, "hinge": tuple(_u(CO._cross(fw, (0.0, 1.0, 0.0))))}
        if extra:
            m.update(extra)
        out[st["id"]] = m


def motion(c, sts):
    """Each station's share of the beat (colony.MOTION_FORMULA): the wings beat as a wave running out each spoke, the
    streamers carry a travelling wave root to eye, each member's tilt solved joint by joint; the crest sways."""
    out, chains = {}, {}
    for st in sts:
        chains.setdefault(st["chain"], []).append(st)
    f_w, f_t = MOTION["wings"], MOTION["tail"]
    reach = 0.0
    for name, ch in chains.items():
        if name.startswith("wing"):
            reach = max(reach, sum(CO.load_part(s["part"])["rear"] * s["s"] for s in ch))
    reach = reach or 1.0
    body_amp = MOTION["body"]["amplitude_share"] * reach
    for name, ch in chains.items():
        if name == "body":
            for st in ch:
                out[st["id"]] = {"a": (0.0, body_amp, 0.0), "lag": 0.0}
        elif name.startswith("wing") or name.startswith("tail"):
            wing = name.startswith("wing")
            L = reach if wing else (sum(CO.load_part(s["part"])["rear"] * s["s"] for s in ch) or 1.0)
            amps, lags, d = [], [], 0.0
            for st in ch:
                u = d / L
                if wing:
                    amps.append(f_w["amplitude_tip"] * reach * u ** f_w["amplitude_pow"] + body_amp)
                    lags.append(f_w["span_lag"] * u)
                else:
                    amps.append(f_t["amplitude_of_length"] * L * u ** f_t["amplitude_pow"] + body_amp * (1 - u))
                    lags.append(0.15 + d / (f_t["wavelength_share"] * L))
                d += CO.load_part(st["part"])["rear"] * st["s"]
            _solve_chain(ch, amps, lags, out)
        elif name.startswith("crest"):
            L = sum(CO.load_part(s["part"])["rear"] * s["s"] for s in ch) or 1.0
            for n, st in enumerate(ch):
                w = MOTION["crest"]["amplitude_tip"] * L * (n + 1) / len(ch)
                out[st["id"]] = {"a": (0.0, body_amp, w), "lag": 0.1 * (n + 1)}
    return out


TILT_SIGN = 1.0

# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins. Time leads (the streamers that ripple and the wings that beat are its propulsion and rhythm);
# Space next (the broad vanes of the flight feathers); Ruby leads the colour (a firebird), Gold next (the flame eyes,
# the crest and the wingtips).
EXPRESSES = ("Time", "Ruby")
RECIPE = [
    ({"part": "phoenix_head"}, "Charge", "Gold"),             # the bill: a stab
    ({"part": "phoenix_body"}, "Mass", "Ruby"),               # the breast and body: the bulk
    ({"part": "phoenix_eye"}, "Charge", "Gold"),              # the burning eyes (tail and crest): the stings at the ends
    ({"chain": "crest"}, "Space", "Gold"),                    # the crest plumes: gold
    ({"id": r"w[rl][0-5]_2"}, "Space", "Gold"),               # the flame-tipped outer feathers: gold tips
    ({"part": "phoenix_feather"}, "Time", "Ruby"),            # the inner flight feathers: the beat
    ({"id": r"t[0-4]_(1|2|3)"}, "Time", "Blue"),              # a blue band at the streamers' roots (hot at the root)
    ({"id": r"t[0-4]_(7|8|9)"}, "Time", "Jade"),              # a jade band down the streamers (a quetzal's sheen)
    ({"part": "phoenix_streamer"}, "Time", "Ruby"),           # the streamers: Time, ruby
]
