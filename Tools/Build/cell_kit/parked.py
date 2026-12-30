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
    python3 Tools/Build/cell_kit/parked.py --resolve       # first settle what a merge left unmerged in the cells' folders (RESOLVE)
    python3 Tools/Build/cell_kit/parked.py --listed        # only bring in the cells a list names; park nothing (merge_trunk.py)
    python3 Tools/Build/cell_kit/parked.py --self-test

A move is staged in git as it is made, so a commit cannot record a cell's files as deleted and nothing else.

`cell.py park` is the same command. `cell.py write` puts a cell's files where it lives and `cell.py list <key>` moves a
cell into Assets/ as it lists it, so this is for what those two did not write: a branch cut before 2026-12-30 adds its
cells under Assets/, and merges cleanly.

THE RULE. A cell is one folder, that folder's .meta, its world prefab and the prefab's .meta (ITEMS). All four live

    under Assets/   when any list the game reads names the cell's config: a cell catalog, the world library, or an
                    on-demand handle (NAMED). A cell with a marker that a list already names stays here.
    under Parked/   when the cell has a marker (waiting.py) and no list names it.

Parked/ mirrors Assets/ (Parked/_SO_Assets/Cell Configs/<NAME> Cell/, Parked/_Prefabs/Spawnables/), so a move is a
change of the first folder and a path is never longer than it was. Only a cell with a marker is ever moved out of
Assets/: a listed cell has none. And only what the kit made for that cell is ever moved (OWNED): 58 hand-made cells
keep their files in the same folder scheme, and a kit cell that takes one of their names is refused, not merged.

KIT CODE NEVER SPELLS A CELL'S PATH. It asks `cell.layout_path(m)` or `parked.find(...)`: a path spelled with Assets/
reads nothing for a waiting cell, and says nothing about it. --check fails on the folder's name in any other kit file.

No numpy here, and no import of the kit: CI runs it before anything is installed."""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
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
CELLS = "Tools/Build/cell_kit/cells"                                      # one <key>.py per kit cell
KIT = "Tools/Build/cell_kit"
ROOTS = (PARKED, f"{ASSETS}/{CONFIGS}", f"{ASSETS}/{PREFABS}")            # everywhere a cell's files can be
NOT_OURS = ("is another cell's, or its .meta cannot be read (a merge conflict in it: take either side, then cell.py write "
            "the cell), so nothing is moved. Two cells cannot share a NAME")


def kit_guid(key, what):
    """The guid cell.py gives one of a cell's files (cell.guid)."""
    return hashlib.md5(f"cosmicshore/cell-kit/{key}/{what}".encode()).hexdigest()


def config_guid(key, name):
    """The guid cell.py gives a cell's config: what every list names the cell by."""
    return kit_guid(key, f"{name} Cell Config")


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


def _meta_guid(path):
    """The guid a .meta file gives its asset, or '' when it has none to read."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("guid: "):
                    return line[len("guid: "):].strip()
    except OSError:
        pass
    return ""


def _layouts(folder):
    """The keys of the layouts (<key>.bytes) in a cell's folder."""
    return sorted(n[:-len(".bytes")] for n in os.listdir(folder) if n.endswith(".bytes")) if os.path.isdir(folder) else []


def has_file(key, root=REPO):
    return os.path.exists(os.path.join(root, CELLS, key + ".py"))


def kin(key, name, root=REPO):
    """The KEYs whose files are this cell's: its own, and any KEY in its folder that has no cell file any more (the
    cell was given a new KEY: what the old one wrote is this cell's to clear away)."""
    folder = items(name)[0]
    return {key} | {k for at in (ASSETS, PARKED) for k in _layouts(os.path.join(root, at, folder)) if not has_file(k, root)}


def owned(key, name, at, root=REPO):
    """(this cell's, another cell's): the cell's items that exist under `at`, by whose they are.

    An item is ANOTHER cell's when it says so: the folder's .meta, the config's .meta or the prefab's .meta carries a
    guid the kit did not make for this cell, or the folder holds the layout of a cell that still has a cell file. A
    hand-made cell (`Garland Cell`, written by its own generator) says so three ways. Another cell's item is never
    moved, merged or removed: `cell.py write` removed a hand-made cell's whole folder that way once, in review."""
    folder, folder_meta, prefab, prefab_meta = items(name)
    mine = kin(key, name, root)
    guids = {what: {kit_guid(k, what) for k in mine} for what in ("folder", "prefab", f"{name} Cell Config")}

    def full(item):
        return os.path.join(root, at, item)

    def foreign(meta, what):
        return os.path.lexists(meta) and _meta_guid(meta) not in guids[what]

    def only_plants(d):
        """A folder that holds nothing but this NAME's plant configs: what a merge leaves under Assets/ when a branch
        added plants to a cell that is parked. Unity then writes the folder a .meta of its own; it is still the cell's."""
        inside = os.listdir(d) if os.path.isdir(d) else []
        return bool(inside) and all(n.startswith(name + " ") and n.endswith((" Flora Config Data.asset", " Flora Config Data.asset.meta"))
                                    for n in inside)

    not_ours = set()
    if foreign(full(folder_meta), "folder") and not only_plants(full(folder)):
        not_ours.add(folder_meta)
    if os.path.lexists(full(folder)) and (folder_meta in not_ours or set(_layouts(full(folder))) - mine
                                         or foreign(os.path.join(full(folder), f"{name} Cell Config.asset.meta"), f"{name} Cell Config")):
        not_ours.add(folder)
    if foreign(full(prefab_meta), "prefab"):
        not_ours |= {prefab_meta} | ({prefab} if os.path.lexists(full(prefab)) else set())
    here = [i for i in items(name) if os.path.lexists(full(i))]
    return [i for i in here if i not in not_ours], [i for i in here if i in not_ours]


def parked_cells(root=REPO, markers=None):
    """({key: NAME} of every cell folder under Parked/, the folders that name no one cell, the layouts an earlier KEY left)."""
    markers = waiting.folders(root) if markers is None else markers
    d = os.path.join(root, PARKED, CONFIGS)
    found, unknown, old = {}, [], []
    for entry in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if not os.path.isdir(os.path.join(d, entry)):
            continue
        keys = _layouts(os.path.join(d, entry))
        if len(keys) > 1:                                # a cell given a new KEY leaves the old layout: its cell file tells them apart
            live = [k for k in keys if has_file(k, root)] or [k for k in keys if name_of(markers.get(k, "")) == name_of(entry)]
            old += [(f"{PARKED}/{CONFIGS}/{entry}/{k}.bytes", live[0]) for k in keys if len(live) == 1 and k != live[0]]
            keys = live
        if len(keys) == 1:
            found[keys[0]] = name_of(entry)
        else:
            unknown.append(f"{PARKED}/{CONFIGS}/{entry}")
    return found, unknown, old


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


def move(name, to, root=REPO, only=None):
    """Bring the cell's items (or `only` these, the ones that are its own) under `to` from the other root. Returns
    (files moved, paths that differ)."""
    moved, differ = 0, []
    for item in items(name) if only is None else only:
        src = os.path.join(root, other(to), item)
        if os.path.lexists(src):
            n, bad = _move(src, os.path.join(root, to, item))
            moved, differ = moved + n, differ + [os.path.relpath(b, root).replace(os.sep, "/") for b in bad]
    return moved, differ


def stage(names, root=REPO):
    """Tell git about these cells' moves. A move is a deletion git knows of and a new file it does not: `git commit -a`
    after `cell.py park` recorded 612 deletions and nothing else, in review, while the check here still passed (it reads
    the disk). Returns what git said if it could not, or ''. Nothing happens outside a repository.

    Every file is named to `git update-index`, under both roots: one that is there is added, one that is gone is
    removed. Pathspecs (`git add -A -- <eight a cell>`) are matched against every entry of the index each, and took
    67 s for 4,000 cells in a small repository."""
    if not names or not os.path.exists(os.path.join(root, ".git")):
        return ""
    files = set()
    for name in names:
        folder, folder_meta, prefab, prefab_meta = items(name)
        files |= {folder_meta, prefab, prefab_meta}
        for at in (ASSETS, PARKED):
            for d, _dirs, inside in os.walk(os.path.join(root, at, folder)):
                rel = os.path.relpath(d, os.path.join(root, at)).replace(os.sep, "/")
                files |= {f"{rel}/{n}" for n in inside}
    paths = sorted(f"{at}/{f}" for f in files for at in (ASSETS, PARKED))
    r = subprocess.run(["git", "-C", root, "update-index", "--add", "--remove", "-z", "--stdin"],
                       input="\0".join(paths).encode(), capture_output=True)
    return r.stderr.decode("utf-8", "replace").strip() or "git update-index failed" if r.returncode else ""


def bring(cells, root=REPO, staged=False):
    """Move these cells, [(key, NAME)], into Assets/ whatever names them: for a tool about to list them (cell.py list,
    fly.py). `staged` tells git too: for a listing that will be committed, not for a flight that is put back."""
    ours = {}
    for key, name in cells:                              # every cell first: a refusal moves none of them
        ours[key], theirs = owned(key, name, PARKED, root)
        theirs = [f"{PARKED}/{i}" for i in theirs] + [f"{ASSETS}/{i}" for i in owned(key, name, ASSETS, root)[1]]
        if theirs:
            raise SystemExit(f"{name}: {theirs[0]} {NOT_OURS} (give {key} another)")
    moved = []
    try:
        for key, name in cells:
            moved.append(name)
            _n, differ = move(name, ASSETS, root, ours[key])
            if differ:
                raise SystemExit(f"{name}: {differ[0]} is under both {ASSETS}/ and {PARKED}/ and the two differ. "
                                 "Run cell.py write for the cell, then again")
    finally:
        failed = stage(moved, root) if staged else ""
        if failed:
            print(f"  NOTE git could not stage the moves: {failed}\n  Run `git add -A {ASSETS} {PARKED}` before you commit")


def unmerged(root=REPO):
    """{path: the sides git still holds for it} for every unmerged path where a cell's files can be: 1 the common
    ancestor, 2 this branch, 3 the branch merged in. {} outside a repository."""
    if not os.path.exists(os.path.join(root, ".git")):
        return {}
    r = subprocess.run(["git", "-C", root, "ls-files", "-u", "-z", "--", *ROOTS], capture_output=True)
    sides = {}
    for row in r.stdout.decode("utf-8", "replace").split("\0") if r.returncode == 0 else ():
        if row:
            head, path = row.split("\t", 1)
            sides.setdefault(path, set()).add(int(head.split()[2]))
    return sides


def resolve(root=REPO, say=print):
    """RESOLVE. Settle what a merge with the move left unmerged under Parked/; returns the paths left for a person.

    A branch from before 2026-12-30 changed a waiting cell's files under Assets/, and the trunk has since renamed them
    into Parked/. Git cannot tell what was meant, and leaves each kind on disk under Parked/:
      a file the branch ADDED    "CONFLICT (file location)": it is put beside its cell. It is kept (`git add`).
      a file the branch DELETED  "CONFLICT (rename/delete)": it is still on disk, and `git add` would bring it back,
                                 with its .meta, where no check but `cell.py --check <key>` sees it. The deletion
                                 stands (`git rm`). One merge of a recast of 1,442 cells left 8,608 of these.
      a file the branch RENAMED  "CONFLICT (rename/rename)". A recast that drops one plant and grows another reads as
                                 a rename: every .asset.meta is the same 210 bytes but for its guid. The old name is
                                 left under Assets/ with the common ancestor alone, and the move's copy of it under
                                 Parked/: both go, the new name is kept.
    Only these. A path both sides wrote is a real conflict, and so is ANY unmerged path under Assets/ that is not such
    an old name: the two folders also hold hand-made cells and 92 hand-made prefabs, and a modify/delete conflict there
    is a person's to settle (the first cut of this removed a tuned Regatta course that way, in review).
    These files are generated: `cell.py --check <key>` for a cell or two of the branch says whether the result is what
    the kit authors."""
    sides = unmerged(root)
    one = ({2}, {3})
    old_names = sorted(p for p, s in sides.items() if s == {1} and p.startswith(ASSETS + "/") and sides.get(place(p, PARKED)) in one)
    copies = {place(p, PARKED) for p in old_names}
    here = {p for p in sides if p.startswith(PARKED + "/")}
    keep = sorted(p for p in here - copies if sides[p] in one)
    drop = sorted(copies | {p for p in here if 1 in sides[p] and len(sides[p]) == 2})
    left = sorted(set(sides) - set(keep) - set(drop) - set(old_names))
    env = dict(os.environ, GIT_LITERAL_PATHSPECS="1")
    for args, group in ((("add",), keep), (("rm", "-q", "-f"), drop), (("rm", "-q", "--cached"), old_names)):
        for at in range(0, len(group), 2000):            # pathspecs are matched against every index entry each
            r = subprocess.run(["git", "-C", root, *args, "--pathspec-from-file=-", "--pathspec-file-nul"],
                               input="\0".join(group[at:at + 2000]).encode(), capture_output=True, env=env)
            if r.returncode:
                raise SystemExit(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip()}")
    if sides:
        say(f"resolved {len(keep) + len(drop) + len(old_names)} unmerged paths under {PARKED}/: kept {len(keep)} the branch added, "
            f"removed {len(drop)} it deleted or renamed away; {len(left)} are yours")
    for p in left[:20]:
        say("  yours: " + p)
    if len(left) > 20:
        say(f"  ... and {len(left) - 20} more")
    return left


def _unpaired(folder):
    """Files in a parked folder without their .meta, and .meta files without their file."""
    names = set(os.listdir(folder))
    return sorted(n for n in names if (n[:-5] not in names if n.endswith(".meta") else n + ".meta" not in names))


def _loose(root, markers):
    """What only a look at every cell can find: a kit cell under Assets/ that nothing names, and kit code that spells
    a cell's path."""
    bad = []
    d = os.path.join(root, ASSETS, CONFIGS)
    for entry in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        for key in _layouts(os.path.join(d, entry)):
            if has_file(key, root) and key not in markers and not named(config_guid(key, name_of(entry)), root):
                bad.append(f"{name_of(entry)}: under {ASSETS}/, but no list names it and it has no marker in {waiting.FOLDER}. "
                           f"A listing taken back half way leaves this: restore the marker (git checkout -- {waiting.FOLDER}/{key}), "
                           f"then cell.py park {key}. A cell that was never committed has no marker to restore: cell.py write {key}")
    kit = os.path.join(root, KIT)
    for name in sorted(os.listdir(kit)) if os.path.isdir(kit) else ():
        if name.endswith(".py") and name not in ("parked.py", "cell.py"):
            with open(os.path.join(kit, name), encoding="utf-8", errors="replace") as fh:
                for n, line in enumerate(fh, 1):
                    if "Cell Configs" in line:
                        bad.append(f"{KIT}/{name}:{n} spells a cell's path. A waiting cell's files are under {PARKED}/: "
                                   "ask cell.layout_path(m) or parked.find(...)")
                        break
    return bad


def settle(keys=None, check=False, root=REPO, say=print, listed_only=False, staged=True):
    """Move every cell (`keys` None) or these to where it lives; with `check`, move nothing and name what is out of
    place. An empty `keys` is no cell at all: fly.py passed one for "none of mine waits" and every cell in the tree was
    moved, silently. `listed_only` brings in the cells a list names and looks at nothing else. Returns the number of
    problems: with `check`, of cells out of place; without, of cells that could not be placed."""
    every = keys is None
    markers = waiting.folders(root)
    cells = {key: name_of(folder) for key, folder in markers.items()}
    parked, unknown, old = parked_cells(root, markers)
    for key, name in parked.items():
        cells.setdefault(key, name)
    missing = sorted(set(keys or ()) - set(cells))
    if missing:
        raise SystemExit(f"{', '.join(missing)}: neither waiting nor parked. A listed cell's files are under {ASSETS}/")
    bad, out, back, files, inward, touched = [], 0, 0, 0, 0, []
    pending = unmerged(root)
    if pending:
        told = (f"{len(pending)} paths in the cells' folders are unmerged, so no cell is moved. `python3 Tools/Build/cell_kit/cell.py "
                "park --resolve` settles them. Do NOT `git add -A` them: that commits back every file the branch deleted")
        if not check:
            raise SystemExit(told)
        bad.append(told)
    if every and not listed_only:
        bad += [f"{u}: no one layout names its cell (cell.py write the cell, or remove the folder)" for u in unknown]
        bad += [f"{path} is left from a KEY the cell no longer has (cell.py write {key} removes it)" for path, key in old]
        bad += [f"{waiting.FOLDER}/{key}: a marker for a cell with no file in {CELLS} (remove the marker)"
                for key in sorted(markers) if not has_file(key, root)]
        bad += _loose(root, markers)
    for key in sorted(cells if every else keys):
        name = cells[key]
        listed = named(config_guid(key, name), root)
        if listed_only and not listed:
            continue
        if not listed and key not in markers:
            bad.append(f"{name}: parked, but it has no marker in {waiting.FOLDER} and no list names it (cell.py write {key})")
            continue
        to = ASSETS if listed else PARKED
        here, clash = owned(key, name, to, root)
        away, clash_away = owned(key, name, other(to), root)
        clash = [f"{to}/{i}" for i in clash] + [f"{other(to)}/{i}" for i in clash_away]
        if clash:
            bad.append(f"{name}: {clash[0]} {NOT_OURS} (give {key} another)")
            continue
        why = "a list names it" if listed else "it waits to be listed"
        if check:
            if away:
                inward += listed
                bad.append(f"{name}: {other(to)}/{away[0]} should be under {to}/, because {why} (cell.py park {key})")
            elif len(here) < 4:
                gone = next(i for i in items(name) if i not in here)
                bad.append(f"{name}: {to}/{gone} is missing (cell.py write {key})")
            elif to == PARKED and (loose := _unpaired(os.path.join(root, to, items(name)[0]))):
                bad.append(f"{name}: {to}/{items(name)[0]}/{loose[0]} has no .meta pair (cell.py write {key})")
            continue
        if not away:
            continue
        moved, differ = move(name, to, root, away)
        files += moved
        touched.append(name)
        if differ:
            bad.append(f"{name}: {differ[0]} is under both roots and the two differ (cell.py write {key})")
        elif to == PARKED:
            out += 1
        else:
            back += 1
    if every and not listed_only:
        claimed = {items(name)[2] for name in cells.values()}
        d = os.path.join(root, PARKED, PREFABS)
        strays = [n for n in sorted(os.listdir(d)) if n.endswith(".prefab") and f"{PREFABS}/{n}" not in claimed] if os.path.isdir(d) else []
        bad += [f"{PARKED}/{PREFABS}/{n}: no parked cell owns it" for n in strays]
    for b in bad[:40]:
        say("  FAIL " + b)
    if len(bad) > 40:
        say(f"  ... and {len(bad) - 40} more")
    if check:
        cost = (f"a list names {inward} of them while their files are under {PARKED}/, where the game cannot load them" if inward else
                f"a waiting cell under {ASSETS}/ is imported by every collaborator's Unity on every pull")
        say(f"{'FAIL' if bad else 'OK'} - {len(cells) if every else len(keys)} waiting or parked cells, {len(bad)} out of place"
            + (f". `python3 Tools/Build/cell_kit/cell.py park` moves a cell that is in the wrong place: {cost} (Parked/README.md)" if bad else ""))
    else:
        failed = stage(touched, root) if staged else ""
        say(f"parked {out} cells out of {ASSETS}/, brought {back} into it: {files} files moved"
            + (" and staged in git" if staged and touched and not failed else "") + f", {len(bad)} cells could not be placed")
        if failed:
            say(f"  NOTE git could not stage the moves: {failed}\n  Run `git add -A {ASSETS} {PARKED}` before you commit")
    return len(bad)


def _git_self_test(put, cell, mark):
    """The two things only a real merge shows: a branch from before the move that added and deleted files in a waiting
    cell, merged with the move; and that a park is staged."""
    fails = []
    with tempfile.TemporaryDirectory() as tmp:
        def git(*args):
            return subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                                  capture_output=True, text=True)
        if git("init", "-q", "-b", "trunk").returncode:
            print("  (no git here: the merge half of the self-test did not run)")
            return fails
        for p in LISTS:
            put(tmp, p, "")
        cell(tmp, ASSETS, "waits", "It Waits")
        mark(tmp, "waits", "It Waits")
        folder = f"{CONFIGS}/It Waits Cell"
        # Plant configs as the kit writes them: alike but for a line or two, and every .meta the same but for its guid.
        # So git reads "dropped one plant, grew another" as a RENAME, and a plain drop as a deletion: both are here.
        def plant(n, at=ASSETS):
            put(tmp, f"{at}/{folder}/It Waits {n} Flora Config Data.asset", "".join(f"  field{i}: {i}\n" for i in range(40)) + f"  species: {n}\n")
            put(tmp, f"{at}/{folder}/It Waits {n} Flora Config Data.asset.meta",
                f"fileFormatVersion: 2\nguid: {kit_guid('waits', n)}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: 11400000\n")

        def gone(n, at):
            return not any(os.path.exists(os.path.join(tmp, at, folder, f"It Waits {n} Flora Config Data.asset{e}")) for e in ("", ".meta"))

        for n in range(12):                                                  # enough files for git to see the folder as renamed
            plant(f"Plant{n}")
        hand = f"{ASSETS}/{PREFABS}/Regatta/Rails.prefab"                    # hand-made, in the same folder as the cells' prefabs
        put(tmp, hand, "a course\n" * 8)
        git("add", "-A"), git("commit", "-qm", "base")
        git("checkout", "-qb", "recast")
        for n in ("Plant0", "Plant1", "Plant2"):                             # three dropped, one grown: one pairs as a rename
            os.remove(os.path.join(tmp, ASSETS, folder, f"It Waits {n} Flora Config Data.asset"))
            os.remove(os.path.join(tmp, ASSETS, folder, f"It Waits {n} Flora Config Data.asset.meta"))
        plant("Fern")
        put(tmp, hand, "a course\n" * 8 + "tuned by hand\n")
        git("add", "-A"), git("commit", "-qm", "recast")
        git("checkout", "-q", "trunk")
        os.remove(os.path.join(tmp, hand))                                   # the trunk retired the course: a conflict that is not the move's
        settle(root=tmp, say=lambda *_a: None)
        status = "\n".join(row for row in git("status", "--porcelain").stdout.splitlines() if "Rails.prefab" not in row)
        if not status or any(not row.startswith("R  ") for row in status.splitlines()):
            fails.append("a park is not staged as renames: " + status[:200])
        git("add", "-A"), git("commit", "-qm", "park")
        git("checkout", "-q", "recast")
        git("merge", "--no-edit", "trunk")
        if not unmerged(tmp):
            print("  (this git merged the recast without a conflict: the resolve half of the self-test did not run)")
            return fails
        try:
            settle(root=tmp, say=lambda *_a: None)
            fails.append("a park went ahead over unmerged paths")
        except SystemExit:
            pass
        if settle(check=True, root=tmp, say=lambda *_a: None) == 0:
            fails.append("the check passes over unmerged paths")
        kinds = sorted(set(map(tuple, map(sorted, unmerged(tmp).values()))))
        left = resolve(tmp, say=lambda *_a: None)
        back = [n for n in ("Plant0", "Plant1", "Plant2") if not (gone(n, PARKED) and gone(n, ASSETS))]
        if left != [hand] or not os.path.exists(os.path.join(tmp, hand)):
            fails.append(f"resolve must leave a hand-made file's conflict to a person, and the file on disk: left {left}")
        if gone("Fern", PARKED) or back or sorted(unmerged(tmp)) != [hand]:
            fails.append(f"resolve (git left {kinds}): the grown plant kept {not gone('Fern', PARKED)}, dropped plants back {back}, "
                         f"still unmerged {sorted(unmerged(tmp))[:3]}")
        git("rm", "-q", "-f", "--", hand)
        if os.path.exists(os.path.join(tmp, ASSETS, folder)):
            settle(root=tmp, say=lambda *_a: None)                           # a git that left the new file under Assets/: park merges it in
        if settle(check=True, root=tmp, say=lambda *_a: None):
            fails.append("the check fails after resolve")
    return fails


def self_test():
    def put(root, path, text="x"):
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def cell(root, at, key, name, by=None):
        """A cell as the kit writes it; `by` another maker's guids (a hand-made cell has no layout and no cell file)."""
        folder, folder_meta, prefab, prefab_meta = items(name)
        if by is None:
            put(root, f"{CELLS}/{key}.py")
            put(root, f"{at}/{folder}/{key}.bytes")
            put(root, f"{at}/{folder}/{key}.bytes.meta")
        put(root, f"{at}/{folder}/{name} Cell Config.asset")
        put(root, f"{at}/{folder}/{name} Cell Config.asset.meta", f"guid: {kit_guid(by or key, f'{name} Cell Config')}\n")
        put(root, f"{at}/{folder_meta}", f"guid: {kit_guid(by or key, 'folder')}\n")
        put(root, f"{at}/{prefab}")
        put(root, f"{at}/{prefab_meta}", f"guid: {kit_guid(by or key, 'prefab')}\n")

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
        expect("added plants alone are the cell's", owned("waits", "It Waits", ASSETS, tmp) == ([items("It Waits")[0]], []))
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell.meta", "fileFormatVersion: 2\r\nguid: " + "9" * 32 + "\r\n")
        expect("and stay the cell's when Unity writes the folder a .meta", owned("waits", "It Waits", ASSETS, tmp)[1] == [])
        os.remove(os.path.join(tmp, ASSETS, CONFIGS, "It Waits Cell.meta"))
        put(tmp, f"{ASSETS}/{CONFIGS}/It Waits Cell/waits.bytes")           # the same bytes as the parked one
        expect("a stray folder of added plants is the cell's, even with a .meta Unity wrote for it",
               owned("waits", "It Waits", ASSETS, tmp)[1] == [])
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
        expect("no key at all moves nothing", settle([], root=tmp, say=quiet) == 0)
        os.remove(os.path.join(tmp, PARKED, items("It Waits")[2]))
        expect("a missing prefab fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        put(tmp, f"{PARKED}/{items('It Waits')[2]}")

        os.remove(os.path.join(tmp, waiting.FOLDER, "waits"))               # parked, no marker, no list
        expect("a parked cell with no marker is named, not moved", settle(check=True, root=tmp, say=quiet) == 1
               and settle(root=tmp, say=quiet) == 1 and has(tmp, PARKED, "It Waits") == [True] * 4)
        mark(tmp, "waits", "It Waits")

        bring([("waits", "It Waits")], tmp)
        expect("bring moves a cell in though nothing names it", has(tmp, ASSETS, "It Waits") == [True] * 4)
        expect("an empty list of keys is no cell, not every cell", settle([], root=tmp, say=quiet) == 0
               and has(tmp, ASSETS, "It Waits") == [True] * 4)
        settle(root=tmp, say=quiet)

        # a kit cell takes the NAME of a hand-made cell: the hand-made cell's files are never moved, merged or removed
        cell(tmp, ASSETS, "", "Garland", by="someone else")
        cell(tmp, PARKED, "wreath", "Garland")
        mark(tmp, "wreath", "Garland")
        expect("a hand-made cell under a kit cell's NAME is named", settle(check=True, root=tmp, say=quiet) == 1)
        expect("and is left where it is", settle(root=tmp, say=quiet) == 1 and has(tmp, ASSETS, "Garland") == [True] * 4
               and has(tmp, PARKED, "Garland") == [True] * 4 and owned("wreath", "Garland", ASSETS, tmp)[0] == [])
        try:
            bring([("wreath", "Garland")], tmp)
            expect("bring refuses a NAME another cell has", False)
        except SystemExit:
            pass
        for at in (ASSETS, PARKED):
            for item in items("Garland"):
                full = os.path.join(tmp, at, item)
                shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
        os.remove(os.path.join(tmp, waiting.FOLDER, "wreath"))

        # the cell was given a new KEY: the old layout is named, and what the old KEY wrote is still the cell's
        cell(tmp, PARKED, "newkey", "Two Keys")
        mark(tmp, "newkey", "Two Keys")
        put(tmp, f"{PARKED}/{CONFIGS}/Two Keys Cell/oldkey.bytes")
        put(tmp, f"{PARKED}/{CONFIGS}/Two Keys Cell/oldkey.bytes.meta")
        expect("a layout an earlier KEY left is named", settle(check=True, root=tmp, say=quiet) == 1
               and parked_cells(tmp)[0].get("newkey") == "Two Keys" and owned("newkey", "Two Keys", PARKED, tmp)[1] == [])
        os.remove(os.path.join(tmp, PARKED, CONFIGS, "Two Keys Cell/oldkey.bytes"))
        os.remove(os.path.join(tmp, PARKED, CONFIGS, "Two Keys Cell/oldkey.bytes.meta"))
        expect("and the check passes without it", settle(check=True, root=tmp, say=quiet) == 0)

        # a listing taken back half way: the lists are restored, the marker is not
        bring([("newkey", "Two Keys")], tmp)
        os.remove(os.path.join(tmp, waiting.FOLDER, "newkey"))
        expect("a kit cell under Assets that nothing names fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        mark(tmp, "newkey", "Two Keys")
        expect("listed_only parks nothing", settle(root=tmp, say=quiet, listed_only=True) == 0 and has(tmp, ASSETS, "Two Keys") == [True] * 4)
        settle(root=tmp, say=quiet)
        put(tmp, LISTS[0], f"  - {config_guid('listed', 'Long Listed')}\n  - {config_guid('newkey', 'Two Keys')}\n")
        expect("listed_only brings in a cell a list names", settle(root=tmp, say=quiet, listed_only=True) == 0
               and has(tmp, ASSETS, "Two Keys") == [True] * 4)
        put(tmp, LISTS[0], f"  - {config_guid('listed', 'Long Listed')}\n")
        settle(root=tmp, say=quiet)

        put(tmp, f"{KIT}/reader.py", 'open("Assets/_SO_Assets/Cell Configs/x")\n')
        expect("kit code that spells a cell's path fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        os.remove(os.path.join(tmp, KIT, "reader.py"))
        put(tmp, f"{waiting.FOLDER}/ghost", f"Assets/{CONFIGS}/Ghost Cell\n")
        told = []
        settle(check=True, root=tmp, say=told.append)
        expect("a marker without a cell file fails the check", any("a marker for a cell with no file" in t for t in told))
        os.remove(os.path.join(tmp, waiting.FOLDER, "ghost"))
        expect("the tree is whole again", settle(check=True, root=tmp, say=quiet) == 0)
        put(tmp, f"{PARKED}/{PREFABS}/SpawnableAuthoredNobody.prefab")
        expect("a parked prefab no cell owns fails the check", settle(check=True, root=tmp, say=quiet) == 1)
        os.remove(os.path.join(tmp, PARKED, PREFABS, "SpawnableAuthoredNobody.prefab"))

        os.remove(os.path.join(tmp, LISTS[2]))
        try:
            settle(root=tmp, say=quiet)
            expect("a missing list stops the run", False)
        except SystemExit:
            pass
    fails += _git_self_test(put, cell, mark)
    for f in fails:
        print("  FAIL " + f)
    print(f"parked self-test: {'FAIL' if fails else 'OK'}")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    flags = {a for a in argv if a.startswith("-")}
    if flags - {"--check", "--resolve", "--listed"}:
        print(__doc__.strip())
        return 0 if flags & {"-h", "--help"} else 2
    if "--resolve" in flags and resolve():
        return 1
    keys = [a for a in argv if not a.startswith("-")]
    return 1 if settle(keys or None, check="--check" in flags, listed_only="--listed" in flags) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
