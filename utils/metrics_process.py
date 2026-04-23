from utils.git_utils import run_git_command


def parse_git_log(log):
    commits = []
    current = None

    for line in log.split("\n"):
        if "|" in line:
            if current:
                commits.append(current)

            parts = line.split("|")
            if len(parts) == 3:
                hash_, author, date = parts
                current = {
                    "hash": hash_,
                    "author": author,
                    "date": date,
                    "files": []
                }

        elif line.strip() and current:
            parts = line.split("\t")

            if len(parts) == 3:
                added, deleted, file = parts
                current["files"].append((added, deleted, file))

    if current:
        commits.append(current)

    return commits


def get_commits(repo_path, ref=None):
    cmd = [
        "log",
        "--numstat",
        "--pretty=format:%H|%an|%ad",
        "--date=short"
    ]

    if ref:
        cmd.insert(1, ref)

    log = run_git_command(repo_path, cmd)

    return parse_git_log(log)


def compute_process_metrics(commits):
    revisions = len(commits)

    authors = set()
    loc_added = 0
    loc_deleted = 0
    max_changeset = 0

    for c in commits:
        authors.add(c["author"])

        files = c["files"]
        max_changeset = max(max_changeset, len(files))

        for added, deleted, _ in files:
            try:
                loc_added += int(added) if added != "-" else 0
                loc_deleted += int(deleted) if deleted != "-" else 0
            except Exception as e:
                print(f"Erro parsing LOC: {e}")
                continue

    return {
        "revisions": revisions,
        "authors": len(authors),
        "loc_added": loc_added,
        "loc_deleted": loc_deleted,
        "code_churn": loc_added + loc_deleted,
        "max_changeset": max_changeset
    }


from collections import defaultdict
import itertools


def compute_change_coupling(commits):
    coupling = defaultdict(int)

    for c in commits:
        files = [f[2] for f in c["files"]]

        for f1, f2 in itertools.combinations(files, 2):
            pair = tuple(sorted([f1, f2]))
            coupling[pair] += 1

    return sum(coupling.values())