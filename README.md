# Build Notebook

A small macOS app that keeps a timeline of **what you were thinking** and **what you committed** while building a project.

You write short notes as you work; the app watches your git repository and logs every new commit. Both end up in one file, sorted by time — a record of how the project was actually built, not just the final code.

![Build Notebook](preview.png)

## Features

- **Notes** — write a thought, press Enter, it's saved with the current time
- **Commit tracking** — new commits are picked up automatically (checked every second)
- **One timeline** — notes and commits together, newest first, grouped by day
- **Plain text log** — everything is stored in `commits_log.txt` inside your project, so it can be committed and pushed with your code
- **`note` command** — open the app or save a note from any project in the terminal

## Requirements

- macOS
- Python 3.14 from [python.org](https://www.python.org/downloads/) (or Homebrew `python` + `python-tk`)
- [`pygit2`](https://www.pygit2.org/)

> **Don't use Apple's built-in Python** (`/usr/bin/python3`, from Xcode Command Line Tools). Its tkinter crashes on macOS 26 with `macOS 26 (2602) or later required, have instead 16 (1602)`. Any virtual environment created from it has the same problem.

## Installation

```bash
git clone <this-repo> ~/projects/notes_python
cd ~/projects/notes_python
python3.14 -m venv .venv
.venv/bin/python -m pip install pygit2
```

Check that everything works:

```bash
.venv/bin/python -c "import tkinter, pygit2; print('ok')"
```

## Usage

Run it from inside any git project:

```bash
cd ~/projects/my-project
~/projects/notes_python/.venv/bin/python ~/projects/notes_python/main.py
```

On first launch, the app writes the project's full commit history to `commits_log.txt`. After that, it logs each new commit as it happens.

### Keyboard shortcuts

| Key | Action |
|---|---|
| `⏎` | Save note |
| `⇧⏎` | New line |
| `Esc` | Clear the input |
| `⌘N` | Jump to the input |

## The `note` command

Add this function to the end of `~/.zshrc`:

```zsh
note() {
  local root
  root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "not a git repository"; return 1; }
  if [ $# -gt 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') [note] $* " >> "$root/commits_log.txt"
    echo "saved"
    return
  fi
  (cd "$root" && nohup ~/projects/notes_python/.venv/bin/python ~/projects/notes_python/main.py >/dev/null 2>&1 &)
}
```

Reload it with `source ~/.zshrc`. Then, inside any git project:

```bash
note                              # opens the app for this project
note "the bug is in the parser"   # saves a note without opening the app
```

`note` finds the repository root, so it works from subfolders too, and every project gets its own `commits_log.txt`.

## Log format

`commits_log.txt` is plain text, one entry per line:

```
2026-12-20 14:02:00 [note] I think the bug is in how paths are parsed
2026-12-20 14:15:00 "Parse paths with pathlib instead of split"
```

- Notes are marked with `[note]`
- Commits are written as their message in quotes
- For multi-line commit messages, the timeline shows only the first line

To keep notes private in a project, add `commits_log.txt` to its `.gitignore`.

## How it works

- **Commit watcher** — a background thread compares the repository's `HEAD` with the last commit it saw, once per second, and appends new commits to the log
- **Window** — built with tkinter; it re-reads the log once per second and redraws the timeline only when the file has changed
- The watcher runs in a separate thread because its loop never ends — on the main thread it would block the window from ever opening

## Known limitations

- Needs a git repository with **at least one commit** (`git init` alone isn't enough — `HEAD` doesn't exist until the first commit)
- Only the commit at `HEAD` is compared, so if several commits are made within one second, only the latest is logged
- Notes typed on several lines are saved as one line

## Roadmap

- [ ] Menu bar version (rumps)
- [ ] Package as a `.app` with py2app
- [ ] Rewrite in Rust
