---
title: "git restore와 --staged 차이: 파일 수정과 스테이징을 따로 되돌리기"
description: "HEAD·인덱스·작업 파일이 각각 v1·v2·v3인 예제로 git restore의 네 가지 결과를 비교합니다. 스테이징 취소, 파일 복원, --source=HEAD의 차이와 실행 전 확인할 diff를 설명합니다."
date: 2026-12-16 17:23:55 +0900
categories: [Development, Git]
tags: [Git, restore, 스테이징, 버전관리, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-16-git-restore-staged-guide-handwritten-hero.png
  alt: "커밋할 목록에서 파일을 빼는 작업과 현재 파일 내용을 복원하는 작업을 구분하는 Git restore 안내"
---

실수로 `git add`한 파일을 커밋 대상에서 빼고 싶다. 이때 `git restore note.txt`를 실행하면 될까? 이 명령은 스테이징 취소가 아니라 **작업 파일의 내용을 인덱스에 맞춰 복원**한다. 추가로 편집한 내용이 사라질 수 있다.

`git restore`를 사용할 때는 **어느 내용을 기준으로, 어디를 바꿀지** 두 가지를 정해야 한다. 기존 [git diff와 --staged 비교 글](/posts/git-diff-staged-working-tree-guide/)에서 확인한 세 위치를 바탕으로, 같은 시작 상태에서 복원 결과를 비교해 보자.

## 실험의 시작 상태: v1, v2, v3

충돌이 없는 일반 파일 `note.txt`를 다음 순서로 바꿨다고 하자.

1. `v1`을 저장하고 커밋한다.
2. 파일을 `v2`로 바꾼 뒤 `git add -- note.txt`를 실행한다.
3. 파일을 다시 `v3`로 바꾸고, 이번에는 add하지 않는다.

| 위치 | note.txt 내용 | 의미 |
| --- | --- | --- |
| `HEAD` | `v1` | 현재 커밋에 저장된 내용 |
| 인덱스 | `v2` | 다음 커밋에 준비된 내용 |
| 작업 파일 | `v3` | 지금 디스크에서 편집한 내용 |

인덱스는 파일 이름만 모아 둔 목록이 아니다. `git add` 시점의 파일 내용이 준비되어 있으므로, 현재 편집 내용과 다를 수 있다. 세 위치의 관계는 [Pro Git의 Three Trees 설명](https://git-scm.com/book/en/v2/Git-Tools-Reset-Demystified)에 정리되어 있다.

```shell
git status --short -- note.txt
# MM note.txt

git show HEAD:note.txt
# v1

git show :note.txt
# v2
```

충돌이 없는 추적 파일에서 상태의 첫 칸은 HEAD와 인덱스 사이, 둘째 칸은 인덱스와 작업 파일 사이의 변경을 나타낸다. 여기서는 둘 다 달라서 `MM`이다. [git status 출력 형식](https://git-scm.com/docs/git-status#_short_format)

**아래 네 실험은 각각 v1·v2·v3 상태에서 따로 시작한다. 명령을 위에서부터 연달아 실행한 결과가 아니다.** 글 끝의 다운로드 예제는 임시 저장소 네 개를 따로 만들어 이 조건을 맞춘다.

## 스테이징만 취소하려면 --staged

```shell
git restore --staged -- note.txt
```

실험 결과는 `HEAD=v1, 인덱스=v1, 작업 파일=v3`이다. 파일의 현재 편집 내용은 그대로 남고, 커밋에 준비했던 v2가 인덱스에서 v1로 바뀐다. 상태는 첫 칸이 공백인 ` M note.txt`가 된다.

원하는 것이 “이번 커밋에서는 빼고 나중에 다시 검토하기”라면 이 방식이 맞다. 다만 부분 스테이징해 둔 구분도 해당 파일에서 풀리므로, 나중에 필요한 부분을 다시 add해야 한다.

![같은 v1·v2·v3 시작 상태에서 --staged는 인덱스를 v1로 바꾸고 기본 restore는 작업 파일을 v2로 바꾸는 비교](/assets/img/2026-12-16-git-restore-staged-guide-targets.png)
_왼쪽은 커밋할 내용을 바꾸고, 오른쪽은 현재 파일을 바꾼다. 두 결과는 각각 같은 시작 상태에서 얻은 것이다._

## 옵션 없는 restore는 인덱스로 파일을 복원한다

```shell
git restore -- note.txt
```

같은 시작 상태에서 실행하면 `HEAD=v1, 인덱스=v2, 작업 파일=v2`가 된다. **작업 파일은 마지막 커밋의 v1이 아니라 스테이징해 둔 v2가 된다.** add 이후의 편집인 v3는 덮어써진다. 상태는 둘째 칸이 공백인 `M  note.txt`다.

기본 복원 대상은 작업 트리이고, 기본 원본은 인덱스다. 반대로 `--staged`가 있으면 기본 원본이 HEAD로 바뀐다. [git restore 기본 동작](https://git-scm.com/docs/git-restore#_description)

## 마지막 커밋을 원본으로 지정하면

```shell
git restore --source=HEAD -- note.txt
```

이 실험에서는 `HEAD=v1, 인덱스=v2, 작업 파일=v1`이다. 원본만 HEAD로 지정했으므로 인덱스의 v2는 유지된다. 작업 파일이 v1로 돌아와도 `git status`는 `MM note.txt`를 표시한다. **파일이 HEAD와 같다는 것만으로 스테이징까지 깨끗해지는 것은 아니다.**

인덱스와 작업 파일 모두를 HEAD로 맞추려면 두 대상을 명시한다.

```shell
git restore --source=HEAD --staged --worktree -- note.txt
```

결과는 세 위치 모두 v1이며, 이 파일의 상태 출력은 비어 있다. v2와 v3 편집 내용을 모두 버리는 선택이므로 보관할 내용이 없는지 먼저 확인한다. 원본과 복원 대상 옵션은 [git restore 옵션 문서](https://git-scm.com/docs/git-restore#_options)를 참고하자.

## 네 결과를 한 번에 비교하기

아래 표에서 HEAD는 모두 v1이다. 이 명령들은 해당 경로의 내용을 복원하며, 실험 중 커밋 SHA는 바뀌지 않는다.

| 같은 시작 상태에서 실행한 명령 | 인덱스 | 작업 파일 | `status --short`의 두 칸 |
| --- | --- | --- | --- |
| `git restore --staged -- note.txt` | v1 | v3 | ` M` |
| `git restore -- note.txt` | v2 | v2 | `M ` |
| `git restore --source=HEAD -- note.txt` | v2 | v1 | `MM` |
| `git restore --source=HEAD --staged --worktree -- note.txt` | v1 | v1 | 출력 없음 |

[실행 예제 다운로드](/assets/code/git-restore-staged-guide/restore_demo.py)를 저장하고 실행하면 같은 비교를 재현할 수 있다. Git 2.23 이상과 Python 3.10 이상이 필요하다. Git 실행 파일은 PATH에 있어야 한다.

```powershell
git --version
python restore_demo.py
```

예제는 시스템 임시 폴더 아래에 독립된 Git 저장소를 만들고, 각 경우의 내용·상태·HEAD 보존을 검사한다. 원격 저장소를 연결하거나 push하지 않는다. 사용자 이름 등은 Git 명령의 일회성 옵션으로만 지정한다.

```text
--staged: HEAD=v1, index=v1, worktree=v3, status=' M note.txt'
default: HEAD=v1, index=v2, worktree=v2, status='M  note.txt'
--source=HEAD: HEAD=v1, index=v2, worktree=v1, status='MM note.txt'
both: HEAD=v1, index=v1, worktree=v1, status=''
```

## 실제 파일을 복원하기 전에 확인할 것

먼저 대상 파일의 두 diff를 본다.

```shell
git diff -- note.txt
git diff --staged -- note.txt
```

첫 번째는 인덱스와 작업 파일의 차이, 두 번째는 HEAD와 인덱스의 차이다. 위 시작 상태라면 각각 v2→v3, v1→v2를 보여 준다. [git diff 공식 문서](https://git-scm.com/docs/git-diff#_description)

작업 파일을 덮어쓰는 복원은 미커밋 편집 내용을 없앨 수 있다. 남겨야 할 내용은 먼저 별도 복사나 적절한 커밋 등으로 보관한다. 그런 다음 `note.txt`를 실제 대상 경로로 바꾸고, 한 파일부터 처리하자. 경로 앞의 `--`는 옵션과 경로를 구분한다.

이 글의 실험은 이미 커밋된 일반 파일의 수정 상태를 대상으로 한다. 신규 파일 추가, 삭제, 병합 충돌은 상태와 복원 결과가 다를 수 있다. 특히 **스테이징을 취소하려는 것인지, 디스크의 편집 내용을 버리려는 것인지** 먼저 정하면 두 명령을 혼동할 일이 줄어든다.
