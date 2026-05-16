import re

from utils.git_utils import get_tags, checkout_tag, checkout_main
from utils.metrics_process import (
    get_commits,
    compute_process_metrics,
    compute_change_coupling
)
from utils.metrics_structure import build_dependency_graph, compute_structure_metrics
from utils.metrics_tech import compute_tech_metrics




#  parse de versão (semver simplificado)
def parse_version(tag):
    match = re.match(r'^v?(\d+)\.(\d+)\.(\d+)$', tag)
    if not match:
        return None

    major = int(match.group(1))
    minor = int(match.group(2))
    patch = int(match.group(3))

    return (major, minor, patch)


#  filtra apenas majors reais (X.0.0)
def filter_major_tags(tags):
    major_tags = []

    for tag in tags:
        parsed = parse_version(tag)
        if not parsed:
            continue

        major, minor, patch = parsed

        if minor == 0 and patch == 0:
            major_tags.append((tag, parsed))

    # ordena corretamente (ex: v2 < v10)
    major_tags.sort(key=lambda x: x[1])

    return [t[0] for t in major_tags]


def analyze_repo(repo_path, name):
    results = []

    tags = get_tags(repo_path)
    major_tags = filter_major_tags(tags)

    print(f"{name}: {len(major_tags)} major releases encontradas")

    if not major_tags:
        print(f"Nenhuma major release válida encontrada em {name}")
        return results

    try:
        for tag in major_tags:
            print(f"→ {name} | {tag}")

            try:
                #  histórico até a release
                commits = get_commits(repo_path, ref=tag)

                print("DEBUG process fn:", type(compute_process_metrics))
                process = compute_process_metrics(commits)

                print("DEBUG coupling fn:", type(compute_change_coupling))
                coupling = compute_change_coupling(commits)

                #  estado do código na release
                checkout_tag(repo_path, tag)

                graph = build_dependency_graph(repo_path)
                print("DEBUG structure fn:", type(compute_structure_metrics))
                structure = compute_structure_metrics(graph)

                

                print("DEBUG tech fn:", type(compute_tech_metrics))
                tech = compute_tech_metrics(repo_path, commits)

                results.append({
                    "repo": name,
                    "release": tag,
                    **process,
                    "change_coupling": coupling,
                    **structure,
                    **tech
                
                })

            except Exception as e:
                print(f"Erro na tag {tag}: {e}")
                continue

    finally:
        #  garante voltar pro estado original SEMPRE
        try:
            checkout_main(repo_path)
        except Exception as e:
            print(f"Falha ao voltar para main/master: {e}")

    return results