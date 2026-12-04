---
title: "AI 코딩 에이전트의 훅(Hook)이란? 파일 편집 직후 자동 검사하기"
description: "AI 코딩 에이전트의 훅이 실행되는 시점과 역할을 살펴보고, Claude Code에서 편집 후 Git diff의 공백 오류를 검사하는 예제로 동작을 확인합니다."
date: 2026-12-04 09:24:16 +0900
categories: [Development, AI]
tags: [AI, Hook, Claude Code, Codex, Git, 자동화]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-04-ai-coding-agent-hooks-guide-handwritten-hero.webp
  alt: "AI 코딩 에이전트가 파일을 편집하면 편집 이벤트가 로컬 변경 검사를 실행하는 흐름"
---

AI 코딩 에이전트에게 “파일을 수정할 때마다 공백 오류를 확인해 줘”라고 부탁할 수 있다. 그런데 실제로 어떤 편집 뒤에 검사가 실행됐는지 알려면 응답이나 로그를 다시 살펴봐야 한다. 지원되는 편집 이벤트에 검사 명령을 연결해 두면, 에이전트가 따로 검사 명령을 선택하지 않아도 그 시점에 실행된다. 이 연결이 **훅(Hook)**이다.

## 훅은 언제 실행될까?

훅을 설정할 때는 **실행 시점**, **대상 도구**, **실행할 동작**을 정한다. 예를 들어 “편집 도구 실행 후”가 시점이고, `Edit`과 `Write`가 대상이며, `git diff --check`가 동작이다. 아래 이름은 Claude Code가 제공하는 이벤트의 예다. 설치한 도구와 버전에 따라 이벤트 이름, 입력 JSON, 결과 처리 방식이 달라진다.

| 이벤트 예 | 실행 시점 | 활용 사례 |
| --- | --- | --- |
| `PreToolUse` | 대상 도구를 실행하기 전 | 실행 조건을 사전에 확인 |
| `PostToolUse` | 대상 도구가 실행된 뒤 | 편집 이후 빠른 검사 실행 |
| `Stop` | 에이전트가 응답을 마치는 시점 | 마무리 점검을 할 기회로 활용 |

![같은 편집 작업에서 훅을 연결하면 편집 직후 검사 단계가 실행되는 비교](/assets/img/2026-12-04-ai-coding-agent-hooks-guide-edit-check.webp)

설정 파일에 연결된 훅은 도구가 이벤트를 발생시킬 때 실행된다. `AGENTS.md`나 `CLAUDE.md`는 작업 규칙을 전달하고, 스킬은 반복되는 작업 절차를 묶어 둔다. Git 훅은 커밋 같은 Git 작업을 기준으로 실행된다. 편집 직후 피드백은 에이전트 훅에, 저장소에 들어오는 변경의 공통 검증은 CI에 두면 각자가 실행되는 시점에 맞는 역할을 맡길 수 있다.

Claude Code에서는 [훅 레퍼런스](https://code.claude.com/docs/en/hooks)와 [Anthropic의 도구 실행 전 훅 예제](https://github.com/anthropics/claude-code/blob/main/examples/hooks/bash_command_validator_example.py)에서 설정 구조를 확인할 수 있다. Codex도 [PostToolUse 입력 스키마](https://github.com/openai/codex/blob/main/codex-rs/hooks/schema/generated/post-tool-use.command.input.schema.json)를 공개한다. 아래 Claude Code 설정을 Codex에 그대로 복사하면 도구 이름과 설정 형식이 맞지 않을 수 있다.

## Claude Code에서 편집 후 공백 검사 걸기

Git으로 관리되는 작업 디렉터리에서 Bash와 Git을 사용할 수 있다고 가정한다. 먼저 아래 파일을 `.claude/hooks/check-diff.sh`에 저장한다.

```bash
#!/usr/bin/env bash
set -u

if output=$(git -C "${CLAUDE_PROJECT_DIR:?Claude Code 프로젝트 경로가 필요합니다}" diff --check HEAD -- 2>&1); then
  exit 0
fi

printf 'Git 변경 검사에 실패했습니다. 아래 출력을 확인하세요.\n%s\n' "$output" >&2
exit 2
```

`git diff --check HEAD --`는 현재 커밋과 비교해 추적 파일에 추가된 줄의 공백 오류나 충돌 표시를 검사한다. Git에 처음 추가할 파일은 미추적 상태에서 검사 범위에 들어오지 않으며, 아직 첫 커밋이 없는 저장소에는 비교할 `HEAD`가 없다. 오류가 있으면 스크립트가 표준 오류로 검사 결과를 전달한다.

프로젝트의 `.claude/settings.json`에 아래 내용을 추가한다. 기존 설정이 있으면 `hooks.PostToolUse` 목록에 항목을 병합한다.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/hooks/check-diff.sh\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

`Edit|Write`는 두 편집 도구 중 하나에 매칭한다. Claude Code는 `PostToolUse` 명령 훅의 종료 코드 `2`와 표준 오류를 에이전트에 전달할 수 있다. 이미 수행된 편집은 남으므로 검사 결과를 보고 해당 줄을 고친다. 에이전트가 Bash 명령으로 직접 파일을 바꾼 경우에는 이 매처가 동작하지 않는다.

## 스크립트와 이벤트를 따로 확인하기

먼저 이미 커밋된 텍스트 파일이 있는 개인 테스트 저장소에서 아래 명령을 실행한다.

```bash
CLAUDE_PROJECT_DIR="$PWD" bash .claude/hooks/check-diff.sh
echo "$?"
```

깨끗한 변경에서는 `0`, 추적 중인 파일에 줄 끝 공백을 추가한 뒤에는 파일·줄 번호와 함께 `2`가 나오는지 확인한다. 그다음 Claude Code의 `/hooks`에서 등록된 훅을 확인하고, 실제로 `Edit`으로 테스트 파일을 바꿔 에이전트에 검사 결과가 돌아오는지 살펴본다. 이 예제는 별도 Git 저장소에서 스크립트의 통과, 공백 오류 검출, 수정 후 재통과를 확인했다. Claude Code 세션의 이벤트 호출 여부는 위 절차로 따로 확인한다.

검사 결과에 방금 수정한 파일이 아닌 다른 파일이 나오면 `git diff --check HEAD --`의 검사 범위를 먼저 확인한다. 이 명령은 해당 편집 한 건만 검사하는 대신 저장소의 추적 변경 전체를 검사한다. 저장소가 커지면 매 편집에 실행하는 검사는 짧게 유지하고, 전체 빌드나 테스트는 변경 묶음이나 CI에서 실행한다. 팀 저장소의 훅은 내 환경에서 명령을 실행하므로 외부에서 가져온 설정과 스크립트는 신뢰하기 전에 내용을 읽는다.
