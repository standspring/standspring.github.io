# 글 완성 후 만드는 손그림 대표 이미지

본문과 본문 그림이 완성되었을 때만 이 단계를 실행한다. 주제를 미리 추측해 만든 그림에 맞춰 글을 바꾸지 않는다.

## 도구와 저장

- 현재 대화에 `imagegen` 스킬이 제공되면 읽고, 내장 이미지 생성 도구(`image_gen` 등)로 새 이미지 한 장을 만든다. 이미지 도구가 직접 제공되면 별도 `imagegen`·`hand-written`·`handwritten` 스킬 설치 없이도 이 지침을 따른다. 스킬 파일만으로 이미지 도구가 생기지는 않는다.
- 새 이미지 생성에는 이전 그림을 편집 대상으로 지정하지 않는다. 이전 그림을 스타일 참고로 사용할 때는 참고 역할과 보존할 내용의 범위를 명시한다.
- 내장 이미지 생성 도구가 없거나 구독 사용량 한도로 실행할 수 없으면 원인을 알리고 이미지 생성 단계가 남았음을 표시한다. 별도 유료 API·CLI로 전환하거나 API 키 등록을 요구하지 않는다. 손그림 PNG를 만든 것처럼 SVG로 대신하지 않는다. 필수 이미지가 빠진 상태에서 완성된 글로 공개 배포하지 않는다.
- 생성 도구의 경로 안내를 따라 결과를 프로젝트에 고유 파일명으로 복사한다. 원본·다른 글의 자산은 덮어쓰지 않는다.
- 이미지 생성 프롬프트를 프로젝트의 기존 프롬프트 보관 위치에 저장한다. 프롬프트에는 사적인 장비 식별자나 계정 정보를 넣지 않는다.

## 기본 스타일

사용자가 다른 스타일을 요청하지 않았다면 다음 분위기를 사용한다.

- 따뜻한 미색 종이와 약한 종이 질감.
- 검은 펜으로 손으로 그린 듯한 선과 한글 손글씨.
- 청록 마커와 부드러운 노란 형광펜 강조.
- 글의 핵심 대상·단계·관계를 보여 주는 단순한 장면.
- 짧은 제목, 적은 수의 레이블, 충분한 여백.
- 가로형 구도. 설명이 길면 3:2 정도가 유용하지만 비율은 내용과 실제 사이트 표시 조건에 맞춘다.

명령어·IP·MAC·긴 문단·빽빽한 표를 대표 그림 안에 넣기보다 본문에 둔다. 실제로 캡처하지 않은 UI를 진짜 화면처럼 만들지 않는다.

## 프롬프트 골격

아래 골격을 완성된 글의 내용으로 채운다. 고정 문구를 그대로 출력할 필요는 없다.

```text
Use case: infographic-diagram or illustration-story.
Asset type: one landscape hero illustration for a Korean technical blog.
Primary request: Summarize the finished article's key idea and practical flow.
Style: warm handwritten sketchnote on off-white textured paper;
black fineliner, teal marker, restrained yellow highlighter, readable Korean.
Title (verbatim): choose a short Korean title from the completed article.
Main visual: identify the actual actors and their roles; show only supported relationships.
Labels (verbatim): choose a few short, accurate labels.
Constraints: correct Korean, complete margins, no secrets, no watermark,
no fake screenshots, no unsupported causal arrows or success claims.
```

특정 네트워크·장비 구성을 매번의 필수 요소로 삼지 않는다. 글이 프로그래밍·금융·여행 등 다른 주제라면 그 주제를 표현하는 시각 구성을 선택한다.

## 확인하고 글 상단에 연결

1. 생성 결과를 직접 보고 한글, 제목, 핵심 관계, 잘림, 잘못 추가된 요소를 확인한다.
2. 수정이 필요하면 문제를 구체적으로 지정해 한 번씩 개선한다. 실패를 해결하려고 비슷한 이미지를 무제한 생성하지 않는다.
3. 프로젝트에 PNG 등 적절한 형식으로 보관한다.
4. Jekyll front matter의 `image.path`와 의미 있는 `image.alt`에 연결한다. 테마가 이미 상단에 표시하면 같은 그림을 본문 시작에 또 넣지 않는다.
5. 본문·캡션·alt에는 AI 생성 여부나 손그림 스타일, 직접 제작 여부, 실제 캡처가 아니라는 관례적 안내를 넣지 않는다. 그림의 내용만 설명한다. 이미지 생성 방식과 프롬프트는 작업 결과 보고나 별도 파일에 기록한다.
6. 게시물 상세 화면에서 전체 그림이 원본 비율로 보이는지 확인한다. 생성된 그림을 클릭해야만 읽을 수 있도록 고정 높이로 자르지 않는다.

완료 보고에는 이미지 경로와 사용한 생성 방식, 필요하면 저장한 프롬프트 링크를 포함한다.
