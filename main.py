from pygit2 import Repository, discover_repository
from pygit2.enums import SortMode
import os

branch = input('write the branch ( default one is "main" ): ')
if not branch or branch == 0:
    branch = "main"

repo = discover_repository(os.getcwd())

if repo:
    repo = Repository(os.getcwd())
    repo = list(repo.walk(repo.head.target, SortMode.TIME))
    last_seen_commit = repo[0].message
    print(last_seen_commit)
else:
    print('repository not found')