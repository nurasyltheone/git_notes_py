import pygit2
from pygit2.enums import SortMode
import os
import pathlib
from datetime import datetime
import time
import threading
import tkinter as tk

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


def add_note(event=None):
    text = entry.get().strip()
    if text:
        note_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("commits_log.txt", "a", encoding="utf-8") as file:
            file.write(f'{note_time} [note] {text} \n')
        entry.delete(0, "end")
        refresh()


def refresh():
    lines = log_file.read_text(encoding="utf-8").splitlines() if log_file.is_file() else []
    if lines != list(timeline.get(0, "end")):
        timeline.delete(0, "end")
        for line in lines:
            timeline.insert("end", line)
            timeline.itemconfig("end", fg="#72B9FC" if "[note]" in line else "#2b6cb0")
        timeline.see("end")


def poll():
    refresh()
    root.after(1000, poll)


if repo:
    threading.Thread(target=watch, daemon=True).start()

    root = tk.Tk()
    root.title("Build Notebook")
    root.geometry("640x520")

    tk.Label(root, text="What are you thinking right now?", padx=10).pack(anchor="w", pady=(10, 0))
    entry = tk.Entry(root, font=("Helvetica", 14))
    entry.pack(fill="x", padx=10, pady=(4, 10))
    entry.bind("<Return>", add_note)
    entry.focus()

    timeline = tk.Listbox(root, font=("Menlo", 12), activestyle="none")
    timeline.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    poll()
    root.mainloop()