---
title: "Python subprocess 사용법: 외부 명령의 종료 코드·출력·시간 초과 처리하기"
description: "subprocess.run으로 다른 프로그램을 실행하는 기본기를 설명합니다. 명령 인자 목록, stdout·stderr와 종료 코드, check=True, timeout, cwd와 한글 인코딩을 로컬 실행 예제로 익힙니다."
date: 2026-11-30 17:22:42 +0900
categories: [Development, Python]
tags: [Python, subprocess, 자동화, 종료코드, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-11-30-python-subprocess-guide-handwritten-hero.png
  alt: "Python에서 자식 프로그램을 실행하고 출력과 종료 코드, 시간 초과를 확인하는 과정"
---

Python 자동화에서 다른 프로그램을 실행한 뒤 결과를 읽고 싶을 때가 있다. 실행 창을 띄웠다는 것과 작업이 끝났다는 것, 기대한 결과가 나왔다는 것은 서로 다른 확인이다.

이 글에서는 `subprocess.run()`으로 작은 Python 자식 프로그램을 실행한다. 정상·실패·대기 세 가지 경로를 비교하며, 파일을 변경하거나 외부 서비스에 접속하지 않는다. 명령은 Windows PowerShell 기준이고 별도 패키지 설치는 필요 없다.

## subprocess는 다른 프로세스와 연결하는 도구

현재 실행 중인 프로그램이 부모, 새로 실행한 프로그램이 자식이다. 부모는 자식에게 인자를 전달하고 종료 결과와 출력을 받아 다음 동작을 결정할 수 있다. 이런 기능을 한 모듈로 모은 배경은 [PEP 324](https://peps.python.org/pep-0324/)에서도 확인할 수 있다.

먼저 짧은 예제를 별도 파일에 저장해 실행해 보자.

```python
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "--version"],
    capture_output=True,
    text=True,
    timeout=5,
)
print("종료 코드:", result.returncode)
print("표준 출력:", result.stdout.strip())
print("표준 오류:", result.stderr.strip())
```

`sys.executable`은 현재 Python 인터프리터의 실행 파일 경로를 얻는 데 쓴다. [sys 문서](https://docs.python.org/3/library/sys.html#sys.executable)처럼 특수한 환경에서는 값이 없을 수도 있지만, 이 글은 설치된 Python 실행 파일로 시작하는 환경을 기준으로 한다. 가상환경에서 실행했다면 같은 Python을 다시 호출하는 데도 유용하다.

## stdout·stderr·종료 코드는 따로 확인하기

| 값 | 확인하는 내용 |
|---|---|
| `stdout` | 자식의 표준 출력, 일반 결과를 내보내는 통로 |
| `stderr` | 자식의 표준 오류 출력, 진단·경고에도 사용 가능 |
| `returncode` | 프로세스 종료 상태를 나타내는 숫자 |

![자식 프로그램의 stdout과 stderr 출력, 종료 코드 표를 각각 받아 확인하는 부모 프로그램](/assets/img/2026-11-30-python-subprocess-guide-streams.png)
_출력 통로의 이름만으로 성공 여부를 판단하지 않고 프로그램의 종료 코드 규칙을 함께 읽는다._

아래 실습의 자식 프로그램은 성공할 때도 `stderr`에 참고 메시지를 남긴다. 따라서 `stderr`가 비어 있는지만 검사하면 정상 작업을 실패로 오해할 수 있다. 반대로 종료 코드 0이어도 원하는 결과 파일이나 업무 처리가 실제로 완성됐는지는 호출하는 도구의 규격에 맞춰 확인한다.

## 1. 명령과 인자를 목록으로 전달하기

다음 두 파일을 같은 새 연습 폴더에 저장한다.

- [worker.py 다운로드](/assets/code/python-subprocess-guide/worker.py): 실제 연습 작업을 하는 자식
- [run_worker.py 다운로드](/assets/code/python-subprocess-guide/run_worker.py): 실행 결과를 확인하는 부모

부모의 명령 구성은 다음과 같다.

```python
command = [
    sys.executable,
    "-X", "utf8",
    str(base_dir / "worker.py"),
    "--mode", args.mode,
]
```

실행 파일과 각 인자를 목록의 요소로 나눈다. 경로에 공백이 있어도 해당 경로 전체를 한 요소로 넘기며, 문자열 안에 따옴표를 덧붙일 필요는 없다. 이 예제는 Python 실행 파일을 `shell=False`로 직접 호출한다. 문자열을 이어 붙여 셸 명령으로 조립하는 방식과 구분하자.

`|`, `>` 같은 셸 구문이 목록 안에서 자동으로 파이프나 리다이렉션이 되지는 않는다. Windows의 `.bat`·`.cmd`는 운영체제가 셸로 실행할 수 있는 별도 경우이므로, 이 예제의 일반 실행 파일 호출과 똑같이 취급하지 않는다.

## 2. 정상 실행과 실패 실행 비교하기

PowerShell에서 두 파일을 저장한 폴더로 이동해 실행한다.

```powershell
python run_worker.py --mode ok
$parentExitCode = $LASTEXITCODE
Write-Output "부모 종료 코드: $parentExitCode"
```

자식은 처리 결과를 `stdout`에, 참고 메시지를 `stderr`에 남기고 0으로 종료한다. 부모는 두 출력과 자식 종료 코드 0을 보여 주고 자신도 0으로 끝난다.

```powershell
python run_worker.py --mode fail
$parentExitCode = $LASTEXITCODE
Write-Output "부모 종료 코드: $parentExitCode"
```

실패 모드의 자식은 `stderr`에 연습용 메시지를 남기고 2로 종료한다. 부모는 이를 작업 실패로 처리하고 종료 코드 1을 반환한다. **자식의 2와 부모의 1은 다른 프로세스의 값**이다. 호출 관계가 여러 단계이면 어느 단계의 코드를 보고 있는지 확인한다.

이 숫자의 의미는 실습에서 정한 규칙이다. 예를 들어 [Robocopy](/posts/robocopy-backup-guide/)처럼 일부 0이 아닌 코드도 정상 상태를 나타내는 도구가 있으므로 다른 명령에는 해당 도구의 설명을 적용한다.

## 3. check=True로 0이 아닌 종료를 예외로 받기

부모는 다음 옵션으로 자식을 호출한다.

```python
result = subprocess.run(
    command,
    cwd=base_dir,
    shell=False,
    capture_output=True,
    text=True,
    encoding="utf-8",
    timeout=1,
    check=True,
)
```

`check=True`는 0이 아닌 종료 코드를 `CalledProcessError`로 받도록 하는 정책이다. 업무 성공 여부를 대신 판단하는 기능은 아니다. 옵션의 정확한 의미는 [subprocess 공식 문서](https://docs.python.org/3/library/subprocess.html#subprocess.run)를 참고한다.

실패 예외에도 수집한 출력을 이용할 수 있다.

```python
except subprocess.CalledProcessError as error:
    print(f"자식 작업 실패: 종료 코드 {error.returncode}", file=sys.stderr)
    print(error.stdout or "", end="")
    print(error.stderr or "", end="", file=sys.stderr)
    return 1
```

이 부분만 독립 실행하는 코드는 아니며, 전체 다운로드 예제의 `try` 뒤에 이어지는 처리다. 반환 코드를 직접 분류해야 하는 도구는 `check=False`로 결과를 받은 뒤 그 도구의 규칙을 적용할 수 있다.

## 4. 끝나지 않는 작업에 대기 제한 두기

```powershell
python run_worker.py --mode wait
$parentExitCode = $LASTEXITCODE
Write-Output "부모 종료 코드: $parentExitCode"
```

대기 모드의 자식은 5초 동안 기다리지만, 부모는 1초 제한을 두었다. 이 경로는 `TimeoutExpired`를 받아 시간 초과 메시지와 부모 종료 코드 2로 구분한다. 실행에 실패한 상태와 ‘시작했지만 기다리는 시간을 넘긴 상태’를 나누는 것이다.

`run()`은 시간 초과 때 직접 실행한 자식을 종료하고 기다린 뒤 예외를 전달한다. 다만 프로세스를 처음 생성하는 데 걸리는 시간까지 정확히 1초로 제한하는 것은 아니며, 자식이 따로 만든 모든 후손 프로세스의 정리까지 보장하는 설명도 아니다. 이 예제의 자식은 다른 프로세스를 만들지 않는다.

## 작업 폴더와 출력 인코딩도 실행 조건

`base_dir`는 부모 파일의 위치에서 정한다.

```python
base_dir = Path(__file__).resolve().parent
```

자식 파일 경로를 이 위치로 만들고 `cwd=base_dir`를 지정했으므로, 부모를 다른 작업 폴더에서 실행해도 이 두 파일을 연결할 수 있다. 외부 명령이 상대 경로로 데이터를 읽는다면 `cwd`도 그 명령에 맞춰 정해야 한다.

한글 출력은 자식과 부모의 약속을 맞췄다. `-X utf8`은 이 예제의 Python 자식에 UTF-8 모드를 지정하고, `encoding="utf-8"`은 부모가 수집한 바이트를 읽는 방식이다. 다른 실행 파일에 같은 인코딩을 무조건 적용하지 말고 실제 출력 형식에 맞춘다.

`capture_output=True`는 이 작은 예제의 출력을 메모리에 모아 종료 후 읽는다. 대량 출력이나 실시간 표시가 필요하면 파일 출력 또는 스트림 처리 설계를 따로 한다.

## 오류가 났을 때 확인할 순서

| 상황 | 먼저 확인할 항목 |
|---|---|
| 실행 파일을 찾지 못함 | 실행 파일 전체 경로와 설치 여부 |
| Python은 실행되지만 자식 파일을 못 찾음 | 스크립트 경로, `cwd`, 자식의 출력과 종료 코드 |
| 자식이 0이 아닌 코드로 끝남 | 도구별 종료 코드 의미와 수집한 출력 |
| 시간 초과 | 대기 제한이 적절한지, 입력을 기다리는 작업인지 |
| 한글이 깨지거나 변환 오류가 남 | 자식 출력 인코딩과 부모의 디코딩 설정 |

전체 부모 예제는 프로세스 시작 단계의 `OSError`도 잡아 종료 코드 3으로 구분한다. 실행 파일을 못 찾는 것과 Python이 시작된 뒤 `worker.py`를 못 찾는 것은 같은 실패 단계가 아니다.

실제 자동화에 연결할 때는 어떤 명령을 실행했고 어느 단계에서 실패했는지를 [Python 로그](/posts/python-logging-guide/)에 남기면 다음 점검이 쉬워진다. 명령 인자나 출력에 비밀값이 있을 수 있으므로 기록할 내용을 정해서 남긴다.
