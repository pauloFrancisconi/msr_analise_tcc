import os

TECH_KEYWORDS = [
    "config", "build", "docker", "yml", "yaml",
    "json", "xml", "gradle", "pom", "package"
]


def classify_file(file):
    if file.endswith(("package.json", "requirements.txt", "Gemfile")):
        return "dependency"
    elif file.endswith(("Dockerfile", ".yml", ".yaml")):
        return "infra"
    else:
        return "domain"
    
def compute_tech_metrics(repo_path, commits):
    languages = set()
    tech_commits = 0

    for root, _, files in os.walk(repo_path):
        for f in files:

            VALID_LANGS = {"py", "js", "ts", "java", "php"}
            ext = f.split(".")[-1]
            if ext in VALID_LANGS:
                languages.add(ext)      

    for c in commits:
        if any(any(k in file.lower() for k in TECH_KEYWORDS)
               for _, _, file in c["files"]):
            tech_commits += 1

    tech_ratio = tech_commits / len(commits) if commits else 0

    return {
        "languages": len(languages),
        "tech_ratio": tech_ratio
    }