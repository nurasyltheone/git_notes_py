import pygit2
from pygit2.enums import SortMode
import os
import pathlib
from datetime import datetime
import time

log_file = pathlib.Path('commits_log.txt')

branch = input('write the branch ( default one is "main" ): ')
if not branch or branch == 0:
    branch = "main"

repo = pygit2.discover_repository(os.getcwd())

if repo:
    repo = pygit2.Repository(os.getcwd())
    last_seen_commit = repo.head.peel(pygit2.Commit)
    last_seen_commit_id = str(last_seen_commit.id)
    while True:
        current_commit = repo.head.peel(pygit2.Commit)
        current_id = str(current_commit.id)
        if current_id != last_seen_commit_id:
            with open("commits_log.txt", "a", encoding="utf-8") as file:
                commit_time = datetime.fromtimestamp(current_commit.commit_time).strftime("%Y-%m-%d %H:%M:%S")
                file.write(f"{commit_time} {current_commit.message} \n")
            last_seen_commit_id = current_id
            last_seen_commit = current_commit
        


else:
    print('repository not found')