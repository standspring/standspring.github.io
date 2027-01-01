# StandSpring 저장소 프로필

이 사용자의 기존 블로그를 대상으로 할 때 읽는다. 다음은 확인된 기본값이며, 실행할 때 현재 저장소·remote·워크플로를 다시 대조한다.

- 작업 위치: 실행 중인 환경에서 체크아웃된 블로그 저장소 루트. 로컬과 Cloud의 절대 경로는 서로 다르므로 고정하지 않는다.
- 저장소 확인: `git rev-parse --show-toplevel`, `git remote -v`와 루트의 `_config.yml`, `_posts/`, `.github/workflows/pages-deploy.yml`을 대조한다.
- Git remote: `https://github.com/standspring/standspring.github.io.git`
- 배포 브랜치: `main`
- 공개 도메인: `https://standspring.github.io`
- 테마: Jekyll + Chirpy, 한국어, `Asia/Seoul`
- 워크플로: `.github/workflows/pages-deploy.yml`, 이름 `Build and Deploy`

상위 작업 공간에도 별도의 `.git`이 있을 수 있다. 글과 배포 커밋은 확인한 **블로그 저장소**에서 수행한다. 개인 전역 스킬·지침 파일을 글과 함께 공개하지 않는다. 이 저장소의 공유 스킬은 이미 버전 관리되므로, 별도 스킬 수정 요청이 없는 글 작성에서는 변경하지 않는다.

## 파일 구성

- 글: `_posts/YYYY-MM-DD-slug.md`
- 본문·대표 그림: `assets/img/YYYY-MM-DD-slug-purpose.png`
- 도식 원본: 같은 이름의 `.svg`를 필요할 때 보관
- 실행 예제: `assets/code/<slug>/` 또는 기존 다운로드 규칙
- 대표 이미지 프롬프트: `tools/imagegen/YYYY-MM-DD-slug-handwritten-prompt.txt`
- 정적 빌드 결과: `_site/` — 커밋하지 않음

원하는 제목과 도입부의 길이에 따라 front matter를 작성한다. 예:

```yaml
---
title: "주제와 구체적인 사용 목적이 드러나는 제목"
description: "대상 독자가 이 글에서 해결할 문제와 배울 내용을 설명한다."
date: 2026-11-09 14:35:27 +0900
categories: [Development, Network]
tags: [주제에맞는태그]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-11-09-topic-handwritten-hero.png
  alt: "그림이 설명하는 내용을 구체적으로 표현"
---
```

날짜·카테고리·파일명을 새 주제에 맞춰 바꾼다. 위 `date`는 형식 예시이므로 복사하지 않고, 도구로 확인한 한국 시간(`Asia/Seoul`) 기준 실제 작성 시각으로 바꾼다. 본문에 제목 H1을 다시 넣지 않는다.

## 빌드와 이미지 표시

Cloud의 Bash 등 POSIX 셸에서 production 빌드:

```sh
JEKYLL_ENV=production bundle exec jekyll build
```

PowerShell에서 production 빌드:

```powershell
$env:JEKYLL_ENV = 'production'
bundle exec jekyll build
```

- Ruby·Bundler 버전과 의존성은 저장소 `Gemfile`과 배포 워크플로를 따른다. Cloud 준비 여부와 설치 절차는 [클라우드 실행 안내](cloud.md)를 참고한다.
- `assets/css/jekyll-theme-chirpy.scss`에 상세 화면 대표 이미지의 원본 비율을 유지하는 보정이 이미 있다. 새 글에도 적용되는지 확인하고 불필요하게 다시 수정하지 않는다.
- Chirpy의 기본 `.preview-img`는 `40 / 21`과 `object-fit: cover`를 사용한다. 현재 상세 화면 보정은 `article > header .preview-img`와 그 내부 `img`에 한정되어 있다.
- 기존 태그 대소문자·아이콘 경로 중복 경고가 있을 수 있다. 빌드 종료 코드와 새 글의 산출물을 확인하고, 경고와 실패를 구분한다.
- 기본 공개 주소는 `/posts/<slug>/`지만 실제 빌드 HTML의 canonical·permalink로 확인한다.
- 예제 셸 파일은 `.gitattributes`의 `*.sh text eol=lf` 규칙을 따른다.

## 표현 참고

기존 글의 구조와 그림 스타일을 참고할 때:

- `_posts/2026-11-08-wake-on-lan-setup-guide.md`
- `_posts/2026-11-09-synology-nas-wol-quickconnect-guide.md`

이 글들의 장비·명령·날짜·성공 여부를 새 주제에 그대로 옮기지 않는다.
