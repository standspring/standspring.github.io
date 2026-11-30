"""Harmless child process for subprocess practice; no file or network writes."""
import argparse
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["ok", "fail", "wait"], default="ok")
    args = parser.parse_args()
    if args.mode == "wait":
        time.sleep(5)
    if args.mode == "fail":
        print("연습용 실패 메시지", file=sys.stderr)
        return 2
    print("작업 완료: 3개 처리")
    print("참고: 이것은 실패가 아닌 진단 메시지입니다.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
