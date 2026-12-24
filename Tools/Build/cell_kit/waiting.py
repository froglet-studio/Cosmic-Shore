"""Cells that are in the project but not yet in the lists every cell shares.

Four generated files hold a line for every cell: Menu_Main and Voyage (the cell list), WorldLibrary.asset and
EcologySpeciesCatalog.asset. Two branches that each add a cell always conflicted there, so each had to be rebuilt after the
other landed. A new cell now leaves them alone and drops a marker of its own, waiting/<key>, holding its asset folder. Two such
branches share no file. `cell.py list` writes every waiting cell into the lists and removes the markers.

The checks accept a missing line only for a cell with a marker. No numpy here: the species catalog's generator reads it too."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FOLDER = "Tools/Build/cell_kit/waiting"


def folders(root=REPO):
    """{key: the cell's asset folder} of every waiting cell."""
    d = os.path.join(root, FOLDER)
    out = {}
    for key in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if key != "README.md":
            with open(os.path.join(d, key), encoding="utf-8") as fh:
                out[key] = fh.read().strip()
    return out


def add(key, folder):
    os.makedirs(os.path.join(REPO, FOLDER), exist_ok=True)
    with open(os.path.join(REPO, FOLDER, key), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(folder + "\n")


def remove(key):
    path = os.path.join(REPO, FOLDER, key)
    if os.path.exists(path):
        os.remove(path)
