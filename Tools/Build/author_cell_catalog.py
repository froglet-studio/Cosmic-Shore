#!/usr/bin/env python3
"""
Author the CELL CATALOGS: the worlds a freestyle scene's Cell can be, named by KEY so none loads until it is chosen
(CellCatalogSO.cs, Cell.ConfigList.cs, Docs/ON_DEMAND_ASSETS.md).

    Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset      Menu_Main's Cell: the Toy Box's Cell Selector, the Arkway
    Assets/_SO_Assets/Cell Catalogs/Voyage Cell Catalog.asset    Voyage's Cell: the voyages' sea

Until 2026-12-28 each scene's Cell held these worlds as a list of references (Cell.CellConfigs, a prefab override in
the scene). A reference loads its config, the config's environment, its cell parts and every creature its spawn profile
names, so entering Menu_Main loaded 573 worlds and the loading bar stood at "creating session" while it did. The scene
now holds one reference, to its catalog, and the catalog holds strings.

A catalog is, slot for slot:

    cells.keys      the config's guid            (Tools/Build/on_demand.py writes the handle it is loaded through)
    cells.names     the config asset's file name (finds a loaded config's slot without loading another)
    listings        its CellName, its traits and its membrane's radius, COPIED from the config, so the Cell Selector can
                    draw its row, the cell can find its boot world and a corridor can be planned with nothing loaded

THE ORDER IS THE WIRE. A slot's index is the config id CellNetworkSync sends, as the index in CellConfigs was, so a
catalog is append-only: a slot never moves and is never removed. A config that was deleted keeps its slot and its key
and loses its name; the runtime reads it as no world.

    py Tools/Build/author_cell_catalog.py              # write: refresh every listing from its config, and the handles
    py Tools/Build/author_cell_catalog.py --check      # fail when a catalog, or a scene's use of it, has drifted
    py Tools/Build/author_cell_catalog.py --self-test  # planted defects must all be caught

The first write MOVES a scene's list out of the scene (the prefab override becomes the catalog). After that a cell
joins a catalog through `append` here, which `cell_kit/cell.py list` and the hand-written cells' generators call.
Run the plain write after changing a listed config's CellName, BootDefault, EnvironmentPrefab, MembranePrefab or
spawn profile: --check (a ship gate) says so.
"""
import argparse
import os
import re
import shutil
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(os.path.join(REPO, "Tools", "Build"))
import on_demand  # noqa: E402

FOLDER = "Assets/_SO_Assets/Cell Catalogs"
FOLDER_GUID = "8f4b2d7e1c6a4930a5e8b7d2c4f1a609"
SCRIPT_GUID = "ea5eb41a0c56d8f0098d4c4a596c1efc"           # CellCatalogSO.cs.meta
WORMHOLE_SCRIPT = "eb8e323d9dfe4d93af832a208fc47fff"       # SpawnableCrystalWormhole.cs.meta
CAPSULE_SCRIPT = "ff4ad87cf2ae84a48a72dfbaf3ee9269"        # CapsuleMembrane.cs.meta
CAPSULE_DEFAULT_RADIUS = 500.0                             # CapsuleMembrane.radius, for a prefab that does not write it

MENU_SCENE = "Assets/_Scenes/Menu_Main.unity"
VOYAGE_SCENE = "Assets/_Scenes/Voyage.unity"
# scene -> (catalog asset, its guid)
CATALOGS = {
    MENU_SCENE: (FOLDER + "/Menu Cell Catalog.asset", "3c9e5a17b2d84f60917a6e4d8b0c2f53"),
    VOYAGE_SCENE: (FOLDER + "/Voyage Cell Catalog.asset", "a71d4c8e39f2460b8d5e2a9c7f6b1e04"),
}

# CellCatalogSO.Traits
ENVIRONMENT, BARE_CANVAS, BOOT_DEFAULT, CRYSTAL_WORMHOLE = 1, 2, 4, 8

GUID = on_demand.GUID
read, write = on_demand.read, on_demand.write

ENTRY = re.compile(r"    - target: \{fileID: (\d+), guid: ([0-9a-f]{32}),\s+type: 3\}\n"
                   r"      propertyPath: '?CellConfigs\.Array\.data\[(\d+)\]'?\n"
                   r"      value: *\n"
                   r"      objectReference: \{fileID: (\d+)(?:, guid: ([0-9a-f]{32}),\s+type: \d)?\}\n")
SIZE = re.compile(r"(    - target: \{fileID: (\d+), guid: ([0-9a-f]{32}),\s+type: 3\}\n"
                  r"      propertyPath: CellConfigs\.Array\.size\n"
                  r"      value: )(\d+)(\n      objectReference: \{fileID: 0\}\n)")
CATALOG_REF = re.compile(r"    - target: \{fileID: \d+, guid: [0-9a-f]{32},\s+type: 3\}\n"
                         r"      propertyPath: cellCatalog\n"
                         r"      value: *\n"
                         r"      objectReference: \{fileID: 11400000, guid: ([0-9a-f]{32}),\s+type: 2\}\n")


# ── reading a config ─────────────────────────────────────────────────────────

def ref(text, field):
    """(fileID, guid or None) of a top-level reference field, or ('0', None) when it is null or not written."""
    m = re.search(r"^  %s: \{([^}]*)\}" % re.escape(field), text, re.M)
    if not m:
        return "0", None
    body = re.sub(r"\s+", " ", m.group(1))
    fid = re.search(r"fileID: (-?\d+)", body)
    guid = re.search(r"guid: (%s)" % GUID, body)
    return (fid.group(1) if fid else "0"), (guid.group(1) if guid else None)


def block(text, file_id):
    """The document of a prefab or asset whose anchor is `file_id`, or ''."""
    m = re.search(r"^--- !u!\d+ &%s\b[^\n]*\n(.*?)(?=^--- |\Z)" % re.escape(file_id), text, re.S | re.M)
    return m.group(1) if m else ""


def number(text):
    return f"{float(text):.9g}"


_PREFABS = {}


def prefab_text(root, path):
    """A prefab's text, read once a run: 573 worlds share 240 membranes."""
    full = os.path.join(root, path)
    stamp = os.path.getmtime(full)
    if _PREFABS.get(full, (None, None))[0] != stamp:
        _PREFABS[full] = (stamp, read(full))
    return _PREFABS[full][1]


def membrane_radius(root, config):
    """Cell.AuthoredMembraneRadius: a capsule membrane's radius, any other membrane's scale, 0 with no membrane."""
    fid, guid = ref(config, "MembranePrefab")
    path = on_demand.guid_index(root).get(guid) if guid else None
    if not path:
        return "0"
    prefab = prefab_text(root, path)
    game_object = block(prefab, fid)
    scale = None
    for component in re.findall(r"- component: \{fileID: (-?\d+)\}", game_object):
        doc = block(prefab, component)
        if f"guid: {CAPSULE_SCRIPT}," in doc:
            m = re.search(r"^  radius: (\S+)", doc, re.M)
            return number(m.group(1)) if m else number(CAPSULE_DEFAULT_RADIUS)
        m = re.search(r"^  m_LocalScale: \{x: ([^,}]+)", doc, re.M)
        if m and scale is None:
            scale = m.group(1)
    if scale is None:
        raise SystemExit(f"{path}: cannot read the membrane's radius (no CapsuleMembrane and no transform on its root)")
    return number(scale)


def traits(root, config):
    """CellCatalogSO.Traits for a config's text (Cell.TraitsOf is the C#, CellCatalogTests holds the two equal)."""
    index = on_demand.guid_index(root)
    out = 0
    env_fid, env_guid = ref(config, "EnvironmentPrefab")
    env_path = index.get(env_guid) if env_guid else None       # a reference to a prefab that is gone reads as none
    if env_path:
        out |= ENVIRONMENT
        if f"guid: {WORMHOLE_SCRIPT}," in block(prefab_text(root, env_path), env_fid):
            out |= CRYSTAL_WORMHOLE
    else:
        _fid, profile_guid = ref(config, "SpawnProfile")
        path = index.get(profile_guid) if profile_guid else None
        profile = read(os.path.join(root, path)) if path else ""
        grows = any(re.search(r"^  %s:\s*\n  - " % f, profile, re.M) for f in ("SupportedFloras", "SupportedFaunas"))
        if not grows:
            out |= BARE_CANVAS
    if re.search(r"^  BootDefault: 1\s*$", config, re.M):
        out |= BOOT_DEFAULT
    return out


def row(root, key):
    """(name, cellName as YAML, traits, membraneRadius) of the config whose guid is `key`; a retired slot when it is gone."""
    path = on_demand.guid_index(root).get(key) if key else None
    if not path:
        return "", "", 0, "0"
    config = read(os.path.join(root, path))
    m = re.search(r"^  CellName:[ \t]*(.*)$", config, re.M)
    return (os.path.basename(path)[:-len(".asset")], m.group(1).rstrip() if m else "", traits(root, config),
            membrane_radius(root, config))


# ── the catalog asset ────────────────────────────────────────────────────────

def render(root, name, keys):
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
        f"  m_Name: {name}",
        "  m_EditorClassIdentifier: ",
        "  cells:",
    ]
    if not keys:
        return "\n".join(out + ["    keys: []", "    names: []", "  listings: []"]) + "\n"
    rows = [row(root, k) for k in keys]
    out.append("    keys:")
    out += ["    - " + k for k in keys]
    out.append("    names:")
    out += ["    - " + on_demand.yaml_str(r[0]) for r in rows]
    out.append("  listings:")
    for _name, cell_name, flags, radius in rows:
        out += [f"  - cellName: {cell_name}", f"    traits: {flags}", f"    membraneRadius: {radius}"]
    return "\n".join(out) + "\n"


def meta(guid):
    return ("fileFormatVersion: 2\n"
            f"guid: {guid}\n"
            "NativeFormatImporter:\n"
            "  externalObjects: {}\n"
            "  mainObjectFileID: 11400000\n"
            "  userData: \n"
            "  assetBundleName: \n"
            "  assetBundleVariant: \n")


FOLDER_META = ("fileFormatVersion: 2\n"
               f"guid: {FOLDER_GUID}\n"
               "folderAsset: yes\n"
               "DefaultImporter:\n"
               "  externalObjects: {}\n"
               "  userData: \n"
               "  assetBundleName: \n"
               "  assetBundleVariant: \n")


def keys_of(text):
    """A catalog's keys in slot order."""
    lists = on_demand.on_demand_lists(text) if text else []
    return list(lists[0][0]) if lists else []


_KEYS = {}


def catalog_keys(scene, root=REPO):
    """The keys of the catalog `scene`'s Cell lists, in slot order; [] before the catalog exists."""
    path = os.path.join(root, CATALOGS[scene][0])
    if not os.path.exists(path):
        return []
    stamp = (os.path.getmtime(path), os.path.getsize(path))    # cell.py --check asks once for each of 560 cells
    if _KEYS.get(path, (None, None))[0] != stamp:
        _KEYS[path] = (stamp, keys_of(read(path)))
    return list(_KEYS[path][1])


def listed(scene, guid, root=REPO):
    """Is the config with this guid offered by `scene`'s Cell?"""
    return guid in catalog_keys(scene, root)


def size(scene, root=REPO):
    return len(catalog_keys(scene, root))


def write_catalog(scene, keys, root=REPO):
    path, guid = CATALOGS[scene]
    name = os.path.basename(path)[:-len(".asset")]
    changed = False
    for rel, text in ((path, render(root, name, keys)), (path + ".meta", meta(guid)), (FOLDER + ".meta", FOLDER_META)):
        full = os.path.join(root, rel)
        if not os.path.exists(full) or read(full) != text:
            write(full, text)
            changed = True
    return changed


def append(scene, guid, root=REPO, sync=True):
    """Offer the config with this guid in `scene`'s Cell: one new slot at the end. False when it was listed already.
    `sync=False`: the caller lists several and runs on_demand.sync (or on_demand.ensure) once itself."""
    keys = catalog_keys(scene, root)
    if guid in keys:
        return False
    if guid not in on_demand.guid_index(root):
        on_demand.forget_index(root)                         # the config may have been written a moment ago
    if guid not in on_demand.guid_index(root):
        raise SystemExit(f"{CATALOGS[scene][0]}: no asset has the guid {guid} - write the cell's config first")
    write_catalog(scene, keys + [guid], root)
    if sync:
        on_demand.sync(root, quiet=True)
    return True


def offer(scene, guid, check, root=REPO):
    """What a cell's own generator does about its place in `scene`'s catalog. Writing: appends it (once). Checking:
    returns the line for its drift list when the cell is not offered, else None."""
    if check:
        return None if listed(scene, guid, root) else f"{CATALOGS[scene][0]} (does not list the cell)"
    append(scene, guid, root)
    return None


# ── the scene ────────────────────────────────────────────────────────────────

def scene_entries(text):
    """{index: guid} of what a scene's Cell still lists by reference (CellConfigs overrides). A null entry is ''."""
    return {int(m.group(3)): (m.group(5) or "") for m in ENTRY.finditer(text)}


def scene_keys(text):
    """The same in index order, an index the scene does not write read as ''."""
    found = scene_entries(text)
    return [found.get(i, "") for i in range(max(found) + 1)] if found else []


def merged(keys, found):
    """A catalog's keys after a scene's by-reference list is moved into it. THE SCENE'S ORDER WINS: where the scene
    names a world at an index, that index is that world's (a merge that brought the list back brought the trunk's
    order, which is already in people's hands as the config id on the wire). A world the catalog held that the scene
    does not name keeps its place when the scene leaves that index alone, and goes to the end when it was displaced."""
    if not found:
        return list(keys)
    head = [found[i] if i in found else (keys[i] if i < len(keys) else "") for i in range(max(found) + 1)]
    return head + [k for k in keys if k and k not in head]


def scene_catalog(text):
    """The guid of the catalog a scene's Cell names, or None."""
    m = CATALOG_REF.search(text)
    return m.group(1) if m else None


def move_out(text, catalog_guid):
    """A scene whose Cell lists by reference -> the same scene naming its catalog: the list's entries go, its size
    becomes 0 (so the prefab's own list is not inherited), and one override points the Cell at the catalog."""
    m = SIZE.search(text)
    if not m:
        raise SystemExit("no CellConfigs.Array.size override on the scene's Cell: is this the scene, and was it moved already?")
    target = (f"    - target: {{fileID: {m.group(2)}, guid: {m.group(3)},\n"
              f"        type: 3}}\n")
    catalog = (target + "      propertyPath: cellCatalog\n      value: \n"
               f"      objectReference: {{fileID: 11400000, guid: {catalog_guid},\n        type: 2}}\n")
    text = text[:m.start(4)] + "0" + text[m.end(4):m.end()] + ("" if CATALOG_REF.search(text) else catalog) + text[m.end():]
    return ENTRY.sub("", text)


def scene_problems(scene, root):
    path = os.path.join(root, scene)
    if not os.path.exists(path):
        return [f"{scene} is missing"]
    text = read(path)
    out = []
    if scene_keys(text):
        out.append(f"{scene}: its Cell lists {len(scene_keys(text))} configs by reference (CellConfigs), which loads "
                   "every one with the scene - they belong in its catalog")
    if scene_catalog(text) != CATALOGS[scene][1]:
        out.append(f"{scene}: its Cell does not name {CATALOGS[scene][0]} (cellCatalog)")
    return out


# ── write / check ────────────────────────────────────────────────────────────

def prefix_problems(scene, base_text, keys):
    """Append-only against history: every slot the committed catalog holds is still at its index."""
    base = keys_of(base_text) if base_text else []
    if len(keys) < len(base):
        return [f"{CATALOGS[scene][0]}: {len(base) - len(keys)} slot(s) removed since the committed catalog"]
    for i, k in enumerate(base):
        if k and keys[i] != k:
            return [f"{CATALOGS[scene][0]}: slot {i} changed world since the committed catalog (a slot is the config's "
                    "id on the wire: append, never reorder)"]
    return []


def git_base_text(root, rel):
    import subprocess
    for ref_name in ("origin/bleeding-edge", "HEAD"):
        try:
            out = subprocess.run(["git", "-C", root, "show", f"{ref_name}:{rel}"], capture_output=True, text=True, encoding="utf-8")
        except OSError:
            return None
        if out.returncode == 0:
            return out.stdout
    return None


def run(root, check, base=None):
    """`base`: {scene: the committed catalog's text} for the history check, or None to skip it."""
    problems = []
    for scene, (path, guid) in CATALOGS.items():
        full = os.path.join(root, path)
        scene_path = os.path.join(root, scene)
        keys = catalog_keys(scene, root)
        by_reference = scene_keys(read(scene_path)) if os.path.exists(scene_path) else []
        if check:
            if not os.path.exists(full):
                problems.append(f"{path} is missing")
            else:
                if read(full) != render(root, os.path.basename(path)[:-len(".asset")], keys):
                    problems.append(f"{path} differs from what the generator writes (a listed config changed, or a hand edit)")
                m = re.search(r"^guid: (%s)" % GUID, read(full + ".meta"), re.M) if os.path.exists(full + ".meta") else None
                if not m or m.group(1) != guid:
                    problems.append(f"{path}.meta is missing or its guid is not {guid}")
                if len(set(k for k in keys if k)) != len([k for k in keys if k]):
                    problems.append(f"{path}: a config is listed twice")
                if base is not None:
                    problems += prefix_problems(scene, base.get(scene), keys)
            problems += scene_problems(scene, root)
            continue

        if by_reference:
            # The move (once, and again whenever a merge brings a by-reference list back).
            was, keys = keys, merged(keys, scene_entries(read(scene_path)))
            moved = [k for i, k in enumerate(was) if k and (i >= len(keys) or keys[i] != k)]
            write(scene_path, move_out(read(scene_path), guid))
            print(f"{scene}: {len(by_reference)} worlds moved out of the scene into {path}"
                  + (f"; {len(moved)} the catalog held changed slot (the scene's order wins)" if moved else ""))
        elif os.path.exists(scene_path) and scene_catalog(read(scene_path)) != guid:
            raise SystemExit(f"{scene}: its Cell neither lists configs nor names {path} - wire cellCatalog on the scene's Cell")
        changed = write_catalog(scene, keys, root)
        retired = [i for i, k in enumerate(keys) if k and k not in on_demand.guid_index(root)]
        print(f"{path}: {len(keys)} worlds{', written' if changed else ''}"
              + (f", {len(retired)} retired (slot {', '.join(map(str, retired))}: its config is gone, the slot stays)" if retired else ""))
    if check:
        for p in problems:
            print(f"FAIL: {p}")
        if problems:
            print("Run: py Tools/Build/author_cell_catalog.py")
            return 1
        print("OK: every freestyle scene's Cell names its catalog, and every listing matches its config")
        return 0
    on_demand.sync(root)
    return 0


# ── self-test ─────────────────────────────────────────────────────────────────

def _asset(root, rel, guid, body):
    write(os.path.join(root, rel), "%YAML 1.1\n--- !u!114 &11400000\nMonoBehaviour:\n" + body)
    write(os.path.join(root, rel + ".meta"), f"fileFormatVersion: 2\nguid: {guid}\n")


def _scene(root, scene, guids):
    target = "    - target: {fileID: 3197094124088707225, guid: cb702179ff5b42f41a3521ccd59e6934,\n        type: 3}\n"
    text = ("PrefabInstance:\n  m_Modification:\n    m_Modifications:\n"
            + target + "      propertyPath: cellTypeChoiceOptions\n      value: 2\n      objectReference: {fileID: 0}\n"
            + target + f"      propertyPath: CellConfigs.Array.size\n      value: {len(guids)}\n      objectReference: {{fileID: 0}}\n")
    for i, g in enumerate(guids):
        text += (target + f"      propertyPath: 'CellConfigs.Array.data[{i}]'\n      value: \n"
                 f"      objectReference: {{fileID: 11400000, guid: {g},\n        type: 2}}\n")
    text += target + "      propertyPath: m_Name\n      value: Cell\n      objectReference: {fileID: 0}\n"
    write(os.path.join(root, scene), text)


def self_test():
    failures = []

    def expect(cond, what):
        if not cond:
            failures.append(what)

    g = lambda n: f"{n:032x}"
    tmp = tempfile.mkdtemp(prefix="cell_catalog_")
    old = sys.stdout
    devnull = open(os.devnull, "w")
    sys.stdout = devnull
    try:
        # A capsule membrane, a plain one, the wormhole's environment and an ordinary one.
        write(os.path.join(tmp, "Assets/P/Capsule.prefab"),
              "--- !u!1 &100\nGameObject:\n  m_Component:\n  - component: {fileID: 101}\n  - component: {fileID: 102}\n"
              "--- !u!4 &101\nTransform:\n  m_LocalScale: {x: 1, y: 1, z: 1}\n"
              f"--- !u!114 &102\nMonoBehaviour:\n  m_Script: {{fileID: 11500000, guid: {CAPSULE_SCRIPT}, type: 3}}\n  radius: 1200\n")
        write(os.path.join(tmp, "Assets/P/Capsule.prefab.meta"), f"guid: {g(50)}\n")
        write(os.path.join(tmp, "Assets/P/Shell.prefab"),
              "--- !u!1 &100\nGameObject:\n  m_Component:\n  - component: {fileID: 101}\n"
              "--- !u!4 &101\nTransform:\n  m_LocalScale: {x: 900.5, y: 900.5, z: 900.5}\n")
        write(os.path.join(tmp, "Assets/P/Shell.prefab.meta"), f"guid: {g(51)}\n")
        for n, script in ((52, WORMHOLE_SCRIPT), (53, g(99))):
            write(os.path.join(tmp, f"Assets/P/Env{n}.prefab"),
                  f"--- !u!114 &7\nMonoBehaviour:\n  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}\n")
            write(os.path.join(tmp, f"Assets/P/Env{n}.prefab.meta"), f"guid: {g(n)}\n")
        _asset(tmp, "Assets/C/Empty Profile.asset", g(60), "  SupportedFloras: []\n  SupportedFaunas: []\n")
        _asset(tmp, "Assets/C/Forest Profile.asset", g(61),
               "  SupportedFloras:\n  - {fileID: 11400000, guid: " + g(70) + ", type: 2}\n  SupportedFaunas: []\n")
        capsule = "  MembranePrefab: {fileID: 100, guid: " + g(50) + ", type: 3}\n"
        _asset(tmp, "Assets/C/Barren Cell Config.asset", g(1),
               "  CellName: Barren\n" + capsule + "  SpawnProfile: {fileID: 11400000, guid: " + g(60) + ", type: 2}\n"
               "  EnvironmentPrefab: {fileID: 0}\n")
        _asset(tmp, "Assets/C/Lattice Cell Config.asset", g(2),
               "  CellName: 'The: Lattice'\n" + capsule + "  SpawnProfile: {fileID: 11400000, guid: " + g(61) + ", type: 2}\n")
        _asset(tmp, "Assets/C/Garland Cell Config.asset", g(3),
               "  CellName: Garland\n  MembranePrefab: {fileID: 100, guid: " + g(51) + ",\n    type: 3}\n  BootDefault: 1\n"
               "  EnvironmentPrefab: {fileID: 7, guid: " + g(53) + ",\n    type: 3}\n")
        _asset(tmp, "Assets/C/Wormhole Cell Config.asset", g(4),
               "  CellName: \n  EnvironmentPrefab: {fileID: 7, guid: " + g(52) + ", type: 3}\n")
        menu = [g(2), g(6), g(1), g(3), g(4)]                                  # g(6): a config that was deleted
        _scene(tmp, MENU_SCENE, menu)
        _scene(tmp, VOYAGE_SCENE, [g(1), g(2), g(3)])

        expect(run(tmp, check=True) == 1, "a scene that lists by reference passes --check")
        run(tmp, check=False)
        expect(run(tmp, check=True) == 0, "a freshly moved scene fails --check")
        expect(catalog_keys(MENU_SCENE, tmp) == menu, "the catalog is not in the scene's order")
        expect(catalog_keys(VOYAGE_SCENE, tmp) == [g(1), g(2), g(3)], "the second scene's catalog is not its own list")
        text = read(os.path.join(tmp, MENU_SCENE))
        expect(not scene_keys(text) and "CellConfigs.Array.data" not in text, "the scene still lists configs by reference")
        expect(scene_catalog(text) == CATALOGS[MENU_SCENE][1], "the scene does not name its catalog")
        expect("propertyPath: CellConfigs.Array.size\n      value: 0\n" in text, "the list's size was not zeroed")
        expect("propertyPath: m_Name\n      value: Cell\n" in text and "cellTypeChoiceOptions\n      value: 2" in text,
               "the move touched another override")
        catalog = read(os.path.join(tmp, CATALOGS[MENU_SCENE][0]))
        names = on_demand.on_demand_lists(catalog)[0][1]
        expect(names == ["Lattice Cell Config", "", "Barren Cell Config", "Garland Cell Config", "Wormhole Cell Config"],
               "the names are not the configs' file names, or the retired slot has one")
        rows = re.findall(r"  - cellName: ?(.*)\n    traits: (\d+)\n    membraneRadius: (\S+)\n", catalog)
        expect(rows == [("'The: Lattice'", "0", "1200"), ("", "0", "0"), ("Barren", str(BARE_CANVAS), "1200"),
                        ("Garland", str(ENVIRONMENT | BOOT_DEFAULT), "900.5"), ("", str(ENVIRONMENT | CRYSTAL_WORMHOLE), "0")],
               f"the listings are wrong: {rows}")
        handles = sorted(n for n in os.listdir(os.path.join(tmp, on_demand.FOLDER)) if n.endswith(".asset"))
        expect(handles == [g(n) + ".asset" for n in (1, 2, 3, 4)], "the handles are not one per live world")

        # Moving twice changes nothing.
        before = read(os.path.join(tmp, MENU_SCENE))
        run(tmp, check=False)
        expect(read(os.path.join(tmp, MENU_SCENE)) == before, "a second write changed the scene")

        # A listed config changes: --check says so, a write refreshes the listing.
        path = os.path.join(tmp, "Assets/C/Barren Cell Config.asset")
        write(path, read(path).replace("CellName: Barren", "CellName: Open Water"))
        expect(run(tmp, check=True) == 1, "a renamed cell passes --check with its old listing")
        run(tmp, check=False)
        expect("cellName: Open Water" in read(os.path.join(tmp, CATALOGS[MENU_SCENE][0])), "a write did not refresh the listing")

        # A new cell is appended, once, and only where asked.
        _asset(tmp, "Assets/C/New Cell Config.asset", g(5), "  CellName: New\n")
        expect(append(MENU_SCENE, g(5), tmp) and not append(MENU_SCENE, g(5), tmp), "append is not once-only")
        expect(catalog_keys(MENU_SCENE, tmp) == menu + [g(5)], "a new cell was not appended at the end")
        on_demand.forget_index(tmp)
        expect(listed(MENU_SCENE, g(5), tmp) and not listed(VOYAGE_SCENE, g(5), tmp), "a cell joined a catalog it was not sent to")
        expect(os.path.exists(os.path.join(tmp, on_demand.FOLDER, g(5) + ".asset")), "an appended cell has no handle")
        expect(run(tmp, check=True) == 0, "an appended cell fails --check")
        try:
            append(MENU_SCENE, g(77), tmp)
            expect(False, "a guid with no asset was appended")
        except SystemExit:
            pass

        # A merge brings a by-reference list back: its order wins, and what the catalog had beside it goes after it.
        _asset(tmp, "Assets/C/Theirs Cell Config.asset", g(8), "  CellName: Theirs\n")
        ours = catalog_keys(MENU_SCENE, tmp)                                    # menu + [g(5)]
        _scene(tmp, MENU_SCENE, menu + [g(8)])
        scene = os.path.join(tmp, MENU_SCENE)
        write(scene, read(scene).replace("propertyPath: m_Name", "propertyPath: cellCatalog\n      value: \n      objectReference: "
              "{fileID: 11400000, guid: %s,\n        type: 2}\n%s      propertyPath: m_Name" % (CATALOGS[MENU_SCENE][1],
              "    - target: {fileID: 3197094124088707225, guid: cb702179ff5b42f41a3521ccd59e6934,\n        type: 3}\n"), 1))
        expect(run(tmp, check=True) == 1, "a list a merge brought back passes --check")
        run(tmp, check=False)
        expect(catalog_keys(MENU_SCENE, tmp) == menu + [g(8), g(5)], "the scene's order did not win the move")
        expect(read(scene).count("propertyPath: cellCatalog") == 1, "the move wrote a second catalog override")
        expect(run(tmp, check=True) == 0, "a list moved a second time fails --check")
        expect(merged(ours, {len(ours): g(8)}) == ours + [g(8)], "an entry past the catalog's end was not appended")
        expect(offer(MENU_SCENE, g(8), True, tmp) is None and offer(VOYAGE_SCENE, g(8), True, tmp), "offer's check is wrong")
        menu = catalog_keys(MENU_SCENE, tmp)[:-1]                               # so `menu + [g(5)]` is the catalog again below

        # History: a slot never moves and never goes.
        committed = read(os.path.join(tmp, CATALOGS[MENU_SCENE][0]))
        keys = catalog_keys(MENU_SCENE, tmp)
        write_catalog(MENU_SCENE, [keys[1], keys[0]] + keys[2:], tmp)
        expect(run(tmp, check=True, base={MENU_SCENE: committed}) == 1, "a reordered catalog passes --check")
        write_catalog(MENU_SCENE, keys[:-1], tmp)
        expect(run(tmp, check=True, base={MENU_SCENE: committed}) == 1, "a catalog with a slot removed passes --check")
        write_catalog(MENU_SCENE, keys, tmp)
        expect(run(tmp, check=True, base={MENU_SCENE: committed}) == 0, "the committed catalog fails its own history")

        # A hand edit, a missing meta, a scene put back.
        full = os.path.join(tmp, CATALOGS[MENU_SCENE][0])
        write(full, read(full).replace("traits: 2", "traits: 3"))
        expect(run(tmp, check=True) == 1, "a hand-edited listing passes --check")
        run(tmp, check=False)
        os.remove(full + ".meta")
        expect(run(tmp, check=True) == 1, "a catalog with no .meta passes --check")
        run(tmp, check=False)
        scene = os.path.join(tmp, VOYAGE_SCENE)
        write(scene, CATALOG_REF.sub("", read(scene)))
        expect(run(tmp, check=True) == 1, "a scene that names no catalog passes --check")
    finally:
        sys.stdout = old
        devnull.close()
        shutil.rmtree(tmp, ignore_errors=True)

    for f in failures:
        print(f"SELF-TEST FAIL: {f}")
    if failures:
        return 1
    print("self-test OK: scenes moved out once, listings follow their configs, append-only held")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    base = {s: git_base_text(REPO, p) for s, (p, _g) in CATALOGS.items()} if args.check else None
    return run(REPO, args.check, base)


if __name__ == "__main__":
    sys.exit(main())
