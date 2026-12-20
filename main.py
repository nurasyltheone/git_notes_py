import pygit2
from pygit2.enums import SortMode
import os
import pathlib
from datetime import datetime, timedelta
import time
import threading
import hashlib
import fcntl
import tkinter as tk
from tkinter import font

log_file = pathlib.Path('commits_log.txt')

repo = pygit2.discover_repository(os.getcwd())

if repo:
    repo = pygit2.Repository(os.getcwd())
    last_seen_commit = repo.head.peel(pygit2.Commit)
    last_seen_commit_id = str(last_seen_commit.id)
    if not log_file.is_file():
        with open("commits_log.txt", "a", encoding="utf-8") as file:
            for commit in repo.walk(repo.head.target, SortMode.TIME | SortMode.REVERSE):
                commit_time = datetime.fromtimestamp(commit.commit_time).strftime("%Y-%m-%d %H:%M:%S")
                file.write(f'{commit_time} \"{commit.message.strip()}\" \n')
    def watch():
        global last_seen_commit_id, last_seen_commit
        while True:
            current_commit = repo.head.peel(pygit2.Commit)
            current_id = str(current_commit.id)
            if current_id != last_seen_commit_id:
                with open("commits_log.txt", "a", encoding="utf-8") as file:
                    commit_time = datetime.fromtimestamp(current_commit.commit_time).strftime("%Y-%m-%d %H:%M:%S")
                    file.write(f'{commit_time} \"{current_commit.message.strip()}\" \n')
                last_seen_commit_id = current_id
                last_seen_commit = current_commit
            time.sleep(1)



else:
    print('repository not found')


paper = "#FAF9F6"
white = "#FFFFFF"
ink = "#1C1C1E"
ink_soft = "#3A3A3C"
muted = "#8E8E93"
faint = "#C7C7CC"
line_color = "#E7E5DF"
note_color = "#E3A33B"
commit_color = "#5B7FA6"
placeholder = "Write a thought…"
placeholder_on = False
last_log_text = None


def read_entries():
    entries = []
    if not log_file.is_file():
        return entries
    with open("commits_log.txt", "r", encoding="utf-8") as file:
        for line in file:
            try:
                entry_time = datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            text = line[20:].strip()
            if text.startswith("[note]"):
                entries.append((entry_time, "note", text[6:].strip()))
            else:
                entries.append((entry_time, "commit", text.strip('"').strip()))
    return entries


def render():
    global last_log_text
    log_text = log_file.read_text(encoding="utf-8") if log_file.is_file() else ""
    if log_text == last_log_text:
        return
    last_log_text = log_text

    entries = read_entries()
    entries.sort(reverse=True)
    notes = len([entry for entry in entries if entry[1] == "note"])
    commits = len(entries) - notes
    note_count.config(text=f'{notes} notes')
    commit_count.config(text=f'{commits} commits')

    timeline.config(state="normal")
    timeline.delete("1.0", "end")
    if not entries:
        timeline.insert("end", "\n\nNo entries yet.\nYour notes and commits will appear here.", "empty")

    today = datetime.now().date()
    current_day = None
    for entry_time, kind, text in entries:
        if entry_time.date() != current_day:
            current_day = entry_time.date()
            if current_day == today:
                day_text = "TODAY"
            elif current_day == today - timedelta(days=1):
                day_text = "YESTERDAY"
            else:
                day_text = current_day.strftime("%a, %d %b %Y").upper()
            timeline.insert("end", f'{day_text}\n', "day")
        timeline.insert("end", "●", f'dot_{kind}')
        timeline.insert("end", f'\t{entry_time.strftime("%H:%M")}\t', "time")
        timeline.insert("end", f'{text}\n', kind)
    timeline.config(state="disabled")


def poll():
    render()
    root.after(1000, poll)


def save_note(event=None):
    if event and event.state & 1:
        return
    text = " ".join(composer.get("1.0", "end").split())
    if text and not placeholder_on:
        note_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("commits_log.txt", "a", encoding="utf-8") as file:
            file.write(f'{note_time} [note] {text} \n')
        composer.delete("1.0", "end")
        render()
    return "break"


def show_placeholder(event=None):
    global placeholder_on
    if not composer.get("1.0", "end").strip():
        composer.delete("1.0", "end")
        composer.insert("1.0", placeholder)
        composer.config(fg=faint)
        placeholder_on = True
    card.config(bg=line_color)


def hide_placeholder(event=None):
    global placeholder_on
    if placeholder_on:
        composer.delete("1.0", "end")
        composer.config(fg=ink)
        placeholder_on = False
    card.config(bg=note_color)


def clear_composer(event=None):
    composer.delete("1.0", "end")
    root.focus_set()
    show_placeholder()
    return "break"


def focus_composer(event=None):
    composer.focus_set()


def unfocus(event=None):
    root.focus_set()


def save_hover(event):
    save_button.config(fg="#C2862A")


def save_leave(event):
    save_button.config(fg=note_color)


if repo:
    lock_path = f'/tmp/build-notebook-{hashlib.md5(repo.workdir.encode()).hexdigest()}.lock'
    lock_file = open(lock_path, "w")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('already open for this project')
        raise SystemExit

    threading.Thread(target=watch, daemon=True).start()

    root = tk.Tk()
    root.title("Build Notebook")
    root.geometry("560x720")
    root.minsize(420, 480)
    root.configure(bg=paper)

    ui_font = "Helvetica"
    for name in ["SF Pro Text", ".AppleSystemUIFont", "Helvetica Neue", "Inter"]:
        if name in font.families():
            ui_font = name
            break
    mono_font = "Courier"
    for name in ["SF Mono", "Menlo", "DejaVu Sans Mono"]:
        if name in font.families():
            mono_font = name
            break

    try:
        branch = repo.head.shorthand
    except pygit2.GitError:
        branch = "no branch"
    repo_name = pathlib.Path(repo.workdir).name

    header = tk.Frame(root, bg=paper, padx=28, pady=22)
    header.pack(fill="x")
    title = tk.Label(header, text="Build Notebook", font=(ui_font, 22, "bold"), fg=ink, bg=paper)
    title.pack(anchor="w")

    meta = tk.Frame(header, bg=paper)
    meta.pack(fill="x", pady=(4, 0))
    repo_label = tk.Label(meta, text=f'{repo_name}  ·  {branch}', font=(mono_font, 11), fg=muted, bg=paper)
    repo_label.pack(side="left")
    commit_count = tk.Label(meta, font=(ui_font, 11), fg=muted, bg=paper)
    commit_count.pack(side="right")
    commit_dot = tk.Label(meta, text="●", font=(ui_font, 9), fg=commit_color, bg=paper)
    commit_dot.pack(side="right", padx=(14, 4))
    note_count = tk.Label(meta, font=(ui_font, 11), fg=muted, bg=paper)
    note_count.pack(side="right")
    note_dot = tk.Label(meta, text="●", font=(ui_font, 9), fg=note_color, bg=paper)
    note_dot.pack(side="right", padx=(0, 4))

    card = tk.Frame(root, bg=line_color, padx=1, pady=1)
    card.pack(fill="x", padx=28)
    inner = tk.Frame(card, bg=white)
    inner.pack(fill="both")

    composer = tk.Text(inner, height=3, wrap="word", font=(ui_font, 14), fg=ink, bg=white, bd=0,
                       highlightthickness=0, padx=16, pady=14, insertbackground=ink,
                       insertwidth=2, spacing2=3, relief="flat", undo=True)
    composer.pack(fill="x")
    composer.bind("<FocusIn>", hide_placeholder)
    composer.bind("<FocusOut>", show_placeholder)
    composer.bind("<Return>", save_note)
    composer.bind("<Command-Return>", save_note)
    composer.bind("<Control-Return>", save_note)
    composer.bind("<Escape>", clear_composer)

    footer = tk.Frame(inner, bg=white, padx=16)
    footer.pack(fill="x", pady=(0, 12))
    hints = tk.Label(footer, text="⏎ save    ⇧⏎ new line    esc clear", font=(ui_font, 10), fg=faint, bg=white)
    hints.pack(side="left")
    save_button = tk.Label(footer, text="Save", font=(ui_font, 12, "bold"), fg=note_color, bg=white, cursor="hand2")
    save_button.pack(side="right")
    save_button.bind("<Button-1>", save_note)
    save_button.bind("<Enter>", save_hover)
    save_button.bind("<Leave>", save_leave)

    spacer = tk.Frame(root, bg=paper, height=18)
    spacer.pack(fill="x")
    divider = tk.Frame(root, bg=line_color, height=1)
    divider.pack(fill="x", padx=28)

    timeline = tk.Text(root, wrap="word", bg=paper, fg=ink, bd=0, highlightthickness=0, relief="flat",
                       padx=28, pady=8, cursor="arrow", font=(ui_font, 13), tabs=(24, 78))
    timeline.pack(fill="both", expand=True)
    timeline.tag_configure("day", font=(ui_font, 10, "bold"), foreground=muted, spacing1=22, spacing3=8)
    timeline.tag_configure("dot_note", font=(ui_font, 9), foreground=note_color, spacing1=7, spacing3=7)
    timeline.tag_configure("dot_commit", font=(ui_font, 9), foreground=commit_color, spacing1=7, spacing3=7)
    timeline.tag_configure("time", font=(mono_font, 11), foreground=muted)
    timeline.tag_configure("note", font=(ui_font, 13), foreground=ink, lmargin2=78, spacing2=3, spacing3=7)
    timeline.tag_configure("commit", font=(mono_font, 12), foreground=ink_soft, lmargin2=78, spacing2=3, spacing3=7)
    timeline.tag_configure("empty", font=(ui_font, 13), foreground=faint, justify="center", spacing2=4)
    timeline.bind("<Button-1>", unfocus)

    root.bind("<Command-n>", focus_composer)
    root.bind("<Control-n>", focus_composer)

    show_placeholder()
    poll()
    root.mainloop()