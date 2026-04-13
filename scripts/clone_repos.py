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

        result = subprocess.run(
            ["git", "clone", repo, path],
            text=True
        )

        print("Return code:", result.returncode)

        if result.returncode == 0:
            print(f"✔ Clonado em {path}\n")
        else:
            print("❌ Erro ao clonar")

    else:
        print(f"{name} já existe\n")

print("Script finalizado")