# Roguelike Tutorial: reference code

The reference code for [Roguelike Tutorial: Python & tcod](https://darky-lucera.github.io/roguelike-tutorial-python-tcod/), a step-by-step guide to building a classic roguelike in Python.

If you are following the tutorial, use this repository to compare your code with the expected result of each part. If you only want to play, see [Run the game](#run-the-game).

## Run the game

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or later. From the project folder:

```bash
uv run main.py
```

The first run installs the dependencies, [tcod](https://python-tcod.readthedocs.io/) and [numpy](https://numpy.org/).

## Find the code of each part

Each part of the tutorial has its own branch:

| Branch | Content |
| --- | --- |
| `part-NN_Title` | The code at the end of part NN, before its exercises |
| `part-NN_exercises` | The same code with the exercises of part NN solved |

Some parts have no exercises branch. Each part starts from the previous one with its exercises done, and comments such as `# Part-21. Exercise 2: Look mode` mark the code that comes from an exercise.

For example, to see the code of Part 7 and what its exercises change:

```bash
git switch part-07_Combat
git diff part-07_Combat part-07_exercises
```

## Controls

| Key | Action |
| --- | --- |
| Arrow keys, numpad | Move and attack (diagonals only on the numpad) |
| `.` or numpad `5` | Wait a turn |
| `G` | Pick up an item |
| `I` | Open the inventory to use an item |
| `D` | Open the inventory to drop an item |
| `Space` | Shoot the nearest enemy |
| `Tab` | Aim and shoot |
| `Enter` | Take the stairs |
| `X` | Look around |
| `S` | Show your stats |
| `PgUp`, `PgDn` | Scroll the message log |
| `Ctrl` with `+`, `-` or `0` | Zoom in, zoom out, reset the zoom |
| `F1` | Help |
| `Esc` | Save and return to the menu |

To change the keys, copy [keys.example.toml](keys.example.toml) as `keys.toml` next to `main.py` and edit it. The example lists every command you can change, with its default keys. The executable reads `keys.toml` from the player's data folder instead; the example file says where that is. [Part 28](https://darky-lucera.github.io/roguelike-tutorial-python-tcod/part-28.html) explains how.

## Build the executable

```bash
uv run build.py
```

This creates the game folder in `dist/roguelike/` and a zip file next to it. PyInstaller builds only for the system it runs on. [Part 29](https://darky-lucera.github.io/roguelike-tutorial-python-tcod/part-29.html) has the details.

## License

The code is under the [MIT License](LICENSE). The tutorial text has its own license, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
