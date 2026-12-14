#!/usr/bin/env python3
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

excludedDirs = {
    ".git",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
}

tracebackFilePattern = re.compile(r'  File "(.*?)", line (\d+)')


#--------------------------------------
def iterPythonModules(rootDir:Path):
    for currentRoot, dirNames, fileNames in os.walk(rootDir):
        dirNames[:] = [dirName for dirName in dirNames if dirName not in excludedDirs]
        for fileName in fileNames:
            if not fileName.endswith(".py"):
                continue

            filePath = Path(currentRoot) / fileName
            relPath = filePath.relative_to(rootDir)
            parts = list(relPath.parts)

            if parts[-1] == "__init__.py":
                parts.pop()
            else:
                parts[-1] = filePath.stem

            if not parts:
                continue

            yield filePath, ".".join(parts)


#--------------------------------------
def getRootCause(stderr:str, rootDir:Path):
    rootCausePath = None
    rootCauseLine = 0

    for pathStr, lineStr in tracebackFilePattern.findall(stderr):
        try:
            path = Path(pathStr).resolve()
            relPath = path.relative_to(rootDir)

        except (OSError, ValueError):
            continue

        rootCausePath = relPath
        rootCauseLine = int(lineStr)

    errorMessage = "Import failed."
    for line in reversed(stderr.splitlines()):
        line = line.strip()
        if line:
            errorMessage = line
            break

    return (str(rootCausePath) if rootCausePath is not None else "<unknown>", rootCauseLine, errorMessage)


#--------------------------------------
def main():
    rootDir = Path(__file__).resolve().parent
    moduleInfos = sorted(iterPythonModules(rootDir), key=lambda item: item[1])

    print(f"Importing {len(moduleInfos)} Python modules...")

    numErrors = 0
    errorGroups = {}
    for filePath, moduleName in moduleInfos:
        command = [
            sys.executable,
            "-Wall",
            "-c",
            (
                "import importlib, sys; "
                f"sys.path.insert(0, {str(rootDir)!r}); "
                f"importlib.import_module({moduleName!r})"
            ),
        ]

        result = subprocess.run(command, check=False, capture_output=True, text=True)
        if result.returncode != 0:
            numErrors += 1
            stderr = result.stderr or result.stdout or ""
            rootCause = getRootCause(stderr, rootDir)
            if rootCause not in errorGroups:
                errorGroups[rootCause] = []
            errorGroups[rootCause].append(moduleName)

    if numErrors > 0:
        print(
            f"Found {len(errorGroups)} unique import error(s) affecting {numErrors} module import(s).",
            file=sys.stderr,
        )
        for (filePath, lineNumber, errorMessage), moduleNames in sorted(errorGroups.items()):
            print(f"ERROR: {filePath}:{lineNumber}: {errorMessage}", file=sys.stderr)
            if len(moduleNames) == 1:
                print(f"  while importing {moduleNames[0]}", file=sys.stderr)
            else:
                print(
                    f"  while importing {moduleNames[0]} and {len(moduleNames) - 1} more module(s)",
                    file=sys.stderr,
                )
        return 1

    print("Import check finished without errors.")
    return 0


#--------------------------------------
if __name__ == "__main__":
    raise SystemExit(main())
