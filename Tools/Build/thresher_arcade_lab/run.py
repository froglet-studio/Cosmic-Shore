#!/usr/bin/env python3
"""Compile and run the Thresher arcade lab (Lab.cs) against the SHIPPED ThresherChainSolver.

    py Tools/Build/thresher_arcade_lab/run.py [haul|harvest|jackstraw]      (python3 on Linux)

Needs a dotnet SDK (8 or later): DOTNET_ROOT, else C:\\Program Files\\dotnet, /usr/lib/dotnet or ~/.dotnet. Works on
Windows and Linux (the chain harness's run.sh is bash-only and writes paths csc cannot read on Windows). The Unity
stubs are the chain harness's (real vector maths). Writes nothing into the repo.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SOURCES = [
    "Tools/Build/thresher_chain_harness/Stubs.cs",
    "Tools/Build/thresher_arcade_lab/Lab.cs",
    "Assets/_Scripts/Controller/Vessel/ThresherChainSolver.cs",
    "Assets/_Scripts/Controller/Vessel/ThresherTouchLaunch.cs",
    "Assets/_Scripts/Controller/Vessel/ThresherSnapAim.cs",
]


def version_key(path):
    return [int(p) if p.isdigit() else 0 for p in os.path.basename(path.rstrip("/\\")).split(".")]


def find_dotnet():
    roots = [os.environ.get("DOTNET_ROOT"), r"C:\Program Files\dotnet", "/usr/lib/dotnet",
             os.path.expanduser("~/.dotnet")]
    for root in roots:
        if not root:
            continue
        exe = os.path.join(root, "dotnet.exe" if os.name == "nt" else "dotnet")
        if os.path.exists(exe):
            return root, exe
    sys.exit("no dotnet SDK found (set DOTNET_ROOT)")


def main():
    root, dotnet = find_dotnet()
    sdks = sorted(glob.glob(os.path.join(root, "sdk", "*", "Roslyn", "bincore", "csc.dll")),
                  key=lambda p: version_key(os.path.dirname(os.path.dirname(os.path.dirname(p)))))
    packs = sorted(glob.glob(os.path.join(root, "packs", "Microsoft.NETCore.App.Ref", "*")), key=version_key)
    runtimes = sorted(glob.glob(os.path.join(root, "shared", "Microsoft.NETCore.App", "*")), key=version_key)
    if not sdks or not packs or not runtimes:
        sys.exit("dotnet SDK incomplete: need sdk/*/Roslyn, packs/Microsoft.NETCore.App.Ref and a runtime")
    # The newest reference pack that has a runtime of the same major to run on.
    majors = {version_key(r)[0] for r in runtimes}
    packs = [p for p in packs if version_key(p)[0] in majors]
    pack = packs[-1]
    major = version_key(pack)[0]
    runtime = [r for r in runtimes if version_key(r)[0] == major][-1]
    refdir = glob.glob(os.path.join(pack, "ref", "net*"))[0]
    tfm = os.path.basename(refdir)

    out = tempfile.mkdtemp(prefix="thresher_arcade_lab_")
    rsp = os.path.join(out, "lab.rsp")
    with open(rsp, "w", encoding="utf-8") as fh:
        fh.write("-langversion:latest\n-nostdlib\n-noconfig\n-target:exe\n-main:Lab\n-define:UNITY_EDITOR\n")
        fh.write("-nowarn:CS0414,CS0649,CS0169,CS8632\n")
        fh.write('-out:"%s"\n' % os.path.join(out, "lab.dll").replace("\\", "/"))
        for dll in glob.glob(os.path.join(refdir, "*.dll")):
            fh.write('-r:"%s"\n' % dll.replace("\\", "/"))
        for src in SOURCES:
            fh.write('"%s"\n' % os.path.join(ROOT, src).replace("\\", "/"))
    build = subprocess.run([dotnet, sdks[-1], "-nologo", "@" + rsp], cwd=ROOT, capture_output=True, text=True)
    if build.returncode != 0:
        sys.stdout.write(build.stdout)
        sys.stderr.write(build.stderr)
        sys.exit(build.returncode)
    with open(os.path.join(out, "lab.runtimeconfig.json"), "w", encoding="utf-8") as fh:
        json.dump({"runtimeOptions": {"tfm": tfm, "framework": {"name": "Microsoft.NETCore.App",
                                                                 "version": os.path.basename(runtime)}}}, fh)
    sys.exit(subprocess.run([dotnet, os.path.join(out, "lab.dll")] + sys.argv[1:], cwd=ROOT).returncode)


if __name__ == "__main__":
    main()
