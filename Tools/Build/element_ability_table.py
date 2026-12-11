#!/usr/bin/env python3
"""
element_ability_table.py — the fleet's element -> ability -> level-5-upgrade table,
read from the SHIPPED ASSETS AND CODE rather than from any document.

    python3 Tools/Build/element_ability_table.py                  # whole fleet
    python3 Tools/Build/element_ability_table.py Dolphin Sparrow  # named vessels
    python3 Tools/Build/element_ability_table.py --element Space  # one column, fleet-wide
    python3 Tools/Build/element_ability_table.py --gaps           # only the rows that disagree
    python3 Tools/Build/element_ability_table.py --json           # machine-readable
    python3 Tools/Build/element_ability_table.py --brief Squirrel # no prose, no action names

Each element row now carries the ability's authored description and its control on every
platform (pad, keyboard, mouse, phone), and each vessel ends with its CORE controls (bindings
no element ability owns - the Squirrel's drift) and its OMNI crystal pickup effects, read off
R_VesselActionHandler's three action lists, Resources/TouchControlProfiles.asset and the
vessel's impact container (vesselCrystalEffects + omniCrystalRetirement).

WHY IT READS THREE SOURCES AND NOT ONE
--------------------------------------
An element's ability is authored in one place and IMPLEMENTED in two others, and the
three drift:

  1. Assets/Resources/ElementalAbilityMaps/{Vessel}.asset
       the DECLARATION: ability name, input, the unlock level / latch policy, and the
       level-5 upgrade's name and prose. It carries NO numbers -- see channel 3.
       `/vessel` SKILL.md 2: this asset is a record of intent -- an `UpgradeLabel` is
       documentation until something gates on it.

  2. `IsUpgradeActive(Element.X)` call sites
       the LEVEL-5 UPGRADE, actually. This is the replicated NetElementUnlocks bit, and
       it is the only thing that makes an upgrade real. A map row with an UpgradeLabel and
       no reachable gate is prose.

  3. ElementalFloats and `ElementalScaling.*` call sites
       the SCALING, actually -- and it is PARAMETER-addressed. Every scaled number
       declares an ElementalFloat (or a bespoke `...AtFullSpace` / `...AtRestCharge`
       endpoint pair) on the asset or component that OWNS it, so it can only ever reach
       that number.

       The generic channel is GONE: the map used to carry MultiplierAtFullLevel +
       MinMultiplier, read back through `handler.Multiplier(element)`, which addressed
       an ELEMENT and never a parameter. Measured at removal: of eight hulls two used
       the fleet-wide boost read as intended, FOUR pinned their map entry to 1.0 purely
       to defend against it, and TWO were silently applying one element twice to one
       ability. That is why a map multiplier of 1 used to be ambiguous on its face --
       there is now no such value to disambiguate.
       Docs/ElementalAbilitySystem/ELEMENT_SCALING_UNIFICATION.md.

Sources 2 and 3 live in C# that a given vessel may or may not REACH, so the join is a
reference walk from the vessel prefab through its wired action SOs, executors, and
impact-effect containers -- never a naming convention. Where a site takes its element or
its endpoints from a serialized field, the value is read from the asset instance the walk
actually arrived at, so the numbers reported are that vessel's numbers.

This is a READER (`Docs/TOOLING.md`): it writes nothing, records no ledger entry, and
needs no ship contract. It never opens Unity.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "Assets")
MAP_DIR = os.path.join(ASSETS, "Resources", "ElementalAbilityMaps")
VESSEL_PREFABS = os.path.join(ASSETS, "_Prefabs", "Spacevessels")
SCRIPTS = os.path.join(ASSETS, "_Scripts")

ELEMENTS = {1: "Charge", 2: "Mass", 3: "Space", 4: "Time"}
ELEMENT_ORDER = ["Charge", "Mass", "Space", "Time"]  # the HUD row's order
ELEMENT_BY_NAME = {v: k for k, v in ELEMENTS.items()}

# InputEvents -> (pad control, keyboard control). Mirrors InputHintBindingMap's table
# (Assets/_Scripts/UI/Elements/InputHintBindingMap.cs) -- the same derivation the ability
# lockup draws its control chip from. A blank is honest: a passive ability has no button,
# and several pad buttons have no keyboard twin.
INPUT_EVENTS = {
    0: ("FullSpeedStraightAction", "", ""),
    1: ("RightStickAction", "RT", "R-Shift"),
    2: ("LeftStickAction", "LT", "L-Shift"),
    3: ("FlipAction", "RB", "E"),
    4: ("IdleAction", "", ""),
    5: ("MinimumSpeedStraightAction", "", ""),
    6: ("Button1Action", "A", "Space"),
    7: ("Button2Action", "B", "T"),   # T since 2026-10-14 (R is the Vessel Studio reset)
    8: ("Button3Action", "X", "Q"),
    9: ("NodeTapAction", "", ""),
    10: ("SelfTapAction", "", ""),
    11: ("OnlyRightStickAction", "RT", "R-Shift"),
    12: ("OnlyLeftStickAction", "LT", "L-Shift"),
    13: ("BothSticksAction", "LT+RT", "Both shifts"),
    14: ("Button4Action", "Y", "F"),
}


TOUCH_PROFILES = os.path.join(ASSETS, "Resources", "TouchControlProfiles.asset")
VESSEL_CLASS = {"Manta": 1, "Dolphin": 2, "Rhino": 3, "Urchin": 4, "Grizzly": 5, "Squirrel": 6,
                "Serpent": 7, "Shrike": 10, "Sparrow": 11, "Scarab": 12, "Butterfly": 13,
                "Thresher": 14, "Stoat": 15, "BrittleStar": 16, "Angler": 17, "Goby": 18,
                "Wrasse": 19, "Orca": 20, "Honeyguide": 23}   # VesselClassType
CORE_ABILITIES = {1: "Drift"}                                 # CoreAbility (OmniCrystal has no input)
# TouchGlyph, as TouchControlsHud draws it. On a ThumbLifts phone the RIGHT thumb lifting is the
# pad's LT and the LEFT is RT (Tools/Build/author_touch_profiles.py).
TOUCH_GLYPH = {1: "lift left thumb", 2: "lift right thumb", 3: "lift either thumb",
               4: "lift both thumbs", 5: "thumbs apart"}
THUMB_LIFT_EVENTS = {1: "lift left thumb", 11: "lift left thumb", 2: "lift right thumb",
                     12: "lift right thumb", 13: "lift both thumbs", 4: "both thumbs off"}
# One-thumb mouse scheme (SingleStickMouseInputStrategy): LMB / RMB raise the trigger events.
MOUSE_EVENTS = {2: "LMB", 12: "LMB", 1: "RMB", 11: "RMB", 13: "LMB+RMB"}

GUID_RE = re.compile(r"guid:\s*([0-9a-f]{32})")
DOC_SPLIT_RE = re.compile(r"^--- !u!\d+ &\d+.*$", re.M)


# ───────────────────────── source scanning ─────────────────────────

def blank_comments(src: str) -> str:
    """Replace comment bodies with spaces, preserving every offset and newline, so a
    regex match's offset still maps to the real line number."""
    out = list(src)
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c == '"' or c == "'":
            q, i = c, i + 1
            while i < n and src[i] != q:
                i += 2 if src[i] == "\\" else 1
            i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                out[i] = " "
                i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "*":
            while i < n and not (src[i] == "*" and i + 1 < n and src[i + 1] == "/"):
                if src[i] != "\n":
                    out[i] = " "
                i += 1
            for j in range(i, min(i + 2, n)):
                out[j] = " "
            i += 2
        else:
            i += 1
    return "".join(out)


_CODE_ONLY_CACHE = {}


def code_only(path: str, src: str) -> str:
    """`src` with comment bodies AND string-literal bodies blanked.

    `blank_comments` deliberately preserves strings -- the call-site scanners read real
    arguments (`Element.Time`), never text. The static-call follow is the one consumer that
    must NOT see text, because it matches a bare `TypeName.` and a type name is exactly the
    sort of thing prose talks about: one doc comment in `VesselTransformer` mentioning
    `ScarabVesselTransformer.Roll()` and two `[Tooltip]` strings in `ScarabAnimation` naming
    `ScarabVesselTransformer.CurrentTopSpeed` were enough to hang the Scarab's Snap Dash gate
    on the Manta, the Rhino and the Squirrel -- three fabricated disagreements, on hulls that
    do not carry that component at all.

    A string's body is blanked in place so every offset and line number still maps."""
    hit = _CODE_ONLY_CACHE.get(path)
    if hit is not None:
        return hit
    out = list(blank_comments(src))
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c == '"' or c == "'":
            q, i = c, i + 1
            while i < n and src[i] != q:
                if src[i] != "\n":
                    out[i] = " "
                i += 2 if src[i] == "\\" else 1
            i += 1
        elif c == "/" and i + 1 < n and src[i + 1] in "/*":
            # already blanked by blank_comments; skip to its end the same way it did
            if src[i + 1] == "/":
                while i < n and src[i] != "\n":
                    i += 1
            else:
                while i < n and not (src[i] == "*" and i + 1 < n and src[i + 1] == "/"):
                    i += 1
                i += 2
        else:
            i += 1
    result = "".join(out)
    _CODE_ONLY_CACHE[path] = result
    return result


def args_at(src: str, open_paren: int):
    """Split the top-level, comma-separated arguments of the call whose '(' is at
    open_paren. Returns (list_of_arg_strings, index_after_close)."""
    depth, i, n = 0, open_paren, len(src)
    start, args = open_paren + 1, []
    while i < n:
        c = src[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                args.append(src[start:i])
                return [a.strip() for a in args], i + 1
        elif c == "," and depth == 1:
            args.append(src[start:i])
            start = i + 1
        i += 1
    return [], n


CALL_RES = {
    # kind          regex over comment-blanked source (matches up to and incl. the '(')
    "upgrade":  re.compile(r"IsUpgradeActive\s*\("),
    "map":      re.compile(r"\.Multiplier\s*\(\s*Element\.(\w+)\s*\)"),
    "scale":    re.compile(r"ElementalScaling\.(Multiplier|ReplicatedMultiplier|MultiplierFromRest|Scale)\s*\("),
    "growth":   re.compile(r"ElementalScaling\.(RoundGrowthFactor|RoundGrowthFactorForLevel)\s*\("),
    "raw":      re.compile(r"ElementalScaling\.(Level01|MeetsQualitativeThreshold)\s*\("),
    # A FOURTH channel: a bespoke lerp fed by a direct level read, with its endpoints
    # declared beside it rather than passed at the call (UrchinSlipActionSO's ghost
    # seconds). Reported only when the file declares an AtRest/AtFull pair NAMED for the
    # element -- which is what keeps the HUD's and the comeback system's level reads,
    # which scale nothing, out of the table.
    "level":    re.compile(r"\.(GetLevel|GetNormalizedLevel)\s*\(\s*Element\.(\w+)\s*\)"),
}

PROP_RE = re.compile(r"public\s+(?:static\s+)?float\s+(\w+)\s*=>\s*([\w.]+)\s*;")

# Field scanning is LINE-BASED on purpose. The obvious single regex --
# `(?:\[[^\]]*\]\s*)*(?:public|private|...)?\s*float\s+(\w+)\s*=\s*(-?[0-9.]+)f?;`
# -- is all-optional at its head and backtracks catastrophically: 15.2s over 151 files,
# three quarters of the tool's entire runtime, for a job that is one pass over lines.
FLOAT_LINE_RE = re.compile(r"\bfloat\s+(\w+)\s*=\s*(-?[0-9.]+)f?\s*;")
BOOL_LINE_RE = re.compile(r"\bbool\s+(\w+)\s*(?:=\s*(true|false)\s*)?;")
ELEM_LINE_RE = re.compile(r"\bElement\s+(\w+)\s*=\s*Element\.(\w+)\s*;")
DECL_HEAD_RE = re.compile(r"^\s*(?:\[[^\]]*\]\s*)*(?:public|private|protected|internal|static|readonly|const|\s)*")


def scan_fields(src: str):
    """{float field: default}, {Element field: name}, {serialized bool field: C# default}.

    The bool's DEFAULT is load-bearing, not bookkeeping: Unity applies only the keys a prefab's
    YAML actually carries, so a serialized bool that is ABSENT there ships its C# initializer
    (the vessel contract's rule 4-i). `turnUpgradeShieldsTrail` is absent on ten of twelve
    vessel prefabs and initialized `false`, so a guard that only read authored YAML called that
    branch LIVE on every one of them -- which is how the Scarab's retired `Armored Switch` read
    as wired."""
    floats, elems, bools = {}, {}, {}
    lines = src.split("\n")
    for i, line in enumerate(lines):
        if "float " in line:
            m = FLOAT_LINE_RE.search(line)
            if m and DECL_HEAD_RE.match(line).end() >= line.index("float"):
                floats.setdefault(m.group(1), float(m.group(2)))
        if "Element " in line:
            m = ELEM_LINE_RE.search(line)
            if m:
                elems.setdefault(m.group(1), m.group(2))
        if "bool " in line:
            m = BOOL_LINE_RE.search(line)
            # [SerializeField] may sit on this line or up to two above it (a Tooltip in
            # between is the house style).
            window = "\n".join(lines[max(0, i - 3):i + 1])
            if m and "SerializeField" in window:
                bools.setdefault(m.group(1), m.group(2) != "false")
    return floats, elems, bools


def scan_symbols(prescanned):
    """Project-wide {property -> backing field} and {field -> code default}.

    An endpoint is regularly authored on a DIFFERENT script from the one that reads it
    (`DeployTeamCrystalActionExecutor` reads `so.CooldownMultiplierAtFullTime`, declared on
    `DeployTeamCrystalActionSO`), and that SO carries no elemental site of its own -- so
    resolving the name inside the reading file alone finds nothing and the tool reports a
    scaling site with no numbers. The lookup has to span the project."""
    props, floats = {}, {}
    for src in prescanned:
        for m in PROP_RE.finditer(src):
            props.setdefault(m.group(1), m.group(2).split(".")[-1])
        for field, value in scan_fields(src)[0].items():
            floats.setdefault(field, value)
    return props, floats


def scan_scripts():
    """(site index, blanked sources that declare an elemental endpoint).

    One walk over _Scripts serves both: the per-file site index, and the project-wide
    symbol table an endpoint authored on another script needs."""
    index, endpoint_sources = {}, []
    for dirpath, _dirs, files in os.walk(SCRIPTS):
        for name in files:
            if not name.endswith(".cs"):
                continue
            path = os.path.join(dirpath, name)
            try:
                raw = open(path, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            # The prefilter is part of the contract, not an optimisation: a file it drops
            # is invisible to every later stage. `UrchinSlipActionSO` names none of the
            # first three and scales the whole Slip ability through the fourth.

            has_endpoint = "AtFull" in raw or "AtRest" in raw or "Multiplier" in raw
            if not has_endpoint and not any(
                    k in raw for k in ("IsUpgradeActive", "ElementalScaling",
                                       ".Multiplier(Element.", "GetLevel(Element.",
                                       "GetNormalizedLevel(Element.")):
                continue
            src = blank_comments(raw)
            if has_endpoint:
                endpoint_sources.append(src)
            line_of = _line_indexer(src)
            sites = []
            for kind, rx in CALL_RES.items():
                for m in rx.finditer(src):
                    if kind == "map":
                        sites.append(dict(kind="map", element=m.group(1),
                                          element_field=None, args=[],
                                          line=line_of(m.start()), fn=None,
                                          near=_nearby(src, m.start())))
                        continue
                    if kind == "level":
                        sites.append(dict(kind="level", element=m.group(2),
                                          element_field=None, args=[],
                                          line=line_of(m.start()), fn=m.group(1),
                                          near=_nearby(src, m.start())))
                        continue
                    open_paren = src.index("(", m.start())
                    args, _ = args_at(src, open_paren)
                    fn = m.group(1) if m.lastindex else None
                    elem, elem_field = _element_from_args(kind, args, fn)
                    sites.append(dict(kind=kind, element=elem, element_field=elem_field,
                                      args=args, line=line_of(m.start()), fn=fn,
                                      near=_nearby(src, m.start())))
            # A file with no indexed CALL SITE is still worth keeping when it DECLARES an
            # ElementalFloat in a C# initializer: `follow_static_calls` can only hop to a
            # script the index knows, and `ScarabBallForge` -- a STATIC class, so no
            # serialized field and no call site -- carries the Scarab's whole SPACE scaling.
            if not sites and not CSHARP_EF_RE.search(src):
                continue
            floats, elems, bools = scan_fields(src)
            index[path] = dict(
                sites=sites,
                props={m.group(1): m.group(2).split(".")[-1] for m in PROP_RE.finditer(src)},
                floats=floats, elems=elems, bools=bools, src=src,
            )
    return index, endpoint_sources


def _nearby(src: str, offset: int, back=400):
    """Identifiers in the innermost parenthesised group the site sits inside -- enough to
    spot a serialized bool that switches the branch off for a particular vessel.

    Scoped to the enclosing group rather than to a window of preceding characters, because
    a DISJUNCT is not a guard: `if (shielded || (massUpgradeShieldsTrail && ...Active(...)))`
    puts two serialized bools in view and only the conjoined one gates the call. A window
    picked up `shielded: 0` and declared the Squirrel's Heavy Trail dead while its real
    gate was authored ON."""
    depth, i, start = 0, offset, max(0, offset - back)
    while i > start:
        c = src[i]
        if c == ")":
            depth += 1
        elif c == "(":
            if depth == 0:
                break
            depth -= 1
        i -= 1
    return set(re.findall(r"[_A-Za-z]\w*", src[i:offset]))


def _line_indexer(src: str):
    starts = [0]
    for i, c in enumerate(src):
        if c == "\n":
            starts.append(i + 1)
    import bisect
    return lambda off: bisect.bisect_right(starts, off)


def _element_from_args(kind, args, fn):
    """(literal element name, serialized-field name) — exactly one is set, or neither."""
    if kind == "growth":
        return "Mass", None            # the round-growth curve is Mass by construction
    for a in args:
        # Optionally namespace-qualified: `Element.Charge` AND
        # `CosmicShore.Data.Element.Charge`. The Manta's bomb bay writes the qualified form
        # (its file already has a `CosmicShore.Data` using, so the author was disambiguating
        # by hand), and a pattern anchored on the bare spelling dropped BOTH of that vessel's
        # level-5 gates -- which then read as `UPGRADE IS PROSE`, i.e. as a design gap, for
        # two upgrades that are fully implemented.
        m = re.fullmatch(r"(?:\w+\.)*Element\.(\w+)", a)
        if m and m.group(1) in ELEMENT_BY_NAME:
            return m.group(1), None
    if kind == "upgrade" and len(args) == 1:
        a = args[0].split(".")[-1]
        if re.fullmatch(r"[_A-Za-z]\w*", a):
            return None, a             # element comes from a serialized field
    return None, None


# ───────────────────────── asset graph ─────────────────────────

def build_guid_index():
    guid_to_path = {}
    for dirpath, _dirs, files in os.walk(ASSETS):
        for name in files:
            if not name.endswith(".meta") or not name.endswith(
                    (".cs.meta", ".asset.meta", ".prefab.meta")):
                continue
            meta = os.path.join(dirpath, name)
            try:
                with open(meta, encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        if line.startswith("guid:"):
                            guid_to_path[line.split()[1].strip()] = meta[:-5]
                            break
            except OSError:
                pass
    return guid_to_path


def documents(text: str):
    """Split a Unity YAML file into per-object documents (script guid, body)."""
    parts = DOC_SPLIT_RE.split(text)
    for body in parts:
        m = re.search(r"m_Script:\s*\{fileID:\s*\d+,\s*guid:\s*([0-9a-f]{32})", body)
        yield (m.group(1) if m else None), body


def walk_from(prefab_path, guid_to_path, script_index, max_depth=3):
    """Every (indexed script .cs or None, owning asset path, document body) the vessel
    prefab reaches, through its wired action SOs, its executors and vessel-root components,
    and its impact-effect containers -- a reference walk, never a naming convention."""
    seen, found = set(), []
    queue = [(prefab_path, 0)]
    while queue:
        path, depth = queue.pop(0)
        if path in seen or not os.path.isfile(path):
            continue
        seen.add(path)
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for script_guid, body in documents(text):
            cs = guid_to_path.get(script_guid) if script_guid else None
            found.append((cs, path, body))
            if depth >= max_depth:
                continue
            for g in set(GUID_RE.findall(body)):
                if g == script_guid:
                    continue
                target = guid_to_path.get(g)
                if target and target.endswith((".asset", ".prefab")) and target not in seen:
                    queue.append((target, depth + 1))
    return found


ELEMENTAL_FLOAT_RE = re.compile(
    r"^([ \t]*)(\w+):[ \t]*\n"
    r"\1[ \t]+Enabled:[ \t]*(\d+)[ \t]*\n"
    r"\1[ \t]+Value:[ \t]*(-?[\d.]+)[ \t]*\n"
    r"\1[ \t]+Min:[ \t]*(-?[\d.]+)[ \t]*\n"
    r"\1[ \t]+Max:[ \t]*(-?[\d.]+)[ \t]*\n"
    r"\1[ \t]+element:[ \t]*(\d+)[ \t]*$", re.M)


def elemental_floats(body: str, owner: str):
    """The THIRD scaling channel: `ElementalFloat` (Assets/_Scripts/Controller/Vessel).

    It carries no call site at all -- element, Min and Max are serialized on the asset and
    `EvaluateLive` lerps Min->Max over level/10 -- so a tool that indexed only C# call sites
    reports `NO SCALING` for an element that demonstrably scales. The Squirrel's Mass slot is
    exactly that: `trailVolume` 1 -> 2.5 on element 2, authored and enabled on the prefab,
    with nothing in code naming Mass."""
    out = []
    for m in ELEMENTAL_FLOAT_RE.finditer(body):
        _indent, field, enabled, _value, lo, hi, element = m.groups()
        name = ELEMENTS.get(int(element))
        if not name:
            continue
        out.append({
            "kind": "elemental-float", "element": name, "field": field,
            "enabled": enabled == "1", "min": float(lo), "max": float(hi),
            "site": f"{field} (ElementalFloat)", "script": "",
            "asset": os.path.relpath(owner, ROOT), "call": "EvaluateLive",
            "endpoints": [], "disabled_by": None if enabled == "1" else "Enabled",
        })
    return out


PREFAB_MOD_RE = re.compile(
    r"-\s*target:\s*\{fileID:\s*(-?\d+)[^}]*\}\s*\n"
    r"\s*propertyPath:\s*([\w.]+)\s*\n"
    r"\s*value:\s*([^\n]*)\n", re.M)

_EF_KEYS = {"Enabled", "Value", "Min", "Max", "element", "UseFloor", "Floor"}


def elemental_float_overrides(body: str, owner: str):
    """ElementalFloats authored as NESTED-PREFAB-INSTANCE OVERRIDES.

    A vessel prefab that nests its skimmer (or any component) as a prefab instance does not
    serialize that component's fields as a block -- it serializes one `m_Modifications` entry
    per changed field, scattered and in arbitrary order among every other override on the same
    target. `ELEMENTAL_FLOAT_RE` matches a contiguous block and is therefore structurally blind
    to them, which reported `NO SCALING` for the Squirrel's SPACE slot while
    `Skimmer.Scale` is authored right there at 15 -> 30 on element 3 and read live on every
    frame. Six of the twelve vessel prefabs author a float this way.

    Entries are grouped by (target fileID, field name), which is what makes one target's
    `Scale.Min` distinguishable from another's."""
    groups = defaultdict(dict)
    for m in PREFAB_MOD_RE.finditer(body):
        target, path, value = m.group(1), m.group(2), m.group(3).strip()
        field, _dot, key = path.rpartition(".")
        if not field or key not in _EF_KEYS:
            continue
        groups[(target, field)][key] = value

    out = []
    for (_target, field), keys in groups.items():
        if "element" not in keys or "Min" not in keys or "Max" not in keys:
            continue
        try:
            name = ELEMENTS.get(int(keys["element"]))
            lo, hi = float(keys["Min"]), float(keys["Max"])
        except ValueError:
            continue
        if not name:
            continue
        # An override block that does not restate Enabled is inheriting the nested prefab's
        # own value; report it as enabled rather than inventing a disabled float, and say so.
        enabled = keys.get("Enabled", "1") == "1"
        out.append({
            "kind": "elemental-float", "element": name, "field": field,
            "enabled": enabled, "min": lo, "max": hi,
            "site": f"{field} (ElementalFloat, nested-prefab override)", "script": "",
            "asset": os.path.relpath(owner, ROOT), "call": "EvaluateLive",
            "endpoints": [], "disabled_by": None if enabled else "Enabled",
        })
    return out


CSHARP_EF_RE = re.compile(
    r"ElementalFloat\s+(\w+)\s*=\s*\n?\s*ElementalFloat\s*\.\s*Multiplier\s*\(\s*"
    r"(-?[\d.]+)f?\s*,\s*(-?[\d.]+)f?\s*,\s*Element\s*\.\s*(\w+)\s*,\s*(-?[\d.]+)f?\s*\)")


def csharp_elemental_floats(cs_path: str, src: str, owner: str):
    """ElementalFloats whose endpoints live in a C# FIELD INITIALIZER rather than in YAML.

    Two cases, and the second is not a corner: (a) a STATIC class can hold no serialized field
    at all, so `ScarabBallForge.BallSizeScale` -- the Scarab's whole SPACE scaling -- exists
    only here; and (b) Unity applies only the keys an asset's YAML actually carries, so a float
    added to the C# after an asset was last written ships its initializer (the vessel
    contract's rule 4-i). Reporting the YAML alone therefore answers a different question from
    "what does this vessel fly on".

    A field found in BOTH is reported once, from the YAML, which is the value that wins the
    moment anyone re-saves the asset."""
    out = []
    for m in CSHARP_EF_RE.finditer(src):
        field, lo, hi, element, floor = m.groups()
        if element not in ELEMENT_BY_NAME:
            continue
        out.append({
            "kind": "elemental-float", "element": element, "field": field,
            "enabled": True, "min": float(lo), "max": float(hi),
            "site": f"{field} (ElementalFloat, C# initializer, floor {float(floor):g})",
            "script": os.path.relpath(cs_path, ROOT),
            "asset": os.path.relpath(owner, ROOT), "call": "EvaluateLive",
            "endpoints": [], "disabled_by": None,
        })
    return out


def follow_static_calls(reached, script_index):
    """One more hop: a STATIC call from a reached script into another indexed one.

    Reachability through serialized references misses a static class outright, because
    nothing ever holds a reference to it. `ScarabBallForge` is referenced by no prefab and
    no asset in the project -- it is reached only as `ScarabBallForge.<member>` from an
    effect SO that IS wired -- so a walk that stopped at references reported the Scarab's
    Space multiplier as authored-but-never-read when it is read on every ball forged."""
    names = {os.path.splitext(os.path.basename(cs))[0]: cs for cs in script_index}
    out, seen = list(reached), {cs for cs, _o, _b in reached if cs}
    frontier = [(cs, owner, body) for cs, owner, body in reached if cs]
    while frontier:
        nxt = []
        for cs, owner, body in frontier:
            info = script_index.get(cs)
            if info is not None:
                src = info["src"]
            else:
                try:
                    src = open(cs, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
            # Code only. An un-indexed script is read RAW here, so without this a doc comment
            # is indistinguishable from a call -- see code_only's note.
            src = code_only(cs, src)
            for name in set(re.findall(r"\b([A-Z]\w+)\s*\.", src)):
                target = names.get(name)
                if target and target not in seen and target != cs:
                    seen.add(target)
                    entry = (target, owner, body)
                    out.append(entry)
                    nxt.append(entry)
        frontier = nxt
    return out


def yaml_value(body: str, field: str):
    m = re.search(rf"^\s*{re.escape(field)}:\s*(-?[\d.]+)\s*$", body, re.M)
    return float(m.group(1)) if m else None


# ───────────────────────── the map asset ─────────────────────────

def parse_map(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    vessel = os.path.splitext(os.path.basename(path))[0]
    entries, cur = [], None
    for line in text.splitlines():
        m = re.match(r"\s*-\s+Element:\s*(\d+)", line)
        if m:
            cur = {"element": ELEMENTS.get(int(m.group(1)), f"?{m.group(1)}")}
            entries.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"\s{4}(\w+):\s*(.*)$", line)
        if m:
            cur[m.group(1)] = m.group(2).strip()
            cur["_last"] = m.group(1)
        elif re.match(r"\s{6}\S", line) and cur.get("_last"):
            cur[cur["_last"]] = (cur[cur["_last"]] + " " + line.strip()).strip()
    for e in entries:
        e.pop("_last", None)
    return vessel, entries


def fnum(entry, key, default):
    try:
        return float(entry.get(key, default))
    except (TypeError, ValueError):
        return default


# ───────────────────────── the rest of the kit ─────────────────────────
# The map asset names only the four ELEMENT abilities. A pilot also flies the hull's core
# controls (the Squirrel's drift, the Manta's yaw-steer) and an omni crystal does something
# per hull. Both are read from the prefab and its impact container, by reference.

def touch_profile(vessel):
    """The hull's row in Resources/TouchControlProfiles.asset, or None (default thumb lifts)."""
    vid = VESSEL_CLASS.get(vessel)
    if vid is None or not os.path.isfile(TOUCH_PROFILES):
        return None
    text = open(TOUCH_PROFILES, encoding="utf-8", errors="replace").read()
    for block in re.split(r"^  - vessel:", text, flags=re.M)[1:]:
        if int(block.split()[0]) != vid:
            continue
        def pairs(name, key):
            m = re.search(rf"^    {name}:\n((?:    -.*\n|      .*\n)*)", block, re.M)
            if not m:
                return {}
            return {int(a): int(b) for a, b in
                    re.findall(rf"-\s*{key}:\s*(\d+)\s*\n\s*glyph:\s*(\d+)", m.group(1))}
        def ints(name):
            m = re.search(rf"^    {name}:\s*\[([^\]]*)\]", block, re.M)
            if m:
                return [int(x) for x in re.findall(r"\d+", m.group(1))]
            m = re.search(rf"^    {name}:\n((?:    - .*\n)*)", block, re.M)
            return [int(x) for x in re.findall(r"-\s*(\d+)", m.group(1))] if m else []
        flag = lambda f: (yaml_value(block, f) or 0) == 1
        return {"scheme": "TotemButtons" if flag("scheme") else "ThumbLifts",
                "glyphs": pairs("glyphs", "element"), "core": pairs("coreGlyphs", "core"),
                "toggles": ints("toggleElements"), "display_only": ints("displayOnlyElements"),
                "tilt_steer": flag("tiltSteersWhileIdle"), "idle_full": flag("idleFullThrottle")}
    return None


def asset_name(guid, guid_to_path):
    path = guid_to_path.get(guid)
    # A guid no .meta carries is a dangling reference in the shipped asset - say so.
    return os.path.splitext(os.path.basename(path))[0] if path else f"MISSING ASSET (guid {guid})"


def action_lists(prefab_text, guid_to_path):
    """{list name: {input id: [action asset names]}} off the vessel's R_VesselActionHandler."""
    out = {}
    for name in ("_inputEventShipActions", "_gamepadActionOverrides", "_touchActionOverrides"):
        m = re.search(rf"^  {name}:(.*?)(?=^  \w)", prefab_text, re.M | re.S)
        lists = {}
        if m:
            for ev, body in re.findall(r"- InputEvent:\s*(\d+)\s*\n\s*ShipActions:\s*\n((?:\s*- \{.*\}\s*\n)*)",
                                       m.group(1)):
                lists[int(ev)] = [asset_name(g, guid_to_path) for g in GUID_RE.findall(body)]
        out[name] = lists
    return out


def phone_control(profile, element_id=None, input_id=None, core_id=None):
    if profile is None:
        profile = {"scheme": "ThumbLifts", "glyphs": {}, "core": {}, "toggles": [],
                   "display_only": []}
    if element_id is not None and element_id in profile["glyphs"]:
        return TOUCH_GLYPH.get(profile["glyphs"][element_id], "?")
    if core_id is not None and core_id in profile["core"]:
        return TOUCH_GLYPH.get(profile["core"][core_id], "?")
    if element_id is not None and element_id in profile["display_only"]:
        return "card is display only"
    if profile["scheme"] == "TotemButtons":
        tog = " (toggle)" if element_id in profile["toggles"] else ""
        return f"card button{tog}"
    return THUMB_LIFT_EVENTS.get(input_id, "card button")


def vessel_kit(vessel, entries, guid_to_path):
    """The hull's controls on every platform, its core (non-element) controls, and its omni
    crystal effect. Element abilities are matched to bindings by the map's own Input."""
    prefab = os.path.join(VESSEL_PREFABS, f"{vessel}.prefab")
    text = open(prefab, encoding="utf-8", errors="replace").read() if os.path.isfile(prefab) else ""
    lists = action_lists(text, guid_to_path)
    shared = lists["_inputEventShipActions"]
    pc = {**shared, **lists["_gamepadActionOverrides"]}   # Keyboard / mouse resolve here too
    touch = {**shared, **lists["_touchActionOverrides"]}
    profile = touch_profile(vessel)

    # The pad raises RightStick (1) where a phone raises OnlyRightStick (11) for the same
    # trigger, so bindings are grouped by SLOT, not by event id.
    def slot(ev):
        return {11: 1, 12: 2}.get(ev, ev)
    claimed = {slot(int(fnum(e, "Input", 0))) for e in entries} - {0}
    # An action an element ability already runs is that ability (the Manta's Yastri turns on
    # either trigger; its Soar is the phone's both-thumbs-off), never a core control.
    owned = set()
    for ev in list(pc) + list(touch):
        if slot(ev) in claimed:
            owned.update(pc.get(ev, []) + touch.get(ev, []))
    core = []
    for sl in sorted({slot(ev) for ev in set(pc) | set(touch)}):
        if sl in claimed:
            continue
        pc_names = [n for ev in pc if slot(ev) == sl for n in pc[ev]]
        touch_names = [n for ev in touch if slot(ev) == sl for n in touch[ev]]
        if set(pc_names + touch_names) <= owned:
            continue
        # A pad binding the ability already runs, on a thumb its phone card says it uses
        # ("lift either thumb"), is that ability's other side however the phone wires it.
        if pc_names and set(pc_names) <= owned and sl in (1, 2) and profile and \
                any(g == 3 for g in profile["glyphs"].values()):
            continue
        names = pc_names or touch_names
        is_drift = any("drift" in n.lower() for n in names)
        pad, key = INPUT_EVENTS.get(sl, ("", "", ""))[1:]
        core.append({
            "name": "Drift" if is_drift else ", ".join(names),
            "pad": pad if pc_names else "", "key": key if pc_names else "",
            "mouse": MOUSE_EVENTS.get(sl, "") if pc_names else "",
            "phone": (phone_control(profile, input_id=sl, core_id=1 if is_drift else None)
                      if touch_names else "not on phone"),
            "pc_actions": pc_names, "touch_actions": touch_names,
        })
    # Touch-only rows the pad lacks (the Manta soars on both thumbs off) show above via `touch`.

    omni = {"effects": [], "retirement": ""}
    for g in dict.fromkeys(GUID_RE.findall(text)):
        path = guid_to_path.get(g, "")
        if not path.endswith(".asset"):
            continue
        body = open(path, encoding="utf-8", errors="replace").read()
        if "vesselCrystalEffects:" not in body or "vesselPrismEffects" not in body:
            continue
        m = re.search(r"^  vesselCrystalEffects:\s*\n((?:  - .*\n)*)", body, re.M)
        if m:
            omni["effects"] = [asset_name(x, guid_to_path) for x in GUID_RE.findall(m.group(1))]
        m = re.search(r"^  omniCrystalRetirement:.*guid:\s*([0-9a-f]{32})", body, re.M)
        if m:
            omni["retirement"] = asset_name(m.group(1), guid_to_path)
        break
    return {"profile": profile, "core": core, "omni": omni, "pc": pc, "touch": touch}


# ───────────────────────── the join ─────────────────────────

def rows_for_vessel(vessel, map_path, guid_to_path, script_index, symbols, max_depth):
    _v, entries = parse_map(map_path)
    prefab = os.path.join(VESSEL_PREFABS, f"{vessel}.prefab")
    reached = walk_from(prefab, guid_to_path, script_index, max_depth) \
        if os.path.isfile(prefab) else []
    # Every document the walk touched, for resolving an endpoint authored on an asset OTHER
    # than the one whose script reads it.
    reached = follow_static_calls(reached, script_index)
    bodies = [(owner, body) for _cs, owner, body in reached]

    per_element = defaultdict(lambda: {"upgrade": [], "map": [], "scale": []})
    # Serialized ElementalFloats, both shapes: a contiguous block on an asset or a plain
    # component, and the scattered `m_Modifications` entries a NESTED PREFAB INSTANCE writes.
    seen_fields = set()
    for _cs, owner, body in reached:
        for ef in elemental_floats(body, owner) + elemental_float_overrides(body, owner):
            per_element[ef["element"]]["scale"].append(ef)
            seen_fields.add(ef["field"])
    # ...and the ones whose endpoints exist only in a C# field initializer. YAML wins where
    # both exist, so this runs second and skips a field already reported.
    for cs, owner, _body in reached:
        if not cs:
            continue
        info = script_index.get(cs)
        try:
            src = info["src"] if info else open(cs, encoding="utf-8",
                                                errors="replace").read()
        except OSError:
            continue
        for ef in csharp_elemental_floats(cs, src, owner):
            if ef["field"] in seen_fields:
                continue
            seen_fields.add(ef["field"])
            per_element[ef["element"]]["scale"].append(ef)
    for cs, owner, body in reached:
        info = script_index.get(cs) if cs else None
        if info is None:
            continue
        for site in info["sites"]:
            element = site["element"]
            if site["element_field"]:
                element = resolve_element_field(site["element_field"], info, body)
            if element not in ELEMENT_BY_NAME:
                continue
            bucket = {"upgrade": "upgrade", "map": "map",
                      "scale": "scale", "growth": "scale", "raw": "scale",
                      "level": "scale"}[site["kind"]]
            described = describe_site(site, cs, owner, info, body, bodies, symbols)
            if described is not None:
                per_element[element][bucket].append(described)

    rows = []
    for entry in entries:
        element = entry.get("element", "?")
        hits = per_element.get(element, {"upgrade": [], "map": [], "scale": []})
        rows.append(build_row(vessel, entry, hits))
    return rows


def resolve_element_field(field, info, body):
    m = re.search(rf"^\s*{re.escape(field)}:\s*(\d+)\s*$", body, re.M)
    if m:
        # An AUTHORED value wins outright - including 0, Element.None, which means "no gate".
        # Falling back to the C# initializer on a None reported a gate the asset had switched
        # off (the Thresher's forked skim-boost effect read as a Charge L5 gate).
        return ELEMENTS.get(int(m.group(1)))
    return info["elems"].get(field)


def find_authored(field, own_body, bodies):
    """(value, source-asset) for a serialized field: the site's own document first, then
    anything else the vessel reaches."""
    v = yaml_value(own_body, field)
    if v is not None:
        return v, None
    for owner, body in bodies:
        v = yaml_value(body, field)
        if v is not None:
            return v, owner
    return None, None


def guard_state(site, info, own_body):
    """A serialized bool in the same condition, authored FALSE on this vessel, means the
    branch is dead here even though the code is reachable -- the Dolphin reaches the
    Squirrel's Heavy Trail gate with `massUpgradeShieldsTrail: 0`."""
    for name in site.get("near", ()):
        if name not in info["bools"]:
            continue
        m = re.search(rf"^\s*{re.escape(name)}:\s*(\d+)\s*$", own_body, re.M)
        if m:
            if m.group(1) == "0":
                return name
            continue
        # Absent from the YAML: Unity ships the C# initializer, so an unauthored `false`
        # is just as dead as an authored 0 -- and far more common.
        if not info["bools"][name]:
            return f"{name} (unauthored, C# default false)"
    return None


def describe_site(site, cs, owner, info, body, bodies, symbols):
    out = {
        "kind": site["kind"],
        "site": f"{os.path.basename(cs)}:{site['line']}",
        "script": os.path.relpath(cs, ROOT),
        "asset": os.path.relpath(owner, ROOT),
        "call": site["fn"] or "IsUpgradeActive",
        "endpoints": [],
        "disabled_by": guard_state(site, info, body),
    }
    if site["kind"] in ("level", "raw"):
        # Endpoints are declared beside the read, not passed to it: take the file's own
        # float fields whose names END in this element, which is the convention the
        # bespoke-endpoint channel already follows (`ghostSecondsAtFullTime`).
        el = site["element"]
        for field in info["floats"]:
            if not re.search(rf"At(?:Rest|Resting|Full){el}$", field):
                continue
            value, elsewhere = find_authored(field, body, bodies)
            src = "asset"
            if value is None:
                value, src = info["floats"][field], "code default"
            out["endpoints"].append({"field": field, "value": value, "from": src,
                                     "authored_on": os.path.relpath(elsewhere, ROOT)
                                     if elsewhere else out["asset"]})
        if not out["endpoints"] and site["kind"] == "level":
            return None          # a level read that scales nothing (HUD, comeback system)
    if site["kind"] in ("scale", "growth"):
        props, floats = symbols
        for arg in site["args"]:
            token = arg.split(".")[-1].strip()
            if not re.fullmatch(r"[_A-Za-z]\w*", token) or token in ("status", "_status"):
                continue
            if re.fullmatch(r"Element\.\w+", arg):
                continue
            field = info["props"].get(token) or props.get(token, token)
            value, elsewhere = find_authored(field, body, bodies)
            src = "asset"
            if value is None:
                value, src = info["floats"].get(field, floats.get(field)), "code default"
            if value is None:
                continue
            out["endpoints"].append({"field": field, "value": value, "from": src,
                                     "authored_on": os.path.relpath(elsewhere, ROOT)
                                     if elsewhere else out["asset"]})
    return out


def build_row(vessel, entry, hits):
    element = entry.get("element", "?")
    at_full = fnum(entry, "MultiplierAtFullLevel", 1.0)
    input_id = int(fnum(entry, "Input", 0))
    label = entry.get("AbilityLabel", "").strip()
    upgrade_label = entry.get("UpgradeLabel", "").strip()
    designed = bool(label) and "(open design slot)" not in label

    map_live = any(not h["disabled_by"] for h in hits["map"])
    scale_sites = dedupe(hits["scale"], by_endpoints=True)
    live_scale = [x for x in scale_sites if not x["disabled_by"] and not is_inert(x)]
    upgrade_sites = dedupe(hits["upgrade"])

    notes = []
    if not designed:
        notes.append("OPEN DESIGN SLOT — nothing authored")
    else:
        live_gates = [g for g in upgrade_sites if not g["disabled_by"]]
        if upgrade_label and not live_gates:
            notes.append("UPGRADE IS PROSE — no live IsUpgradeActive gate"
                         + (" (every gate is authored off on this hull)"
                            if upgrade_sites else ""))
        if not upgrade_label and live_gates:
            notes.append("gate exists but the map names no upgrade")
        # The retired generic channel's three flags (DEAD MAP MULTIPLIER, pinned-to-x1,
        # TWO LIVE SCALING CHANNELS) are gone with it. A leftover MultiplierAtFullLevel in
        # an asset is now a loud finding rather than a tuning value, because nothing reads
        # it -- so say that instead of pricing it.
        if abs(at_full - 1.0) > 1e-6 or map_live:
            notes.append("RETIRED CHANNEL PRESENT — this entry still carries a generic map "
                         "multiplier, or something still calls handler.Multiplier(element). "
                         "Scaling belongs in an ElementalFloat on whatever owns the number "
                         "(ELEMENT_SCALING_UNIFICATION.md).")
        if not live_scale:
            notes.append("NO SCALING — this element changes no number")
        # There is deliberately NO multi-channel flag any more. The old one guarded a specific
        # hazard -- the map's generic multiplier AND a bespoke endpoint landing on the SAME
        # parameter -- which cannot exist once every channel names its own parameter. Several
        # channels on one element is now ordinary and correct (the Sparrow's MASS scales turret
        # prism stretch, bullet growth and missile growth: three parameters, one element), so a
        # flag here would fire on three legitimate rows and teach readers to skip the notes.

    return {
        "vessel": vessel,
        "element": element,
        "ability": label,
        "description": entry.get("AbilityDescription", "").strip(),
        "input_id": input_id,
        "input": INPUT_EVENTS.get(input_id, (f"?{input_id}", "", ""))[0],
        "pad": INPUT_EVENTS.get(input_id, ("", "", ""))[1],
        "key": INPUT_EVENTS.get(input_id, ("", "", ""))[2],
        "map_multiplier_at_full": at_full,
        "map_min_multiplier": fnum(entry, "MinMultiplier", 0.25),
        "map_multiplier_is_read": map_live,
        "map_multiplier_read_at": [h["site"] for h in dedupe(hits["map"])],
        "unlock_level": int(fnum(entry, "UnlockLevel", 5)),
        "relock_below": int(fnum(entry, "RelockBelowLevel", 4)),
        "latch": "LatchForLife" if fnum(entry, "LatchPolicy", 0) == 1 else "Relock",
        "upgrade": upgrade_label,
        "upgrade_description": entry.get("UpgradeDescription", "").strip(),
        "upgrade_gates": upgrade_sites,
        "scaling": scale_sites,
        "notes": notes,
    }


def dedupe(sites, by_endpoints=False):
    """Collapse repeats. With by_endpoints, several call sites reading ONE authored pair
    collapse into one row that lists them all -- the Dolphin's blast reads
    `_heightMultiplierAtFullSpace` at three call sites and that is one number, not three."""
    seen, out = {}, []
    for s in sites:
        key = ((s["asset"], s["kind"], s.get("field", ""),
                tuple(sorted(e["field"] for e in s["endpoints"])))
               if by_endpoints else
               (s["site"], tuple(sorted(e["field"] for e in s["endpoints"]))))
        if key in seen:
            seen[key].setdefault("also", []).append(s["site"])
            continue
        seen[key] = s
        out.append(s)
    return out


# ───────────────────────── report ─────────────────────────

W = 96


def wrap(text, indent, width=W):
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width - len(indent):
            out.append(indent + line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(indent + line)
    return out


def endpoint_pair(site):
    """(at-rest, at-full) of a scaling site, ignoring the min-multiplier FLOOR that rides
    along in the same argument list. The floor is a guard against inversion, never a
    statement about how the element scales, so folding it into the reading makes an
    authored x1 -> x1 (the author saying `this element does not scale me`) look live."""
    eps = site["endpoints"]
    at_rest = next((e for e in eps
                    if "AtRest" in e["field"] or "AtResting" in e["field"]), None)
    at_full = next((e for e in eps if "AtFull" in e["field"]), None)
    return at_rest, at_full


def is_inert(site):
    if site["kind"] == "elemental-float":
        return abs(site["max"] - site["min"]) < 1e-6
    at_rest, at_full = endpoint_pair(site)
    if at_full is None:
        return bool(site["endpoints"]) and all(
            abs(e["value"] - 1.0) < 1e-6 for e in site["endpoints"])
    return (abs(at_full["value"] - 1.0) < 1e-6
            and (at_rest is None or abs(at_rest["value"] - 1.0) < 1e-6))


def endpoint_phrase(site):
    eps = site["endpoints"]
    if not eps and site["kind"] != "elemental-float":
        return None
    if site["kind"] == "elemental-float":
        return f"{site['min']:g} -> {site['max']:g} across L0..L10"
    at_rest, at_full = endpoint_pair(site)
    if at_full and at_rest:
        unit = "" if site["kind"] != "level" else " (absolute, not a multiplier)"
        pre = "" if site["kind"] == "level" else "x"
        return (f"{pre}{at_rest['value']:g} at rest -> "
                f"{pre}{at_full['value']:g} at L10{unit}")
    if at_full:
        return f"x1 at rest -> x{at_full['value']:g} at L10"
    return ", ".join(f"{e['field']}={e['value']:g}" for e in eps)


def controls_phrase(pad, key, mouse, phone):
    if not pad and not phone:
        return "passive - no button on any platform"
    parts = []
    if pad:
        parts.append(f"pad {pad}")
    if key:
        parts.append(f"keyboard {key}")
    if mouse:
        parts.append(f"mouse {mouse}")
    parts.append(f"phone {phone or 'passive'}")
    return "  |  ".join(parts)


def print_prose(tag, text):
    lines = wrap(text, " " * 18)
    print(f"          {tag:<8}" + lines[0].strip())
    for line in lines[1:]:
        print(line)


def print_kit(kit, brief):
    print("  CORE    controls with no element (never upgraded, never scaled)")
    if not kit["core"]:
        print("          (none bound)")
    for c in kit["core"]:
        print(f"          {c['name']:<26} "
              f"{controls_phrase(c['pad'], c['key'], c['mouse'], c['phone'])}")
        if not brief and c["touch_actions"] != c["pc_actions"]:
            print(f"                  pad/keys run {', '.join(c['pc_actions']) or '-'}; "
                  f"phone runs {', '.join(c['touch_actions']) or '-'}")
        elif not brief:
            print(f"                  runs {', '.join(c['pc_actions'])}")
    p = kit["profile"]
    if p and not brief:
        extra = [x for x, on in (("tilt steers with both thumbs off", p["tilt_steer"]),
                                 ("full throttle with no thumb down", p["idle_full"])) if on]
        print(f"          phone scheme: {p['scheme']}" + (f"; {'; '.join(extra)}" if extra else ""))
    omni = kit["omni"]
    print("  OMNI    crystal pickup (every hull; no button)")
    if omni["effects"] or omni["retirement"]:
        if omni["effects"]:
            print(f"          effects     {', '.join(omni['effects'])}")
        if omni["retirement"]:
            print(f"          retirement  {omni['retirement']}")
    else:
        print("          (no vessel-specific effect - the shared collect only)")


def print_row(row, verbose, brief=False):
    pad, key = row["pad"], row["key"]
    control = f"{pad} / {key}" if pad and key else (pad or "passive")
    head = f"  {row['element'].upper():<7} {row['ability'] or '(open design slot)':<34} {control}"
    print(head)
    if pad or row.get("phone"):
        print(f"          input   {controls_phrase(pad, key, row.get('mouse', ''), row.get('phone', ''))}")
    if row["description"] and not brief:
        print_prose("what", row["description"])

    if not row["ability"] or "(open design slot)" in row["ability"]:
        for n in row["notes"]:
            print(f"          ! {n}")
        return

    # scaling
    shown = [s for s in row["scaling"]
             if verbose or not (s["kind"] == "elemental-float" and s["disabled_by"])]
    if shown:
        for s in shown:
            phrase = (endpoint_phrase(s)
                      or f"drives a value off the raw {row['element']} level "
                         f"(no endpoint pair named for the element)")
            off = (f"   [OFF: {s['disabled_by']} = 0]" if s["disabled_by"]
                   else ("   (inert - authored x1)" if is_inert(s) else ""))
            print(f"          scale   {phrase}{off}")
            where = ", ".join([s["site"]] + s.get("also", []))
            src = s["endpoints"][0]["authored_on"] if s["endpoints"] else s["asset"]
            if s["kind"] == "elemental-float":
                print(f"                  {s['site']}  <- {os.path.basename(s['asset'])}")
                continue
            print(f"                  {where}  <- {os.path.basename(src)}")
    if row["map_multiplier_is_read"] or abs(row["map_multiplier_at_full"] - 1) > 1e-6:
        # Retired surface. Printed loudly rather than priced, because nothing reads it.
        print(f"          scale   RETIRED map multiplier x{row['map_multiplier_at_full']:g} "
              f"still authored" + ("  AND STILL READ" if row["map_multiplier_is_read"] else ""))
        for site in row["map_multiplier_read_at"][:3]:
            print(f"                  read at {site}")
    elif not shown:
        print("          scale   none reachable")

    # upgrade
    lvl = row["unlock_level"]
    latch = "" if row["latch"] == "Relock" else f", {row['latch']}"
    if row["upgrade"]:
        print(f"          L{lvl}      {row['upgrade']}   "
              f"(relock < {row['relock_below']}{latch})")
    else:
        print(f"          L{lvl}      -")
    for g in row["upgrade_gates"]:
        off = f"   [OFF: {g['disabled_by']} = 0]" if g["disabled_by"] else ""
        print(f"                  gated at {g['site']}  <- "
              f"{os.path.basename(g['asset'])}{off}")
    if not row["upgrade_gates"] and row["upgrade"]:
        print("                  gated at (nothing)")
    if row["upgrade_description"] and not brief:
        for line in wrap(row["upgrade_description"], " " * 18):
            print(line)

    for n in row["notes"]:
        lines = wrap(n, " " * 18)
        print("          !       " + lines[0].strip())
        for line in lines[1:]:
            print(line)


def main():
    ap = argparse.ArgumentParser(
        description="The fleet's element -> ability -> L5-upgrade table, read from assets + code.")
    ap.add_argument("vessels", nargs="*", help="vessel names (default: every map asset)")
    ap.add_argument("--element", "-e", help="only this element (Charge/Mass/Space/Time)")
    ap.add_argument("--gaps", action="store_true",
                    help="only rows whose declaration and wiring disagree")
    ap.add_argument("--verbose", "-v", action="store_true",
                    help="also list ElementalFloats that are authored off")
    ap.add_argument("--brief", "-b", action="store_true",
                    help="drop the ability prose and action names (the old one-line rows)")
    ap.add_argument("--json", action="store_true", help="machine-readable")
    ap.add_argument("--depth", type=int, default=3,
                    help="reference-walk depth from the vessel prefab (default 3)")
    args = ap.parse_args()

    if not os.path.isdir(MAP_DIR):
        sys.exit(f"no map folder at {MAP_DIR}")

    available = sorted(f[:-6] for f in os.listdir(MAP_DIR) if f.endswith(".asset"))
    if args.vessels:
        wanted, unknown = [], []
        for v in args.vessels:
            match = next((a for a in available if a.lower() == v.lower()), None)
            (wanted if match else unknown).append(match or v)
        if unknown:
            sys.exit(f"no ability map for: {', '.join(unknown)}\nhave: {', '.join(available)}")
    else:
        wanted = available

    script_index, endpoint_sources = scan_scripts()
    symbols = scan_symbols(endpoint_sources)
    guid_to_path = build_guid_index()

    all_rows, by_vessel_all, kits = [], {}, {}
    for vessel in wanted:
        map_path = os.path.join(MAP_DIR, f"{vessel}.asset")
        rows = rows_for_vessel(vessel, map_path, guid_to_path, script_index, symbols, args.depth)
        kit = vessel_kit(vessel, parse_map(map_path)[1], guid_to_path)
        kits[vessel] = kit
        for r in rows:
            ev = r["input_id"]
            r["mouse"] = MOUSE_EVENTS.get(ev, "")
            r["phone"] = (phone_control(kit["profile"], element_id=ELEMENT_BY_NAME.get(r["element"]),
                                        input_id=ev) if ev else "")
        order = {e: i for i, e in enumerate(ELEMENT_ORDER)}
        rows.sort(key=lambda r: order.get(r["element"], 9))
        by_vessel_all[vessel] = rows          # the counts describe the VESSEL, never the filter
        all_rows.extend(rows)

    if args.element:
        el = args.element.capitalize()
        all_rows = [r for r in all_rows if r["element"] == el]
    if args.gaps:
        all_rows = [r for r in all_rows if r["notes"]]

    if args.json:
        kit_out = {v: {k: kits[v][k] for k in ("core", "omni", "profile")} for v in wanted}
        json.dump({"rows": all_rows, "kits": kit_out}, sys.stdout, indent=2)
        print()
        return

    print("=" * W)
    print("ELEMENT ABILITY TABLE".center(W))
    print("declared in Resources/ElementalAbilityMaps -- wired in the code the prefab reaches"
          .center(W))
    print("=" * W)

    by_vessel = defaultdict(list)
    for r in all_rows:
        by_vessel[r["vessel"]].append(r)

    for vessel in wanted:
        rows = by_vessel.get(vessel)
        if not rows:
            continue
        whole = by_vessel_all[vessel]
        designed = sum(1 for r in whole
                       if r["ability"] and "(open design slot)" not in r["ability"])
        # An upgrade counts as wired only when the map NAMES one and something gates it.
        # A shared effect SO puts a gate within every vessel's reach -- every hull carries a
        # crystal-explosion effect and a VesselPrismController -- so counting bare gates
        # credits Manta with upgrades it has never declared.
        gated = sum(1 for r in whole if r["upgrade"]
                    and any(not g["disabled_by"] for g in r["upgrade_gates"]))
        scaled = sum(1 for r in whole
                     if any(not x["disabled_by"] and not is_inert(x) for x in r["scaling"])
                     or (r["map_multiplier_is_read"]
                         and abs(r["map_multiplier_at_full"] - 1) > 1e-6))
        print(f"\n{vessel.upper()}   abilities {designed}/4   scaling wired {scaled}/4   "
              f"L5 gates wired {gated}/4")
        print("-" * W)
        for r in rows:
            print_row(r, args.verbose, args.brief)
        if not args.element and not args.gaps:
            print_kit(kits[vessel], args.brief)

    print("\n" + "-" * W)
    flagged = [r for r in all_rows if r["notes"]]
    print(f"{len(all_rows)} rows, {len(flagged)} with a declaration/wiring disagreement"
          f"{'  (--gaps to list only those)' if flagged and not args.gaps else ''}")


if __name__ == "__main__":
    main()
