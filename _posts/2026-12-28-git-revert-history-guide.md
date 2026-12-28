---
title: "Git revert 사용법: 기존 기록을 남기고 과거 커밋 되돌리기"
description: "임시 Git 저장소에서 과거 커밋 B만 되돌리고 이후 C의 변경을 유지하는 예제를 실행하며, 새 커밋 생성과 충돌 시 처리 절차를 설명합니다."
date: 2026-12-28 17:25:21 +0900
categories: [Development, Git]
tags: [git, revert, commit, version-control]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-28-git-revert-history-guide-handwritten-hero.png
  alt: "A·B·C 뒤에 B의 변경을 되돌리는 D가 추가되고 기존 커밋은 기록에 남음"
---

이미 공유한 커밋에서 잘못된 변경을 발견했지만, 그 뒤에 들어온 다른 작업은 유지하고 싶을 때가 있습니다. 이때 `git revert`는 지정한 커밋의 변경을 반대로 적용하고 **그 결과를 새 커밋으로 기록**합니다.

예를 들어 기록이 `A → B → C`라면 B를 되돌린 뒤에는 `A → B → C → D`가 됩니다. B가 기록에서 없어지는 것이 아니라, D에 되돌린 내용이 담깁니다. 기본 동작은 [git-revert 공식 문서](https://git-scm.com/docs/git-revert)에 설명되어 있습니다.

## 특정 커밋의 변경과 저장소 전체 상태는 다르다

실습에서는 두 파일을 별도로 수정하는 일반 커밋 세 개를 만듭니다. A·B·C는 설명용 이름이며 실제로는 각 커밋에 고유 SHA가 붙습니다.

| 커밋 | 변경 |
| --- | --- |
| A: Base files | `app.txt`에 `mode=base`, `notes.txt`에 `start` 저장 |
| B: Enable experimental mode | `app.txt`만 `mode=experimental`로 변경 |
| C: Keep later note | `notes.txt`만 `keep later note`로 변경 |

C까지 완료한 상태에서 B를 되돌리면 `app.txt`는 `mode=base`가 됩니다. C가 별도 파일에 남긴 `notes.txt`의 변경은 유지됩니다.

![B를 되돌리면 app.txt의 모드만 base로 돌아오고 C가 수정한 notes.txt는 유지됨](/assets/img/2026-12-28-git-revert-history-guide-file-changes.png)
_이 예제에서는 B와 C가 서로 다른 파일을 수정하므로 B의 변경을 충돌 없이 되돌릴 수 있습니다._

결과를 A 시점의 저장소 전체와 비교하면 다릅니다. A에는 없던 C의 메모가 남아 있기 때문입니다. `revert`할 대상을 고를 때는 커밋 날짜뿐 아니라 그 커밋이 바꾼 내용도 확인해야 합니다.

## 임시 저장소에서 직접 실행하기

[실행 파일 다운로드](/assets/code/git-revert-history-guide/revert_demo.py)를 저장한 뒤 실행합니다. Python 3.8 이상과 Git 2.28 이상이 필요하며, `git` 명령을 실행할 수 있어야 합니다.

```console
python revert_demo.py
```

프로그램은 운영체제 임시 폴더 아래 새 저장소를 만들어 A·B·C와 되돌리기 커밋을 생성한 뒤 해당 임시 폴더를 정리합니다. Git 작성자와 서명·훅 설정은 이 임시 저장소에만 적용하고, 전역 설정은 변경하지 않습니다. 원격 저장소에 연결하거나 push하지 않습니다.

실행 결과는 다음과 같습니다. 커밋 SHA는 실행마다 달라질 수 있어 파일 값·커밋 수·제목으로 결과를 표시했습니다.

```text
before_app mode=experimental
before_notes keep later note
before_commits 3
after_app mode=base
after_notes keep later note
after_commits 4
original_still_in_history True
clean True
history
- Revert "Enable experimental mode"
- Keep later note
- Enable experimental mode
- Base files
```

`original_still_in_history True`는 B가 새 HEAD의 조상으로 남아 있다는 뜻입니다. `clean True`는 되돌리기 커밋까지 생성한 뒤 작업 트리와 스테이징 영역에 변경이 없다는 뜻입니다. 아래 `history`는 최신 커밋부터 보여 줍니다.

## 실제 저장소에서는 대상을 확인한 뒤 실행하기

다음 명령은 사용 중인 저장소에서 수행할 수 있는 절차입니다. 우선 현재 변경 상태와 최근 기록을 확인합니다.

```console
git status --short
git log --oneline -5
```

기존 작업이 남아 있다면 먼저 내용을 확인해 보존하고, 작업 트리를 정리한 뒤 진행합니다. 그다음 되돌릴 커밋의 SHA를 골라 변경 내용을 살펴봅니다. 아래의 `TARGET_COMMIT_SHA`는 실제 SHA로 바꿔야 하는 자리표시자입니다.

```console
git show --stat TARGET_COMMIT_SHA
git show TARGET_COMMIT_SHA
```

`git show`로 커밋과 그 변경을 확인하는 방법은 [공식 문서](https://git-scm.com/docs/git-show)에 정리되어 있습니다. 예제처럼 B만 되돌리려면 최신 C의 SHA가 아니라 B의 SHA를 지정해야 합니다.

```console
git revert --no-edit TARGET_COMMIT_SHA
```

`--no-edit`은 커밋 메시지 편집기를 열지 않고 기본 되돌리기 메시지를 사용합니다. 기본 방식에서는 되돌린 변경을 담은 커밋도 함께 생성됩니다. 완료한 뒤에는 새 커밋과 현재 상태를 확인합니다.

```console
git log --oneline -4
git show --stat HEAD
git show HEAD
git status --short
```

커밋이 생겼다는 사실과 애플리케이션이 정상 동작한다는 사실은 별개입니다. 되돌린 코드에 맞는 테스트도 실행한 뒤 공유하면 됩니다. 원격 반영이 필요한 프로젝트에서는 새 커밋을 기존 협업 절차에 따라 전달합니다.

## 이후 변경과 겹치면 충돌할 수 있다

실습의 C는 `notes.txt`만 고쳤지만, 실제로 C가 B와 같은 줄을 다시 수정했다면 자동으로 되돌리지 못할 수 있습니다. 이 경우 `git status`로 충돌 파일을 확인하고, 원하는 최종 내용을 결정해 편집한 뒤 해결한 파일만 스테이징합니다.

```console
git status
git add -- PATH_TO_RESOLVED_FILE
git revert --continue
```

`PATH_TO_RESOLVED_FILE`은 해결한 파일 경로로 바꿉니다. 진행 중인 되돌리기 작업을 취소하고 시작 전 상태로 돌아가려면 다음 명령을 사용합니다.

```console
git revert --abort
```

`--continue`와 `--abort`는 [git-revert의 작업 제어 문서](https://git-scm.com/docs/git-revert#_sequencer_subcommands)에 나와 있습니다. 이 글의 실습은 부모가 하나인 일반 커밋을 대상으로 합니다. 병합 커밋은 어느 부모를 기준으로 되돌릴지와 이후 병합에 미칠 영향까지 검토해야 하므로 같은 명령을 그대로 적용하지 않습니다.

되돌리기 뒤에는 원래 커밋이 기록에 남는지와 실제 파일 내용이 원하는 상태인지를 함께 확인하세요. 커밋 전의 파일 변경을 복원하거나 스테이징만 취소하는 작업은 [git restore와 git restore --staged 예제](/posts/git-restore-staged-guide/)에서 구분해서 볼 수 있습니다.
