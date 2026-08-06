"""Build the problem-8 native CUDA kernels into DLLs loadable by ctypes.

Toolchain notes for this machine (recorded because they are non-obvious and cost
time to find):
  * CUDA 12.4's `cudafe++` segfaults against the default MSVC on this box
    (VS 18 / cl 19.5x).  `vcvars64.bat -vcvars_ver=14.44` selects the VS-2022-era
    toolset (cl 19.44), which works; `-allow-unsupported-compiler` is still
    required because 12.4's host_config.h only whitelists VS 2017-2022 by
    marketing version.
  * GTX 1650 (TU117) is compute capability 7.5 -> `-arch=sm_75`.
  * The DLLs are called through ctypes on raw torch device pointers, so they run
    inside torch's own primary CUDA context; no separate context is created.

Usage:  python build.py [name.cu ...]        (default: all .cu in this folder)
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
VCVARS = (r"C:\Program Files\Microsoft Visual Studio\18\Community"
          r"\VC\Auxiliary\Build\vcvars64.bat")
VCVARS_VER = "14.44"
ARCH = "sm_75"


def build(src: pathlib.Path) -> pathlib.Path:
    dll = src.with_suffix(".dll")
    cmd = (f'call "{VCVARS}" -vcvars_ver={VCVARS_VER} >nul 2>&1 && '
           f'nvcc -O3 -shared -arch={ARCH} -allow-unsupported-compiler '
           f'-lineinfo -Xcompiler /MD -o "{dll}" "{src}"')
    before = dll.stat().st_mtime if dll.exists() else -1.0
    # A .bat file rather than `cmd /c "<string>"`: Windows' argument-quoting rules
    # mangle the nested quotes around the vcvars path when the command is passed
    # inline, and the failure is silent (empty stdout, non-zero rc).
    bat = HERE / "_build_tmp.bat"
    bat.write_text("@echo off\r\n" + cmd + "\r\n")
    r = subprocess.run(["cmd", "/c", str(bat)], capture_output=True, text=True)
    bat.unlink(missing_ok=True)
    # nvcc's own exit code is not reliable through `cmd /c call ...` on this box
    # (a benign LINK LNK4098 warning propagates as non-zero), so freshness of the
    # DLL is the build criterion and the compiler log is always echoed.
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    if not dll.exists() or dll.stat().st_mtime <= before:
        raise SystemExit(f"build failed: {src.name}")
    print(f"built {dll.name}")
    return dll


if __name__ == "__main__":
    names = sys.argv[1:]
    srcs = ([HERE / n for n in names] if names
            else sorted(p for p in HERE.glob("*.cu") if not p.name.startswith("_")))
    for s in srcs:
        build(s)
