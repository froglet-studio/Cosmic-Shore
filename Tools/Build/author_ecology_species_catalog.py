#!/usr/bin/env python3
"""
Author the ecology SPECIES CATALOG: every FaunaConfigurationSO and FloraConfigurationSO in the project, each at a
STABLE index - the name a species carries across the wire (Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md §1 decision 2,
Docs/ECOSYSTEM_NETWORK_SYNC.md §3.3).

    Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset   EcologySpeciesCatalog: faunas[], floras[]

Each slot NAMES its config (SpeciesRef: shelf, asset name, guid as text); the configs themselves stand on the species shelves
this script also writes (author_species_shelves.py), because the menu references the catalog and would load them all.

STABILITY IS THE WHOLE CONTRACT. An index is what a host writes and a guest reads, so the same index must name the
same species in every build that has it:

  * APPEND, never reorder: entries already in the asset keep their slot; new configs are appended in asset-path
    order (so two sessions that add the same configs get the same indices).
  * NEVER remove: a config that was deleted keeps its slot (its reference then reads as None in Unity, and the
    runtime treats it as "no species"). The run prints it as RETIRED, so it is visible, not silent.
  * The order the configs sit on disk does not matter: moving or renaming a config keeps its guid and its slot. After a
    rename or a delete run this again, since the slot also holds the config's name.

    python3 Tools/Build/author_ecology_species_catalog.py              # write (append the new configs)
    python3 Tools/Build/author_ecology_species_catalog.py --check      # fail when a config is missing or the asset
                                                                        # differs from what this script writes
    python3 Tools/Build/author_ecology_species_catalog.py --self-test  # planted defects must all be caught

    python3 Tools/Build/author_ecology_species_catalog.py --wait       # a branch with new species: see below

On a branch that adds species use --wait, not the plain write. Two branches that each append to this one file always
conflict; --wait leaves the trunk's catalog as it is and drops a marker per new species (Tools/Build/cell_kit/waiting.py),
so the branches share no file. It also takes back what this branch had already appended, so it settles a conflict here.
The configs of a WAITING cell or species are left out until `cell_kit/cell.py list` lists them (the ship gates run --check).
"""
import argparse
import os
import re
import shutil
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(os.path.join(REPO, "Tools", "Build", "cell_kit"))
import waiting  # noqa: E402
sys.path.append(os.path.join(REPO, "Tools", "Build"))
import author_species_shelves as shelves  # noqa: E402
import species_refs as refs  # noqa: E402
CATALOG = "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset"
CATALOG_GUID = "d2b31f49d7077d251814f7542ed8dae9"
SCRIPT_GUID = "7a3e8d8c4ca4f2ba481f5bf18acc17d1"          # EcologySpeciesCatalog.cs.meta
FAUNA_SCRIPT = "c778cfbe4dfc4c5c8401e40c17802311"          # FaunaConfigurationSO.cs.meta
FLORA_SCRIPT = "a32a297a7606432885f4d3e1f83bea9a"          # FloraConfigurationSO.cs.meta
OLD_REF_RE = re.compile(r"guid: ([0-9a-f]{32}), type: 2\}")
MAX_ENTRIES = 0xFFFF                                       # EcologySpeciesCatalog.None is ushort.MaxValue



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
    """The catalog's current lists as [guid or None] in slot order."""
    lists = {"fauna": [], "flora": []}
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
            m = OLD_REF_RE.search(s)             # a catalog from before the shelves held the configs themselves
            lists[current].append(m.group(1) if m else None)
        elif current and s.startswith("id: "):
            lists[current][-1] = s[4:] or None
        elif current and s and not line.startswith("    "):
            current = None
    return lists


def merge(existing, scanned):
    """Append-only merge. Returns (slots, appended, retired): slots is [guid or None]."""
    slots = list(existing)
    known = {e for e in slots if e}
    appended = []
    for path, guid, _fid in scanned:
        if guid in known:
            continue
        slots.append(guid)
        known.add(guid)
        appended.append(path)
    live = {g for _p, g, _f in scanned}
    retired = [i for i, e in enumerate(slots) if e and e not in live]
    return slots, appended, retired


def render(slots, where):
    """The asset's text; `where` is {guid: (shelf, asset name)}. A retired slot keeps its guid and names nothing."""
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
    for key, kind in (("faunas", "fauna"), ("floras", "flora")):
        entries = slots[kind]
        if not entries:
            out.append(f"  {key}: []")
            continue
        out.append(f"  {key}:")
        for e in entries:
            out.append((refs.item("  ", *where[e], e) if e in where else refs.item("  ", "", "", e or "")).rstrip("\n"))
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
        known = {e for e in existing[kind] if e}
        s, appended, retired = merge(existing[kind], [r for r in scanned[kind] if r[1] in known or not r[0].startswith(later)])
        if len(s) > MAX_ENTRIES:
            raise SystemExit(f"{kind}: {len(s)} entries exceed the wire's ushort index")
        slots[kind] = s
        report[kind] = (len(s), appended, retired)
    where = shelves.places(root, scanned)
    names = {}
    for kind in ("fauna", "flora"):
        for g in slots[kind]:
            if g in where:
                names.setdefault((kind, where[g][1]), []).append(g)
    twice = sorted(n for (_kind, n), g in names.items() if len(g) > 1)
    if twice:                                    # the game finds a config's index by its asset name
        raise SystemExit("two configs of one kind share an asset name, rename one: " + ", ".join(twice))
    return render(slots, where), report, scanned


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
            if e and c[i] != e:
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
    text, report, scanned = build(root)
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
        problems += shelves.run(root, True, scanned)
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
    print(f"species shelves: {shelves.run(root, False, scanned)} files changed")
    return 0


def cell_is_listed(root, path):
    """True when the cell whose folder holds the config at `path` is already in the menu's cell list."""
    folder = os.path.dirname(path)
    config = os.path.join(root, folder, os.path.basename(folder) + " Config.asset")
    menu = os.path.join(root, "Assets/_Scenes/Menu_Main.unity")
    return os.path.exists(config + ".meta") and os.path.exists(menu) and asset_guid(config) in read(menu)


def wait(root, base_text):
    """Put the trunk's catalog back and mark every species it does not name as waiting."""
    if base_text is None:
        raise SystemExit("--wait needs the trunk's catalog: git fetch origin bleeding-edge")
    path = os.path.join(root, CATALOG)
    mine = read(path) if os.path.exists(path) else None
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(base_text)
    _text, report, scanned = build(root)
    new = [p for kind in ("fauna", "flora") for p in report[kind][1]]
    cells = [p for p in new if "/Cell Configs/" in p and not cell_is_listed(root, p)]      # a listed cell may be recast: its new plants wait like a species
    if cells:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(mine if mine is not None else base_text)
        raise SystemExit("these belong to a cell that is neither listed nor waiting (cell_kit/cell.py write <key>):\n  "
                         + "\n  ".join(cells))
    names = sorted({waiting.add_species(p, root) for p in new})
    shelves.run(root, False, scanned)
    print(f"{len(names)} species wait to be listed (cell_kit/cell.py list): {', '.join(names)}" if names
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
            expect(first["fauna"] == [g(2), g(1)], "first run is not asset-path order")
            expect(first["flora"] == [g(3)], "flora list wrong")

            # A new config sorts BEFORE the others on disk: it must still be APPENDED, never inserted.
            _config(tmp, "Assets/0/Brittle.asset", g(5), FAUNA_SCRIPT)
            expect(run(tmp, check=True) == 1, "an unlisted config passes --check")
            run(tmp, check=False)
            second = parse_catalog(read(os.path.join(tmp, CATALOG)))
            expect(second["fauna"] == [g(2), g(1), g(5)], "a new config reordered the slots")

            # Moving a config keeps its guid, so it keeps its slot.
            os.makedirs(os.path.join(tmp, "Assets/Z"), exist_ok=True)
            for ext in ("", ".meta"):
                shutil.move(os.path.join(tmp, "Assets/A/Quad.asset" + ext), os.path.join(tmp, "Assets/Z/Quad.asset" + ext))
            expect(run(tmp, check=True) == 0, "moving a config changed the catalog")

            # Deleting a config keeps its slot (retired), so the later indices keep their meaning.
            os.remove(os.path.join(tmp, "Assets/B/Shark.asset"))
            os.remove(os.path.join(tmp, "Assets/B/Shark.asset.meta"))
            expect(run(tmp, check=True) == 1, "a catalog that still names a deleted config passes --check")
            run(tmp, check=False)
            expect(parse_catalog(read(os.path.join(tmp, CATALOG)))["fauna"] == second["fauna"], "deleting a config removed a slot")
            expect(run(tmp, check=True) == 0, "a retired slot fails --check")
            _t, report, _s = build(tmp)
            expect(report["fauna"][2] == [1], "a deleted config is not reported as retired")

            # A hand edit (two slots swapped) fails --check against the committed catalog.
            path = os.path.join(tmp, CATALOG)
            text = read(path)
            committed = text
            a, b = f"id: {g(2)}", f"id: {g(5)}"
            with open(path, "w") as f:
                f.write(text.replace(a, "@@").replace(b, a).replace("@@", b))
            expect(run(tmp, check=True, base_text=committed) == 1, "a hand-reordered catalog passes --check")
            # A removed slot fails it too.
            expect(prefix_problems(committed, render({"fauna": parse_catalog(committed)["fauna"][:1], "flora": []}, {})),
                   "a removed slot passes the history check")
            # ...and the writer keeps the edited order (append-only means it never reorders, even to undo).
            run(tmp, check=False)
            kept = parse_catalog(read(path))
            expect(kept["fauna"][0] == g(5), "the writer reordered existing slots")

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
            expect(parse_catalog(read(path))["flora"] == [g(3), g(8), g(6)], "a listed cell's configs were not appended")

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
            _config(tmp, "Assets/Cell Configs/Late Cell/Reed.asset", g(22), FLORA_SCRIPT)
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
            expect("Reed" in waiting.species(tmp), "--wait refused a new plant in a cell that is already listed")
            os.remove(os.path.join(tmp, "Assets/Cell Configs/Late Cell/Reed.asset"))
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
    slots = {"fauna": [g(7), None, g(9)], "flora": []}
    back = parse_catalog(render(slots, {g(7): ("Lion", "Lion: the 'first'")}))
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
