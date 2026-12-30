#!/usr/bin/env python3
"""Where a kit cell's generated files LIVE: under Assets/ once a list names the cell, under Parked/ while it waits.

Unity imports every file under Assets/, whether or not a scene, a menu or a Resources file reaches it, and it imports
native files (.asset, .prefab) one at a time. On 2026-12-28 the cells that WAIT (waiting.py: written, in no list, so
nothing in the game can load them) were 126,860 of the 257,000 files under Assets/, and 30,000 to 55,000 more arrived
a day. Every pull paid for them in the editor: ten to twenty minutes. A waiting cell's files are now kept in Parked/,
at the root of the repository, where Unity never looks. They keep their .meta files, so every guid is the one the cell
will have when it is listed, and listing a cell is a move, not a rewrite.

    python3 Tools/Build/cell_kit/parked.py                 # move every cell to where it lives (a READER of the lists; moves files)
    python3 Tools/Build/cell_kit/parked.py <key> ...       # only these
    python3 Tools/Build/cell_kit/parked.py --check         # fail if a cell is in the wrong place, in both, or in pieces (CI, ship gate)
    python3 Tools/Build/cell_kit/parked.py --self-test

`cell.py park` is the same command. `cell.py write` puts a cell's files where it lives and `cell.py list <key>` moves a
cell into Assets/ as it lists it, so this is for what those two did not write: a branch cut before 2026-12-30 adds its
cells under Assets/, and merges cleanly.

THE RULE. A cell is one folder, that folder's .meta, its world prefab and the prefab's .meta (ITEMS). All four live

    under Assets/   when any list the game reads names the cell's config: a cell catalog, the world library, or an
                    on-demand handle (NAMED). A cell with a marker that a list already names stays here.
    under Parked/   when the cell has a marker (waiting.py) and no list names it.

Parked/ mirrors Assets/ (Parked/_SO_Assets/Cell Configs/<NAME> Cell/, Parked/_Prefabs/Spawnables/), so a move is a
change of the first folder and a path is never longer than it was. Only a cell with a marker is ever moved out of
Assets/: a listed cell has none. No numpy here, and no import of the kit: CI runs it before anything is installed."""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import waiting  # noqa: E402

ASSETS, PARKED = "Assets", "Parked"
CONFIGS = "_SO_Assets/Cell Configs"
PREFABS = "_Prefabs/Spawnables"
# Every list that can name a cell, and so load it. A list that is missing stops the run: with none to read, every
# waiting cell would look unnamed.
LISTS = ("Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset",       # author_cell_catalog.py
         "Assets/_SO_Assets/Cell Catalogs/Voyage Cell Catalog.asset",
         "Assets/Resources/WorldLibrary.asset")                           # cell_kit/arenas.py
HANDLES = "Assets/Resources/OnDemand"                                     # on_demand.py: one <config guid>.asset per listed cell


def config_guid(key, name):
    """The guid cell.py gives a cell's config: what every list names the cell by."""
    return hashlib.md5(f"cosmicshore/cell-kit/{key}/{name} Cell Config".encode()).hexdigest()


def items(name):
    """The four things that are one cell, relative to the root it lives under."""
    folder = f"{CONFIGS}/{name} Cell"
    prefab = f"{PREFABS}/SpawnableAuthored{name.replace(' ', '')}.prefab"
    return folder, folder + ".meta", prefab, prefab + ".meta"


def place(path, home):
    """An Assets/ path as cell.py writes it, under the root the cell lives in."""
    if not path.startswith(ASSETS + "/"):
        raise ValueError(f"{path} is not under {ASSETS}/")
    return home + path[len(ASSETS):]


def other(home):
    return PARKED if home == ASSETS else ASSETS


_LISTS = {}


def _lists(root):
    """The text of every list, read again only when one changed."""
    paths = [os.path.join(root, p) for p in LISTS]
    missing = [p for p, full in zip(LISTS, paths) if not os.path.exists(full)]
    if missing:
        raise SystemExit(f"{', '.join(missing)}: missing, so no cell can be placed (is this the repository root?)")
    stamp = tuple((os.path.getmtime(p), os.path.getsize(p)) for p in paths)
    if _LISTS.get(root, (None, None))[0] != stamp:
        text = []
        for p in paths:
            with open(p, encoding="utf-8") as fh:
                text.append(fh.read())
        _LISTS[root] = (stamp, "\n".join(text))
    return _LISTS[root][1]


def named(guid, root=REPO):
    """Does anything the game reads name the config with this guid?"""
    return guid in _lists(root) or os.path.exists(os.path.join(root, HANDLES, guid + ".asset"))


def home(key, name, root=REPO):
    """The root a cell's files live under."""
    return ASSETS if named(config_guid(key, name), root) else PARKED


def find(path, key, name, root=REPO):
    """An Assets/ path of a cell's file, where it is now: where the cell lives, else the other root (a cell an older
    branch left there, which --check names), else where it lives."""
    first = home(key, name, root)
    for at in (first, other(first)):
        if os.path.exists(os.path.join(root, place(path, at))):
            return place(path, at)
    return place(path, first)


def name_of(folder):
    """The cell's NAME from its marker: "Assets/_SO_Assets/Cell Configs/<NAME> Cell"."""
    base = folder.rstrip("/").rsplit("/", 1)[-1]
    return base[:-len(" Cell")] if base.endswith(" Cell") else base


def parked_cells(root=REPO):
    """{key: NAME} of every cell folder under Parked/, and the folders that hold no layout to name their key."""
    d = os.path.join(root, PARKED, CONFIGS)
    found, unknown = {}, []
    for entry in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if not os.path.isdir(os.path.join(d, entry)):
            continue
        keys = [n[:-len(".bytes")] for n in os.listdir(os.path.join(d, entry)) if n.endswith(".bytes")]
        if len(keys) == 1:
            found[keys[0]] = name_of(entry)
        else:
            unknown.append(f"{PARKED}/{CONFIGS}/{entry}")
    return found, unknown


def _same(a, b):
    with open(a, "rb") as fa, open(b, "rb") as fb:
        return fa.read() == fb.read()


def _move(src, dst):
    """Move a file or a folder. Where both exist, a folder is merged and a file that is the same on both sides is
    dropped from `src`. Returns (files moved, the paths that differ on the two sides: left alone)."""
    if not os.path.lexists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        n = sum(len(names) for _d, _dirs, names in os.walk(src)) if os.path.isdir(src) else 1
        os.replace(src, dst)
        return n, []
    if os.path.isdir(src) and os.path.isdir(dst):
        moved, differ = 0, []
        for entry in sorted(os.listdir(src)):
            n, bad = _move(os.path.join(src, entry), os.path.join(dst, entry))
            moved, differ = moved + n, differ + bad
        if not os.listdir(src):
            os.rmdir(src)
        return moved, differ
    if os.path.isfile(src) and os.path.isfile(dst) and _same(src, dst):
        os.remove(src)
        return 1, []
    return 0, [src]


def move(name, to, root=REPO):
    """Bring the cell's four items under `to` from the other root. Returns (files moved, paths that differ)."""
    moved, differ = 0, []
    for item in items(name):
        src = os.path.join(root, other(to), item)
        if os.path.lexists(src):
            n, bad = _move(src, os.path.join(root, to, item))
            moved, differ = moved + n, differ + [os.path.relpath(b, root).replace(os.sep, "/") for b in bad]
    return moved, differ


def bring(names, root=REPO):
    """Move these cells into Assets/ whatever names them: for a tool about to list them (cell.py list, fly.py)."""
    for name in names:
        _moved, differ = move(name, ASSETS, root)
        if differ:
            raise SystemExit(f"{name}: {differ[0]} is under both {ASSETS}/ and {PARKED}/ and the two differ. "
                             "Run cell.py write for the cell, then again")


def _unpaired(folder):
    """Files in a parked folder without their .meta, and .meta files without their file."""
    names = set(os.listdir(folder))
    return sorted(n for n in names if (n[:-5] not in names if n.endswith(".meta") else n + ".meta" not in names))


def settle(keys=(), check=False, root=REPO, say=print):
    """Move every cell (or `keys`) to where it lives; with `check`, move nothing and name what is out of place.
    Returns the number of problems: with `check`, of cells out of place; without, of cells that could not be placed."""
    markers = waiting.folders(root)
    cells = {key: name_of(folder) for key, folder in markers.items()}
    parked, unknown = parked_cells(root)
    for key, name in parked.items():
        cells.setdefault(key, name)
    missing = sorted(set(keys) - set(cells))
    if missing:
        raise SystemExit(f"{', '.join(missing)}: neither waiting nor parked. A listed cell's files are under {ASSETS}/")
    bad, out, back, files = [], 0, 0, 0
    bad += [f"{u}: no layout names its cell (cell.py write the cell, or remove the folder)" for u in unknown if not keys]
    for key in sorted(keys or cells):
        name = cells[key]
        listed = named(config_guid(key, name), root)
        if not listed and key not in markers:
            bad.append(f"{name}: parked, but it has no marker in {waiting.FOLDER} and no list names it (cell.py write {key})")
            continue
        to = ASSETS if listed else PARKED
        here = [i for i in items(name) if os.path.lexists(os.path.join(root, to, i))]
        away = [i for i in items(name) if os.path.lexists(os.path.join(root, other(to), i))]
        why = "a list names it" if listed else "it waits to be listed"
        if check:
            if away:
                bad.append(f"{name}: {other(to)}/{away[0]} should be under {to}/, because {why} (cell.py park {key})")
            elif len(here) < 4:
                gone = next(i for i in items(name) if i not in here)
                bad.append(f"{name}: {to}/{gone} is missing (cell.py write {key})")
            elif to == PARKED and (loose := _unpaired(os.path.join(root, to, items(name)[0]))):
                bad.append(f"{name}: {to}/{items(name)[0]}/{loose[0]} has no .meta pair (cell.py write {key})")
            continue
        if not away:
            continue
        moved, differ = move(name, to, root)
        files += moved
        if differ:
            bad.append(f"{name}: {differ[0]} is under both roots and the two differ (cell.py write {key})")
        elif to == PARKED:
            out += 1
        else:
            back += 1
    if not keys:
        claimed = {items(name)[2] for name in cells.values()}
        d = os.path.join(root, PARKED, PREFABS)
        strays = [n for n in sorted(os.listdir(d)) if n.endswith(".prefab") and f"{PREFABS}/{n}" not in claimed] if os.path.isdir(d) else []
        bad += [f"{PARKED}/{PREFABS}/{n}: no parked cell owns it" for n in strays]
    for b in bad[:40]:
        say("  FAIL " + b)
    if len(bad) > 40:
        say(f"  ... and {len(bad) - 40} more")
    if check:
        say(f"{'FAIL' if bad else 'OK'} - {len(cells) if not keys else len(keys)} waiting or parked cells, {len(bad)} out of place"
            + (f". `python3 Tools/Build/cell_kit/cell.py park` moves them: a waiting cell under {ASSETS}/ is imported by "
               "every collaborator's Unity on every pull (Parked/README.md)" if bad else ""))
    else:
        say(f"parked {out} cells out of {ASSETS}/, brought {back} into it: {files} files moved, {len(bad)} cells could not be placed")
    return len(bad)


def self_test():
    def put(root, path, text="x"):
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def cell(root, at, key, name):
        folder, folder_meta, prefab, prefab_meta = items(name)
        put(root, f"{at}/{folder}/{key}.bytes")
        put(root, f"{at}/{folder}/{key}.bytes.meta")
        put(root, f"{at}/{folder}/{name} Cell Config.asset")
        put(root, f"{at}/{folder}/{name} Cell Config.asset.meta")
        put(root, f"{at}/{folder_meta}")
        put(root, f"{at}/{prefab}")
        put(root, f"{at}/{prefab_meta}")

    def mark(root, key, name):
        put(root, f"{waiting.FOLDER}/{key}", f"Assets/{CONFIGS}/{name} Cell\n")

    def has(root, at, name):
        return [os.path.lexists(os.path.join(root, at, i)) for i in items(name)]

    quiet = lambda *_a: None                                                 # noqa: E731
    fails = []

    def expect(what, ok):
        if not ok:
            fails.append(what)

    with tempfile.TemporaryDirectory() as tmp:
        for p in LISTS:
            put(tmp, p, "")
        cell(tmp, ASSETS, "waits", "It Waits")
        mark(tmp, "waits", "It Waits")
        cell(tmp, ASSETS, "listed", "Long Listed")                           # no marker: never touched
        put(tmp, LISTS[0], f"  - {config_guid('listed', 'Long Listed')}\n")
        cell(tmp, ASSETS, "half", "Half Listed")                             # a marker AND a list: stays in Assets
        mark(tmp, "half", "Half Listed")
        put(tmp, f"{HANDLES}/{config_guid('half', 'Half Listed')}.asset")
        expect("a waiting cell under Assets fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        expect("settle parks it", settle(root=tmp, say=quiet) == 0 and has(tmp, PARKED, "It Waits") == [True] * 4
               and has(tmp, ASSETS, "It Waits") == [False] * 4)
        expect("a listed cell is not touched", has(tmp, ASSETS, "Long Listed") == [True] * 4)
        expect("a cell with a marker that a list names stays", has(tmp, ASSETS, "Half Listed") == [True] * 4)
        expect("the check passes after", settle(check=True, root=tmp, say=quiet) == 0)
        expect("a second run moves nothing", settle(root=tmp, say=quiet) == 0 and has(tmp, PARKED, "It Waits") == [True] * 4)
        expect("home follows the lists", home("waits", "It Waits", tmp) == PARKED and home("listed", "Long Listed", tmp) == ASSETS)
        expect("find reads where the file is", find(f"Assets/{CONFIGS}/It Waits Cell/waits.bytes", "waits", "It Waits", tmp)
               == f"Parked/{CONFIGS}/It Waits Cell/waits.bytes")

        put(tmp, LISTS[1], f"  - {config_guid('waits', 'It Waits')}\n")     # now listed: it must come back
        expect("a parked cell a list names fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        expect("settle brings it back", settle(root=tmp, say=quiet) == 0 and has(tmp, ASSETS, "It Waits") == [True] * 4
               and has(tmp, PARKED, "It Waits") == [False] * 4)
        put(tmp, LISTS[1], "")
        expect("and parks it again when the list lets go", settle(root=tmp, say=quiet) == 0 and has(tmp, PARKED, "It Waits") == [True] * 4)

        # a branch from before the change added a file to the cell's old folder: the folders are merged
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell/It Waits Moss Flora Config Data.asset")
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell/It Waits Moss Flora Config Data.asset.meta")
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell/waits.bytes")           # the same bytes as the parked one
        expect("a folder in both roots is merged", settle(root=tmp, say=quiet) == 0
               and os.path.exists(os.path.join(tmp, PARKED, CONFIGS, "It Waits Cell/It Waits Moss Flora Config Data.asset"))
               and not os.path.exists(os.path.join(tmp, ASSETS, CONFIGS, "It Waits Cell")))
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell/waits.bytes", "another world")
        expect("a file that differs on the two sides is left and named", settle(root=tmp, say=quiet) == 1
               and os.path.exists(os.path.join(tmp, ASSETS, CONFIGS, "It Waits Cell/waits.bytes")))
        os.remove(os.path.join(tmp, ASSETS, CONFIGS, "It Waits Cell/waits.bytes"))
        os.rmdir(os.path.join(tmp, ASSETS, CONFIGS, "It Waits Cell"))

        os.remove(os.path.join(tmp, PARKED, CONFIGS, "It Waits Cell/waits.bytes.meta"))
        expect("a parked file without its .meta fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        put(tmp, f"{PARKED}/{CONFIGS}/It Waits Cell/waits.bytes.meta")
        os.remove(os.path.join(tmp, PARKED, items("It Waits")[2]))
        expect("a missing prefab fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        put(tmp, f"{PARKED}/{items('It Waits')[2]}")

        os.remove(os.path.join(tmp, waiting.FOLDER, "waits"))               # parked, no marker, no list
        expect("a parked cell with no marker is named, not moved", settle(check=True, root=tmp, say=quiet) == 1
               and settle(root=tmp, say=quiet) == 1 and has(tmp, PARKED, "It Waits") == [True] * 4)
        mark(tmp, "waits", "It Waits")

        bring(["It Waits"], tmp)
        expect("bring moves a cell in though nothing names it", has(tmp, ASSETS, "It Waits") == [True] * 4)
        settle(root=tmp, say=quiet)
        put(tmp, f"{PARKED}/{PREFABS}/SpawnableAuthoredNobody.prefab")
        expect("a parked prefab no cell owns fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        os.remove(os.path.join(tmp, PARKED, PREFABS, "SpawnableAuthoredNobody.prefab"))

        os.remove(os.path.join(tmp, LISTS[2]))
        try:
            settle(root=tmp, say=quiet)
            expect("a missing list stops the run", False)
        except SystemExit:
            pass
    for f in fails:
        print("  FAIL " + f)
    print(f"parked self-test: {'FAIL' if fails else 'OK'}")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if any(a.startswith("-") and a != "--check" for a in argv):
        print(__doc__.strip())
        return 0 if set(argv) & {"-h", "--help"} else 2
    return 1 if settle([a for a in argv if a != "--check"], check="--check" in argv) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
