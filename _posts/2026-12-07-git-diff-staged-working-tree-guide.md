---
title: "git diff와 git diff --staged 차이: 커밋할 내용과 현재 파일을 따로 확인하기"
description: "같은 파일을 수정하고 git add한 뒤 다시 수정하는 실습으로 HEAD·인덱스·작업 폴더를 비교합니다. MM 상태와 스테이징된 변경, 커밋 전 확인할 명령을 설명합니다."
date: 2026-12-07 17:24:02 +0900
categories: [Development, Git]
tags: [Git, diff, 스테이징, 버전관리, PowerShell, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-07-git-diff-staged-working-tree-guide-handwritten-hero.png
  alt: "마지막 커밋과 스테이징 내용, 현재 작업 파일을 나눠 비교하는 Git 변경 확인 과정"
---

파일을 바꾸고 `git add`까지 했는데 `git diff`에는 아무것도 나오지 않는다. 반대로 `git add`한 파일을 다시 수정하면 같은 파일이 변경 목록의 두 곳에 나타나기도 한다.

이럴 때는 변경이 사라졌다고 생각하기보다 **무엇과 무엇을 비교하는 명령인지** 확인해야 한다. Git에서 현재 파일의 내용과 다음 커밋에 준비된 내용은 다를 수 있다.

## 같은 파일을 세 위치에서 바라보기

일반적인 수정·커밋 흐름에서 세 위치를 구분하자.

| 위치 | 의미 |
|---|---|
| `HEAD` | 현재 체크아웃한 마지막 커밋 |
| 인덱스, 스테이징 영역 | 다음 커밋에 담으려고 준비한 내용 |
| 작업 폴더 | 지금 편집기나 디스크에서 보는 파일 |

`git add`는 실행한 시점의 내용을 인덱스에 반영한다. 이후 파일을 더 수정해도 그 내용이 자동으로 인덱스에 따라 들어가지는 않는다. 이 동작은 [Git add 공식 문서](https://git-scm.com/docs/git-add)에 설명되어 있다.

![HEAD의 version 1, 인덱스의 version 2, 작업 폴더의 version 3을 각각 다른 비교 명령으로 확인하는 장면](/assets/img/2026-12-07-git-diff-staged-working-tree-guide-comparisons.png)
_인덱스를 사이에 두고 왼쪽을 비교하는지, 오른쪽을 비교하는지에 따라 출력이 달라진다._

## 두 diff 명령의 비교 대상

| 명령 | 비교 |
|---|---|
| `git diff` | 인덱스 → 작업 폴더 |
| `git diff --staged` | `HEAD` → 인덱스 |
| `git diff HEAD` | `HEAD` → 작업 폴더 |

표의 화살표는 이전·이후 비교 방향이다. 파일을 이동하거나 스테이징하는 동작을 뜻하지 않는다. `--staged`와 `--cached`는 같은 비교를 요청하는 이름이다. 아래 실습은 첫 커밋이 이미 있고 병합 충돌이 없는 저장소를 기준으로 한다. 상세 비교 형식은 [Git diff 공식 문서](https://git-scm.com/docs/git-diff)를 참고할 수 있다.

## 새 임시 저장소에서 기준 커밋 만들기

Windows PowerShell과 설치된 Git을 사용한다. 기존 프로젝트 대신 새 임시 폴더를 만들고, 한 줄짜리 파일을 첫 커밋으로 기록한다.

```powershell
$lab = Join-Path ([IO.Path]::GetTempPath()) ('git-diff-demo-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $lab | Out-Null
Push-Location $lab
git init

Set-Content -LiteralPath note.txt -Value 'version=1' -Encoding ASCII
git add -- note.txt
git -c user.name=Example -c user.email=example@example.com -c commit.gpgsign=false commit -m 'Create initial note'
```

`-c` 설정은 그 명령에만 적용된다. 개인의 전역 작성자 정보를 바꾸지 않고 임시 실습 커밋을 만들기 위한 예시다. 원격 저장소로 보내지는 않는다.

이제 같은 창에서 다음 절차를 이어 간다. 실습을 마치면 마지막의 `Pop-Location`으로 원래 폴더로 돌아온다.

## 수정하고 add하면 기본 diff가 비는 이유

내용을 2로 바꾸고 인덱스에 올린다.

```powershell
Set-Content -LiteralPath note.txt -Value 'version=2' -Encoding ASCII
git add -- note.txt

git --no-pager diff -- note.txt
git --no-pager diff --staged -- note.txt
```

첫 번째 비교에는 내용이 나오지 않는다. 인덱스와 작업 파일이 모두 `version=2`이기 때문이다. 두 번째 비교에는 다음 핵심 변경이 나타난다.

```diff
-version=1
+version=2
```

`git diff`가 비어 있어도 커밋할 변경이 없다는 뜻은 아니다. 어떤 두 상태가 같은지 알려 주는 결과다. `--no-pager`는 결과를 별도 페이지 보기 프로그램으로 열지 않고 출력하기 위한 옵션이다.

## add한 뒤 파일을 다시 수정하면

이번에는 3으로 바꾸되 아직 `git add`하지 않는다.

```powershell
Set-Content -LiteralPath note.txt -Value 'version=3' -Encoding ASCII
git status --short
git --no-pager diff -- note.txt
git --no-pager diff --staged -- note.txt
```

상태에는 `MM note.txt`가 나타난다. 이 일반 수정 상황에서 첫 번째 `M`은 인덱스가 마지막 커밋과 다르다는 뜻이고, 두 번째 `M`은 작업 파일이 인덱스와 다르다는 뜻이다. 상태 문자의 자세한 구분은 [Git status 공식 문서](https://git-scm.com/docs/git-status#_short_format)에 정리되어 있다.

이제 기본 diff에는 2에서 3으로 바뀐 내용이 나온다.

```diff
-version=2
+version=3
```

스테이징 diff에는 여전히 1에서 2로 바뀐 내용이 나온다. 같은 파일에 대해 **이미 준비한 수정과 아직 준비하지 않은 수정이 동시에 존재**하는 상태다.

일반적인 `git commit -m '메시지'`라면 준비한 인덱스 내용을 커밋한다. 이 예에서 `version=3`까지 담고 싶으면 먼저 다시 `git add -- note.txt`를 실행하고 스테이징 diff를 확인해야 한다. `commit -a`나 경로를 직접 지정하는 커밋처럼 다른 선택 방식과 섞어 생각하지 않는다.

## 전체 비교 하나로 커밋 검토를 대신하지 않기

```powershell
git --no-pager diff HEAD -- note.txt
```

이 시점에는 마지막 커밋의 1과 현재 작업 파일의 3을 비교한다. 중간에 준비한 2가 무엇인지 따로 보여 주는 결과는 아니다.

가령 인덱스가 2인 상태에서 작업 파일만 다시 1로 되돌렸다면 `git diff HEAD`는 비어 있을 수 있다. 그래도 인덱스에는 1에서 2로 바뀐 내용이 남는다. 따라서 커밋 검토에는 스테이징 비교가 필요하다.

새로 만든 미추적 파일도 기본 diff의 출력만으로 빠짐없이 확인할 수 없다. `git status --short`로 파일 목록부터 확인한다. 파일이 제외 규칙 때문에 보이지 않는 상황은 [.gitignore와 추적 상태 구분하기](/posts/gitignore-tracked-files-guide/)에서 이어서 비교할 수 있다.

## 커밋 전 확인할 세 가지

먼저 `git status --short`로 어떤 파일이 어느 상태인지 살펴본다. 다음으로 `git diff --staged`에서 실제 커밋할 내용을 읽고, 마지막으로 `git diff`에서 아직 남겨 둔 작업이 무엇인지 확인한다.

파일 하나만 더 담을 의도라면 그 경로를 지정해 `git add`한다. 이번에 담지 않을 다른 파일까지 함께 올리지 않도록 범위를 명확히 한다. `git diff --staged --stat`은 파일별 변경량을 빠르게 훑는 데 도움이 되지만 본문 변경 검토를 대신하지는 않는다.

실습을 마치면 원래 위치로 돌아온다.

```powershell
Pop-Location
```

임시 저장소 위치는 `$lab`에 남아 있다. 이 글의 명령은 수정 내용을 지우거나 스테이징을 초기화하지 않으므로, 비교 결과가 다르면 세 위치에 어떤 내용이 있는지부터 다시 살펴보면 된다.
