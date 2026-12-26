#!/usr/bin/env python3
"""
Author the SPECIES SHELVES: Assets/Resources/Species/<shelf>.asset, one SpeciesShelf per species, holding the configs that
the generated lists name (SpeciesRef.cs). The game loads a shelf when a species is wanted, so the menu holds the names of
every species and the bodies of none.

A config is on a shelf when one of these lists names it:
    Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset        author_ecology_species_catalog.py
    Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset                   author_spawn_matrix_roster.py
    Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset      author_shapeshifter_cell.py
Those scripts run this one, so it is rarely run by hand. The shelf is the species of the config's prefab, so a cell's own
copy of a species stands beside that species.

    python3 Tools/Build/author_species_shelves.py            # write
    python3 Tools/Build/author_species_shelves.py --check    # fail when a shelf is out of date, or when anything in the
                                                             # project references every species again
"""
import hashlib
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(os.path.join(REPO, "Tools", "Build"))
import species_refs as R  # noqa: E402

FOLDER = "Assets/Resources/Species"
SCRIPT = "Assets/_Scripts/Utility/DataContainers/SpeciesShelf.cs"
LISTS = ("Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset", "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset",
         "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset")
LOOSE = "Loose"          # the shelf of a config with no prefab
MAX_DIRECT = 150         # species configs one asset outside this folder may reference (the largest is a test cell's profile)
ON_DEMAND = ("Assets/Resources/Codex.asset",)          # no scene references it: it is read when the Codex opens, and holds light entries
PREFAB_RE = re.compile(r"^  (?:Fauna|Flora)Prefab: \{fileID: -?\d+, guid: ([0-9a-f]{32})", re.M)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def guid_of(path):
    m = re.search(r"^guid: ([0-9a-f]{32})", read(path + ".meta"), re.M) if os.path.exists(path + ".meta") else None
    return m.group(1) if m else None


def prefab_names(root):
    """{prefab guid: its file name without the extension}."""
    out = {}
    for d, _dirs, files in os.walk(os.path.join(root, "Assets")):
        for n in files:
            if n.endswith(".prefab.meta"):
                g = guid_of(os.path.join(d, n[:-5]))
                if g:
                    out[g] = n[:-len(".prefab.meta")]
    return out


def shelf_for(config_text, prefabs):
    """The shelf a config stands on, from the prefab it spawns."""
    m = PREFAB_RE.search(config_text)
    return R.shelf_of(prefabs[m.group(1)]) if m and m.group(1) in prefabs else LOOSE


def places(root, scanned, prefabs=None):
    """{config guid: (shelf, asset name)} for the configs a catalog scan found."""
    prefabs = prefab_names(root) if prefabs is None else prefabs
    return {g: (shelf_for(read(os.path.join(root, p)), prefabs), os.path.basename(p)[:-len(".asset")])
            for kind in scanned.values() for p, g, _fid in kind}


def meta(key, folder=False):
    g = hashlib.md5(f"cosmic-shore:species-shelf:{key}".encode()).hexdigest()
    if folder:
        return f"fileFormatVersion: 2\nguid: {g}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    return (f"fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: 11400000\n"
            "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def shelf_text(script_guid, key, faunas, floras):
    def block(name, refs):
        return f"  {name}:" + ("\n" + "".join(f"  - {{fileID: {f}, guid: {g}, type: 2}}\n" for g, f in sorted(refs)) if refs else " []\n")
    return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n"
            "  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n"
            "  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n  m_Name: {R.scalar(key)}\n  m_EditorClassIdentifier: \n"
            + block("faunas", faunas) + block("floras", floras))


def build(root, scanned):
    """{relative path: text} of every shelf and its .meta."""
    named = set()
    for path in LISTS:
        full = os.path.join(root, path)
        if os.path.exists(full):
            named.update(R.ids(read(full)))
    where = places(root, scanned)
    shelves = {}
    for kind in ("fauna", "flora"):
        for _path, g, fid in scanned[kind]:
            if g in named:
                shelves.setdefault(where[g][0], {"fauna": [], "flora": []})[kind].append((g, fid))
    script = guid_of(os.path.join(root, SCRIPT))
    out = {FOLDER + ".meta": meta("folder", folder=True)}
    for key, refs in shelves.items():
        out[f"{FOLDER}/{key}.asset"] = shelf_text(script, key, refs["fauna"], refs["flora"])
        out[f"{FOLDER}/{key}.asset.meta"] = meta(key)
    folded = {}
    for key in shelves:
        folded.setdefault(key.lower(), []).append(key)
    clash = [v for v in folded.values() if len(v) > 1]
    if clash:
        raise SystemExit(f"shelves whose names differ only by case: {clash}")
    return out


def heavy(root, scanned):
    """Assets that reference more species configs than any one cell uses: a list like that, in reach of a scene, loads every
    species with it. A SpeciesRef is the way to name one."""
    known = {g for kind in scanned.values() for _p, g, _f in kind}
    out = []
    for d, _dirs, files in os.walk(os.path.join(root, "Assets")):
        rel = os.path.relpath(d, root).replace(os.sep, "/")
        if rel == FOLDER:
            continue
        for n in files:
            full = os.path.join(d, n)
            if f"{rel}/{n}" not in ON_DEMAND and n.endswith((".asset", ".prefab", ".unity")) and os.path.getsize(full) > MAX_DIRECT * 60:
                many = len(known.intersection(re.findall(r"\{fileID: -?\d+, guid: ([0-9a-f]{32})", read(full))))
                if many > MAX_DIRECT:
                    out.append(f"{rel}/{n} references {many} species configs: name them with SpeciesRef instead")
    return out


def run(root, check, scanned=None):
    """The problems found (check), or the number of files changed (write)."""
    if scanned is None:
        import author_ecology_species_catalog as catalog
        scanned = catalog.scan(root)
    want = build(root, scanned)
    folder = os.path.join(root, FOLDER)
    have = {f"{FOLDER}/{n}" for n in os.listdir(folder)} if os.path.isdir(folder) else set()
    stale = sorted(have - set(want))
    changed = [p for p, t in want.items() if not os.path.exists(os.path.join(root, p)) or read(os.path.join(root, p)) != t]
    if check:
        problems = [f"{p} is no species' shelf any more" for p in stale] + [f"{p} is missing or out of date" for p in changed]
        shown = problems[:8] + ([f"... and {len(problems) - 8} more"] if len(problems) > 8 else [])
        return ([*shown, "Run: python3 Tools/Build/author_species_shelves.py"] if shown else []) + heavy(root, scanned)
    os.makedirs(folder, exist_ok=True)
    for p in stale:
        os.remove(os.path.join(root, p))
    for p in changed:
        with open(os.path.join(root, p), "w", encoding="utf-8", newline="\n") as f:
            f.write(want[p])
    return len(stale) + len(changed)


def main():
    if "--check" in sys.argv:
        problems = run(REPO, True)
        for p in problems:
            print(f"FAIL: {p}")
        if not problems:
            print("OK: every species the lists name is on its shelf, and nothing references them all")
        return 1 if problems else 0
    print(f"species shelves: {run(REPO, False)} files changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
