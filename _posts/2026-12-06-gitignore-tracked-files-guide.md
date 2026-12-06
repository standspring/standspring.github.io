---
title: ".gitignore가 적용되지 않는 이유: 이미 추적 중인 파일과 제외 규칙 구분하기"
description: ".gitignore에 추가한 파일이 Git에서 사라지지 않는 이유를 설명합니다. 임시 저장소에서 git ls-files와 check-ignore로 상태를 확인하고, 로컬 파일을 남긴 채 특정 파일의 추적을 해제하는 과정을 비교합니다."
date: 2026-12-06 17:25:45 +0900
categories: [Development, Git]
tags: [Git, gitignore, 버전관리, PowerShell, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-06-gitignore-tracked-files-guide-handwritten-hero.png
  alt: "제외 규칙과 Git의 추적 목록을 따로 확인하고 로컬 파일은 유지하면서 추적을 해제하는 과정"
---

로그 파일 이름을 `.gitignore`에 적었는데도 Git의 변경 목록에 계속 보인다. 이런 경우에는 규칙의 오타를 찾기 전에 **이미 추적 중인 파일인지**부터 확인해야 한다.

`.gitignore`는 추적하지 않는 파일을 기본 추가 대상에서 제외하는 규칙이다. 이미 Git이 관리하는 파일을 자동으로 추적 해제하거나 디스크에서 삭제하지 않는다. 이 차이는 [Git 공식 gitignore 문서](https://git-scm.com/docs/gitignore)에 명시되어 있다.

## 같은 확장자라도 추적 상태에 따라 다르다

저장소에 `*.log` 규칙을 추가했다고 생각해 보자.

| 파일 | 규칙 추가 전 상태 | 규칙 추가 후 |
|---|---|---|
| `new.log` | 아직 추가하지 않음 | 기본 추가 대상에서 제외 |
| `tracked.log` | 이미 인덱스에 추가됨 | 계속 추적 중 |

인덱스는 다음 커밋에 담을 내용을 준비하는 영역이다. 파일을 `git add`로 인덱스에 올렸다면, 첫 커밋 전이라도 아래 실습에서는 추적하는 파일로 다룬다.

![같은 log 제외 규칙 아래에서 새 파일은 기본 추가 대상에서 제외되고 기존 tracked.log는 Git 추적 목록 안에 남는 비교](/assets/img/2026-12-06-gitignore-tracked-files-guide-tracking.png)
_제외 규칙을 바꾸는 일과 기존 추적 목록을 바꾸는 일은 서로 다른 작업이다._

## 기존 프로젝트 대신 새 임시 저장소에서 비교하기

Windows PowerShell과 설치된 Git을 사용한다. 다음 명령은 고유한 임시 폴더를 만들며 원격 저장소나 커밋 작성자 설정은 필요 없다.

```powershell
$lab = Join-Path ([IO.Path]::GetTempPath()) ('gitignore-demo-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $lab | Out-Null
Push-Location $lab
git init

Set-Content -LiteralPath tracked.log -Value 'tracked sample' -Encoding ASCII
git add -f -- tracked.log

Set-Content -LiteralPath new.log -Value 'new sample' -Encoding ASCII
Set-Content -LiteralPath keep.log -Value 'keep sample' -Encoding ASCII
Set-Content -LiteralPath .gitignore -Value @('*.log', '!keep.log') -Encoding ASCII
```

여기서 `-f`는 개인의 기존 제외 설정과 관계없이 실습 파일 하나를 먼저 추가하려고 사용했다. 평소에 제외 파일을 무조건 강제 추가하라는 의미는 아니다.

이제 임시 폴더 안에 있다. 이후 명령도 같은 PowerShell 창에서 실행하고, 비교를 마친 뒤 마지막의 `Pop-Location`으로 원래 위치로 돌아온다.

`.gitignore`의 두 줄은 모든 `.log` 파일을 제외하되 `keep.log`는 예외로 두는 규칙이다. 예외는 파일을 자동으로 스테이징하는 기능이 아니다.

## 먼저 추적 여부, 그다음 매칭 규칙 확인하기

어떤 파일이 인덱스에 있는지 확인한다.

```powershell
git ls-files -- tracked.log new.log keep.log
```

이 실습의 출력은 `tracked.log` 한 줄이다. 다음으로 새 파일에 적용된 제외 규칙을 확인한다.

```powershell
git check-ignore -v -- new.log
```

```text
.gitignore:1:*.log    new.log
```

출력은 규칙 파일, 줄 번호, 규칙, 검사한 경로를 보여 준다. 공백처럼 보이는 구분 문자는 탭일 수 있다.

이미 추적 중인 파일에 같은 명령을 실행하면 기본적으로 출력되지 않는다.

```powershell
git check-ignore -v -- tracked.log
```

추적 상태를 잠시 고려하지 않고 패턴만 검사하려면 다음처럼 실행한다.

```powershell
git check-ignore -v --no-index -- tracked.log
```

이때 `*.log`와 일치한다고 나와도 실제 추적이 해제된 것은 아니다. `--no-index`는 진단 방법을 바꾸는 옵션이다. 기본적으로 추적 파일을 출력하지 않는 동작과 옵션의 의미는 [git check-ignore 문서](https://git-scm.com/docs/git-check-ignore)에 설명되어 있다.

`-v`로 예외 파일을 검사하면 `!keep.log`처럼 느낌표 규칙이 출력될 수도 있다. 따라서 출력이 있다는 이유만으로 무조건 제외되었다고 판단하지 말고 매칭된 규칙을 읽는다.

## 로컬 파일을 남기고 특정 파일의 추적 해제하기

이 임시 저장소에서 `tracked.log`를 Git의 준비 영역에서만 빼 보자.

```powershell
git rm --cached -- tracked.log
Test-Path -LiteralPath tracked.log
git ls-files -- tracked.log
git check-ignore -v -- tracked.log
```

`Test-Path`는 `True`다. 파일은 디스크에 남아 있고, `git ls-files`에는 더 이상 나오지 않는다. 이제 추적하지 않는 파일이 되었으므로 `*.log` 제외 규칙을 확인할 수 있다.

`--cached`는 작업 폴더의 파일을 유지하고 인덱스에서만 제거한다. `--` 뒤에는 대상 경로를 적는다. 기본 `git rm`과의 차이는 [git rm 공식 문서](https://git-scm.com/docs/git-rm#Documentation/git-rm.txt---cached)를 참고할 수 있다.

실제 프로젝트에서 이미 커밋한 파일의 추적을 해제하면 다음 커밋에 삭제로 기록할 변경이 스테이징된다. 반면 이 실습은 커밋 전의 새 파일을 올렸다가 내린 것이므로 같은 삭제 표시를 기대하면 안 된다. 두 경우 모두 로컬 파일이 남는지는 직접 확인한다.

이미 커밋한 파일에 적용할 때는 대상 파일과 스테이징 내용을 확인하고, `.gitignore` 변경과 추적 해제 내용을 함께 검토한 뒤 커밋한다. 이 작업은 이전 커밋에 남아 있는 파일 내용을 지우지는 않는다.

## 결과를 확인하고 원래 폴더로 돌아오기

```powershell
git status --short --ignored
Get-Content -LiteralPath tracked.log
Pop-Location
```

이 실습에서는 `.gitignore`와 `keep.log`가 미추적 파일로, `new.log`와 `tracked.log`가 무시된 파일로 보인다. 짧은 상태 표시에서 `??`는 미추적, `!!`는 무시된 파일이다. `--ignored`를 붙였기 때문에 무시된 파일도 표시된다.

임시 폴더는 `$lab`에 기록되어 있다. 정리할 때는 해당 경로를 확인하고 그 실습 폴더만 처리한다.

## 규칙이 맞지 않을 때의 확인 순서

먼저 `git ls-files -- 경로`로 추적 여부를 확인한다. 추적 중이라면 제외 규칙을 고치는 것만으로 원하는 상태가 되지 않을 수 있다.

다음으로 `git check-ignore -v -- 경로`를 실행해 어떤 규칙 파일과 줄이 적용됐는지 확인한다. 추적 파일의 패턴만 조사할 때는 `--no-index`를 추가한다.

마지막으로 규칙의 위치와 경로를 확인한다. `.gitignore`가 어느 폴더에 있는지, 예외 규칙이나 더 하위의 `.gitignore`가 있는지에 따라 결과가 달라진다. 이름만 보고 추측하기보다 Git이 알려 주는 매칭 근거를 확인하면 수정할 지점을 좁힐 수 있다.
