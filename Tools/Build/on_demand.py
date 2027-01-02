#!/usr/bin/env python3
"""
On-demand assets: the HANDLES that let a list name an asset by key and load it only when it is asked for
(Docs/ON_DEMAND_ASSETS.md, Assets/_Scripts/Utility/DataContainers/OnDemandAssets.cs).

A serialized reference loads its target, and everything the target references, with the object that holds it. A list
of 573 cell configs on the menu's Cell therefore loaded 573 worlds with the menu, and the species catalog (held by
every scene) loaded every creature in the game. Those lists now hold KEYS (the target's guid, a string), and for each
key there is one small handle asset under a Resources folder:

    Assets/Resources/OnDemand/<target guid>.asset      OnDemandAssetSO { asset: <the target> }

`OnDemandAssets.Load(key)` is `Resources.Load("OnDemand/<key>")`, so a target loads the first time something asks.

This script writes exactly the handles the lists name, and removes any other. The lists themselves are written by
their own generators, which call `sync()` here when they change a list:

    Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset    faunas            author_ecology_species_catalog.py
    Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset               fauna ElementKeys author_spawn_matrix_roster.py
    Assets/_SO_Assets/Cell Catalogs/*.asset                    cells             author_cell_catalog.py
    Assets/Resources/WorldLibrary.asset                        ConfigKey         cell_kit/arenas.py
    Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset  species ElementKeys  author_shapeshifter_cell.py

    py Tools/Build/on_demand.py              # write the handles the lists name; remove the rest
    py Tools/Build/on_demand.py --check      # fail when a handle is missing, stale or differs (a ship gate)
    py Tools/Build/on_demand.py --self-test  # planted defects must all be caught

Adding an on-demand list: store keys with `OnDemandList` (or a string field), add its asset to SOURCES below, and have
its generator write the keys. Nothing else: the handles follow.
"""
import argparse
import glob
import hashlib
import os
import re
import shutil
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

FOLDER = "Assets/Resources/OnDemand"
FOLDER_GUID = "5d0e7c1b9a3f4e62b8c4d1f07a6e9b35"
HANDLE_SCRIPT = "11edb03ee8eb493c7075f2a6e4408fee"        # OnDemandAssetSO.cs.meta

# Every asset that names on-demand keys (globs, relative to the repo root).
SOURCES = (
    "Assets/_SO_Assets/Lifeforms/EcologySpeciesCatalog.asset",
    "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset",
    "Assets/_SO_Assets/Cell Catalogs/*.asset",
    "Assets/Resources/WorldLibrary.asset",
    "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset",
)

GUID = r"[0-9a-f]{32}"
PLAIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _.()+,;!?'/&-]*\Z")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def yaml_str(s):
    """A string as Unity writes it in a YAML list or after a key: plain when that is safe, else single-quoted."""
    if s is None or s == "":
        return ""
    if PLAIN.match(s) and not s.endswith(" ") and ": " not in s and " #" not in s:
        return s
    return "'" + s.replace("'", "''") + "'"


def unyaml_str(s):
    """The inverse, for the scalars this kit writes (plain or single-quoted, on one line)."""
    s = s.strip()
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


_INDEX = {}


def guid_index(root=REPO):
    """{guid: path, relative to root} of every .asset and .prefab under Assets. One pass over the metas, kept for the
    run: git reads the tracked ones in a few seconds (walking 90,000 metas takes minutes on a cold disk), and the files
    git does not track yet (a cell being written) are read one by one."""
    if root in _INDEX:
        return _INDEX[root]
    import subprocess
    kinds = (".asset.meta", ".prefab.meta")
    index = {}
    grep = None
    try:
        grep = subprocess.run(["git", "-C", root, "grep", "-I", "-o", "-E", "^guid: [0-9a-f]{32}", "--"]
                              + ["Assets/*" + k for k in kinds], capture_output=True, text=True, encoding="utf-8")
        new = subprocess.run(["git", "-C", root, "ls-files", "-o", "--exclude-standard", "-z", "--"]
                             + ["Assets/*" + k for k in kinds], capture_output=True, text=True, encoding="utf-8")
    except OSError:
        grep = None
    if grep is not None and grep.returncode in (0, 1) and new.returncode == 0 and grep.stdout:
        for line in grep.stdout.splitlines():
            at = line.rfind(".meta:guid: ")
            if at > 0:
                index[line[at + 12:]] = line[:at].strip('"')
        loose = [p for p in new.stdout.split("\0") if p]
    else:                                                    # not a git checkout (the self-tests): walk it
        loose = [os.path.relpath(os.path.join(d, n), root).replace(os.sep, "/")
                 for d, _dirs, names in os.walk(os.path.join(root, "Assets")) for n in names if n.endswith(kinds)]
    for meta in loose:
        path = os.path.join(root, meta)
        m = re.search(r"^guid: (%s)" % GUID, read(path), re.M) if os.path.exists(path) else None
        if m:
            index[m.group(1)] = meta[:-len(".meta")]
    index = {g: p for g, p in index.items() if os.path.exists(os.path.join(root, p))}
    _INDEX[root] = index
    return index


def forget_index(root=REPO):
    """Call after writing or deleting assets in a run that asks the index again."""
    _INDEX.pop(root, None)


def string_list(text, start):
    """The list of scalars that follows the key line ending at `start` ('  keys:\\n- a\\n- b'), and where it ends.
    The items sit at the key's own indent, as Unity writes them."""
    line_start = text.rfind("\n", 0, start) + 1
    key_line = text[line_start:text.find("\n", line_start)]
    if key_line.rstrip().endswith("[]"):
        return [], text.find("\n", line_start) + 1
    indent = len(key_line) - len(key_line.lstrip(" "))
    # A list that belongs to a '- Name:' row sits two columns in from the dash.
    if key_line.lstrip(" ").startswith("- "):
        indent += 2
    pos = text.find("\n", line_start) + 1
    items = []
    item = re.compile(r" {%d}-(?: (.*))?\n" % indent)
    while True:
        m = item.match(text, pos)
        if not m:
            return items, pos
        items.append(unyaml_str(m.group(1) or ""))
        pos = m.end()


def on_demand_lists(text):
    """Every OnDemandList in an asset: [(keys, names)]. A list is a `keys:` block followed by a `names:` block."""
    found = []
    for m in re.finditer(r"^ *(?:- )?keys:.*$", text, re.M):
        keys, end = string_list(text, m.end())
        n = re.compile(r" *names:.*\n").match(text, end)
        names, _ = string_list(text, n.end() - 1) if n else ([], end)
        found.append((keys, names))
    return found


def keys_named(text):
    """The keys an asset asks to be loadable: a listed key with a name (no name = a retired slot), every ElementKeys
    entry, and every ConfigKey."""
    keys = []
    for ks, names in on_demand_lists(text):
        for i, k in enumerate(ks):
            if k and i < len(names) and names[i]:
                keys.append(k)
    for m in re.finditer(r"^ *(?:- )?ElementKeys:.*$", text, re.M):
        keys += [k for k in string_list(text, m.end())[0] if k]
    keys += re.findall(r"^ *(?:- )?ConfigKey: (%s)\s*$" % GUID, text, re.M)
    return keys


def wanted(root):
    """{key: the first source that names it}, for every key any source names."""
    keys = {}
    for pattern in SOURCES:
        for path in sorted(glob.glob(os.path.join(root, pattern))):
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            for k in keys_named(read(path)):
                if not re.fullmatch(GUID, k):
                    raise SystemExit(f"{rel}: '{k}' is not a guid - an on-demand key is the target asset's guid")
                keys.setdefault(k, rel)
    return keys


def handle_guid(key):
    return hashlib.md5(("OnDemandAsset:" + key).encode()).hexdigest()


def handle_text(key):
    return (
        "%YAML 1.1\n"
        "%TAG !u! tag:unity3d.com,2011:\n"
        "--- !u!114 &11400000\n"
        "MonoBehaviour:\n"
        "  m_ObjectHideFlags: 0\n"
        "  m_CorrespondingSourceObject: {fileID: 0}\n"
        "  m_PrefabInstance: {fileID: 0}\n"
        "  m_PrefabAsset: {fileID: 0}\n"
        "  m_GameObject: {fileID: 0}\n"
        "  m_Enabled: 1\n"
        "  m_EditorHideFlags: 0\n"
        f"  m_Script: {{fileID: 11500000, guid: {HANDLE_SCRIPT}, type: 3}}\n"
        f"  m_Name: {key}\n"
        "  m_EditorClassIdentifier: \n"
        f"  asset: {{fileID: 11400000, guid: {key}, type: 2}}\n"
    )


def handle_meta(key):
    return (
        "fileFormatVersion: 2\n"
        f"guid: {handle_guid(key)}\n"
        "NativeFormatImporter:\n"
        "  externalObjects: {}\n"
        "  mainObjectFileID: 11400000\n"
        "  userData: \n"
        "  assetBundleName: \n"
        "  assetBundleVariant: \n"
    )


FOLDER_META = (
    "fileFormatVersion: 2\n"
    f"guid: {FOLDER_GUID}\n"
    "folderAsset: yes\n"
    "DefaultImporter:\n"
    "  externalObjects: {}\n"
    "  userData: \n"
    "  assetBundleName: \n"
    "  assetBundleVariant: \n"
)


def expected(root):
    """{relative path: text} of everything the handles folder should hold."""
    files = {FOLDER + ".meta": FOLDER_META}
    for key in wanted(root):
        files[f"{FOLDER}/{key}.asset"] = handle_text(key)
        files[f"{FOLDER}/{key}.asset.meta"] = handle_meta(key)
    return files


def present(root):
    folder = os.path.join(root, FOLDER)
    names = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    return {f"{FOLDER}/{n}" for n in names}


def problems(root):
    files = expected(root)
    found = []
    missing = [p for p in files if not os.path.exists(os.path.join(root, p))]
    differs = [p for p in files if p not in missing and read(os.path.join(root, p)) != files[p]]
    stale = sorted(present(root) - set(files))
    if missing:
        found.append(f"{len(missing)} handle file(s) missing, e.g. {missing[0]}")
    if differs:
        found.append(f"{len(differs)} handle file(s) differ from what the generator writes, e.g. {differs[0]}")
    if stale:
        found.append(f"{len(stale)} file(s) in {FOLDER} that no list names, e.g. {stale[0]}")
    return found


def sync(root=REPO, quiet=False):
    """Write the handles the lists name and remove the rest. Returns (written, removed)."""
    files = expected(root)
    written = 0
    for rel, text in files.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path) or read(path) != text:
            write(path, text)
            written += 1
    removed = 0
    for rel in sorted(present(root) - set(files)):
        os.remove(os.path.join(root, rel))
        removed += 1
    if not quiet:
        print(f"on-demand handles: {(len(files) - 1) // 2} keys, {written} file(s) written, {removed} removed")
    return written, removed


def ensure(keys, root=REPO):
    """Write the handles of these keys and touch no other: for a tool that lists something for a while (cell_kit/fly.py)
    and must not have the rest swept away. Returns the paths it created, for that tool to remove again."""
    made = []
    for key in keys:
        for rel, text in ((f"{FOLDER}/{key}.asset", handle_text(key)), (f"{FOLDER}/{key}.asset.meta", handle_meta(key))):
            path = os.path.join(root, rel)
            if not os.path.exists(path):
                write(path, text)
                made.append(path)
    return made


def run(root, check):
    if not check:
        sync(root)
        return 0
    found = problems(root)
    for p in found:
        print(f"FAIL: {p}")
    if found:
        print("Run: py Tools/Build/on_demand.py")
        return 1
    print(f"OK: {len(wanted(root))} on-demand handles, one per key the lists name")
    return 0


# ── self-test ─────────────────────────────────────────────────────────────────

def self_test():
    failures = []

    def expect(cond, what):
        if not cond:
            failures.append(what)

    g = lambda n: f"{n:032x}"
    expect(yaml_str("Shark Fauna Mass") == "Shark Fauna Mass", "a plain name is quoted")
    expect(yaml_str("Don't Look") == "Don't Look", "an apostrophe inside a word is quoted")
    for odd in ("'Quoted", "Trailing ", "Key: value", "- dash", "#hash", "[x]", " lead", "a #b"):
        expect(yaml_str(odd).startswith("'") and unyaml_str(yaml_str(odd)) == odd, f"'{odd}' does not round-trip quoted")
    expect(yaml_str("") == "", "an empty string is not empty")

    catalog = ("MonoBehaviour:\n  faunas:\n    keys:\n    - " + g(1) + "\n    - " + g(2) + "\n    - \n"
               "    names:\n    - Shark\n    - \n    - Ghost\n  floras:\n  - {fileID: 11400000, guid: " + g(9) + ", type: 2}\n")
    expect(on_demand_lists(catalog) == [([g(1), g(2), ""], ["Shark", "", "Ghost"])], "an OnDemandList is misread")
    expect(keys_named(catalog) == [g(1)], "a retired slot (no name) or a keyless one is asked for")
    expect(on_demand_lists("  cells:\n    keys: []\n    names: []\n") == [([], [])], "an empty list is misread")
    toy = ("  faunaSpecies:\n  - Name: Shark\n    ElementKeys:\n    - " + g(3) + "\n    - " + g(4) + "\n"
           "  - Name: Empty\n    ElementKeys: []\n  floraSpecies:\n  - Name: Fern\n    ElementConfigs:\n"
           "    - {fileID: 11400000, guid: " + g(8) + ", type: 2}\n")
    expect(keys_named(toy) == [g(3), g(4)], "a roster row's keys are misread")
    library = "  worlds:\n  - ConfigKey: " + g(5) + "\n    ConfigName: A\n  - ConfigKey: " + g(6) + "\n    ConfigName: B\n"
    expect(keys_named(library) == [g(5), g(6)], "the world library's keys are misread")

    tmp = tempfile.mkdtemp(prefix="on_demand_")
    old = sys.stdout
    devnull = open(os.devnull, "w")
    sys.stdout = devnull
    try:
        write(os.path.join(tmp, SOURCES[0]), catalog)
        write(os.path.join(tmp, SOURCES[1]), toy)
        write(os.path.join(tmp, "Assets/_SO_Assets/Cell Catalogs/Menu.asset"),
              "  cells:\n    keys:\n    - " + g(5) + "\n    names:\n    - A Cell Config\n")
        write(os.path.join(tmp, SOURCES[3]), library)
        expect(run(tmp, check=True) == 1, "a missing handles folder passes --check")
        run(tmp, check=False)
        expect(run(tmp, check=True) == 0, "freshly written handles fail --check")
        names = sorted(n for n in os.listdir(os.path.join(tmp, FOLDER)) if n.endswith(".asset"))
        expect(names == [g(n) + ".asset" for n in (1, 3, 4, 5, 6)], "the handles are not one per named key")
        one = os.path.join(tmp, FOLDER, g(3) + ".asset")
        expect(f"guid: {g(3)}, type: 2" in read(one) and f"m_Name: {g(3)}\n" in read(one), "a handle does not name its target")
        metas = {read(os.path.join(tmp, FOLDER, n + ".meta")) for n in names}
        expect(len(metas) == len(names), "two handles share a guid")

        os.remove(one)
        expect(run(tmp, check=True) == 1, "a missing handle passes --check")
        run(tmp, check=False)
        write(one, read(one).replace(g(3) + ", type: 2", g(7) + ", type: 2"))
        expect(run(tmp, check=True) == 1, "a handle that names another asset passes --check")
        run(tmp, check=False)
        write(os.path.join(tmp, FOLDER, g(7) + ".asset"), handle_text(g(7)))
        expect(run(tmp, check=True) == 1, "a handle no list names passes --check")
        run(tmp, check=False)
        expect(not os.path.exists(os.path.join(tmp, FOLDER, g(7) + ".asset")), "a stale handle was kept")

        # A key leaves its list: its handle goes with it.
        write(os.path.join(tmp, SOURCES[1]), toy.replace("    - " + g(4) + "\n", ""))
        expect(run(tmp, check=True) == 1, "a handle whose key left its list passes --check")
        run(tmp, check=False)
        expect(not os.path.exists(os.path.join(tmp, FOLDER, g(4) + ".asset.meta")), "a dropped key kept its handle")
        expect(run(tmp, check=True) == 0, "the folder does not settle")

        write(os.path.join(tmp, SOURCES[3]), library.replace(g(6), "not-a-guid-not-a-guid-not-a-guid"))
        write(os.path.join(tmp, SOURCES[1]), toy.replace(g(3), "Shark Fauna Mass"))
        try:
            wanted(tmp)
            expect(False, "a key that is not a guid is accepted")
        except SystemExit:
            pass
    finally:
        sys.stdout = old
        devnull.close()
        shutil.rmtree(tmp, ignore_errors=True)

    for f in failures:
        print(f"SELF-TEST FAIL: {f}")
    if failures:
        return 1
    print("self-test OK: one handle per named key, stale and wrong handles caught")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    return run(REPO, args.check)


if __name__ == "__main__":
    sys.exit(main())
