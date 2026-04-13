import subprocess

print("Clonando repositórios...")
subprocess.run(["uv", "run", "scripts/clone_repos.py"], check=True)

print("\nAnalisando repositórios...")
subprocess.run(["uv", "run", "python", "-m", "scripts.analyze_all"], check=True)

print("\nFinalizado!")