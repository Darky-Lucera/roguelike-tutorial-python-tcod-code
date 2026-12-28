# Part-29. Exercise 1: A build script
from __future__ import annotations

import shutil

import PyInstaller.__main__

from game.data import config


def main() -> None:
    PyInstaller.__main__.run([
        "--noconfirm",
        "--onedir",
        "--windowed",
        "--name", "roguelike",
        "--add-data", "res:res",
        "--icon", "icon.png",  # Part-29. Exercise 2: An icon
        "main.py",
    ])

    shutil.copy("keys.example.toml", "dist/roguelike")

    archive = shutil.make_archive(f"dist/roguelike-{config.VERSION}", "zip", "dist", "roguelike")
    print(f"Created {archive}")


if __name__ == "__main__":
    main()
