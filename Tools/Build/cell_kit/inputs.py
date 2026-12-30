"""What `cell.py --check` reads from the repository, stated once, and held true by the check itself.

The check re-measures every shipped cell, which takes half an hour. Its result depends only on the files named here, so a
branch that changes none of them gets the result the trunk already has, and the ship gates skip it
(Tools/Build/ship_gates.py, SKIP_WHEN_UNCHANGED). That is only safe while this list is complete, so the check watches its
own reads: watch() notes every repository file or folder the process opens, and a read outside the list fails the cell
that made it. Widen the list then; never narrow it to make a branch skip.

No numpy here: ship_gates.py loads this file on machines that only run the fast gates."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Everything the generators live in, and every asset. C# is left out, but for the few scripts the kit reads (their metas'
# guids, the shapeshifters' sources, the world library's type).
# Parked/ holds the files of the cells that wait to be listed (parked.py): the check reads a waiting cell from there.
INPUTS = ("Tools/Build/", "Assets/", "Parked/")
NOT_INPUTS = ("Assets/_Scripts/",)
INPUTS_ALL_THE_SAME = (
    "Assets/_Scripts/Controller/Environment/",
    "Assets/_Scripts/ScriptableObjects/WorldLibrarySO.cs",
    "Assets/_Scripts/ScriptableObjects/ElementalCrystalSetSO.cs",      # the crystal set's constants (mass_armour_lib.py)
    "Assets/_Scripts/Utility/DataContainers/FloraElementalForm.cs",    # the flora form law (fauna_kit/erosion.py)
    "Assets/_Scripts/Tests/Editor/ShapeshifterTests.cs",
)
# Opened by Python or git while the check runs, and never read by the check.
BESIDE = ("/__pycache__/", ".git/")


def is_input(path):
    """True when a change to the repository path `path` (forward slashes, from the root) can change the check's result."""
    if path.startswith(INPUTS_ALL_THE_SAME) or (path + "/").startswith(INPUTS_ALL_THE_SAME):
        return True
    return path.startswith(INPUTS) and not path.startswith(NOT_INPUTS)


_strays = set()
_watching = False


def _note(event, args):
    if event not in ("open", "os.listdir", "os.scandir") or not args:
        return
    path = args[0]
    if isinstance(path, bytes):
        path = os.fsdecode(path)
    if not isinstance(path, str):          # a file descriptor, or the current folder
        return
    path = os.path.abspath(path)
    if not path.startswith(REPO + os.sep):
        return
    rel = path[len(REPO) + 1:].replace(os.sep, "/")
    if any(b in "/" + rel + "/" for b in BESIDE) or rel.startswith(".git"):
        return
    # A folder above the inputs is listed on the way down to them (os.walk, glob); that reads no file's content.
    if event != "open" and any(p.startswith(rel + "/") for p in INPUTS + INPUTS_ALL_THE_SAME):
        return
    if not is_input(rel):
        _strays.add(rel)


def watch():
    """Note, from now on, every repository path this process reads that is_input() does not name. Once a process."""
    global _watching
    if not _watching:
        _watching = True
        sys.addaudithook(_note)


def strays():
    """The reads outside the list since the last call, as FAIL lines' text. Empties the note."""
    found = sorted(_strays)
    _strays.clear()
    return [f"the check read {p}, which Tools/Build/cell_kit/inputs.py does not name: add it there, or a branch that "
            "changes it would skip this check" for p in found]


def self_test():
    errs = []
    for path, want in (("Tools/Build/cell_kit/cells/abacus.py", True), ("Assets/_Prefabs/FloraAndFauna/Whale.prefab.meta", True),
                       ("Assets/_Scenes/Menu_Main.unity", True), ("Assets/_Scripts/Controller/AI/AIPilot.cs", False),
                       ("Assets/_Scripts/Controller/Environment/HealthPrism.cs.meta", True),
                       ("Assets/_Scripts/Controller/Environment", True),
                       ("Assets/_Scripts/ScriptableObjects/WorldLibrarySO.cs", True), ("Docs/ECOSYSTEM.md", False),
                       (".claude/skills/ship/SKILL.md", False), ("Port/Engine/a.cs", False)):
        if is_input(path) != want:
            errs.append(f"is_input({path!r}) is {not want}")
    watch()
    strays()
    for path in ("Docs/TEAM.md", "Tools/Build/ship_gates.py"):
        with open(os.path.join(REPO, path), "rb"):
            pass
    os.listdir(os.path.join(REPO, "Assets"))
    os.listdir(REPO)
    found = strays()
    if len(found) != 1 or "Docs/TEAM.md" not in found[0]:
        errs.append(f"watch() should have noted Docs/TEAM.md alone, and noted {found}")
    if strays():
        errs.append("strays() did not empty the note")
    for e in errs:
        print("FAIL:", e)
    print("cell_kit inputs self-test:", "OK" if not errs else f"{len(errs)} failure(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv else 0)
