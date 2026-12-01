"""Demonstrate process environment inheritance; no persistent settings are changed."""
import os
from pathlib import Path
import subprocess
import sys

KEY = "BLOG_ENV_DEMO"


def read_child(mode, child_env=None):
    result = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), mode],
        env=child_env, capture_output=True, text=True, timeout=5, check=True,
    )
    return result.stdout.strip()


def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "--wait-child":
            print("READY", flush=True)
            input()
        print(os.environ.get(KEY, "<missing>"), flush=True)
        return 0

    original = os.environ.get(KEY)
    early_child = None
    try:
        os.environ[KEY] = "blue"
        early_child = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--wait-child"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
        )
        if early_child.stdout.readline().strip() != "READY":
            raise RuntimeError("Early child did not start")
        os.environ[KEY] = "green"
        later_value = read_child("--read-child")
        earlier_output, earlier_error = early_child.communicate("continue\n", timeout=5)
        if early_child.returncode != 0:
            raise RuntimeError(earlier_error)
        custom_env = os.environ.copy()
        custom_env[KEY] = "amber"
        custom_value = read_child("--read-child", custom_env)
        print("parent:", os.environ[KEY])
        print("earlier child:", earlier_output.strip())
        print("later child:", later_value)
        print("custom-env child:", custom_value)
        assert earlier_output.strip() == "blue"
        assert later_value == "green"
        assert custom_value == "amber"
        assert os.environ[KEY] == "green"
    finally:
        if early_child is not None and early_child.poll() is None:
            early_child.kill()
            early_child.communicate()
        if original is None:
            os.environ.pop(KEY, None)
        else:
            os.environ[KEY] = original
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
