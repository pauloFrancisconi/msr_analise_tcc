import os
import re
from collections import defaultdict
from pathlib import Path


# linguagens consideradas
VALID_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".php"
}

# diretórios ignorados
IGNORED_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build",
    "coverage", ".next", ".cache", "target", "out",
    "tmp", "temp", "__pycache__"
}


# ----------------------------
# LISTAGEM DE ARQUIVOS
# ----------------------------
def list_source_files(repo_path):
    files = []

    for root, dirs, filenames in os.walk(repo_path):
        # remove dirs ignorados
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for f in filenames:
            path = os.path.join(root, f)

            if Path(path).suffix.lower() in VALID_EXTENSIONS:
                files.append(os.path.normpath(path))

    return files


# ----------------------------
# EXTRAÇÃO DE DEPENDÊNCIAS
# ----------------------------
def extract_dependencies(file_path):
    deps = set()

    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        # Python
        deps.update(re.findall(r"^\s*import\s+([\w\.]+)", content, re.MULTILINE))
        deps.update(re.findall(r"^\s*from\s+([\w\.]+)\s+import", content, re.MULTILINE))

        # JS/TS
        deps.update(re.findall(r"(?:import|export)\s+(?:.+?\s+from\s+)?[\"'](.+?)[\"']", content))
        deps.update(re.findall(r"require\([\"'](.+?)[\"']\)", content))

        # Java / similares
        deps.update(re.findall(r"^\s*import\s+([\w\.]+);", content, re.MULTILINE))

        # PHP
        deps.update(re.findall(
            r"(?:include|require|include_once|require_once)\s*\(?[\"'](.+?)[\"']\)?",
            content
        ))

    except Exception:
        pass

    return deps


# ----------------------------
# RESOLUÇÃO DE DEPENDÊNCIAS
# ----------------------------
def resolve_dependency(repo_path, source_file, dep):
    """
    Resolve apenas dependências internas ao projeto.
    Ignora libs externas (react, express, etc).
    """

    dep = dep.strip().strip("'\"")
    dep = dep.split("?")[0]  # remove query params

    source_dir = os.path.dirname(source_file)

    candidates = []

    # caso relativo
    if dep.startswith("."):
        base = os.path.normpath(os.path.join(source_dir, dep))
        candidates.append(base)
    else:
        # tenta tratar como caminho interno
        base = os.path.join(repo_path, dep.replace(".", os.sep))
        candidates.append(base)

    resolved_files = []

    for base in candidates:
        # tenta com extensões
        for ext in VALID_EXTENSIONS:
            if os.path.isfile(base + ext):
                resolved_files.append(os.path.normpath(base + ext))

        # tenta index files
        for ext in VALID_EXTENSIONS:
            index_file = os.path.join(base, "index" + ext)
            if os.path.isfile(index_file):
                resolved_files.append(os.path.normpath(index_file))

        # caso já seja arquivo direto
        if os.path.isfile(base):
            resolved_files.append(os.path.normpath(base))

    return resolved_files


# ----------------------------
# GRAFO DE DEPENDÊNCIA
# ----------------------------
def build_dependency_graph(repo_path):
    source_files = list_source_files(repo_path)

    # inicializa todos os nós
    graph = {file_path: set() for file_path in source_files}

    for source_file in source_files:
        deps = extract_dependencies(source_file)

        for dep in deps:
            resolved = resolve_dependency(repo_path, source_file, dep)

            for target in resolved:
                if target != source_file:
                    graph[source_file].add(target)

    return graph


# ----------------------------
# MÉTRICAS ESTRUTURAIS
# ----------------------------
def compute_structure_metrics(graph):
    all_nodes = set(graph.keys())

    for deps in graph.values():
        all_nodes.update(deps)

    if not all_nodes:
        return {
            "avg_fan_in": 0,
            "avg_fan_out": 0,
            "avg_instability": 0
        }

    fan_in = defaultdict(int)
    fan_out = {node: 0 for node in all_nodes}

    for node in all_nodes:
        deps = graph.get(node, set())
        fan_out[node] = len(deps)

        for dep in deps:
            fan_in[dep] += 1

    avg_fan_in = sum(fan_in.get(n, 0) for n in all_nodes) / len(all_nodes)
    avg_fan_out = sum(fan_out.get(n, 0) for n in all_nodes) / len(all_nodes)

    instability_values = []

    for node in all_nodes:
        fi = fan_in.get(node, 0)
        fo = fan_out.get(node, 0)

        if fi + fo > 0:
            instability_values.append(fo / (fi + fo))
        else:
            instability_values.append(0)

    avg_instability = sum(instability_values) / len(instability_values)

    return {
        "avg_fan_in": avg_fan_in,
        "avg_fan_out": avg_fan_out,
        "avg_instability": avg_instability
    }