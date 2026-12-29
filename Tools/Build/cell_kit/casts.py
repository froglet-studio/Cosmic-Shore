"""Who lives where: how many cells share a plant or a creature, and which cells have exactly the same cast.

Run through `cell.py casts` (every cell) or `cell.py casts <key> ...` (what those cells hold, and how common each is). Written after 44 cells turned out
to carry the same five creatures, because each new file had been started from the last one.
"""
import collections


def tally(cells):
    """(plants, creatures, casts): a count by species for each, and the cells under every set of creatures."""
    plants, creatures, casts = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for m in cells:
        flora, fauna = {f["species"] for f in m.FLORA}, {f["species"] for f in m.FAUNA}
        plants.update(flora)
        creatures.update(fauna)
        if fauna:
            casts[tuple(sorted(fauna))].append(m.KEY)
    return plants, creatures, casts


def report(cells, only=()):
    plants, creatures, casts = tally(cells)
    if only:
        lines = []
        for m in (m for m in cells if m.KEY in only):
            lines.append(m.NAME)
            for word, rows, count in (("plants", m.FLORA, plants), ("creatures", m.FAUNA, creatures)):
                lines.append(f"  {word}: " + ", ".join(f"{s} ({count[s]})" for s in dict.fromkeys(f["species"] for f in rows)))
            same = [k for k in casts[tuple(sorted({f["species"] for f in m.FAUNA}))] if k != m.KEY] if m.FAUNA else []
            if same:
                lines.append(f"  the same creatures as {len(same)} other(s): " + ", ".join(same[:8]))
        return "\n".join(lines)
    row = lambda count: ", ".join(f"{s} {n}" for s, n in count.most_common())
    shared = sorted(((len(v), k, v) for k, v in casts.items() if len(v) > 1), reverse=True)
    return "\n".join([f"plants over {len(cells)} cells: {row(plants)}", f"creatures: {row(creatures)}", "cells with exactly the same creatures:"]
                     + [f"  {n:>3}  {', '.join(k)}: {', '.join(v[:12])}{' ...' if n > 12 else ''}" for n, k, v in shared])
