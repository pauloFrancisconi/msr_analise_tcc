import os
import subprocess
from config import REPOS

print("Script iniciou")

BASE_DIR = "repos"
os.makedirs(BASE_DIR, exist_ok=True)

print("Repos configurados:", REPOS)

for repo in REPOS:
    print(f"Processando repo: {repo}")

    name = repo.split("/")[-1].replace(".git", "")
    path = os.path.join(BASE_DIR, name)

    print(f"Nome: {name}")
    print(f"Caminho: {path}")

    if not os.path.exists(path):
        print(f"Clonando {repo}...")

    try:
        subprocess.run(
            ["git", "clone", repo, path],
            text=True,
            check=True
        )
        print(f"✔ Clonado em {path}\n")

    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao clonar {repo}")
        print(f"Return code: {e.returncode}")
        print(f"Cmd: {e.cmd}")

else:
    print(f"{name} já existe\n")

print("Script finalizado")