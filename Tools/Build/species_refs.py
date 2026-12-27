"""
How a generated list names a species config without holding it (SpeciesRef.cs): the shelf it stands on, its asset name and
its guid as plain text. The menu reaches every list that names all the species, and Unity loads what a scene references, so
a `{fileID, guid}` there would load every creature in the game. The shelves are written by author_species_shelves.py.
"""
import re

ELEMENTS = ("Charge", "Mass", "Space", "Time")
ID_RE = re.compile(r"^\s+id: ([0-9a-f]{32})$", re.M)


def shelf_of(prefab_name):
    """The shelf of the species a prefab belongs to: `Manis`, `ManisMass`, `ManisSpace` are one species, `Manis`."""
    for e in ELEMENTS:
        if prefab_name.endswith(e) and len(prefab_name) > len(e):
            return prefab_name[:-len(e)].rstrip(" _-") or prefab_name
    return prefab_name


def scalar(text):
    """`text` as a YAML scalar, plain where that is safe and single quoted where it is not, as Unity writes it."""
    plain = text and text == text.strip() and text[0] not in "!&*-?[]{}|>@`\"'%#,:=~0123456789" and ": " not in text \
        and " #" not in text and not text.endswith(":") and text.lower() not in ("null", "true", "false", "yes", "no", "on", "off", "y", "n")
    return text if plain else "'" + text.replace("'", "''") + "'"


def fields(indent, shelf, config, guid):
    """The three lines of a SpeciesRef inside a mapping, each at `indent`."""
    return f"{indent}shelf: {scalar(shelf)}\n{indent}config: {scalar(config)}\n{indent}id: {guid}\n"


def item(indent, shelf, config, guid):
    """A SpeciesRef as an item of a list whose dash stands at `indent`."""
    return indent + "- " + fields(indent + "  ", shelf, config, guid)[len(indent) + 2:]


def empty(indent, dash=False):
    """A ref that names nothing: a retired slot, or an element the species has no form for."""
    body = f"{indent}shelf: \n{indent}config: \n{indent}id: \n"
    return indent[:-2] + "- " + body[len(indent):] if dash else body


def ids(text):
    """Every config guid a generated list names, in order."""
    return ID_RE.findall(text)
