---
title: "ChatGPT 모델별 특성 비교 | Instant·Thinking·Pro와 Astra·Sol·Terra·Luna"
description: "ChatGPT 일반 채팅의 Instant·Thinking·Pro가 어떤 질문에 맞는지, Work·Codex의 Astra·Sol·Terra·Luna가 어떤 작업에 강한지 예시로 비교합니다."
date: 2026-12-06 11:46:37 +0900
categories: [Development, AI]
tags: [ChatGPT, GPT-6.2, Codex, ChatGPT Work, 모델비교]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-06-chatgpt-model-comparison-handwritten-hero.png
  alt: "Astra, Sol, Terra, Luna의 작업 특성을 매듭, 코드, 눈, 체크리스트로 표현한 모델 카드"
---

용어를 짧게 설명받을 때는 **Instant**, 여러 조건을 비교하며 답을 구할 때는 **Thinking**이 잘 맞는다. Work·Codex에서 직접 파일을 고치고 테스트까지 맡기려면 **GPT-6.2 Sol**, 여러 시스템을 살피며 원인을 좁혀야 한다면 **GPT-6.2 Astra**가 좋은 출발점이다. 화면을 읽는 일이 중심이라면 **GPT-6.1 Terra**, 형식이 정해진 반복 처리라면 **GPT-6 Luna**도 살펴볼 만하다. [OpenAI 일반 채팅 모델 안내](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt) · [ChatGPT Learn 모델 선택 가이드](https://learn.chatgpt.com/docs/model-selection)

## 일반 채팅의 Instant, Thinking, Pro

일반 채팅에서 GPT-6.2가 표시되는 계정의 **Latest**는 Instant와 Thinking에 GPT-6.2를 사용한다. 이전 선택기에서 **GPT-6**을 선택하면 이 옵션들은 GPT-6 Sol이 담당한다. **GPT-6 Pro**는 GPT-6 Astra 기반의 별도 선택지다. 사용 가능한 모델과 추론 수준은 계정에 표시되는 메뉴에서 확인할 수 있다. 2026년 12월 6일 OpenAI 공식 문서 기준이다. [OpenAI 일반 채팅 모델 선택 안내](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt)

| 선택지 | 잘 맞는 질문 | 예시 |
| --- | --- | --- |
| **Instant** | 답변 범위가 분명하고 빠르게 확인할 수 있는 질문 | “이 문장을 자연스러운 한국어로 바꿔줘.” |
| **Thinking** | 여러 단계로 풀거나 조건을 하나씩 검토해야 하는 문제 | “두 설계안의 전제와 장단점을 비교하고, 조건이 바뀌면 결론이 어떻게 달라지는지 알려줘.” |
| **GPT-6 Pro** | 서로 다른 자료를 대조하고 복잡한 제약이나 반례까지 검토할 문제 | “세 문서의 주장이 충돌하는 부분을 찾아 근거를 대조하고, 결론이 성립하는 조건을 정리해 줘.” |

Thinking의 **Medium**은 기본 추론, **High**는 더 깊은 검토에 쓰인다. **Extra High**는 제공되는 경우 선택할 수 있는 더 높은 Thinking 단계다. Free·Go의 일반 채팅과 **Think**는 GPT-5.6 Luna가 담당한다. 아래 Work·Codex 표에서 다루는 Luna는 **GPT-6 Luna**다. [OpenAI 일반 채팅 추론 수준 안내](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt)

## Work·Codex의 Astra, Sol, Terra, Luna

Work·Codex의 모델 선택 화면에서는 Astra와 Sol 등 구체적인 모델 이름을 고를 수 있다. OpenAI는 대부분의 작업에서 Sol을 출발점으로 제시하고, 설계 판단이나 여러 단계의 검증이 필요한 경우 Astra를 제시한다. Terra는 화면이나 차트를 이해하는 작업에, Luna는 범위가 명확한 반복 작업에 잘 맞는다. [ChatGPT Learn Work·Codex 모델 안내](https://learn.chatgpt.com/docs/models) · [ChatGPT Learn 모델 선택 가이드](https://learn.chatgpt.com/docs/model-selection)

| 모델 | 강점 | 잘 맞는 작업 |
| --- | --- | --- |
| **GPT-6.2 Astra** | 여러 자료와 제약을 연결해 원인을 추론하고 검증 계획 세우기 | 서비스 여러 개에 걸친 오류 조사, 설계 대안과 실패 가능성 검토 |
| **GPT-6.2 Sol** | 일상적인 코딩과 문서 작성, 중간에 확인과 수정이 필요한 작업 진행 | 기능 추가 후 테스트 실행, 여러 회의록을 모아 계획서 초안 작성 |
| **GPT-6.1 Terra** | 이미지와 화면의 정보를 읽고 앱에서 필요한 항목 찾기 | 대시보드 스크린샷 해석, 지원되는 앱에서 화면의 표를 확인해 정리 |
| **GPT-6 Luna** | 결과 형식이 분명한 작은 작업을 반복해서 처리하기 | 문서에서 날짜와 담당자 추출, 로그를 정해진 항목으로 분류 |

### 같은 장애를 조사해도 맡길 일이 다르다

결제 요청에서 오류가 났다고 가정하자. 무엇을 맡길지는 필요한 결과를 기준으로 정할 수 있다.

- **Luna**에 로그를 주고 오류 코드, 발생 시각, 요청 ID를 표로 추출해 달라고 한다.
- **Terra**에 모니터링 화면을 보여 주고 오류율이 튄 구간과 함께 움직인 지표를 찾아 달라고 한다.
- **Sol**에 특정 모듈의 재현 조건을 주고 테스트를 추가한 뒤 수정 결과를 확인하게 한다.
- **Astra**에 여러 서비스의 코드와 로그를 함께 주고, 원인 후보를 세운 뒤 어떤 관찰로 각 후보를 검증할지 정리하게 한다.

같은 장애라도 **정보 추출, 화면 해석, 코드 수정, 시스템 전체의 원인 추적**은 서로 다른 일이다. 모델을 고를 때는 필요한 산출물과 검증 범위를 먼저 정하면 선택하기 쉽다. [ChatGPT Learn 작업별 모델 예시](https://learn.chatgpt.com/docs/model-selection)
