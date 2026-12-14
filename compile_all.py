#!/usr/bin/env python3
from __future__ import annotations

import os
import py_compile
import sys
import warnings
from pathlib import Path

excludedDirs = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
}


#--------------------------------------
def iterPythonFiles(rootDir:Path):
    for currentRoot, dirNames, fileNames in os.walk(rootDir):
        dirNames[:] = [dirName for dirName in dirNames if dirName not in excludedDirs]
        for fileName in fileNames:
            if fileName.endswith(".py"):
                yield Path(currentRoot) / fileName


#--------------------------------------
def main():
    rootDir = Path(__file__).resolve().parent
    warnings.simplefilter("default")

    filePaths = sorted(iterPythonFiles(rootDir))
    print(f"Compiling {len(filePaths)} Python files...")

    numErrors = 0
    for filePath in filePaths:
        try:
            py_compile.compile(str(filePath), doraise=True)

        except py_compile.PyCompileError as ex:
            numErrors += 1
            relPath = filePath.relative_to(rootDir)
            print(f"ERROR: {relPath}", file=sys.stderr)
            print(ex.msg, file=sys.stderr)

    if numErrors > 0:
        print(f"Failed: {numErrors} file(s) with compilation errors.", file=sys.stderr)
        return 1

    print("Compilation finished without errors.")
    return 0


#--------------------------------------
if __name__ == "__main__":
    raise SystemExit(main())
