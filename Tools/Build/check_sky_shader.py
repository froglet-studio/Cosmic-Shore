#!/usr/bin/env python3
"""Keep HyperSeaSkybox.shader compilable, and every sky material on the variant it needs.

    python3 Tools/Build/check_sky_shader.py              # the gate
    python3 Tools/Build/check_sky_shader.py --write      # put the right keywords on every sky material
    python3 Tools/Build/check_sky_shader.py --self-test  # planted defects must all be caught

On 2026-12-28 the shader held 314 horizon drawings in one program, Unity's compiler timed out (Bug Ledger E-94e0ca354f) and
every sky was magenta. Now a material's keywords say what its sky is made of and only that is compiled: about 3.5 s a variant, 24 at most, in
Microsoft's own compiler. The keywords follow from the material's numbers, so nobody writes them by hand: the cell kit
(parts/skies.py) and --write both ask keywords_for().

A sky whose keywords do not match its numbers has no error, it just draws without its scenery. That is what the gate is for.
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHADER = "Assets/_Graphics/Materials/Shaders/HyperSeaSkybox.shader"
GUID = "a8f4e2b6c9d1357024681acf3b5d7e90"
OFF = 0.001          # the shader's own "this is off"
KINDS_A_PART = 16    # one _SKY_SLOT_<n> each

GROUPS = {
    "_SKY_HEAVENS": ("Curtain", "Shaft", "Current", "Sister", "Halo", "Globe", "Cloud"),
    "_SKY_LAND": ("Ridge", "Town", "Trunk", "Rock", "Wheel", "Grass"),
    "_SKY_SEA": ("Sea",),
    "_SKY_ROOMS": ("Pane", "Pipe", "Page", "Arch", "Shelf", "Canvas", "Drape"),
}
PART = re.compile(r"#(?:el)?if defined\(_SKY_STAND_(\d+)\)\s*// kinds (\d+) to (\d+)\s*"
                  r"#define SKY_KIND \((\d+)\.0 \+ SKY_SLOT\)\s*#define SKY_STAND_PART (standPart\d+)")
FLOAT = re.compile(r"(?m)^    - (_\w+): (-?[\d.eE+-]+)\s*$")
KEYWORDS = re.compile(r"(?m)^  m_ValidKeywords:(?: \[\]\n|\n(?:  - .*\n)*)")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def parts(shader):
    """[(part, first kind, last kind)], as the shader's own lines say."""
    return [(int(p), int(a), int(b)) for p, a, b, _, _ in PART.findall(shader)]


def keywords_for(numbers, shader):
    """The keywords of a sky with these numbers ({"_SeaStrength": 1.0, ...}), sorted as Unity writes them."""
    on = {k for k, names in GROUPS.items() if any(numbers.get(f"_{n}Strength", 0.0) >= OFF for n in names)}
    if numbers.get("_StandStrength", 0.0) >= OFF:
        kind = int(numbers.get("_StandKind", 0.0) + 0.5)
        home = [(p, a) for p, a, b in parts(shader) if a <= kind <= b]
        if not home:
            raise SystemExit(f"HyperSeaSkybox.shader has no part for _StandKind {kind}: add its kinds to a _SKY_STAND_ line")
        on.add(f"_SKY_STAND_{home[0][0]}")
        if kind > home[0][1]:
            on.add(f"_SKY_SLOT_{kind - home[0][1]}")
    return sorted(on)


def with_keywords(material, shader):
    """The material's text with the keywords its numbers ask for."""
    words = keywords_for({k: float(v) for k, v in FLOAT.findall(material)}, shader)
    block = "  m_ValidKeywords:" + ("\n" + "".join(f"  - {w}\n" for w in words) if words else " []\n")
    text, n = KEYWORDS.subn(lambda _: block, material, count=1)
    if n != 1:
        raise SystemExit("a sky material has no m_ValidKeywords")
    return text


def sky_materials():
    found = subprocess.run(["git", "grep", "-l", "--untracked", GUID, "--", "*.mat"], cwd=ROOT, capture_output=True, text=True)
    return sorted(f for f in found.stdout.splitlines() if f)


def shader_faults(shader):
    out, listed = [], parts(shader)
    # Comments may name a keyword; only code counts below.
    code = "\n".join(re.sub(r"//.*", "", line) for line in shader.splitlines())
    drawings = sorted(int(n) for n in re.findall(r"float3 standPart(\d+)\(", code))
    if drawings != sorted(p for p, _, _ in listed):
        out.append(f"standPart functions {drawings} and the _SKY_STAND_ lines {sorted(p for p, _, _ in listed)} differ: each part needs its line")
    offered = {w for line in re.findall(r"#pragma shader_feature_local_fragment(.*)", code) for w in line.split()}
    wanted = {f"_SKY_STAND_{p}" for p in drawings} | {f"_SKY_SLOT_{n}" for n in range(1, KINDS_A_PART)} | set(GROUPS)
    if wanted - offered:
        out.append(f"no #pragma shader_feature_local_fragment offers {sorted(wanted - offered)}")
    after = 0
    for (p, a, b), (_, _, _, base, func) in zip(listed, PART.findall(shader)):
        if a != after or int(base) != a or func != f"standPart{p}":
            out.append(f"_SKY_STAND_{p}: kinds {a} to {b} must begin at {after}, count from {a} and draw standPart{p}")
        if b - a >= KINDS_A_PART:
            out.append(f"_SKY_STAND_{p} holds {b - a + 1} kinds, {KINDS_A_PART} at most: start a new part")
        after = b + 1
    known = {n for names in GROUPS.values() for n in names} | {"Stand"}
    # What every sky draws, whatever its keywords.
    known |= {"Ambient", "GalacticNoise", "Nebula", "Dust", "CellOverlay", "Atmosphere"}
    strays = {n for n in re.findall(r"^\s*(?:\[.*?\]\s*)*_(\w+)Strength\s*\(", shader, re.M)} - known
    if strays:
        out.append(f"{sorted(strays)}: a new piece of scenery needs a keyword group (GROUPS here, an #if in hyperSeaFrag)")
    body = code[code.index("half4 hyperSeaFrag("):]
    inside = 0
    for line in body.splitlines():
        if line.strip().startswith("#if"):
            inside += 1
        elif line.strip().startswith("#endif"):
            inside -= 1
        elif not inside and re.search(r"\bcompute(?!OpenSky)\w+\(", line):
            out.append(f"every sky would compile this scenery, it stands outside every #if: {line.strip()}")
    return out


def material_faults(name, text, shader):
    try:
        right = with_keywords(text, shader)
    except SystemExit as why:
        return [f"{name}: {why}"]
    return [] if right == text else [f"{name}: its keywords do not match its numbers, so its scenery is not drawn. Run: python3 Tools/Build/check_sky_shader.py --write"]


def self_test():
    shader = read(SHADER)
    sky = read("Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat")
    lit = re.sub(r"_StandStrength: .*", "_StandStrength: 1", re.sub(r"_StandKind: .*", "_StandKind: 17", sky))
    assert keywords_for({"_StandStrength": 1, "_StandKind": 17, "_SeaStrength": 1}, shader) == ["_SKY_SEA", "_SKY_SLOT_1", "_SKY_STAND_1"]
    assert not shader_faults(shader) and not material_faults("sky", sky, shader)
    assert not material_faults("lit", with_keywords(lit, shader), shader)
    planted = {
        "a sky with scenery and no keyword": material_faults("lit", lit, shader),
        "a kind no part holds": material_faults("far", lit.replace("_StandKind: 17", "_StandKind: 9999"), shader),
        "a part with no line": shader_faults(shader.replace("    half4 computeStand(", "    float3 standPart99(float kind)\n    half4 computeStand(", 1)),
        "a keyword nothing offers": shader_faults(re.sub(r"_ _SKY_LAND\b", "_", shader)),
        "a part too big": shader_faults(re.sub(r"// kinds 302 to \d+", "// kinds 302 to 340", shader)),
        "scenery with no group": shader_faults(shader.replace('        _GrassStrength (', '        _IceStrength ("Ice", Range(0, 1)) = 0\n        _GrassStrength (', 1)),
        "scenery every sky compiles": shader_faults(shader.replace("        half open = 1.0;\n", "        half open = 1.0;\n        color += computeHalos(dir);\n", 1)),
    }
    missed = [k for k, faults in planted.items() if not faults]
    print("self-test:", f"MISSED {missed}" if missed else f"{len(planted)} planted defects caught")
    return 1 if missed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    shader = read(SHADER)
    faults, skies, wrote = shader_faults(shader), sky_materials(), 0
    for name in skies:
        text = read(name)
        if a.write and not faults:
            right = with_keywords(text, shader)
            if right != text:
                (ROOT / name).write_text(right, encoding="utf-8", newline="\n")
                wrote += 1
                text = right
        faults += material_faults(name, text, shader)
    for fault in faults[:20]:
        print("FAIL:", fault)
    if len(faults) > 20:
        print(f"... and {len(faults) - 20} more")
    if a.write:
        print(f"{wrote} material(s) written")
    if not faults:
        print(f"OK: {len(skies)} skies each on the variant their numbers ask for, {len(parts(shader))} parts of drawings")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
