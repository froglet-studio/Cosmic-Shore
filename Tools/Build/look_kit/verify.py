#!/usr/bin/env python3
"""verify.py - the flatness gate and the other per-effect gates of the look language
(.claude/skills/world-look/references/LOOK_LANGUAGE.md; Docs/Shaders/WORLD_LOOK_SKILL_PLAN.md section 7).

    python3 Tools/Build/look_kit/verify.py crystal_capture        # every gate, a line each; exit 1 on a fail
    python3 Tools/Build/look_kit/verify.py --all                  # every spec under Tools/Build/look_kit/specs/
    python3 Tools/Build/look_kit/verify.py --self-test            # negative controls: each gate fails on a broken spec

Every gate is a MEASUREMENT of the spec's built geometry and its motion (effect.py builds both), so it judges the
effect the game will draw, not the words in the spec. What "lit" means here is the fleet's facing two-tone (CONFIRMED,
Garrett 2026-12-09): a facet's tone is lerp(body, face, facing), so the flatness gate measures DEPTH and FACET
CONTRAST, not whether a shader is Unity's Lit. The audit (audit.py --check) is the gate at the prefab; this is the gate
at the spec. Neither is the sheet: the owner's eye decides (SKILL.md section 4, LESSONS 4).
numpy only.
"""
import argparse
import copy
import glob
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import effect as E  # noqa: E402

# The thresholds, each with where it comes from.
VOLUME_MIN = 0.25          # the burst's thinnest extent / its longest at mid-life: a burst that lies in one plane is a sheet
THIN_RATIO = 0.08          # one piece's thinnest / longest extent: audit.py's THIN_RATIO (a sheet, not a volume)
FACET_DIRECTIONS_MIN = 6   # distinct facet normals per piece: fewer is a slab or a card
BODY_TONE, FACE_TONE = 0.18, 1.0   # the two-tone's ends: the switch ring's face reads ~5.5x its edge-on body (SPINDLE_LOD.md:510)
CREASE_CONTRAST_MIN = 0.12  # mean tone step across a crease, over many views: a smooth or washed surface has none
TONE_RANGE_MIN = 2.5        # area-weighted p90 / p10 tone in one view: facets that land in one bright band fail (rule 4)
FLARE_FACE_MAX = 2.0        # a face may brighten, but a gain past 2x washes the cut out (LESSONS 9)
FLARE_MEAN_MAX = 1.25       # the mean gain over face and body: brightness is not the signal, contrast is
CHASE_FOV_DEG = 60.0        # the chase camera's vertical FOV (vessel-model SKILL.md: "60 degree FOV")
SCREEN_PX = 1080            # a 1080 p screen's height
FEATURE_PX_MIN = 2.0        # LOOK_LANGUAGE rule 9: the feature is at least 2 px on the tile
VIEWS = 96
SECTION_DEPTH_MIN = 0.3     # a swept volume's short diagonal / its long one: under this it is a ribbon seen edge-on
FORBIDDEN_KEYS = ("presets", "looks", "variants", "look_switch")                     # rule 11
ELEMENT_COLOUR_KEYS = ("colour_by_element", "color_by_element", "element_colour", "element_color")  # rule 7


def _views(n=VIEWS, seed=7):
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(n, 3))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def tones(normals: np.ndarray, view: np.ndarray) -> np.ndarray:
    """The facing two-tone: edge-on is the dark body, square-on the bright face (VesselGraph's lerp by facing)."""
    facing = np.abs(normals @ view)
    return BODY_TONE + (FACE_TONE - BODY_TONE) * facing


def creases(soup: np.ndarray) -> list:
    """Pairs of triangles that share an edge and are not coplanar (the seams the two-tone draws)."""
    key = lambda p: tuple(np.round(p, 5))
    edges = {}
    for ti, tri in enumerate(soup):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((key(tri[a]), key(tri[b]))))
            edges.setdefault(k, []).append(ti)
    n = E.face_normals(soup)
    out = []
    for tris in edges.values():
        if len(tris) == 2 and n[tris[0]] @ n[tris[1]] < 0.999:
            out.append(tuple(tris))
    return out


def piece_metrics(soup: np.ndarray) -> dict:
    pts = soup.reshape(-1, 3)
    centred = pts - pts.mean(axis=0)
    # principal extents, so a tilted plate is measured in its own frame
    _, s, vt = np.linalg.svd(centred, full_matrices=False)
    proj = centred @ vt.T
    ext = np.ptp(proj, axis=0)
    n = E.face_normals(soup)
    area = 0.5 * np.linalg.norm(np.cross(soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0]), axis=1)
    dirs = {tuple(np.round(x, 3)) for x in n}
    cr = creases(soup)
    steps, ranges = [], []
    for v in _views():
        t = tones(n, v)
        if cr:
            steps.append(np.mean([abs(t[a] - t[b]) for a, b in cr]))
        order = np.argsort(t)
        cum = np.cumsum(area[order]) / area.sum()
        p10 = t[order][np.searchsorted(cum, 0.10)]
        p90 = t[order][min(len(t) - 1, np.searchsorted(cum, 0.90))]
        ranges.append(p90 / max(p10, 1e-6))
    return {
        "extents": ext,
        "thin_ratio": float(ext.min() / max(ext.max(), 1e-9)),
        "facet_directions": len(dirs),
        "crease_contrast": float(np.mean(steps)) if steps else 0.0,
        "tone_range": float(np.median(ranges)),
        "triangles": len(soup),
    }


def burst_volume(spec: dict, element: str) -> float:
    shards = E.pose(spec, element, 0.6)
    pts = np.concatenate([s.reshape(-1, 3) for s, _ in shards])
    centred = pts - pts.mean(axis=0)
    _, s, vt = np.linalg.svd(centred, full_matrices=False)
    ext = np.ptp(centred @ vt.T, axis=0)
    return float(ext.min() / max(ext.max(), 1e-9))


def px_at(units: float, distance: float) -> float:
    return units / (2 * distance * math.tan(math.radians(CHASE_FOV_DEG) / 2)) * SCREEN_PX


def run(spec: dict, check_meshes: bool = True) -> list:
    """[(gate, rule, ok, detail)]"""
    out = []

    def gate(name, rule, ok, detail):
        out.append((name, rule, bool(ok), detail))

    prim = spec["primitive"]
    gate("not a ring", 5, prim not in E.RING_PRIMITIVES or spec.get("ring_is_object"),
         f"primitive {prim}" + (" (the ring IS the object)" if spec.get("ring_is_object") else ""))
    if prim == "swept_volume":
        return run_swept(spec, out, gate, check_meshes)
    if prim not in ("shard_burst", "shard_shell"):
        gate("builder", "-", False, f"no builder for {prim} yet")
        return out

    elements = list(spec["shards"]["shape_by_element"])
    shapes = sorted({s for el in elements for s in E.shard_shapes(spec, el)})
    for shape in shapes:
        m = piece_metrics(E.shard_mesh(spec, shape))
        gate(f"{shape}: a volume, not a sheet", 1, m["thin_ratio"] >= THIN_RATIO,
             f"thinnest/longest {m['thin_ratio']:.2f} (floor {THIN_RATIO})")
        gate(f"{shape}: faceted", 4, m["facet_directions"] >= FACET_DIRECTIONS_MIN,
             f"{m['facet_directions']} facet directions (floor {FACET_DIRECTIONS_MIN})")
        gate(f"{shape}: facet contrast", 4, m["crease_contrast"] >= CREASE_CONTRAST_MIN,
             f"mean tone step across a crease {m['crease_contrast']:.2f} (floor {CREASE_CONTRAST_MIN})")
        gate(f"{shape}: tone range", 4, m["tone_range"] >= TONE_RANGE_MIN,
             f"p90/p10 tone {m['tone_range']:.2f}x (floor {TONE_RANGE_MIN}x; the switch ring ~5.5x)")
        r_min = min(spec["owner"]["radius_units"])
        thinnest = float(m["extents"].min()) * r_min
        px = px_at(thinnest, spec["distances"]["chase"])
        gate(f"{shape}: reads at the chase camera", 9, px >= FEATURE_PX_MIN,
             f"thinnest {thinnest:.2f} u on the smallest owner = {px:.1f} px at {spec['distances']['chase']} u")

    if prim == "shard_shell":
        _shell_gates(spec, gate)
    else:
        for el in elements:
            vol = burst_volume(spec, el)
            gate(f"{el}: the burst stands out of its plane", 1, vol >= VOLUME_MIN,
                 f"thinnest/longest at mid-life {vol:.2f} (floor {VOLUME_MIN})")
            tris = sum(len(E.shard_mesh(spec, s)) for s in E.shard_shapes(spec, el))
            b = spec["budget"]
            gate(f"{el}: phone budget", 10, tris <= b["triangles"] and len(E.shard_shapes(spec, el)) <= b["renderers"],
                 f"{tris} triangles (budget {b['triangles']}), {len(E.shard_shapes(spec, el))} pieces (budget {b['renderers']})")

    gate("one material", 10, spec["budget"].get("materials", 1) == 1, f"{spec['budget'].get('materials')} material(s)")

    fl = spec.get("flare")
    if fl:
        fg, bg = fl["face_gain"], fl["body_gain"]
        gate("flare is contrast, not brightness", 4,
             bg < 1.0 <= fg <= FLARE_FACE_MAX and (fg + bg) / 2 <= FLARE_MEAN_MAX,
             f"face x{fg}, body x{bg}, mean x{(fg + bg) / 2:.2f} (face <= {FLARE_FACE_MAX}, body < 1, mean <= {FLARE_MEAN_MAX})")

    m = spec["motion"]
    life, payoff = m["life_seconds"], spec["payoff_seconds"]
    gate("never outlasts its payoff", 13, life <= payoff, f"life {life} s, payoff {payoff} s")
    if prim == "shard_shell":
        ends = [E.shell_state(spec, u, c)[1] for c in (False, True) for u in (0.0, 1.0)]
        gate("nothing pops", 13, m["in"] in E.EASES_IN and m["out"] in E.EASES_OUT and max(ends) == 0,
             f"in '{m['in']}', out '{m['out']}'; plate size at each beat's birth and end {max(ends):.2f}")
        travel = [abs(E.shell_state(spec, 0.9, c)[0] - E.shell_state(spec, 0.1, c)[0]) for c in (False, True)]
        gate("motion is a shape: the same plates displaced, not streaked", 6,
             min(travel) > 0 and not any(k in m for k in ("streak", "trail", "ribbon")),
             f"the shell's radius moves {min(travel):.2f}-{max(travel):.2f} owner radii over a beat; no streak geometry")
    else:
        rows = E.layout(spec)
        s0 = max(E.shard_state(spec, r, 0.0)[2] for r in rows)
        o1 = max(E.shard_state(spec, r, 1.0)[3] for r in rows)
        gate("nothing pops", 13, m["in"] in E.EASES_IN and m["out"] in E.EASES_OUT and s0 == 0 and o1 == 0,
             f"in '{m['in']}' (scale at birth {s0:.2f}), out '{m['out']}' (opacity at death {o1:.2f})")
        delays = sorted(r["delay"] for r in rows)
        gate("motion is a shape: strung out, not streaked", 6,
             delays[-1] - delays[0] > 0 and not any(k in m for k in ("streak", "trail", "ribbon")),
             f"departures spread over {delays[-1] - delays[0]:.2f} of the life; no streak geometry")

    keys = set(_all_keys(spec))
    gate("no colour keyed by element", 7, not keys & set(ELEMENT_COLOUR_KEYS),
         "colour: " + str(spec["colour"])[:70])
    gate("one look", 11, not keys & set(FORBIDDEN_KEYS), "no preset, look switch or variant")

    d = spec["distances"]
    far_px = px_at(max(spec["owner"]["radius_units"]) * 2, d["far"])
    gate("names what the far view keeps", 9, far_px >= FEATURE_PX_MIN or bool(d.get("far_note")),
         f"the largest owner is {far_px:.1f} px at {d['far']} u" + ("; far_note given" if d.get("far_note") else ""))
    gate("names the card", 9, bool(d.get("card")), str(d.get("card"))[:70])

    if check_meshes:
        drift = E.check(spec)
        gate("written meshes match the spec", "-", not drift, "; ".join(drift) or "every mesh current")
    return out


def _shell_gates(spec: dict, gate) -> None:
    """The shell's own: it stands out of every plane, it never swallows the owner, and it fits the phone."""
    shell = E.pose_shell(spec, 0.5)
    pts = np.concatenate([s.reshape(-1, 3) for s, _ in shell])
    centred = pts - pts.mean(axis=0)
    _, _, vt = np.linalg.svd(centred, full_matrices=False)
    ext = np.ptp(centred @ vt.T, axis=0)
    vol = float(ext.min() / max(ext.max(), 1e-9))
    gate("the shell stands out of its plane", 1, vol >= VOLUME_MIN, f"thinnest/longest at mid-beat {vol:.2f} (floor {VOLUME_MIN})")
    shape = E.shard_shapes(spec, next(iter(spec["shards"]["shape_by_element"])))[0]
    reach = float(np.linalg.norm(E.shard_mesh(spec, shape).reshape(-1, 3)[:, :2], axis=1).max())
    nearest = min(E.shell_state(spec, u / 50, c)[0] - reach
                  * E.shell_state(spec, u / 50, c)[1] for c in (False, True) for u in range(51))
    gate("the shell clears the body", 3, nearest > 1.0,
         f"the shell's nearest plate edge is {nearest:.2f} owner radii from the centre (the body is 1)")
    tris = len(E.shard_mesh(spec, shape)) * len(E.shell_axes())
    b = spec["budget"]
    gate("phone budget", 10, tris <= b["triangles"] and b["renderers"] >= 1,
         f"{tris} triangles in one mesh (budget {b['triangles']}), {b['renderers']} renderer")


def run_swept(spec: dict, out: list, gate, check_meshes: bool) -> list:
    """The gates for a trail drawn as a volume (R2): every one measures the streak effect.py sweeps along the
    sample swing, the same geometry VolumeTrailGeometry.cs builds."""
    sec, m, own = spec["section"], spec["motion"], spec["owner"]
    sw = spec["swing"]
    mid = 0.5 * sw["seconds"] + 0.5 * m["life_seconds"] * 0.5
    soup = E.swept_pose(spec, min(mid, sw["seconds"]), 1.0)
    if len(soup) == 0:
        gate("a volume, not a sheet", 1, False, "the sample swing built nothing")
        return out
    # measured on the BUILT head section, not read off the spec: its extent across the swing over its extent down the blade
    t_mid = min(mid, sw["seconds"])
    head_p, head_axis = E.swing_state(spec, t_mid, 1.0)
    pts = soup.reshape(-1, 3)
    near = pts[np.linalg.norm(pts - head_p, axis=1) <= sec["head_width_units"]]
    down = np.ptp(near @ head_axis) if len(near) else 0.0
    across = np.ptp(near[:, 1]) if len(near) else 0.0     # the sample swing yaws about Y, so across the swing is Y
    ratio = across / down if down > 1e-9 else 0.0
    gate("the section is a volume, not a ribbon", 1, ratio >= SECTION_DEPTH_MIN,
         f"built head section {across:.2f} u across the swing / {down:.2f} u down the blade = {ratio:.2f} "
         f"(floor {SECTION_DEPTH_MIN}; a camera-facing ribbon is 0)")
    pm = piece_metrics(soup)
    gate("faceted", 4, pm["facet_directions"] >= FACET_DIRECTIONS_MIN,
         f"{pm['facet_directions']} facet directions (floor {FACET_DIRECTIONS_MIN})")
    gate("facet contrast", 4, pm["crease_contrast"] >= CREASE_CONTRAST_MIN,
         f"mean tone step across a crease {pm['crease_contrast']:.2f} (floor {CREASE_CONTRAST_MIN})")
    gate("tone range", 4, pm["tone_range"] >= TONE_RANGE_MIN,
         f"p90/p10 tone {pm['tone_range']:.2f}x (floor {TONE_RANGE_MIN}x; the switch ring ~5.5x)")

    head, depth = sec["head_width_units"], sec["head_width_units"] * sec["depth_ratio"]
    share = head / own["thickness_units"]
    gate("size is a share of the owner", 3, abs(share - sec.get("head_width_share", -1)) < 0.01 and share < 1.0,
         f"head {head} u = {share:.2f} of the blade's {own['thickness_units']} u (spec says {sec.get('head_width_share')})")
    px = px_at(depth, spec["distances"]["chase"])
    gate("reads at the chase camera", 9, px >= FEATURE_PX_MIN,
         f"its thinnest ({depth:.2f} u deep) = {px:.1f} px at {spec['distances']['chase']} u "
         f"(across: {px_at(head, spec['distances']['chase']):.1f} px)")

    b = spec["budget"]
    worst = E.max_triangles(spec)
    built = max(len(E.swept_pose(spec, t, 1.0)) for t in np.linspace(0.0, sw["seconds"] + m["life_seconds"], 12))
    gate("phone budget", 10, worst <= b["triangles"] and built <= worst and spec["prefab"]["count"] <= b["renderers"],
         f"at most {worst} triangles per streak (budget {b['triangles']}; the sample swing peaks at {built}), "
         f"{spec['prefab']['count']} streaks (budget {b['renderers']})")
    gate("one material", 10, b.get("materials", 1) == 1, f"{b.get('materials')} material(s)")

    gate("never outlasts its payoff", 13, m["life_seconds"] <= spec["payoff_seconds"],
         f"life {m['life_seconds']} s, payoff {spec['payoff_seconds']} s")
    born_inside = m["in"] != "born_inside_owner" or head < own["thickness_units"]
    gate("nothing pops", 13,
         m["in"] in E.EASES_IN and m["out"] in E.EASES_OUT and born_inside
         and (m["out"] != "taper" or sec["width_curve_end"] == 0.0),
         f"in '{m['in']}' (head {head} u inside a {own['thickness_units']} u owner: {born_inside}), "
         f"out '{m['out']}' (width at the tail {sec['width_curve_end']})")
    gate("motion is a shape: one volume smeared along its path", 6,
         sec["depth_ratio"] >= SECTION_DEPTH_MIN and not any(k in m for k in ("streak", "ribbon", "lines")),
         "the same lozenge all along, tapering; no line or ribbon geometry")

    keys = set(_all_keys(spec))
    gate("no colour keyed by element", 7, not keys & set(ELEMENT_COLOUR_KEYS), "colour: " + str(spec["colour"])[:70])
    gate("one look", 11, not keys & set(FORBIDDEN_KEYS), "no preset, look switch or variant")
    d = spec["distances"]
    far_px = px_at(head, d["far"])
    gate("names what the far view keeps", 9, far_px >= FEATURE_PX_MIN or bool(d.get("far_note")),
         f"the streak is {far_px:.1f} px at {d['far']} u" + ("; far_note given" if d.get("far_note") else ""))
    gate("names the card", 9, bool(d.get("card")), str(d.get("card"))[:70])
    if check_meshes:
        drift = E.check(spec)
        gate("the prefab carries the spec", "-", not drift, "; ".join(drift) or "every VolumeTrail current")
    return out


def _all_keys(d):
    if isinstance(d, dict):
        for k, v in d.items():
            yield k
            yield from _all_keys(v)
    elif isinstance(d, list):
        for v in d:
            yield from _all_keys(v)


def report(name: str, results: list) -> bool:
    ok = all(r[2] for r in results)
    print(f"{name}: {'PASS' if ok else 'FAIL'}")
    for g, rule, passed, detail in results:
        print(f"  {'ok  ' if passed else 'FAIL'} [rule {rule}] {g}: {detail}")
    return ok


# --------------------------------------------------------------------------------------------------------------------
# Negative controls: a broken copy of the spec must fail the gate that names why
# --------------------------------------------------------------------------------------------------------------------

def _failed(spec, gate_word):
    return [r for r in run(spec, check_meshes=False) if gate_word in r[0] and not r[2]]


def self_test() -> int:
    base = E.load_spec("crystal_capture")
    problems = []

    def expect(label, mutate, gate_word):
        s = copy.deepcopy(base)
        mutate(s)
        if not _failed(s, gate_word):
            problems.append(f"{label}: expected '{gate_word}' to fail")

    def flat(s):
        s["shards"]["thickness"] = 0.005
        s["shards"]["bevel"] = 0.0
    expect("a flat card", flat, "a volume, not a sheet")
    expect("the old flare (3x everywhere)", lambda s: s["flare"].update(face_gain=3.0, body_gain=3.0),
           "flare is contrast")
    expect("the old 3 s drag", lambda s: s["motion"].update(life_seconds=3.0), "never outlasts")
    expect("a pop out", lambda s: s["motion"].update(out="none"), "nothing pops")
    expect("a ring", lambda s: s.update(primitive="ring"), "not a ring")
    def one_flat_piece(s):
        flat(s)
        s["shards"]["count"] = 1
    expect("one flat piece", one_flat_piece, "stands out of its plane")
    expect("an element colour", lambda s: s.update(colour_by_element={"Time": "Jade"}), "no colour keyed")
    expect("a look switch", lambda s: s.update(presets=["a", "b"]), "one look")
    expect("over budget", lambda s: s["shards"].update(count=40), "phone budget")
    expect("a hairline", lambda s: s["owner"].update(radius_units=[0.05, 6.0]), "reads at the chase")
    expect("streaks", lambda s: s["motion"].update(streak=True), "motion is a shape")

    shell = E.load_spec("grizzly_bomb_shell")

    def expect_shell(label, mutate, gate_word):
        sh = copy.deepcopy(shell)
        mutate(sh)
        if not _failed(sh, gate_word):
            problems.append(f"{label}: expected '{gate_word}' to fail")
    expect_shell("a shell that pops in", lambda sh: sh["shell"]["beats"]["flight"].update(in_share=0.0), "nothing pops")
    expect_shell("a shell inside the bomb", lambda sh: sh["shell"]["beats"]["armed"].update(to_radius=0.6), "clears the body")
    if not all(r[2] for r in run(shell, check_meshes=False)):
        problems.append("the bomb shell spec fails its own gates")

    # a smooth, washed surface: a finely tessellated sphere has many directions but no crease contrast
    sphere = _sphere(24)
    m = piece_metrics(sphere)
    if m["crease_contrast"] >= CREASE_CONTRAST_MIN:
        problems.append(f"a smooth sphere passed facet contrast ({m['crease_contrast']:.3f})")

    # and the real spec passes
    if not all(r[2] for r in run(base, check_meshes=False)):
        problems.append("the crystal capture spec fails its own gates")

    # the swept volume (R2): a broken copy of the Swordfish's blade trail fails the gate that names why
    trail = E.load_spec("swordfish_blade_trail")

    def expect_t(label, mutate, gate_word):
        s = copy.deepcopy(trail)
        mutate(s)
        if not _failed(s, gate_word):
            problems.append(f"{label}: expected '{gate_word}' to fail")
    expect_t("the old camera-facing ribbon", lambda s: s["section"].update(depth_ratio=0.02), "a volume, not a ribbon")
    expect_t("the old 0.5 u hairline, flattened", lambda s: s["section"].update(head_width_units=0.1, head_width_share=0.01),
             "reads at the chase")
    expect_t("a fade that ends wide (a pop)", lambda s: s["section"].update(width_curve_end=0.6), "nothing pops")
    expect_t("wider than the blade", lambda s: s["section"].update(head_width_units=14, head_width_share=1.4),
             "size is a share")
    expect_t("a streak that outlasts the swing", lambda s: s["motion"].update(life_seconds=0.6), "never outlasts")
    expect_t("over budget", lambda s: s["section"].update(max_samples=64), "phone budget")
    if not all(r[2] for r in run(trail, check_meshes=False)):
        problems.append("the Swordfish blade trail spec fails its own gates")

    for p in problems:
        print("SELF-TEST FAIL:", p)
    print("verify.py --self-test:", "FAIL" if problems else "ok (20 negative controls)")
    return 1 if problems else 0


def _sphere(n):
    tris = []
    for i in range(n):
        for j in range(2 * n):
            def p(a, b):
                th, ph = math.pi * a / n, math.pi * b / n
                return (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
            a, b, c, d = p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)
            if i > 0:
                tris.append((a, b, d))
            if i < n - 1:
                tris.append((b, c, d))
    return E._outward(np.array(tris))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    names = [os.path.splitext(os.path.basename(p))[0] for p in sorted(glob.glob(os.path.join(E.SPECS, "*.json")))] \
        if a.all else [a.spec]
    if not names or names == [None]:
        ap.error("name a spec or pass --all")
    ok = True
    for n in names:
        ok &= report(n, run(E.load_spec(n)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
