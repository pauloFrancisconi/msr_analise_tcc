import subprocess


def run_git_command(repo_path, cmd):
    result = subprocess.run(
        ["git", "-C", repo_path] + cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if result.returncode != 0:
        raise Exception(result.stderr.decode("utf-8", errors="ignore"))

    return result.stdout.decode("utf-8", errors="ignore").strip()


def get_tags(repo_path):
    tags = run_git_command(repo_path, ["tag"])
    return [t.strip() for t in tags.split("\n") if t.strip()]


def checkout_tag(repo_path, tag):
    run_git_command(repo_path, ["checkout", tag])


def checkout_main(repo_path):
    for branch in ["main", "master"]:
        try:
            run_git_command(repo_path, ["checkout", branch])
            return
        except:
            continue

    print("⚠️ Não conseguiu voltar para main/master")