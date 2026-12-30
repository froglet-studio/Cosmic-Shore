"""Cells and species that are written but not yet in the lists every branch shares.

Four generated files hold a line for every cell: Menu_Main and Voyage (the cell list), WorldLibrary.asset and
EcologySpeciesCatalog.asset. Two branches that each add a cell always conflicted there, so each had to be rebuilt after the
other landed. A new cell now leaves them alone and drops a marker of its own, waiting/<key>, holding its asset folder. Two such
branches share no file. `cell.py list <key> ...` writes waiting cells into the lists and removes their markers.

The marker holds the folder the cell will have under Assets/ once it is listed. Until then the cell's files are in Parked/,
outside what Unity imports (parked.py): the same path with Parked in place of Assets.

A new plant or creature waits the same way, for the species catalog alone: `author_ecology_species_catalog.py --wait` drops
waiting/species/<species>, holding the start of its configs' paths. Until it is listed a guest's Spawn Matrix releases it on
the guest's own machine only (EcologyToyRelay), as it does any species the catalog cannot name.

The checks accept a missing line only for a cell with a marker. No numpy here: the species catalog's generator reads it too."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FOLDER = "Tools/Build/cell_kit/waiting"


def species(root=REPO):
    """{marker: the path every config of a waiting species starts with}."""
    d = os.path.join(root, FOLDER, "species")
    out = {}
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        with open(os.path.join(d, name), encoding="utf-8") as fh:
            out[name] = fh.read().rstrip("\n")
    return out


def add_species(path, root=REPO):
    """Mark the species of the config at `path` as waiting: "Lion Fauna Time.asset" waits with all of "Lion Fauna "."""
    m = re.match(r"(.*/([^/]+?) (Fauna|Flora) )[^/]*$", path)
    prefix, name = (m.group(1), f"{m.group(2)} {m.group(3)}") if m else (path, os.path.basename(path)[:-len(".asset")])
    name = name.replace(" ", "-")
    os.makedirs(os.path.join(root, FOLDER, "species"), exist_ok=True)
    with open(os.path.join(root, FOLDER, "species", name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(prefix + "\n")
    return name


def folders(root=REPO):
    """{key: the cell's asset folder} of every waiting cell."""
    d = os.path.join(root, FOLDER)
    out = {}
    for key in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if key != "species":
            with open(os.path.join(d, key), encoding="utf-8") as fh:
                out[key] = fh.read().strip()
    return out


def has(key, root=REPO):
    """Is this cell waiting? Asks for its one marker: folders() reads all of them, thousands, on every call."""
    return key != "species" and os.path.isfile(os.path.join(root, FOLDER, key))


def add(key, folder):
    os.makedirs(os.path.join(REPO, FOLDER), exist_ok=True)
    with open(os.path.join(REPO, FOLDER, key), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(folder + "\n")


def remove(key):
    path = os.path.join(REPO, FOLDER, key)
    if os.path.exists(path):
        os.remove(path)
