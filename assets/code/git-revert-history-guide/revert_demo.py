"""Create an isolated temporary Git repository and revert one normal commit."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, gettempdir


def git(repo, *args, check=True):
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    result = subprocess.run(["git", *args], cwd=repo, env=env, check=check,
                            capture_output=True, text=True, encoding="utf-8",
                            timeout=15)
    return result


def create_history(repo):
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.name", "Blog Demo"),
                       ("user.email", "demo@example.invalid"),
                       ("commit.gpgsign", "false"),
                       ("core.autocrlf", "false"),
                       ("core.hooksPath", str(repo / ".git" / "no-hooks"))):
        git(repo, "config", "--local", key, value)
    (repo / "app.txt").write_bytes(b"mode=base\n")
    (repo / "notes.txt").write_bytes(b"start\n")
    git(repo, "add", "--", "app.txt", "notes.txt")
    git(repo, "commit", "-q", "-m", "Base files")
    (repo / "app.txt").write_bytes(b"mode=experimental\n")
    git(repo, "add", "--", "app.txt")
    git(repo, "commit", "-q", "-m", "Enable experimental mode")
    target = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "notes.txt").write_bytes(b"keep later note\n")
    git(repo, "add", "--", "notes.txt")
    git(repo, "commit", "-q", "-m", "Keep later note")
    return target


def main():
    with TemporaryDirectory(prefix="blog-revert-") as folder:
        repo = Path(folder).resolve()
        if repo.parent != Path(gettempdir()).resolve():
            raise RuntimeError("Unexpected temporary directory")
        target = create_history(repo)
        for label in ("before", "after"):
            if label == "after":
                git(repo, "revert", "--no-edit", target)
            print(label + "_app", (repo / "app.txt").read_text().strip())
            print(label + "_notes", (repo / "notes.txt").read_text().strip())
            print(label + "_commits", git(repo, "rev-list", "--count", "HEAD").stdout.strip())
        ancestor = git(repo, "merge-base", "--is-ancestor", target, "HEAD", check=False)
        print("original_still_in_history", ancestor.returncode == 0)
        print("clean", not git(repo, "status", "--porcelain").stdout)
        print("history")
        for subject in git(repo, "log", "--format=%s").stdout.splitlines():
            print("-", subject)


if __name__ == "__main__":
    main()
