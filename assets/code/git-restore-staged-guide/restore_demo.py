"""Compare restore targets in temporary repositories, never in the caller's repo."""

import os
from pathlib import Path
import subprocess
import tempfile


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", "-c", "core.autocrlf=false",
         "-c", f"core.hooksPath={repo / '.empty-hooks'}",
         "-c", "commit.gpgSign=false",
         "-c", "user.name=Restore Demo",
         "-c", "user.email=demo@example.com", *args],
        cwd=repo, env=env, check=True, capture_output=True,
        text=True, encoding="utf-8",
    ).stdout


def prepare(repo):
    repo.mkdir()
    (repo / ".empty-hooks").mkdir()
    git(repo, "init", "--quiet")
    (repo / "note.txt").write_text("v1\n", encoding="utf-8")
    git(repo, "add", "--", "note.txt")
    git(repo, "commit", "--quiet", "-m", "Save v1")
    (repo / "note.txt").write_text("v2\n", encoding="utf-8")
    git(repo, "add", "--", "note.txt")
    (repo / "note.txt").write_text("v3\n", encoding="utf-8")


def snapshot(repo):
    return (
        git(repo, "show", "HEAD:note.txt").strip(),
        git(repo, "show", ":note.txt").strip(),
        (repo / "note.txt").read_text(encoding="utf-8").strip(),
        git(repo, "status", "--porcelain=v1", "--", "note.txt").rstrip("\n"),
    )


def main():
    cases = [
        ("--staged", ["--staged"], ("v1", "v1", "v3", " M note.txt")),
        ("default", [], ("v1", "v2", "v2", "M  note.txt")),
        ("--source=HEAD", ["--source=HEAD"], ("v1", "v2", "v1", "MM note.txt")),
        ("both", ["--source=HEAD", "--staged", "--worktree"],
         ("v1", "v1", "v1", "")),
    ]
    with tempfile.TemporaryDirectory(prefix="git-restore-demo-") as folder:
        demo_root = Path(folder).resolve()
        # Cleanup is limited to this newly allocated system temporary directory.
        assert demo_root.parent == Path(tempfile.gettempdir()).resolve()
        for i, (label, options, expected) in enumerate(cases):
            repo = demo_root / f"case-{i}"
            prepare(repo)
            assert snapshot(repo) == ("v1", "v2", "v3", "MM note.txt")
            before = git(repo, "rev-parse", "HEAD")
            git(repo, "restore", *options, "--", "note.txt")
            actual = snapshot(repo)
            assert actual == expected, (label, actual)
            assert git(repo, "rev-parse", "HEAD") == before
            head, index, worktree, status = actual
            print(f"{label}: HEAD={head}, index={index}, worktree={worktree}, status={status!r}")


if __name__ == "__main__":
    main()
