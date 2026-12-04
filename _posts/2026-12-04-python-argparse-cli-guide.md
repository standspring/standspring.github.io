---
title: "Python argparse 입문: 파일 입력과 옵션이 있는 명령줄 도구 만들기"
description: "argparse로 필수 파일 경로, 숫자 옵션, 상세 출력 플래그를 정의합니다. 도움말과 입력 오류, 파일 읽기 실패의 종료 코드를 구분하는 텍스트 미리보기 예제를 제공합니다."
date: 2026-12-04 17:18:31 +0900
categories: [Development, Python]
tags: [Python, argparse, CLI, PowerShell, 자동화, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-04-python-argparse-cli-guide-handwritten-hero.png
  alt: "파일 경로와 출력 줄 수, 상세 출력 옵션을 받아 텍스트를 미리 보는 명령줄 도구"
---

자동화 스크립트를 만들다 보면 파일명이나 처리 개수를 바꿀 때마다 코드를 수정하게 된다. 실행할 때 값을 전달하도록 바꾸면 같은 코드를 다른 작업에 재사용하기 편하다.

Python 표준 라이브러리의 `argparse`로 작은 텍스트 미리보기 도구를 만들어 보자. 파일을 변경하지 않고 앞부분만 출력한다. Python 3.10 이상과 PowerShell을 기준으로 하며 추가 패키지는 필요 없다.

## 명령 한 줄에는 서로 다른 종류의 입력이 있다

완성할 도구는 이렇게 실행한다.

```powershell
python .\preview.py .\sample.txt --lines 3 --verbose
```

| 부분 | 이 도구에서의 역할 |
|---|---|
| `sample.txt` | 반드시 전달할 입력 파일 경로 |
| `--lines 3` | 출력할 최대 줄 수를 지정하는 옵션 |
| `--verbose` | 상세 정보를 켜는 플래그 |

![파일 경로, 값이 필요한 lines 옵션, 값 없이 켜는 verbose 플래그를 세 칸으로 구분한 명령](/assets/img/2026-12-04-python-argparse-cli-guide-arguments.png)
_값을 받는 옵션과 존재 여부로 동작하는 플래그를 구분하면 사용법이 명확해진다._

위치 인수와 옵션의 기본 개념은 [Python argparse 튜토리얼](https://docs.python.org/3/howto/argparse.html)에서도 살펴볼 수 있다. 이 글의 파일 미리보기는 그 개념을 적용한 별도 예제다.

## 입력 규칙을 먼저 정의하기

핵심 설정은 다음과 같다.

```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Preview a UTF-8 text file.",
    allow_abbrev=False,
)
parser.add_argument("input", type=Path)
parser.add_argument("--lines", type=int, default=3)
parser.add_argument("--verbose", action="store_true")
args = parser.parse_args()
```

`args.input`은 경로 객체, `args.lines`는 정수, `args.verbose`는 참·거짓 값이 된다. 이 설정에서 `--verbose`를 생략하면 `False`, 넣으면 `True`다. `--verbose True`처럼 별도 값을 붙이지 않는다.

`type=Path`는 문자열을 경로 객체로 바꾸는 설정이다. 파일이 실제로 존재하거나 읽을 수 있는지까지 확인하지는 않는다. 또한 위의 `type=int`는 정수 변환만 하므로 음수도 받을 수 있다. 다운로드 예제에서는 별도 변환 함수로 줄 수를 **1부터 1000까지** 제한한다.

`allow_abbrev=False`는 옵션 이름을 `--lin`처럼 줄여 입력하는 것을 허용하지 않기 위한 선택이다. 예약 실행 명령에는 정의한 이름을 그대로 적도록 했다. 설정과 오류 처리 동작의 자세한 내용은 [argparse 공식 문서](https://docs.python.org/3/library/argparse.html)에 정리되어 있다.

## 실행 가능한 예제 내려받기

아래 두 파일을 같은 폴더에 저장한다.

- [preview.py 다운로드](/assets/code/python-argparse-cli-guide/preview.py)
- [sample.txt 다운로드](/assets/code/python-argparse-cli-guide/sample.txt)

PowerShell에서 해당 폴더로 이동한 뒤 실행한다.

```powershell
python .\preview.py .\sample.txt
```

```text
1: 첫 번째 기록
2: 두 번째 기록
3: 세 번째 기록
```

기본 최대 줄 수는 3이다. 2줄만 보고 싶다면 다음처럼 지정한다.

```powershell
python .\preview.py .\sample.txt --lines 2
```

파일을 열 때는 읽기 모드와 `encoding="utf-8-sig"`를 사용한다. UTF-8 파일과 시작 BOM이 있는 UTF-8 파일을 받으며, 다른 인코딩을 자동 판별하지는 않는다. 파일 열기의 모드와 인코딩은 [Python open 문서](https://docs.python.org/3/library/functions.html#open)에서 확인할 수 있다.

실제 읽기 부분은 파일 전체를 리스트로 만들지 않고 지정한 줄 수까지만 순회한다.

```python
from itertools import islice

with args.input.open("r", encoding="utf-8-sig") as stream:
    for number, line in enumerate(islice(stream, args.lines), start=1):
        print(f"{number}: {line.rstrip(chr(10))}")
```

`chr(10)`은 줄바꿈 문자 `\n`이다. `print()`가 줄바꿈을 추가하므로 읽은 줄의 끝에서 그 문자를 제거한다. 일반적인 `rstrip()`처럼 뒤쪽 공백 전체를 지우지는 않는다. 줄 개수 제한이 매우 긴 한 줄의 메모리 사용까지 제한하는 것은 아니라는 점은 구분해 두자.

## 도움말과 잘못된 입력 확인하기

다음 명령은 파일을 읽지 않고 사용법을 보여 준다.

```powershell
python .\preview.py --help
$LASTEXITCODE
```

도움말에는 입력 파일, `--lines`, `--verbose`가 나타나며 종료 코드는 0이다. 도움말의 언어·색상·배치는 Python 버전과 실행 환경에 따라 달라질 수 있다.

잘못된 입력도 일부러 넣어 보자.

```powershell
python .\preview.py .\sample.txt --lines abc
$LASTEXITCODE

python .\preview.py .\sample.txt --lines 0
$LASTEXITCODE
```

첫 명령은 정수 변환, 둘째는 허용 범위에서 거절된다. 이 예제에서는 모두 종료 코드 2다. 필수 파일 경로 누락이나 정의되지 않은 옵션도 인수 오류로 처리된다. `$LASTEXITCODE`는 확인할 명령 바로 다음에 읽어야 한다.

다운로드 코드의 입력 검사는 다음과 같다.

```python
def line_count(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("lines must be an integer") from exc
    if not 1 <= number <= 1000:
        raise argparse.ArgumentTypeError("lines must be between 1 and 1000")
    return number
```

이 함수를 `type=line_count`로 등록한다. 인수를 해석하는 단계에서 거절되면 파일 읽기를 시작하지 않는다.

## 입력 오류와 파일 읽기 실패를 구분하기

존재하지 않는 파일명을 전달하는 경우는 문법상 올바른 명령일 수 있다. 이때는 파일을 여는 단계에서 실패한다. 코드에서는 파일 접근·문자 해석 오류를 표준 오류로 출력하고 1을 반환하도록 정했다.

| 상황 | 이 예제의 종료 코드 |
|---|---|
| 정상 미리보기 또는 `--help` | 0 |
| 파일 접근·인코딩 오류 | 1 |
| 필수 입력 누락·옵션 값 오류 | 2 |

정상 미리보기에서 `--lines`는 **최대 줄 수**다. 파일이 더 짧거나 비어 있어도 읽기 오류가 없으면 성공이다. 반대로 읽는 도중 오류가 나면 일부 출력이 이미 나왔을 수 있으므로 출력 유무만으로 성공을 판단하지 않는다.

`--verbose`를 추가하면 해석한 경로와 줄 수가 표준 오류에 표시된다. 상세 정보가 표준 오류에 있다는 사실만으로 실패라고 판단해서는 안 된다. 이 구분은 [subprocess로 종료 코드와 출력을 다루는 방법](/posts/python-subprocess-guide/)과 연결된다.

공백이 있는 파일 경로는 `'D:\자료 폴더\notes.txt'`처럼 따옴표로 묶는다. 상대 경로는 실행 위치를 기준으로 해석한다. 예약 실행에서만 파일을 찾지 못한다면 [작업 디렉터리와 코드 위치의 차이](/posts/python-pathlib-working-directory-guide/)부터 확인해 보자.
