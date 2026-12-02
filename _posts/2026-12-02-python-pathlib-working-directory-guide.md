---
title: "Python 파일 경로 오류 해결: 작업 디렉터리와 __file__을 pathlib로 구분하기"
description: "파일이 있는데도 FileNotFoundError가 발생하는 이유를 작업 디렉터리와 스크립트 위치로 나누어 설명합니다. PowerShell에서 실행 폴더를 바꾸고 같은 파일명이 다른 내용을 읽는 상황을 직접 비교합니다."
date: 2026-12-02 17:20:22 +0900
categories: [Development, Python]
tags: [Python, pathlib, Windows, PowerShell, 파일경로, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-02-python-pathlib-working-directory-guide-handwritten-hero.png
  alt: "실행 위치를 기준으로 읽는 사용자 파일과 코드 위치를 기준으로 읽는 앱 파일을 구분하는 두 폴더"
---

편집기에서 실행하면 잘 읽히는 파일이 터미널이나 예약 작업에서는 없다고 나온다. 분명히 코드 옆에 `data.txt`를 두었는데 `FileNotFoundError`가 발생한다면, 파일명보다 먼저 **어느 폴더를 기준으로 찾는지** 확인해야 한다.

`open("data.txt")`는 일반적인 파일 실행에서 자동으로 코드 옆을 찾아주지 않는다. 이 글에서는 Windows PowerShell과 Python 3.10 이상을 기준으로 실행 위치와 스크립트 위치를 비교한다. 실습은 새 임시 폴더의 작은 텍스트 파일만 사용한다.

## 실행한 파일의 위치와 현재 폴더는 다르다

다음 구조를 생각해 보자.

```text
work/
├── data.txt          # TERMINAL_DATA
└── app/
    ├── read_data.py
    └── data.txt      # APP_DATA
```

`work`에서 `python app/read_data.py`를 실행하면 Python이 실행하는 코드는 `app` 안에 있다. 하지만 현재 작업 디렉터리는 여전히 `work`다. 이때 `Path("data.txt")`로 파일을 읽으면 `work/data.txt`가 대상이 된다.

작업 디렉터리는 프로그램이 상대 경로를 해석하는 기준이다. 스크립트의 경로를 지정하는 일과 작업 디렉터리를 바꾸는 일은 별개다. 공식 문서의 [`os.getcwd()`](https://docs.python.org/3/library/os.html#os.getcwd)는 이 현재 작업 디렉터리를 반환하는 함수다.

![실행 위치와 코드 위치에 같은 이름의 data.txt가 있고 서로 다른 기준점으로 파일을 찾는 비교](/assets/img/2026-12-02-python-pathlib-working-directory-guide-bases.png)
_같은 이름의 파일 두 개가 있으면 오류 없이 다른 내용을 읽을 수도 있다. 기준점을 먼저 출력하면 원인을 좁히기 쉽다._

## pathlib로 두 기준점을 출력하기

파일로 저장한 Python 코드 안에서 다음 값을 비교한다.

```python
from pathlib import Path

print("현재 작업 폴더:", Path.cwd())
print("이 코드의 폴더:", Path(__file__).resolve().parent)
print("상대 경로의 대상:", Path("data.txt").resolve())
```

각 표현의 역할은 다음과 같다.

| 표현 | 의미 |
|---|---|
| `Path.cwd()` | 현재 작업 디렉터리를 경로 객체로 반환 |
| `Path("data.txt")` | 아직 특정 기준을 붙이지 않은 상대 경로 |
| `Path(__file__).resolve().parent` | 이 예제 스크립트의 실제 경로를 구한 뒤 부모 폴더 선택 |
| `base / "data.txt"` | 기준 폴더와 파일명을 경로로 결합 |

`resolve()`는 경로를 절대 경로로 만들고 심볼릭 링크를 해석한다. 기본 호출이 성공했다고 파일 존재까지 보장되는 것은 아니다. 존재 확인이 필요하면 용도에 따라 `is_file()`을 쓰거나 실제 읽기에서 발생하는 예외를 처리한다. 경로 연산과 파일 입출력의 상세 동작은 [pathlib 공식 문서](https://docs.python.org/3/library/pathlib.html)를 참고할 수 있다.

`__file__`은 파일에서 실행하는 모듈의 경로를 다룰 때 유용하다. 대화형 창이나 일부 노트북 환경에서는 정의되어 있지 않으므로 아래 실습은 `.py` 파일로 실행한다. 관련 정의는 [Python 모듈의 `__file__` 설명](https://docs.python.org/3/reference/import.html#__file__)에서 확인할 수 있다.

## 같은 코드를 다른 폴더에서 실행해 보기

두 파일을 내려받아 같은 폴더에 보관한다.

- [read_data.py 다운로드](/assets/code/python-pathlib-working-directory-guide/read_data.py)
- [data.txt 다운로드](/assets/code/python-pathlib-working-directory-guide/data.txt)

`read_data.py`의 핵심은 두 경로를 따로 구성하는 부분이다.

```python
caller_input = Path("data.txt")
beside_script = Path(__file__).resolve().parent / "data.txt"

print(caller_input.read_text(encoding="utf-8-sig"))
print(beside_script.read_text(encoding="utf-8-sig"))
```

다운로드 예제는 선택적인 입력 파일 인수도 받고, 파일이 없으면 `MISSING`을 출력해 나머지 비교를 이어간다. 따라서 이 비교 프로그램의 종료 코드 0은 모든 파일을 읽었다는 뜻이 아니다. 실제 업무용 프로그램이라면 필수 입력 실패를 종료 코드에 반영하도록 설계한다.

PowerShell에서 다운로드한 폴더를 현재 위치로 연 뒤 다음 명령을 실행한다. 임시 폴더 이름은 매번 새로 만들어 기존 자료와 겹치지 않게 한다.

```powershell
$lab = Join-Path ([IO.Path]::GetTempPath()) ("path-demo-" + [guid]::NewGuid().ToString('N'))
$app = Join-Path $lab 'app'
New-Item -ItemType Directory -Path $app | Out-Null
Copy-Item -LiteralPath '.\read_data.py' -Destination $app
Copy-Item -LiteralPath '.\data.txt' -Destination $app
Set-Content -LiteralPath (Join-Path $lab 'data.txt') -Value 'TERMINAL_DATA' -Encoding UTF8

Push-Location $lab
try {
    python .\app\read_data.py
} finally {
    Pop-Location
}
```

경로 출력은 PC마다 다르지만, 값은 다음처럼 나뉜다.

```text
caller value: TERMINAL_DATA
script value: APP_DATA
```

이번에는 코드가 있는 폴더로 이동해서 실행한다.

```powershell
Push-Location $app
try {
    python .\read_data.py
} finally {
    Pop-Location
}
```

```text
caller value: APP_DATA
script value: APP_DATA
```

코드는 같지만 첫 번째 읽기의 기준점이 바뀌었다. 두 번째 읽기는 스크립트 옆의 `data.txt`를 계속 가리킨다. 임시 폴더는 비교 후 `$lab` 값을 확인하고 탐색기에서 해당 폴더만 정리하면 된다.

## 어떤 기준점을 선택해야 할까

앱과 함께 보관하는 작은 기본 데이터처럼 **코드와 한 묶음인 파일**에는 스크립트 기준이 편리하다.

```python
BASE_DIR = Path(__file__).resolve().parent
template_path = BASE_DIR / "templates" / "notice.txt"
```

사용자가 명령줄로 지정한 파일이라면 **사용자가 실행한 위치 기준**이 자연스러울 수 있다. 다운로드 예제에서 다음처럼 인수를 주면 `caller` 쪽만 달라진다.

```powershell
python .\read_data.py 'D:\자료 폴더\report.txt'
```

상대 경로 인수는 현재 작업 폴더 기준이고, 절대 경로 인수는 지정한 위치를 사용한다. `D:\자료 폴더\report.txt`는 설명용 경로이므로 실제 파일 위치로 바꾼다. 파일명에 공백이 있으면 따옴표로 묶어 하나의 인수로 전달한다.

기본 폴더에 임의 입력을 붙일 때는 절대 경로 인수가 앞의 기준 경로를 대체할 수 있다는 점도 알아두자. `base / user_input`만으로 파일 접근을 특정 폴더 안에 제한할 수는 없다.

패키지 안에 포함된 자원이나 실행 파일로 묶은 앱은 별도 자원 접근 규칙이 있을 수 있다. 이 글의 스크립트 옆 파일 방식을 모든 배포 형태에 그대로 적용하지 말고 해당 패키징 도구의 규칙을 확인한다.

## 예약 실행에서만 실패한다면 확인할 순서

첫째, 실패하는 실행 방식에서 `Path.cwd()`와 읽으려는 파일의 절대 경로를 로그로 남긴다. 편집기에서 찍은 값만으로 예약 실행의 기준점을 추측하지 않는다.

둘째, 파일이 코드와 함께 배포되는 자료인지, 실행할 때 사용자가 선택하는 입력인지 결정한다. 전자는 명시적인 앱 기준 경로, 후자는 입력 인수와 작업 디렉터리의 약속을 사용한다.

셋째, 확장자와 권한도 확인한다. 경로가 맞아도 `data.txt.txt`로 저장되어 있거나 읽기 권한이 없으면 다른 오류가 발생할 수 있다. `FileNotFoundError`, `PermissionError`, `UnicodeDecodeError`는 서로 원인이 다르다.

마지막으로, 프로그램 전체에서 `os.chdir()`를 호출하는 해결책은 신중하게 선택한다. 작업 디렉터리가 바뀌면 이후의 다른 상대 경로 연산도 함께 달라진다. 읽을 파일의 기준점을 코드에 드러내면 호출 순서에 덜 의존한다.

환경변수와 실행 위치는 각각 별개의 설정이다. 실행 방식에 따라 프로그램의 입력이 달라지는 다른 사례는 [Windows 환경변수와 자식 프로그램의 상속](/posts/windows-environment-variables-guide/)에서 이어서 볼 수 있다.
