#!/usr/bin/env python3
"""
Author the ecology SPECIES CATALOG: every FaunaConfigurationSO and FloraConfigurationSO in the project, each at a
STABLE index - the name a species carries across the wire (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md §1 decision 2,
Docs/ECOSYSTEM_NETWORK_SYNC.md §3.3).

    Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset   EcologySpeciesCatalog: faunas[], floras[]

THE FAUNAS ARE NAMED BY KEY, NOT BY REFERENCE (Docs/ON_DEMAND_ASSETS.md). Every scene holds this catalog, and a
reference to a fauna config loads its prefab and every mesh of its body, so a list of references loaded every creature
in the game with every scene. The fauna list is two lists of strings, slot for slot: `keys` (the config's guid) and
`names` (its file name, which finds a config's slot without loading anything). Tools/Build/on_demand.py writes the
handle each key is loaded through; this script runs it. The floras stay references: a flora config is small.

STABILITY IS THE WHOLE CONTRACT. An index is what a host writes and a guest reads, so the same index must name the
same species in every build that has it:

  * APPEND, never reorder: entries already in the asset keep their slot; new configs are appended in asset-path
    order (so two sessions that add the same configs get the same indices).
  * NEVER remove: a config that was deleted keeps its slot (a flora reference then reads as None in Unity; a fauna
    slot keeps its key and loses its name; the runtime treats either as "no species"). The run prints it as RETIRED,
    so it is visible, not silent.
  * The order the configs sit on disk does not matter: moving or renaming a config keeps its guid and its slot.

    python3 Tools/Build/author_ecology_species_catalog.py              # write (append the new configs)
    python3 Tools/Build/author_ecology_species_catalog.py --check      # fail when a config is missing or the asset
                                                                        # differs from what this script writes
    python3 Tools/Build/author_ecology_species_catalog.py --self-test  # planted defects must all be caught

    python3 Tools/Build/author_ecology_species_catalog.py --wait       # a branch with new species: see below

On a branch that adds species use --wait, not the plain write. Two branches that each append to this one file always
conflict; --wait leaves the trunk's catalog as it is and drops a marker per new species (Tools/Build/cell_kit/waiting.py),
so the branches share no file. It also takes back what this branch had already appended, so it settles a conflict here.
The configs of a WAITING cell or species are left out until `cell_kit/cell.py list <key>` or `list --species` lists them (the ship
gates run --check). A bare `cell.py list` is refused since 2026-12-30.
"""
import argparse
import os
import re
import shutil
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(os.path.join(REPO, "Tools", "Build", "cell_kit"))
sys.path.append(os.path.join(REPO, "Tools", "Build"))
import waiting  # noqa: E402
import on_demand  # noqa: E402
CATALOG = "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset"
CATALOG_GUID = "d2b31f49d7077d251814f7542ed8dae9"
SCRIPT_GUID = "7a3e8d8c4ca4f2ba481f5bf18acc17d1"          # EcologySpeciesCatalog.cs.meta
FAUNA_SCRIPT = "c778cfbe4dfc4c5c8401e40c17802311"          # FaunaConfigurationSO.cs.meta
FLORA_SCRIPT = "a32a297a7606432885f4d3e1f83bea9a"          # FloraConfigurationSO.cs.meta
MENU_CATALOG = "Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset"   # author_cell_catalog.py
MAX_ENTRIES = 0xFFFF                                       # EcologySpeciesCatalog.None is ushort.MaxValue

REF_RE = re.compile(r"\{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: 2\}")
NULL_REF = "{fileID: 0}"


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def asset_guid(asset_path):
    meta = asset_path + ".meta"
    if not os.path.exists(meta):
        return None
    m = re.search(r"^guid: ([0-9a-f]{32})", read(meta), re.M)
    return m.group(1) if m else None


def main_object_file_id(text, script_guid):
    """The fileID of the MonoBehaviour document whose script is the config class (11400000 for every shipped one)."""
    for m in re.finditer(r"^--- !u!114 &(-?\d+)[^\n]*\n(.*?)(?=^--- |\Z)", text, re.S | re.M):
        if f"guid: {script_guid}," in m.group(2):
            return m.group(1)
    return None


def scan(root):
    """{'fauna': [(path, guid, fileID)], 'flora': [...]} for every config asset under root/Assets, path-sorted."""
    found = {"fauna": [], "flora": []}
    assets = os.path.join(root, "Assets")
    for dirpath, _dirs, files in os.walk(assets):
        for name in files:
            if not name.endswith(".asset"):
                continue
            path = os.path.join(dirpath, name)
            text = read(path)
            head = text[:4096]
            for kind, script in (("fauna", FAUNA_SCRIPT), ("flora", FLORA_SCRIPT)):
                if f"guid: {script}," not in head and f"guid: {script}," not in text:
                    continue
                fid = main_object_file_id(text, script)
                guid = asset_guid(path)
                if fid and guid:
                    found[kind].append((os.path.relpath(path, root).replace(os.sep, "/"), guid, fid))
    for kind in found:
        found[kind].sort(key=lambda r: r[0])
    return found


def parse_catalog(text):
    """The catalog's current lists as [(fileID, guid) or None] in slot order. Reads the faunas as keys (how they are
    written now) and as references (how the trunk's catalog held them before, which --check compares against)."""
    lists = {"fauna": [], "flora": []}
    by_key = re.search(r"^  faunas:\n    keys:", text, re.M)
    if by_key:
        keys, _names = on_demand.on_demand_lists(text[by_key.start():])[0]
        lists["fauna"] = [("11400000", k) if k else None for k in keys]
    current = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("faunas:"):
            current = "fauna"
            if s.endswith("[]"):
                current = None
            continue
        if s.startswith("floras:"):
            current = "flora"
            if s.endswith("[]"):
                current = None
            continue
        if current and s.startswith("- "):
            m = REF_RE.search(s)
            lists[current].append((m.group(1), m.group(2)) if m else None)
        elif current and s and not s.startswith("- "):
            current = None
    return lists


def merge(existing, scanned):
    """Append-only merge. Returns (slots, appended, retired): slots is [(fileID, guid) or None]."""
    slots = list(existing)
    known = {e[1] for e in slots if e}
    appended = []
    for path, guid, fid in scanned:
        if guid in known:
            continue
        slots.append((fid, guid))
        known.add(guid)
        appended.append(path)
    live = {g for _p, g, _f in scanned}
    retired = [i for i, e in enumerate(slots) if e and e[1] not in live]
    return slots, appended, retired


def render(slots, names=None):
    """The catalog's text. `names` is {guid: file name} for every fauna config on disk; a slot with no name is retired."""
    names = names or {}
    out = [
        "%YAML 1.1",
        "%TAG !u! tag:unity3d.com,2011:",
        "--- !u!114 &11400000",
        "MonoBehaviour:",
        "  m_ObjectHideFlags: 0",
        "  m_CorrespondingSourceObject: {fileID: 0}",
        "  m_PrefabInstance: {fileID: 0}",
        "  m_PrefabAsset: {fileID: 0}",
        "  m_GameObject: {fileID: 0}",
        "  m_Enabled: 1",
        "  m_EditorHideFlags: 0",
        f"  m_Script: {{fileID: 11500000, guid: {SCRIPT_GUID}, type: 3}}",
        "  m_Name: EcologySpeciesCatalog",
        "  m_EditorClassIdentifier: ",
    ]
    faunas = slots["fauna"]
    out.append("  faunas:")
    if not faunas:
        out += ["    keys: []", "    names: []"]
    else:
        out.append("    keys:")
        out += [f"    - {e[1]}" if e else "    - " for e in faunas]
        out.append("    names:")
        out += [("    - " + on_demand.yaml_str(names.get(e[1], ""))) if e else "    - " for e in faunas]
    floras = slots["flora"]
    if not floras:
        out.append("  floras: []")
    else:
        out.append("  floras:")
        for e in floras:
            out.append(f"  - {{fileID: {e[0]}, guid: {e[1]}, type: 2}}" if e else f"  - {NULL_REF}")
    return "\n".join(out) + "\n"


META = (
    "fileFormatVersion: 2\n"
    f"guid: {CATALOG_GUID}\n"
    "NativeFormatImporter:\n"
    "  externalObjects: {}\n"
    "  mainObjectFileID: 11400000\n"
    "  userData: \n"
    "  assetBundleName: \n"
    "  assetBundleVariant: \n"
)


def build(root):
    """(text, report) the catalog should hold for the configs under root."""
    path = os.path.join(root, CATALOG)
    existing = parse_catalog(read(path)) if os.path.exists(path) else {"fauna": [], "flora": []}
    scanned = scan(root)
    later = tuple(f + "/" for f in waiting.folders(root).values()) + tuple(waiting.species(root).values())
    slots, report = {}, {}
    for kind in ("fauna", "flora"):
        known = {e[1] for e in existing[kind] if e}
        s, appended, retired = merge(existing[kind], [r for r in scanned[kind] if r[1] in known or not r[0].startswith(later)])
        if len(s) > MAX_ENTRIES:
            raise SystemExit(f"{kind}: {len(s)} entries exceed the wire's ushort index")
        slots[kind] = s
        report[kind] = (len(s), appended, retired)
    names = {guid: os.path.basename(p)[:-len(".asset")] for p, guid, _fid in scanned["fauna"]}
    return render(slots, names), report


def prefix_problems(base_text, text):
    """Stability against history: every slot the BASE catalog (the committed one) holds must still be at the same
    index - the base is a prefix of the current. That is what catches a hand reorder or a removed slot, which the
    append-only writer would otherwise accept as the new history."""
    if base_text is None:
        return []
    base, cur = parse_catalog(base_text), parse_catalog(text)
    problems = []
    for kind in ("fauna", "flora"):
        b, c = base[kind], cur[kind]
        if len(c) < len(b):
            problems.append(f"{kind}: {len(b) - len(c)} slot(s) removed since the committed catalog")
        for i, e in enumerate(b[:len(c)]):
            if e and (not c[i] or c[i][1] != e[1]):
                problems.append(f"{kind}: slot {i} changed species since the committed catalog (indices are append-only)")
                break
    return problems


def git_base_text(root):
    """The catalog as committed (origin/bleeding-edge when present, else HEAD), or None when it is not committed."""
    import subprocess
    for ref in ("origin/bleeding-edge", "HEAD"):
        try:
            out = subprocess.run(["git", "-C", root, "show", f"{ref}:{CATALOG}"], capture_output=True, text=True)
        except OSError:
            return None
        if out.returncode == 0:
            return out.stdout
    return None


def run(root, check, base_text=None):
    text, report = build(root)
    path = os.path.join(root, CATALOG)
    current = read(path) if os.path.exists(path) else None
    for kind in ("fauna", "flora"):
        n, appended, retired = report[kind]
        print(f"{kind}: {n} slots, {len(appended)} new, {len(retired)} retired")
        for p in appended:
            print(f"  + {p}")
        for i in retired:
            print(f"  RETIRED slot {i} (its config was deleted; the slot stays so later indices keep their meaning)")
    meta_path = path + ".meta"
    meta_ok = os.path.exists(meta_path) and asset_guid(path) == CATALOG_GUID
    if check:
        problems = []
        if current is None:
            problems.append(f"{CATALOG} is missing")
        elif current != text:
            problems.append(f"{CATALOG} differs from what the generator writes (a new config, or a hand edit)")
        if not meta_ok:
            problems.append(f"{CATALOG}.meta is missing or its guid is not {CATALOG_GUID}")
        if current is not None:
            problems += prefix_problems(base_text, current)
        for p in problems:
            print(f"FAIL: {p}")
        if problems:
            print("Run: python3 Tools/Build/author_ecology_species_catalog.py --wait (a branch that adds species)")
            return 1
        print("OK: the species catalog lists every config, append-only")
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if current != text:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote {CATALOG}")
    if not meta_ok:
        with open(meta_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(META)
        print(f"wrote {CATALOG}.meta")
    on_demand.sync(root)   # one handle per fauna key, so the runtime can load it
    return 0


def cell_is_listed(root, path):
    """True when the cell whose folder holds the config at `path` is already in the menu's cell list (its catalog;
    the scene itself, for a checkout from before the list moved there)."""
    folder = os.path.dirname(path)
    config = os.path.join(root, folder, os.path.basename(folder) + " Config.asset")
    if not os.path.exists(config + ".meta"):
        return False
    guid = asset_guid(config)
    lists = [os.path.join(root, MENU_CATALOG), os.path.join(root, "Assets/_Scenes/Menu_Main.unity")]
    return any(os.path.exists(p) and guid in read(p) for p in lists)


def wait(root, base_text):
    """Put the trunk's catalog back and mark every species it does not name as waiting."""
    if base_text is None:
        raise SystemExit("--wait needs the trunk's catalog: git fetch origin bleeding-edge")
    path = os.path.join(root, CATALOG)
    mine = read(path) if os.path.exists(path) else None
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(base_text)
    _text, report = build(root)
    new = [p for kind in ("fauna", "flora") for p in report[kind][1]]
    cells = [p for p in new if "/Cell Configs/" in p and not cell_is_listed(root, p)]      # a listed cell may be recast: its new plants wait like a species
    if cells:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(mine if mine is not None else base_text)
        raise SystemExit("these belong to a cell that is neither listed nor waiting (cell_kit/cell.py write <key>):\n  "
                         + "\n  ".join(cells))
    names = sorted({waiting.add_species(p, root) for p in new})
    print(f"{len(names)} species wait to be listed (cell_kit/cell.py list --species, or with the cell that names them): {', '.join(names)}" if names
          else "no new species: the catalog is the trunk's")
    return 0


# ── self-test ─────────────────────────────────────────────────────────────────

def _config(root, rel, guid, script, fid="11400000"):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("%YAML 1.1\n--- !u!114 &" + fid + "\nMonoBehaviour:\n"
                f"  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}\n  m_Name: x\n")
    with open(path + ".meta", "w") as f:
        f.write(f"fileFormatVersion: 2\nguid: {guid}\n")


def self_test():
    failures = []

    def expect(cond, what):
        if not cond:
            failures.append(what)

    g = lambda n: f"{n:032x}"
    tmp = tempfile.mkdtemp(prefix="eco_catalog_")
    try:
        _config(tmp, "Assets/B/Shark.asset", g(1), FAUNA_SCRIPT)
        _config(tmp, "Assets/A/Quad.asset", g(2), FAUNA_SCRIPT)
        _config(tmp, "Assets/A/Cactus.asset", g(3), FLORA_SCRIPT)
        _config(tmp, "Assets/A/Other.asset", g(4), g(99))                      # not a config: ignored
        devnull = open(os.devnull, "w")
        old = sys.stdout
        sys.stdout = devnull
        try:
            expect(run(tmp, check=True) == 1, "a missing catalog passes --check")
            run(tmp, check=False)
            expect(run(tmp, check=True) == 0, "a freshly written catalog fails --check")
            first = parse_catalog(read(os.path.join(tmp, CATALOG)))
            expect([e[1] for e in first["fauna"]] == [g(2), g(1)], "first run is not asset-path order")
            expect([e[1] for e in first["flora"]] == [g(3)], "flora list wrong")

            # A new config sorts BEFORE the others on disk: it must still be APPENDED, never inserted.
            _config(tmp, "Assets/0/Brittle.asset", g(5), FAUNA_SCRIPT)
            expect(run(tmp, check=True) == 1, "an unlisted config passes --check")
            run(tmp, check=False)
            second = parse_catalog(read(os.path.join(tmp, CATALOG)))
            expect([e[1] for e in second["fauna"]] == [g(2), g(1), g(5)], "a new config reordered the slots")

            # Moving a config keeps its guid, so it keeps its slot.
            os.makedirs(os.path.join(tmp, "Assets/Z"), exist_ok=True)
            for ext in ("", ".meta"):
                shutil.move(os.path.join(tmp, "Assets/A/Quad.asset" + ext), os.path.join(tmp, "Assets/Z/Quad.asset" + ext))
            expect(run(tmp, check=True) == 0, "moving a config changed the catalog")

            # Deleting a config keeps its slot (retired), so the later indices keep their meaning.
            os.remove(os.path.join(tmp, "Assets/B/Shark.asset"))
            os.remove(os.path.join(tmp, "Assets/B/Shark.asset.meta"))
            # (A fauna slot is a key and a name: the name goes with the config, so the catalog is written again.)
            expect(run(tmp, check=True) == 1, "a deleted fauna config's slot still carries its name")
            run(tmp, check=False)
            expect(run(tmp, check=True) == 0, "a catalog rewritten after a delete fails --check")
            after = parse_catalog(read(os.path.join(tmp, CATALOG)))["fauna"]
            expect(len(after) == 3 and after[1] and after[1][1] == g(1), "deleting a config removed or moved its slot")
            expect(on_demand.on_demand_lists(read(os.path.join(tmp, CATALOG)))[0][1] == ["Quad", "", "Brittle"],
                   "a retired slot kept its name, or a live one lost it")
            expect(not os.path.exists(os.path.join(tmp, on_demand.FOLDER, g(1) + ".asset")), "a retired slot kept its handle")
            expect(os.path.exists(os.path.join(tmp, on_demand.FOLDER, g(5) + ".asset")), "a live fauna has no handle")
            _t, report = build(tmp)
            expect(report["fauna"][2] == [1], "a deleted config is not reported as retired")

            # A hand edit (two slots swapped) fails --check against the committed catalog.
            path = os.path.join(tmp, CATALOG)
            text = read(path)
            committed = text
            a, b = g(2), g(5)                                                   # the keys trade places; the names stay
            with open(path, "w") as f:
                f.write(text.replace(a, "@@").replace(b, a).replace("@@", b))
            expect(run(tmp, check=True, base_text=committed) == 1, "a hand-reordered catalog passes --check")
            # A removed slot fails it too.
            expect(prefix_problems(committed, render({"fauna": parse_catalog(committed)["fauna"][:1], "flora": []})),
                   "a removed slot passes the history check")
            # ...and the writer keeps the edited order (append-only means it never reorders, even to undo).
            run(tmp, check=False)
            kept = parse_catalog(read(path))
            expect(kept["fauna"][0][1] == g(5), "the writer reordered existing slots")

            # A waiting cell's configs are left out by both, and nothing beside its folder is.
            _config(tmp, "Assets/Cells/New Cell/Moss.asset", g(6), FLORA_SCRIPT)
            expect(run(tmp, check=True) == 1, "a cell with no marker passes --check")
            marker = os.path.join(tmp, waiting.FOLDER, "new")
            os.makedirs(os.path.dirname(marker))
            with open(marker, "w") as f:
                f.write("Assets/Cells/New Cell\n")
            expect(run(tmp, check=True) == 0, "a waiting cell fails --check")
            _config(tmp, "Assets/Cells/New Cell 2/Fern.asset", g(8), FLORA_SCRIPT)
            expect(run(tmp, check=True) == 1, "a waiting cell hides its neighbour's config")
            os.remove(marker)
            run(tmp, check=False)
            expect([e[1] for e in parse_catalog(read(path))["flora"]] == [g(3), g(8), g(6)], "a listed cell's configs were not appended")

            # A new species waits: the catalog stays the trunk's, --check passes, and listing appends it.
            trunk = read(path)
            for n, element in enumerate(("Mass", "Time")):
                _config(tmp, f"Assets/Life/Lion Fauna {element}.asset", g(10 + n), FAUNA_SCRIPT)
            _config(tmp, "Assets/Life/Lion.asset", g(20), FAUNA_SCRIPT)
            run(tmp, check=False)                                               # the old way: this branch appended
            wait(tmp, trunk)
            expect(read(path) == trunk, "--wait did not put the trunk's catalog back")
            expect(run(tmp, check=True, base_text=trunk) == 0, "a waiting species fails --check")
            expect(list(waiting.species(tmp)) == ["Lion", "Lion-Fauna"], "--wait did not mark each species once")
            _config(tmp, "Assets/Life/Lioness Fauna Mass.asset", g(21), FAUNA_SCRIPT)
            expect(run(tmp, check=True) == 1, "a waiting species hides one whose name starts the same")
            os.remove(os.path.join(tmp, "Assets/Life/Lioness Fauna Mass.asset"))
            _config(tmp, "Assets/Cell Configs/Late Cell/Moss.asset", g(22), FLORA_SCRIPT)
            try:
                wait(tmp, trunk)
                expect(False, "--wait hid a cell that has no marker")
            except SystemExit:
                pass
            _config(tmp, "Assets/Cell Configs/Late Cell/Late Cell Config.asset", g(23), "0" * 32)
            os.makedirs(os.path.join(tmp, "Assets/_Scenes"), exist_ok=True)
            with open(os.path.join(tmp, "Assets/_Scenes/Menu_Main.unity"), "w") as f:
                f.write(f"  - {{fileID: 11400000, guid: {g(23)}, type: 2}}\n")
            wait(tmp, trunk)
            expect("Moss" in waiting.species(tmp), "--wait refused a new plant in a cell that is already listed")
            os.remove(os.path.join(tmp, "Assets/Cell Configs/Late Cell/Moss.asset"))
            shutil.rmtree(os.path.join(tmp, waiting.FOLDER, "species"))
            run(tmp, check=False)
            expect(len(parse_catalog(read(path))["fauna"]) == len(parse_catalog(trunk)["fauna"]) + 3,
                   "a listed species was not appended")

            # A missing .meta fails --check.
            os.remove(path + ".meta")
            expect(run(tmp, check=True) == 1, "a catalog with no .meta passes --check")
        finally:
            sys.stdout = old
            devnull.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # The round trip of the YAML itself, including the retired (null) slot.
    slots = {"fauna": [("11400000", g(7)), None], "flora": []}
    back = parse_catalog(render(slots))
    expect(back["fauna"] == slots["fauna"] and back["flora"] == [], "render/parse round trip lost a slot")

    for f in failures:
        print(f"SELF-TEST FAIL: {f}")
    if failures:
        return 1
    print("self-test OK: append-only, stable under moves and deletes, hand edits caught")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--wait", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.wait:
        return wait(REPO, git_base_text(REPO))
    return run(REPO, args.check, git_base_text(REPO) if args.check else None)


if __name__ == "__main__":
    sys.exit(main())
