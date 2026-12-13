"""Leviathan (Kaiju: 50 to 100 crystals): a manta ray the size of a kaiju, wider and longer than three cells: a wide
diamond of wing, two horns curling forward at the mouth, and a whip of a tail.

THE REAL ANIMAL: the giant oceanic manta (Mobula birostris) flies through the water on its pectoral fins: a disc
about twice as wide as it is long, the wingtips pointed and swept back, the cephalic lobes either side of a wide
terminal mouth, five pairs of gill slits on the trunk, and a thin tail about as long as the disc (from memory, not
looked up). A child draws: a wide diamond with pointed corners, two horns at the front, a long thin tail.
THE HYPERSEA'S: one member a crystal, 100 at its top: the head (a wide mouth between two big paddle lobes curling
forward and in), a trunk of gill bands scaled by place so the disc's middle is a diamond (widest behind the head,
narrowing to the tail), the pelvic fins at the tail's root, a whip tail, and each wing a CRESCENT of four spar chains
side by side across the chord. Every panel is TAPER times the one inside it and narrows by TAPER along itself, so a
spar's rims run on as one straight edge and the chord narrows evenly out along the wing's mid line; that line turns
back as it goes out (SWEEP), so the leading edge is convex and sweeps back to a pointed, back-curved tip and the
trailing edge is a smooth concave curve; every spar ends in a tip that closes to a point. At rest the wings stand in
a shallow arch (the tips raised ARCH of the semispan), so from ahead it is a smile, not a line.
DELIBERATELY BONKERS: its size (more than three cells across) and its tail (longer than the disc).

WHAT WITHERS: the tail shortens from its tip the whole way down. The wings lose the trailing spar first (tip to root),
then the outer panels of the other three, the further back the sooner, so at 50 it is a three-spar crescent whose
edge steps are small (panels near the tip are small); then the third spar goes and the leading two shorten, so at 31
it is a slimmer crescent on a full trunk with head, lobes, pelvic fins and a stub of tail. Below that the tail, the
wings, the pelvic fins, then the trunk from behind; the head is the last.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

K = CO.KAIJU
HEAD = 1.5                          # the head's scale over K
GILL = [1.56, 1.52, 1.42, 1.28, 1.12, 0.94, 0.76]   # the trunk bands' scales over K, by place: the disc's diamond, widest
                                    # behind the head, narrowing to the tail (parts/leviathan_gill.py: 54 u half-width at 1)
GILLS = len(GILL)
FLANK = 0.9                         # where a spar's root sits: this share of the trunk's half-width (inside its flank)
PANEL = CO.load_part("leviathan_panel")
L_P, R_P = PANEL["rear"], 22.0      # a panel's length along its spar and half-width across it, at scale 1
TAPER = 0.72                        # each panel is TAPER times the one inside it (parts/leviathan_panel.py ends that narrow)
SPARS = 4                           # spars across the chord, leading (0) to trailing (3)
REACH = 10                          # members on each spar: 9 panels, then a tip
SWEEP = math.radians(46.0)          # how far the wing's mid-chord line has turned back by the tip (chosen: the crescent)
SWEEP_POW = 2.0                     # the turn grows outward (convex leading edge, concave trailing edge)
ARCH = 0.11                         # the tips stand this share of the semispan above the root at rest (chosen: a shallow smile)
PELVIC = 1.7                        # the tail root's scale over K
TAIL = 100 - 1 - GILLS - 2 * SPARS * REACH - 1
TAIL_ROOT, TAIL_TAPER = 1.45, 0.95
STAGGER = 1.0                       # a spar behind withers as if it reached this many panels further out (the crescent narrows)


def _trunk():
    """The head and the gill bands, nose first along -z."""
    items = [("head", "leviathan_head", "head", round(K * HEAD, 4))] + [(f"g{i}", "leviathan_gill", "body", round(K * GILL[i - 1], 4)) for i in range(1, GILLS + 1)]
    return CO.chain(items, name="trunk")


def _flank(trunk, z):
    """The trunk's half-width at z (u): read off the bands, each as wide as its scale says, joined straight."""
    pts = []
    for st in trunk:
        rear = CO.tail_point(st)[2]
        pts.append((0.5 * (st["p"][2] + rear), 54.0 * st["s"]))
    pts.sort()
    if z <= pts[0][0]:
        return pts[0][1]
    if z >= pts[-1][0]:
        return pts[-1][1]
    for (z0, w0), (z1, w1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            return w0 + (w1 - w0) * (z - z0) / (z1 - z0)


def _wing(sign, trunk):
    """One wing (sign +1 right, -1 left): SPARS spars side by side across the chord, each a chain of panels that are
    TAPER times narrower each step, so the chord narrows evenly with the distance out along the wing's mid line; the
    mid line turns back as it goes (SWEEP), so the leading edge is convex and the trailing edge concave: a crescent.
    Panel i of every spar sits on one chord line, the spars at even shares of the chord."""
    gill = CO.load_part("leviathan_gill")
    z_front = trunk[0]["p"][2] - 0.25 * 60.0 * K * HEAD                # the root chord starts behind the lobes
    z_rear = CO.tail_point(trunk[-1])[2] + 0.3 * gill["rear"] * K * GILL[-1]
    c0 = z_front - z_rear
    s0 = c0 / (SPARS * 2 * R_P)
    D = L_P * s0 / (1 - TAPER)                                         # the mid line's length to where the chord is nothing
    mid0 = 0.5 * (z_front + z_rear)
    x0 = FLANK * _flank(trunk, mid0)
    # the mid line, walked in fine steps: heading phi(t) from +x, turning back (-z) as it goes out
    n_int = 2000
    path, mx, mz, lead_arc, ex0 = [], x0, mid0, 0.0, None
    for k in range(n_int + 1):
        t = D * k / n_int
        ph = SWEEP * (t / D) ** SWEEP_POW
        nx, nz = math.sin(ph), math.cos(ph)                            # the chord's way, forward
        off = c0 * (1 - t / D) * (0.5 - 0.5 / SPARS)                   # where the leading spar runs
        ex, ez = mx + nx * off, mz + nz * off
        if ex0 is not None:
            lead_arc += math.hypot(ex - ex0[0], ez - ex0[1])
        ex0 = (ex, ez)
        path.append((lead_arc, mx, mz, nx, nz))
        mx += math.cos(ph) * D / n_int
        mz -= math.sin(ph) * D / n_int
    pts = {}                                                           # (j, i) -> point, i = 0 .. REACH
    for i in range(REACH + 1):
        want = L_P * s0 * (1 - TAPER ** i) / (1 - TAPER)               # panel i starts where the leading spar's panels end
        _, mx, mz, nx, nz = next((q for q in path if q[0] >= want), path[-1])
        c = c0 * TAPER ** i
        for j in range(SPARS):
            off = c * (0.5 - (j + 0.5) / SPARS)
            px, pz = mx + nx * off, mz + nz * off
            pts[(j, i)] = (px, pz)
    for j in range(SPARS):                                             # the root panels reach in to the trunk's flank, ending
        (x1, z1), (xr, zr) = pts[(j, 1)], pts[(j, 0)]                  # where the next panel starts (no slit between them)
        xr = FLANK * _flank(trunk, zr)
        dl = math.hypot(x1 - xr, z1 - zr)
        pts[(j, 0)] = (x1 - (x1 - xr) * L_P * s0 / dl, z1 - (z1 - zr) * L_P * s0 / dl)
    semi = max(p[0] for p in pts.values())
    out = []
    for j in range(SPARS):
        for i in range(REACH):
            px, pz = pts[(j, i)]
            nx_, nz_ = pts[(j, i + 1)]
            y = ARCH * semi * ((px - x0) / (semi - x0)) ** 2 if px > x0 else 0.0
            y1 = ARCH * semi * ((nx_ - x0) / (semi - x0)) ** 2
            d = CO._unit([nx_ - px, y1 - y, nz_ - pz])                 # the way the spar runs: out to the next panel
            side = CO._unit([-d[2], 0.0, d[0]])                        # in the wing's plane, square to the spar
            part = "leviathan_tip" if i == REACH - 1 else "leviathan_panel"
            s = s0 * TAPER ** i
            out.append({"id": f"w{'rl'[sign < 0]}{j}_{i + 1}", "part": part, "role": "limb",
                        "p": [round(sign * px, 2), round(y, 2), round(pz, 2)],
                        "q": CO.quat_facing([-sign * d[0], -d[1], -d[2]], [sign * side[0], 0.0, side[2]]), "s": round(s, 4),
                        "chain": f"wing{'rl'[sign < 0]}{j}", "u": round(i / (REACH - 1), 4)})
    return out


def _tail(trunk):
    items = [("pel", "leviathan_pelvic", "tail", round(K * PELVIC, 4))]
    items += [(f"t{i}", "leviathan_tail", "tail", round(K * TAIL_ROOT * TAIL_TAPER ** (i - 1), 4)) for i in range(1, TAIL + 1)]
    return CO.chain(items, start=CO.tail_point(trunk[-1]), name="tail", first_at_start=False)


def _full():
    trunk = _trunk()
    return trunk + _wing(1, trunk) + _wing(-1, trunk) + _tail(trunk)


FULL = _full()
BY_ID = {st["id"]: st for st in FULL}


def _outer(key):
    """How soon a wing panel withers (higher first): its place out along its spar, the trailing spars sooner (so the
    trailing edge goes before the leading edge at the same place)."""
    j, i = int(key[0]), int(key.split("_")[1])
    return i + STAGGER * j + (100 if j == SPARS - 1 else 0)


def _order():
    """Every member but the head, in the order it withers (first to go first). The tail shortens from its tip while
    the wings lose panels outermost and trailing first, both wings in step, so the wing stays a crescent, slimmer and
    shorter; below 31 the rest of the tail and wings go, the pelvic fins, then the trunk from behind; the head last."""
    keys = sorted({k[2:] for k in BY_ID if k.startswith("w")})
    jj, ii = (lambda k: int(k[0])), (lambda k: int(k.split("_")[1]))
    # by 50 crystals: the trailing spar, tip to root, then the next three spars' outer panels (the crescent shortens
    # with tiny steps at its edge, since panels near the tip are small); by 31 the third spar goes and the leading two
    # shorten again; below that the rest, outermost first
    a = sorted([k for k in keys if jj(k) == SPARS - 1], key=lambda k: -ii(k))
    rest = sorted([k for k in keys if jj(k) < SPARS - 1], key=lambda k: (-(ii(k) + STAGGER * jj(k)), jj(k)))
    a += rest[:12]
    b = sorted([k for k in rest[12:] if jj(k) == SPARS - 2], key=lambda k: -ii(k))
    c = sorted([k for k in rest[12:] if jj(k) < SPARS - 2], key=lambda k: (-(ii(k) + 2 * jj(k)), jj(k)))
    wing = []
    for k in a + b + c:
        wing += ["wr" + k, "wl" + k]
    tail = [f"t{i}" for i in range(TAIL, 0, -1)]
    keep_tail = 2
    first = 100 - 31                                                   # members gone by 31 crystals
    tail_now = tail[:TAIL - keep_tail]
    wing_now = wing[:first - len(tail_now)]
    o, wi, ti = [], 0, 0
    while len(o) < first:                                              # the tail and the wings wither together, in step
        if ti < len(tail_now) and (wi >= len(wing_now) or ti * len(wing_now) <= wi * len(tail_now)):
            o.append(tail_now[ti])
            ti += 1
        else:
            o.append(wing_now[wi])
            wi += 1
    o += tail[TAIL - keep_tail:] + wing[len(wing_now):] + ["pel"]
    o += [f"g{i}" for i in range(GILLS, 0, -1)]
    return o


ORDER = _order()
assert len(ORDER) == 99 and len(set(ORDER)) == 99 and set(ORDER) == set(BY_ID) - {"head"}, (len(ORDER), len(set(ORDER)))

# How it moves (science). A manta flies by oscillatory ("mobuliform") flapping of its pectoral fins: each wing beats
# up and down with an amplitude growing from root to tip, while a wave runs out along the span (the tip lags the root)
# and back across the chord (the trailing edge lags the leading edge, less than one wave over the chord). Fish,
# Schreiber, Moored, Liu, Dong and Bart-Smith 2016 (Aerospace 3:20, "Hydrodynamic performance of aquatic flapping:
# efficiency of underwater flight in the manta") measured the beat of Manta birostris and found a propulsive
# efficiency near 0.89. The numbers below are FROM MEMORY, NOT LOOKED UP, or CHOSEN: a real manta beats about once
# every 2 to 3 s (from memory); the tip's half-stroke is about a fifth of the semispan (chosen, near what the films
# show); the tip lags the root by 0.3 of a cycle (chosen) and the trailing edge the leading edge by 0.03 (chosen,
# far below the chordwise wave number of about 0.4 reported for mantas, from memory: Moored et al. 2011, because a
# rigid panel cannot bend across the chord: at 0.1 the four spars parted by about 500 u at the tip mid-beat). A kaiju beats
# slowly: 0.15 Hz (chosen). The lobes unroll and roll a little each beat (chosen: the real lobes unroll to feed); the
# tail does nothing: it trails, and the beat runs down it as a small wave.
MOTION = {"kind": "flap", "frequency_hz": 0.15, "squeeze_share": 0.5,
          "wings": {"chains": "wing*", "amplitude_tip": 0.2, "amplitude_pow": 2.4, "span_lag": 0.3, "chord_lag": 0.03,
                    "formula": "a panel at share u of the semispan (|x| / semispan) and spar j (0 leading .. 3 trailing) heaves by "
                               "amplitude_tip * semispan * u^2.4 * sin(2 pi (f t - span_lag u - chord_lag j / 3)), and tilts about its "
                               "own chord by the wave's slope"},
          "lobes": {"radius_open": 1.0, "radius_furled": 0.82, "formula": "the head is scaled across by 1.0 -> 0.82 -> 1.0 each beat"},
          "tail": {"chain": "tail", "amplitude_tip": 0.03, "amplitude_pow": 1.5, "wavelength": 1.0, "lag_cycles": 0.3,
                   "formula": "a reach at share u along the tail heaves by amplitude_tip * tail length * u^1.5, lagging 0.3 + u cycles"},
          "source": "Fish, Schreiber, Moored, Liu, Dong and Bart-Smith 2016, Aerospace 3:20 (manta flapping); chordwise wave number from memory "
                    "(Moored, Dewey, Smits and Haj-Hariri 2011), not looked up"}

COLONY = {"name": "Leviathan", "tier": "Kaiju", "crystals": (50, 100), "hurt_to": 30, "symmetry": 2, "becomes": "kraken",
          "premise": "A manta ray wider and longer than three cells: a diamond of wing that flaps in a slow wave, two horns at its mouth, a whip of a tail.",
          "science": "Mobuliform flapping: each wing heaves with an amplitude growing to the tip, a wave running out along the span and back across the chord (Fish et al. 2016).",
          "motion": MOTION}
SEMISPAN = max(abs(st["p"][0]) + CO.load_part(st["part"])["rear"] * st["s"] for st in FULL if st["chain"].startswith("wing"))


def layout(c):
    have = set(ORDER[99 - (c - 1):]) if c > 1 else set()
    have.add("head")
    return [dict(st, p=list(st["p"]), q=list(st["q"])) for st in FULL if st["id"] in have]


def motion(c, sts):
    """Each station's share of the beat (colony.MOTION_FORMULA): wing panels heave by their place on the span and the
    chord, and tilt by the wave's slope; the head furls its lobes; the tail trails the beat."""
    out = {}
    w, tl = MOTION["wings"], MOTION["tail"]
    tail = [st for st in FULL if st["chain"] == "tail"]
    tail_len = math.dist(tail[0]["p"], CO.tail_point(tail[-1]))
    for st in sts:
        if st["chain"].startswith("wing"):
            m = CO.quat_matrix(st["q"])
            out_dir = (-m[0][2], -m[1][2], -m[2][2])                    # the panel's own -z: out along its spar
            mid = abs(st["p"][0]) + out_dir[0] * math.copysign(1.0, st["p"][0]) * 0.5 * CO.load_part(st["part"])["rear"] * st["s"]
            u = min(1.0, mid / SEMISPAN)
            j = int(st["id"][2])
            amp = w["amplitude_tip"] * SEMISPAN * u ** w["amplitude_pow"]
            hinge = CO._unit(CO._cross(out_dir, (0.0, 1.0, 0.0)))     # turns the outward way toward +y for a positive tilt
            slope = amp * 2 * math.pi * w["span_lag"] / SEMISPAN
            out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": w["span_lag"] * u + w["chord_lag"] * j / (SPARS - 1),
                             "tilt": -math.atan(slope), "hinge": hinge}
        elif st["chain"] == "tail":
            u = math.dist(tail[0]["p"], st["p"]) / tail_len
            amp = tl["amplitude_tip"] * tail_len * u ** tl["amplitude_pow"]
            out[st["id"]] = {"a": (0.0, amp, 0.0), "lag": tl["lag_cycles"] + u / tl["wavelength"],
                             "tilt": -math.atan(amp * 2 * math.pi / (tl["wavelength"] * tail_len)), "hinge": (1.0, 0.0, 0.0)}
        elif st["id"] == "head":
            out[st["id"]] = {"sq": (MOTION["lobes"]["radius_open"], MOTION["lobes"]["radius_furled"])}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5: one multi-element, multi-domain form; ladder/recipes.py).
# First match wins; a selector names a part, a role, a chain prefix or an id (regular expression).
EXPRESSES = ("Space", "Blue")      # its largest element share and its largest domain share
RECIPE = [
    ({"part": "leviathan_head"}, "Charge", "Blue"),
    ({"part": "leviathan_gill"}, "Mass", "Jade"),    # the trunk's diamond: Mass
    ({"part": "leviathan_pelvic"}, "Mass", "Jade"),
    ({"part": "leviathan_tail"}, "Time", "Blue"),    # the whip tail
    ({"part": "leviathan_tip"}, "Space", "Jade"),    # jade wingtips
    ({"part": "leviathan_panel"}, "Space", "Blue"),  # the great wings: Space
]
