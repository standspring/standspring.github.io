---
title: "ChatGPT 모델별 특성과 사용량 비교 | GPT-6.2, Astra·Sol·Terra·Luna"
description: "ChatGPT 일반 채팅의 Instant·Thinking·Pro와 Work·Codex 모델의 차이를 살펴봅니다. Plus의 5시간 사용량 추정치, Fast 차감 배율, Astra와 Sol의 크레딧 단가를 예제로 비교합니다."
date: 2026-12-06 11:46:37 +0900
categories: [Development, AI]
tags: [ChatGPT, GPT-6.2, Codex, ChatGPT Work, 모델비교, 사용량, 크레딧]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-06-chatgpt-model-usage-guide-handwritten-hero.png
  alt: "Astra, Sol, Terra, Luna 모델 카드와 사용량을 나타내는 모래시계"
---

짧은 질문에는 일반 채팅의 **Instant**, 여러 조건을 비교하는 질문에는 **Thinking**을 쓸 수 있다. 파일을 직접 수정하거나 테스트를 돌리는 **Work·Codex**에서는 보통 **GPT-6.2 Sol**부터 시작하고, 여러 파일이나 시스템을 함께 살펴야 하는 어려운 작업에는 **GPT-6.2 Astra**를 고려할 만하다. 어느 쪽의 사용량이 줄어드는지는 먼저 작업을 시작한 화면을 보면 알 수 있다. [OpenAI 일반 채팅 모델 안내](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt) · [ChatGPT Learn 모델 선택 가이드](https://learn.chatgpt.com/docs/model-selection)

2026년 12월 6일에 확인한 OpenAI 공식 문서 기준이다. 모델 선택 메뉴와 사용 한도는 요금제, 순차 배포 상태, 워크스페이스 설정에 따라 달라진다.

## 일반 채팅과 Work·Codex의 한도는 어디에서 차감될까?

**일반 채팅(Chat)**에는 요금제와 모델에 따른 한도가 적용된다. **Work와 Codex**는 구독에 포함된 사용량을 서로 공유한다. 예를 들어 Work에서 보고서를 만들고 Codex에서 코드를 수정하면 두 작업이 같은 사용량에 반영된다. 일반 채팅에서 GPT-6 Pro를 쓸 때는 채팅 쪽 한도가 적용된다. Codex를 API 키로 사용하는 경우에는 OpenAI API 요금이 적용된다. [OpenAI Work·Codex 안내](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) · [OpenAI의 Work·Codex 사용량 설명](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex)

![Chat은 채팅 한도에, Work와 Codex는 하나의 공유 한도에 연결된 그림](/assets/img/2026-12-06-chatgpt-model-usage-guide-chat-work-codex.png)
_Work에서 사용한 양만큼 Codex에서 쓸 수 있는 공유 사용량도 줄어든다._

## 일반 채팅의 Instant, Thinking, Pro

새 모델 선택기에 GPT-6.2가 표시되는 계정에서 **Latest**는 지원되는 수준의 GPT-6.2 Instant와 Thinking을 사용한다. 이전 선택기에 **GPT-6**이 보이면 Instant부터 Extra High까지는 GPT-6 Sol이 담당한다. 가장 어려운 작업에 쓰는 **GPT-6 Pro**는 GPT-6 Astra 기반이며, 새 선택기에서 접근 권한이 있다면 **Latest → 6 Pro**에서 선택할 수 있다. [OpenAI 일반 채팅 모델 선택 안내](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt)

| 일반 채팅에서 고르는 옵션 | 잘 맞는 질문 |
| --- | --- |
| **Instant** | 용어 설명, 짧은 번역, 문장 다듬기처럼 바로 답을 확인할 질문 |
| **Thinking Medium / High / Extra High** | 표의 조건을 비교하거나 여러 단계로 풀 문제. Medium은 기본 추론, High와 Extra High는 더 깊은 추론이 필요한 작업에 사용 |
| **GPT-6 Pro** | 긴 자료의 주장을 대조하거나 여러 제약을 동시에 검토하는 어려운 작업. 제공되는 요금제와 계정에서 선택 가능 |

**Free·Go**에서는 GPT-5.6 Luna로 일상적인 텍스트 채팅을 할 수 있다. 공식 도움말은 악용 방지 조치가 적용되는 일상 텍스트 채팅을 무제한으로 안내하며, 파일 업로드와 이미지 생성·음성·데이터 분석에는 별도 한도가 적용된다고 설명한다. **Plus**는 Medium과 High, **Pro**는 Extra High와 이용 가능한 Pro 모델도 선택할 수 있다. [OpenAI 일반 채팅의 요금제별 옵션과 한도](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt)

일반 채팅 도움말은 Instant·Medium·High를 하나의 숫자로 환산하는 공통 차감 배율을 제시하지 않는다. Thinking 한도에 도달하면 다른 모델로 이어질 수 있고, 재설정 시간이 확인 가능한 경우 화면에 표시된다. GPT-6 Pro에도 한도가 있다. 예를 들어 **Pro $100**은 GPT-6 Pro와 GPT-5.6 Sol Pro가 주간 한도를 공유한다. [OpenAI Thinking 및 Pro 모델 한도](https://help.openai.com/en/articles/20001354-gpt-6-and-other-models-in-chatgpt)

## Work·Codex에서는 모델별로 얼마나 쓸 수 있을까?

아래 수치는 OpenAI가 공개한 **Plus와 Business Standard의 5시간당 로컬 메시지 추정치**다. 작업당 차감량은 처리하는 자료의 양, 추론 수준, 도구 사용, 캐시 활용에 따라 달라진다. 이 범위는 모델마다 따로 지급되는 횟수가 아니며, 클라우드 작업은 로컬보다 사용량을 더 많이 쓸 수 있다. 주간 한도도 적용될 수 있다. 공식 요금표는 현재 Pro 구독에는 Work·Codex 5시간 한도가 적용되지 않는다고 안내한다. [ChatGPT Learn 구독 포함 사용량](https://learn.chatgpt.com/docs/pricing#included-usage)

| 모델 | 잘 맞는 작업 | 5시간당 로컬 메시지 추정치 |
| --- | --- | ---: |
| **GPT-6.2 Astra** | 여러 서비스에 걸친 오류 추적, 자료 조사부터 최종 산출물까지 이어지는 복잡한 작업 | **6~50회** |
| **GPT-6.2 Sol** | 코드 수정, 테스트, 초안 작성 등 대부분의 일상 작업 | **17~180회** |
| **GPT-6.1 Terra** | 화면·차트 읽기, 브라우저나 앱에서 필요한 정보를 찾아 정리하기 | **35~285회** |
| **GPT-6 Luna** | 형식이 정해진 요약, 필드 추출, 작은 파일 수정 등 반복 작업 | **350~3,000회** |

네 모델 중 복잡한 작업을 끝까지 맡기는 데는 Astra가, 입력과 출력이 명확한 반복 작업에는 Luna가 잘 맞는다. 예를 들어 오류 메시지를 분류하는 일은 Luna, 한 모듈을 고치고 테스트하는 일은 Sol, 여러 서비스의 로그와 코드 변경을 대조해 원인을 찾아야 하는 일은 Astra를 선택해 볼 수 있다. [ChatGPT Learn 모델 특성과 작업 예시](https://learn.chatgpt.com/docs/models)

## 모델, 추론 수준, 응답 속도가 사용량에 미치는 영향

Work·Codex에서 **추론 수준**을 높이면 복잡한 계획과 검토에 더 많은 계산을 쓸 수 있다. **응답 속도**는 같은 모델에서 토큰이 생성되는 속도를 바꾸는 별도 설정이다. 개인 요금제의 구독 포함 사용량 기준, GPT-6.2 Astra·Sol은 **Fast에서 Standard의 2배**, 지원되는 **Ultrafast에서 6배** 요율이 적용된다. 예를 들어 Pro $200에서 Ultrafast를 쓸 수 있는 조합은 **Codex의 GPT-6.2 Sol**이다. 실제 응답 시간과 지원 옵션은 작업·모델·요금제에 따라 달라진다. [ChatGPT Learn 속도별 차감 배율](https://learn.chatgpt.com/docs/pricing#speed-multipliers) · [OpenAI Ultrafast 이용 조건](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)

### 크레딧으로 계산하면 Astra와 Sol은 얼마나 차이 날까?

**추가 크레딧으로 정산하는 경우** Standard의 100만 토큰당 단가는 GPT-6.2 Astra가 입력 200·캐시 입력 10·출력 1,000크레딧, GPT-6.2 Sol이 입력 50·캐시 입력 2.5·출력 250크레딧이다. 같은 토큰 조합이라면 Astra의 크레딧 단가가 4배다. [ChatGPT Learn 토큰별 크레딧 요금표](https://learn.chatgpt.com/docs/pricing#token-rates)

가령 캐시에 적중하지 않은 입력 10만 토큰과 출력 1만 토큰을 각각 사용했다고 가정하면 다음과 같다.

| 모델 | Standard 기준 계산 | 합계 |
| --- | --- | ---: |
| GPT-6.2 Sol | 0.1 × 50 + 0.01 × 250 | **7.5크레딧** |
| GPT-6.2 Astra | 0.1 × 200 + 0.01 × 1,000 | **30크레딧** |

같은 요청이어도 두 모델이 실제로 처리하거나 생성하는 토큰 수는 달라질 수 있다. 내 구독 한도에서 얼마나 빠르게 차감되는지는 사용량 화면에서 확인한다. [ChatGPT Learn 사용량과 크레딧 설명](https://learn.chatgpt.com/docs/pricing)

## 내 계정에서 직접 비교하는 방법

Work·Codex의 **Settings → Usage(설정 → 사용량)**에서 남은 사용량과 재설정 시간을 확인한다. 어떤 작업이 사용량을 많이 쓰는지 알고 싶다면, 비슷한 작업 두 개를 **같은 모델·추론 수준·Standard 속도**로 실행해 전후의 잔여량을 비교한다. 모델 차이를 보고 싶다면 같은 파일과 요청을 새 작업에서 각각 실행하고, 결과가 요구사항을 얼마나 충족했는지도 함께 본다. 비교 중 다른 Work·Codex 작업을 실행하면 그 사용량도 같은 한도에 반영된다. [OpenAI Work·Codex 잔여량 확인 안내](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex)
