#!/usr/bin/env bash
# ensure_dotnet.sh - make the two .NET roots the headless tools need, once, in a cached per-user path.
#
#   bash Tools/Build/ensure_dotnet.sh            # the compiler root ($HOME/.dotnet): csc + a runtime, and the 8.0 SDK over it
#   bash Tools/Build/ensure_dotnet.sh --sdk      # ...and the .NET 10 SDK ($HOME/.dotnet10) that Amoebius builds with
#   bash Tools/Build/ensure_dotnet.sh --check    # install nothing; say what is there (exit 1 if a root is missing)
#   bash Tools/Build/ensure_dotnet.sh --self-test
#
# WHY. A cloud session starts with no dotnet at all, and every tool then failed in its own way: ship_gates.py
# printed `SKIP refcompile` (a skipped compile that read like a pass), the *_harness run.sh files died on an
# `ls` of a missing folder, prisma_edit_mode_tests exited 2. Measured 2026-12-13 in a cloud session: the
# compiler root takes 3 s and the SDK 10 s, so installing is cheaper than explaining.
#
# TWO ROOTS, because they are two different things:
#   $HOME/.dotnet     (DOTNET_ROOT)      built by unity_refcompile/dotnet_from_nuget.py from seven nuget.org packages:
#                                        a host, the 8.0 runtime, its reference pack, netstandard2.1 and Roslyn.
#                                        What unity_refcompile and every csc-only *_harness use. Not an SDK.
#                                        Then the real 8.0 SDK is laid over it when dot.net is reachable, because eight
#                                        *_harness folders call `dotnet run` / `dotnet build` on this same root. Where
#                                        dot.net is refused, those eight cannot run and this script says so (exit 0:
#                                        the compiler root alone is what the verify rule needs).
#   $HOME/.dotnet10   (DOTNET10_ROOT)    the real .NET 10 SDK from dot.net's install script (`dotnet build`, `dotnet
#                                        test`): what Port/ (Amoebius), editmode_headless and prisma_* need.
# Idempotent: a root that already works is left alone. Exit 0 = every root asked for works; 1 = one is missing
# (--check) or could not be installed.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CSC_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
SDK_ROOT="${DOTNET10_ROOT:-$HOME/.dotnet10}"
WANT_SDK=0 CHECK=0
for a in "$@"; do
  case "$a" in
    --sdk) WANT_SDK=1 ;;
    --check) CHECK=1; WANT_SDK=1 ;;
    --self-test) SELF=1 ;;
    *) echo "ensure_dotnet: unknown argument $a" >&2; exit 2 ;;
  esac
done

# A root is a compiler root when unity_refcompile can compile with it: the layout dotnet_from_nuget.py builds, or a
# real .NET SDK (8.0 or newer) found the way unity_refcompile/build.py finds one (sdk/*/Roslyn/bincore/csc.dll, a
# runtime, a reference pack) whose csc runs. Without the second form a machine with an installed SDK was called
# rootless, the rebuild over a non-empty root was refused, and the compile and every harness read COULD NOT RUN.
csc_ok() {
  python3 "$HERE/unity_refcompile/dotnet_from_nuget.py" --check --root "$1" >/dev/null 2>&1 && return 0
  [ -x "$1/dotnet" ] || return 1
  local csc; csc="$(ls "$1"/sdk/*/Roslyn/bincore/csc.dll 2>/dev/null | sort -V | tail -1)"
  [ -n "$csc" ] || return 1
  ls -d "$1"/shared/Microsoft.NETCore.App/*/ >/dev/null 2>&1 || return 1
  ls -d "$1"/packs/Microsoft.NETCore.App.Ref/*/ref/net*.0 >/dev/null 2>&1 || return 1
  "$1/dotnet" "$csc" -help 2>/dev/null | head -1 | grep -q "C# Compiler"
}
sdk_ok() { [ -x "$1/dotnet" ] && "$1/dotnet" --list-sdks 2>/dev/null | grep -q "^${2:-10}\\."; }
install_sdk() {   # $1 = channel, $2 = root
  local S; S="$(mktemp)"
  curl -fsSL --retry 3 -o "$S" https://dot.net/v1/dotnet-install.sh \
    && bash "$S" --channel "$1" --install-dir "$2" --no-path >/dev/null 2>&1
  local rc=$?; rm -f "$S"; return $rc
}

if [ "${SELF:-0}" = 1 ]; then
  # The planted defect: an empty folder is not a .NET root, and a root with a host but no SDK is not an SDK.
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  mkdir -p "$T/empty" "$T/hostonly"
  printf '#!/bin/sh\nexit 0\n' > "$T/hostonly/dotnet"; chmod +x "$T/hostonly/dotnet"
  csc_ok "$T/empty" && { echo "ensure_dotnet self-test: FAIL, an empty folder passed as a compiler root"; exit 1; }
  mkdir -p "$T/hostonly/sdk/8.0.0/Roslyn/bincore" "$T/hostonly/shared/Microsoft.NETCore.App/8.0.0" "$T/hostonly/packs/Microsoft.NETCore.App.Ref/8.0.0/ref/net8.0"
  : > "$T/hostonly/sdk/8.0.0/Roslyn/bincore/csc.dll"
  csc_ok "$T/hostonly" && { echo "ensure_dotnet self-test: FAIL, an SDK-shaped root whose csc does not run passed as a compiler root"; exit 1; }
  sdk_ok "$T/empty" && { echo "ensure_dotnet self-test: FAIL, an empty folder passed as an SDK"; exit 1; }
  sdk_ok "$T/hostonly" && { echo "ensure_dotnet self-test: FAIL, a host that lists no 10.x SDK passed as an SDK"; exit 1; }
  DOTNET_ROOT="$T/empty" DOTNET10_ROOT="$T/empty" bash "$0" --check >/dev/null 2>&1 \
    && { echo "ensure_dotnet self-test: FAIL, --check exited 0 on empty roots"; exit 1; }
  echo "ensure_dotnet self-test: ok"; exit 0
fi

rc=0
if csc_ok "$CSC_ROOT"; then echo "ensure_dotnet: compiler root ok   $CSC_ROOT"
elif [ $CHECK = 1 ]; then echo "ensure_dotnet: compiler root MISSING $CSC_ROOT  (bash Tools/Build/ensure_dotnet.sh)"; rc=1
else
  echo "ensure_dotnet: building the compiler root from nuget.org packages -> $CSC_ROOT"
  python3 "$HERE/unity_refcompile/dotnet_from_nuget.py" --root "$CSC_ROOT" >/dev/null 2>&1
  csc_ok "$CSC_ROOT" && echo "ensure_dotnet: compiler root ok   $CSC_ROOT" \
    || { echo "ensure_dotnet: could not build $CSC_ROOT (is api.nuget.org reachable?)" >&2; rc=1; }
fi

if [ $rc = 0 ]; then
  if sdk_ok "$CSC_ROOT" 8; then echo "ensure_dotnet: .NET 8 SDK ok      $CSC_ROOT"
  elif [ $CHECK = 1 ]; then echo "ensure_dotnet: .NET 8 SDK missing   $CSC_ROOT  (the harnesses that call 'dotnet run' cannot run)"
  elif install_sdk 8.0 "$CSC_ROOT" && sdk_ok "$CSC_ROOT" 8 && csc_ok "$CSC_ROOT"; then echo "ensure_dotnet: .NET 8 SDK ok      $CSC_ROOT"
  else echo "ensure_dotnet: no .NET 8 SDK (dot.net refused?): the harnesses that call 'dotnet run' cannot run; csc works"
  fi
fi

if [ $WANT_SDK = 1 ]; then
  if sdk_ok "$SDK_ROOT"; then echo "ensure_dotnet: .NET 10 SDK ok     $SDK_ROOT"
  elif [ $CHECK = 1 ]; then echo "ensure_dotnet: .NET 10 SDK MISSING  $SDK_ROOT  (bash Tools/Build/ensure_dotnet.sh --sdk)"; rc=1
  elif install_sdk 10.0 "$SDK_ROOT" && sdk_ok "$SDK_ROOT"; then echo "ensure_dotnet: .NET 10 SDK ok     $SDK_ROOT"
  else echo "ensure_dotnet: could not install the .NET 10 SDK (dot.net refused? the Amoebius layers cannot run)" >&2; rc=1
  fi
fi
exit $rc
