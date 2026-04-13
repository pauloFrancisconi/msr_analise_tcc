import re

from utils.git_utils import get_tags, checkout_tag, checkout_main
from utils.metrics_process import (
    get_commits,
    compute_process_metrics,
    compute_change_coupling
)
from utils.metrics_structure import build_dependency_graph, compute_structure_metrics
from utils.metrics_tech import compute_tech_metrics


# 🔥 extrai número da versão
def parse_version(tag):
    match = re.search(r'^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?$', tag)
    if not match:
        return None

    major = int(match.group(1))
    minor = int(match.group(2)) if match.group(2) else 0
    patch = int(match.group(3)) if match.group(3) else 0

    return (major, minor, patch)


# 🔥 filtra major releases corretamente
def filter_major_tags(tags):
    versions = []

    for tag in tags:
        parsed = parse_version(tag)
        if parsed:
            versions.append((tag, parsed))

    # ordena corretamente (ex: v2 < v10)
    versions.sort(key=lambda x: x[1])

    major_seen = set()
    major_tags = []

    for tag, (major, minor, patch) in versions:
        if major not in major_seen:
            major_seen.add(major)
            major_tags.append(tag)

    return major_tags


def analyze_repo(repo_path, name):
    results = []

    tags = get_tags(repo_path)
    major_tags = filter_major_tags(tags)

    print(f"{name}: {len(major_tags)} major releases encontradas")

    try:
        for tag in major_tags:
            print(f"→ {name} | {tag}")

            # 🔥 histórico até a release
            commits = get_commits(repo_path, ref=tag)

            process = compute_process_metrics(commits)
            coupling = compute_change_coupling(commits)

            # 🔥 estado do código na release
            checkout_tag(repo_path, tag)

            graph = build_dependency_graph(repo_path)
            structure = compute_structure_metrics(graph)

            tech = compute_tech_metrics(repo_path, commits)

            results.append({
                "repo": name,
                "release": tag,
                **process,
                "change_coupling": coupling,
                **structure,
                **tech
            })

    finally:
        # 🔥 garante que sempre volta pro estado original
        checkout_main(repo_path)

    return results