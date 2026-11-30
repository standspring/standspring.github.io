"""Run the adjacent worker and distinguish child failure, timeout, and launch error."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["ok", "fail", "wait"], default="ok")
    args = parser.parse_args()
    base_dir = Path(__file__).resolve().parent
    command = [sys.executable, "-X", "utf8", str(base_dir / "worker.py"),
               "--mode", args.mode]
    try:
        result = subprocess.run(
            command, cwd=base_dir, shell=False, capture_output=True,
            text=True, encoding="utf-8", timeout=1, check=True,
        )
    except subprocess.CalledProcessError as error:
        print(f"자식 작업 실패: 종료 코드 {error.returncode}", file=sys.stderr)
        print(error.stdout or "", end="")
        print(error.stderr or "", end="", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print("시간 초과: 자식 작업을 기다리는 제한 시간을 넘었습니다.", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"프로세스 시작 실패: {error}", file=sys.stderr)
        return 3
    print(f"자식 종료 코드: {result.returncode}")
    print("stdout:", result.stdout.strip())
    print("stderr:", result.stderr.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
