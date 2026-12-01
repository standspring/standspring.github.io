---
title: "Windows 환경변수 이해하기: PowerShell 현재 창과 자식 프로그램의 값이 다른 이유"
description: "환경변수의 Process·User·Machine 범위와 자식 프로세스 상속을 설명합니다. 임시 변수를 만들어 Python에 전달하고, 먼저 실행된 프로그램과 나중에 실행한 프로그램의 값 차이를 실습합니다."
date: 2026-12-01 17:26:31 +0900
categories: [Development, Windows]
tags: [Windows, PowerShell, 환경변수, Python, PATH, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-01-windows-environment-variables-guide-handwritten-hero.png
  alt: "현재 프로그램의 환경변수가 새 자식 프로그램에 전달되고 기존 프로그램은 이전 값을 유지하는 과정"
---

환경변수를 바꿨는데 실행 중인 프로그램에서는 예전 값이 보인다. 터미널에서는 Python을 찾지만 편집기에서는 다른 Python이 실행되기도 한다. 이럴 때는 값 하나만 보지 말고 **어느 프로세스가 언제 시작되었고, 누구에게서 환경을 받았는지** 확인해야 한다.

이 글에서는 전용 임시 변수 하나로 동작을 비교한다. PowerShell과 설치된 Python을 사용하며, 사용자·시스템 설정이나 PATH를 영구 변경하지 않는다.

## 환경변수는 프로그램이 받는 이름과 값

환경변수는 프로그램이 사용할 수 있는 문자열 설정이다. PowerShell에서는 `$env:이름`으로 접근한다. Windows의 주요 범위는 다음과 같다. 기본 개념과 명령 문법은 [PowerShell 환경변수 문서](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_environment_variables)를 참고할 수 있다.

| 범위 | 의미 |
|---|---|
| Process | 현재 실행 중인 프로세스가 가진 환경 |
| User | 사용자별로 저장하는 환경변수 설정 |
| Machine / System | 시스템 수준으로 저장하는 환경변수 설정 |

`$env:이름 = '값'`은 현재 PowerShell 프로세스의 환경을 바꾼다. User나 Machine 저장값을 바꾸는 명령과는 다르다. 창을 닫은 뒤에도 필요한 값인지, 이번 실행에만 필요한 값인지 먼저 나누면 설정 위치를 정하기 쉽다.

## 시작할 때 부모의 환경을 받는다

[Windows 프로세스 문서](https://learn.microsoft.com/en-us/windows/win32/procthread/environment-variables)에서는 기본적으로 자식 프로세스가 부모의 환경을 상속한다고 설명한다. 실행하는 쪽에서 별도의 환경을 지정할 수도 있다.

![부모가 blue일 때 시작한 자식은 blue를 유지하고 부모가 green으로 바뀐 뒤 시작한 자식은 green을 받는 비교](/assets/img/2026-12-01-windows-environment-variables-guide-inheritance.png)
_기본 상속을 사용하는 경우의 비교다. 새 프로그램에 별도 환경을 지정하면 전달할 값을 바꿀 수 있다._

이것은 실행 중인 모든 프로그램이 하나의 값 저장소를 계속 함께 읽는 구조가 아니다. 부모의 Process 환경을 바꿨다고 이미 실행된 자식이 자동 갱신되지는 않는다. 반대로 자식에서 값을 바꿔도 부모의 환경을 직접 바꾸지는 않는다.

## 1. 연습용 임시 변수 만들기

PowerShell에서 아래 코드를 같은 창에 순서대로 실행한다. 기존에 같은 이름이 있으면 덮어쓰지 않도록 먼저 멈춘다. 이 경우 변수 이름을 다른 전용 이름으로 바꾸고 이후 예제에도 똑같이 적용한다.

```powershell
if (Test-Path Env:BLOG_ENV_DEMO) {
    throw '이미 같은 이름의 변수가 있습니다. 다른 연습용 이름을 사용하세요.'
}

$env:BLOG_ENV_DEMO = 'blue'
$env:BLOG_ENV_DEMO
```

표시되는 값은 `blue`다. 일반 PowerShell 변수인 `$BLOG_ENV_DEMO`와 환경변수인 `$env:BLOG_ENV_DEMO`는 다른 접근이다. 여기서는 자식에게 전달되는 환경변수를 사용한다.

Process 값과 저장된 User·Machine 값을 읽기만 하려면 다음처럼 범위를 지정할 수 있다.

```powershell
[Environment]::GetEnvironmentVariable('BLOG_ENV_DEMO', 'Process')
[Environment]::GetEnvironmentVariable('BLOG_ENV_DEMO', 'User')
[Environment]::GetEnvironmentVariable('BLOG_ENV_DEMO', 'Machine')
```

이번 실습에서 설정한 것은 Process 값이다. 영구 저장 설정은 만들지 않았으므로, 이번 명령으로 User·Machine에 새 값이 생기지는 않는다. 출력이 없는 범위는 해당 저장값이 없을 수 있다.

## 2. 새 Python 프로그램에 전달해 보기

```powershell
python -c "import os; print(os.environ.get('BLOG_ENV_DEMO', '<missing>'))"
```

이 PowerShell이 실행한 새 Python은 `blue`를 읽는다. Python에서는 [os.environ](https://docs.python.org/3/library/os.html#os.environ)으로 환경에 접근할 수 있다.

다음 Python은 자기 프로세스 안에서만 값을 바꾼다.

```powershell
python -c "import os; os.environ['BLOG_ENV_DEMO'] = 'child-only'; print(os.environ['BLOG_ENV_DEMO'])"
$env:BLOG_ENV_DEMO
```

Python이 출력한 값은 `child-only`, 돌아온 PowerShell의 값은 여전히 `blue`다. Python 코드가 부모 창의 값을 영구 수정한 것이 아니다.

이제 부모 창에서 바꾸고 새 Python을 다시 시작한다.

```powershell
$env:BLOG_ENV_DEMO = 'green'
python -c "import os; print(os.environ.get('BLOG_ENV_DEMO', '<missing>'))"
```

새로 시작한 Python은 `green`을 읽는다. 이 실습은 매번 새 프로세스를 실행했으므로, 이미 실행 중인 프로그램의 갱신 여부와는 구분해야 한다.

## 3. 먼저 실행된 자식과 나중 자식 비교하기

[상속 비교 예제 다운로드](/assets/code/windows-environment-variables-guide/inheritance_demo.py)를 새 연습 폴더에 저장하고 실행한다.

```powershell
python inheritance_demo.py
```

이 파일은 자신의 Python 프로세스 안에서 임시 값을 만들고 두 자식을 다른 시점에 시작한다. 먼저 실행한 자식이 준비되었다는 신호를 보낸 뒤 부모 값을 바꾸므로, 시작 순서를 비교할 수 있다. 추가로 한 자식에게만 별도 환경을 지정한다.

예제의 기대 결과는 다음과 같다.

```text
parent: green
earlier child: blue
later child: green
custom-env child: amber
```

먼저 시작한 자식은 부모가 바뀐 뒤 값을 읽어도 `blue`를 유지한다. 별도 환경을 받은 자식만 `amber`를 읽으며 부모 값은 계속 `green`이다. 전체 예제는 이 조건도 확인하고 정상 종료한다. 사용자·시스템 설정이나 파일을 변경하지 않는다.

자식에게 별도 값을 넘기는 핵심 부분은 다음과 같다.

```python
custom_env = os.environ.copy()
custom_env["BLOG_ENV_DEMO"] = "amber"
subprocess.run(command, env=custom_env, check=True)
```

현재 환경을 복사한 뒤 필요한 값만 바꿔 전달한다. `env`에 작은 사전 하나만 새로 만들면 다른 필요한 환경값까지 빠질 수 있다. `command` 구성과 실행 결과 처리는 [subprocess 사용법](/posts/python-subprocess-guide/)도 참고하자.

## 4. 실습 변수 정리하기

첫 PowerShell 창에서 만든 전용 변수를 제거한다. 처음에 같은 이름이 없음을 확인한 실습 변수만 대상으로 한다.

```powershell
Remove-Item Env:BLOG_ENV_DEMO
Test-Path Env:BLOG_ENV_DEMO
```

결과는 `False`다. 이것도 현재 프로세스의 변경이며, 다른 프로세스가 이미 받은 환경에서 같은 이름을 찾아 지우는 명령은 아니다.

## 새 터미널인데 왜 이전 값이 보일까?

새 탭이나 통합 터미널도 이미 실행 중인 앱이 만드는 자식일 수 있다. User·Machine의 저장값을 바꾼 뒤 새 터미널을 열었다고 해서, 모든 실행 경로가 즉시 최신 환경으로 구성된다고 단정하지 않는다. 편집기나 터미널 앱 자체를 다시 시작해야 하는 경우도 있다.

특히 한 PowerShell 창에서만 설정한 Process 값은 별도로 실행한 다른 창에서 보이지 않을 수 있다. 다른 창을 어느 프로그램이 시작했는지부터 확인한다. ‘새 창’이라는 외형보다 프로세스의 시작 경로가 중요한 이유다.

## PATH와 .env를 혼동하지 않기

PATH도 환경변수이며 실행 파일을 찾는 데 쓰인다. 명령이 어느 실행 파일로 해석되는지 읽기만 하려면 다음 명령을 사용할 수 있다.

```powershell
Get-Command python | Select-Object CommandType, Name, Source
```

현재 PowerShell에서 찾은 대상과 편집기가 직접 선택한 Python이 다를 수 있다. PATH를 무작정 덮어쓰기 전에 [가상환경의 Python 경로 확인](/posts/python-venv-windows-guide/)과 함께 살펴본다.

`.env`는 흔히 쓰는 파일 이름이다. 파일에 이름과 값을 적었다는 사실만으로 현재 프로세스에 등록되지는 않는다. Python의 `os.environ` 자체는 `.env` 파일을 찾아 읽는 로더가 아니며, 사용하는 프레임워크·실행 도구의 읽기 규칙을 따로 확인해야 한다.

## 값이 다를 때의 점검 순서

| 증상 | 먼저 확인할 항목 |
|---|---|
| 현재 창에는 있고 다른 창에는 없음 | Process 값만 바꿨는지, 각 창의 부모 앱 |
| 이미 실행된 앱에서 이전 값이 보임 | 앱 시작 시점과 환경을 다시 읽는 방식 |
| 영구 저장값과 현재 값이 다름 | Process·User·Machine 중 어느 범위를 읽었는지 |
| 자식만 다른 값으로 동작함 | 실행 코드의 별도 `env` 지정 여부 |
| `.env`를 만들었지만 값이 없음 | 실제로 파일을 읽는 도구가 있는지 |

환경변수 값은 문자열이므로 `"false"`가 곧 Python의 `False` 객체라는 뜻도 아니다. 프로그램이 기대하는 값으로 변환·검사하는 규칙을 정한다. 진단할 때는 필요한 변수 이름만 확인하고, 토큰이나 비밀번호가 들어 있을 수 있는 전체 환경을 그대로 공개 로그에 출력하지 않는다.
