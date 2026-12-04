# TypeFlow

[![Build desktop apps](https://github.com/Tenka2/typeflow/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/Tenka2/typeflow/actions/workflows/build.yml)

**A calm, dark typing trainer for English.** Type the grey wall of text: every
correct letter turns yellow, and a mistake flashes red for one second.

TypeFlow is a minimalist trainer for faster English typing: a dark window, a wall
of grey text, live metrics, and no clutter — just start typing.

![TypeFlow](docs/screenshot.png)

*Every correctly typed letter turns yellow; the metrics update live.*

After the final character, a short summary appears:

![Run summary](docs/screenshot-result.png)

## Download

Prebuilt versions are published on the
[Releases page](https://github.com/Tenka2/typeflow/releases/latest). The same
codebase is built natively for each system, so no Python installation is needed.

**Windows (x64)** — download
[TypeFlow-windows-x64.zip](https://github.com/Tenka2/typeflow/releases/latest/download/TypeFlow-windows-x64.zip),
extract it, and run `TypeFlow.exe`. The binary is unsigned, so Windows
SmartScreen may ask for confirmation: choose **More info** → **Run anyway**.

**Linux (x86_64)** — download
[TypeFlow-linux-x86_64.tar.gz](https://github.com/Tenka2/typeflow/releases/latest/download/TypeFlow-linux-x86_64.tar.gz),
extract it, and run:

```bash
chmod +x TypeFlow
./TypeFlow
```

The Linux build targets Ubuntu 22.04-compatible distributions and needs a
desktop session with the standard X11 libraries. Wayland sessions work through
XWayland.

## Features

- Dark, distraction-free minimalist interface.
- Every correct letter turns yellow; a mistake flashes red for one second.
- A mistake does not advance the cursor: correct it before moving on.
- Live metrics: timer, WPM, accuracy, error count, and a progress bar.
- English keyboard layout warning. The app tries to detect the active layout on
  Windows, macOS, and Linux; non-Latin keystrokes do not hurt your stats — they
  simply remind you to switch.
- 10 English texts, chosen randomly or specified from the command line.
- Keyboard controls: `Tab` for a new text, `Esc` to restart, `Backspace` to undo,
  `Ctrl+Q` to quit.
- Works offline. The only dependency is Tkinter from Python's standard library.
- Automatic monospace font selection (JetBrains Mono, Cascadia, Fira Code,
  DejaVu Sans Mono, and others).

## Requirements

- Python **3.10+**.
- Tkinter (Tk). On Linux it often has to be installed separately:

```bash
# Arch Linux / Manjaro
sudo pacman -S tk

# Debian / Ubuntu
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter
```

On Windows and macOS, the official Python installers from
[python.org](https://www.python.org/downloads/) already include Tkinter.

## Getting started

```bash
cd typeflow
python3 -m typeflow
```

Practice a specific text or browse the list:

```bash
python3 -m typeflow --list-texts
python3 -m typeflow --text 3
```

You can also install it as a command-line program (optional):

```bash
python3 -m pip install -e .
typeflow
```

## Building a native version

The repository keeps one shared codebase. The Windows and Linux packages are
build artifacts, not separate source trees, so there is no duplicated logic to
maintain. Build on the target operating system (PyInstaller cannot cross-compile):

```bash
python3 -m pip install pyinstaller
python3 packaging/build_release.py
```

This creates `release/TypeFlow-windows-x64.zip` on Windows or
`release/TypeFlow-linux-x86_64.tar.gz` on Linux. Each archive contains the
standalone executable, a short README, and the license.

GitHub Actions runs the same build on `windows-latest` and `ubuntu-22.04` for
every push to `main`. Pushing a tag such as `v0.1.0` also publishes both
archives as a GitHub release.

## Controls

| Key | Action |
| --- | --- |
| any letter | start the run / keep typing |
| `Backspace` | move one character back |
| `Tab` | load a new random text |
| `Esc` | restart the current text |
| `R` | after finishing — repeat the same text |
| `Ctrl+Q` / `Cmd+Q` | close the app |

The timer starts on the first keystroke. WPM uses the standard formula
`characters / 5 / minutes`; accuracy is the share of correct keystrokes among all
keystrokes. Wrong keystrokes do not advance the cursor, so the text is always
typed exactly.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The typing logic (`typeflow/engine.py`) is separate from Tkinter, so most tests
run without a graphical environment: correct typing, mistakes, timer, WPM,
accuracy, Backspace, completion, and text validation. There is also a Tkinter
GUI smoke test; it is skipped automatically when no display is available.

## Project layout

```
typeflow/
├── typeflow/
│   ├── app.py        # window, widgets, key handling
│   ├── cli.py        # command-line arguments
│   ├── engine.py     # pure typing-session logic (no GUI)
│   ├── layout.py     # active keyboard layout detection
│   ├── texts.py      # English practice texts
│   ├── theme.py      # colours and fonts
│   └── __main__.py   # entry point: python -m typeflow
├── packaging/
│   ├── typeflow.spec        # PyInstaller recipe
│   └── build_release.py     # build and package a native archive
├── assets/                  # application icon
├── .github/workflows/       # Windows/Linux build pipeline
├── tests/
├── docs/
└── pyproject.toml
```

## Roadmap

- Custom texts from a file or the clipboard.
- Modes with numbers and more complex punctuation.
- Pause the timer when the window loses focus.
- Save run history.
- AppImage and `.deb` packages for Linux.
- Code signing for the Windows executable.

## License

MIT. See [LICENSE](LICENSE).
