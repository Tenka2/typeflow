# TypeFlow

**A calm, dark typing trainer for English.** Type the grey wall of text: every
correct letter turns yellow, and a mistake flashes red for one second.

TypeFlow is a minimalist trainer for faster English typing: a dark window, a wall
of grey text, live metrics, and no clutter — just start typing.

![TypeFlow](docs/screenshot.png)

*Every correctly typed letter turns yellow; the metrics update live.*

After the final character, a short summary appears:

![Run summary](docs/screenshot-result.png)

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
├── tests/
├── docs/
└── pyproject.toml
```

## Roadmap

- Custom texts from a file or the clipboard.
- Modes with numbers and more complex punctuation.
- Pause the timer when the window loses focus.
- Save run history.
- Package a single `.exe` / `.app` for users without Python.

## License

MIT. See [LICENSE](LICENSE).
