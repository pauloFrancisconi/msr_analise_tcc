import os
import pandas as pd
from scripts.config import REPOS
from scripts.analyze_repo import analyze_repo

results = []

for repo in REPOS:
    name = repo.split("/")[-1].replace(".git", "")
    path = os.path.join("repos", name)

    print(f"\nAnalisando {name}...")
    
    repo_results = analyze_repo(path, name)
    results.extend(repo_results)

# cria dataframe final
df = pd.DataFrame(results)

os.makedirs("data", exist_ok=True)
df.to_csv("data/metrics.csv", index=False)

print("\nFinalizado!")