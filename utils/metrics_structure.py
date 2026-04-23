import os
import re
from collections import defaultdict


# 🔹 cria mapa: modulo → arquivo
def build_module_map(repo_path):
    module_map = {}

    for root, _, files in os.walk(repo_path):
        for f in files:
            if f.endswith((".py", ".js", ".ts", ".java", ".php")):
                path = os.path.join(root, f)

                name = os.path.splitext(f)[0]
                module_map.setdefault(name, []).append(path)

    return module_map


# 🔹 extrai dependências
def extract_dependencies(file_path):
    deps = set()

    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        deps.update(re.findall(r"import\s+([\w\.]+)", content))
        deps.update(re.findall(r"from\s+([\w\.]+)\s+import", content))
        deps.update(re.findall(r"import\s+.*?from\s+[\"'](.+?)[\"']", content))
        deps.update(re.findall(r"require\([\"'](.+?)[\"']\)", content))
        deps.update(re.findall(r"import\s+([\w\.]+);", content))
        deps.update(re.findall(
            r"(?:include|require|include_once|require_once)\s*\(?[\"'](.+?)[\"']\)?",
            content
        ))

    except Exception as e:
        print(f"Erro lendo {file_path}: {e}")

    return deps


# 🔹 grafo com resolução simples
def build_dependency_graph(repo_path):
    graph = defaultdict(set)
    module_map = build_module_map(repo_path)

    for root, _, files in os.walk(repo_path):
        for f in files:
            if not f.endswith((".py", ".js", ".ts", ".java", ".php")):
                continue

            path = os.path.join(root, f)
            deps = extract_dependencies(path)

            for dep in deps:
                dep_name = dep.split(".")[0]  # pega módulo base

                if dep_name in module_map:
                    for p in module_map[dep_name]:
                        graph[path].add(p)

    return graph


# 🔹 métricas
def compute_structure_metrics(graph):
    fan_in = defaultdict(int)
    fan_out = {}

    for node in graph:
        fan_out[node] = len(graph[node])

    for node in graph:
        for dep in graph[node]:
            fan_in[dep] += 1

    if not graph:
        return {
            "avg_fan_in": 0,
            "avg_fan_out": 0,
            "avg_instability": 0
        }

    avg_fan_in = sum(fan_in.values()) / len(graph) if fan_in else 0
    avg_fan_out = sum(fan_out.values()) / len(graph)

    instability_values = []

    for node in graph:
        fi = fan_in.get(node, 0)
        fo = fan_out.get(node, 0)

        if (fi + fo) > 0:
            instability_values.append(fo / (fi + fo))

    avg_instability = (
        sum(instability_values) / len(instability_values)
        if instability_values else 0
    )

    return {
        "avg_fan_in": avg_fan_in,
        "avg_fan_out": avg_fan_out,
        "avg_instability": avg_instability
    }