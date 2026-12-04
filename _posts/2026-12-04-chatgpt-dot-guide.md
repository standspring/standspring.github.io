---
title: "ChatGPT Dot이란? 이용 조건, 백그라운드 작업, 데이터 설정"
description: "OpenAI 공식 문서로 ChatGPT Dot의 이용 조건과 시작 방법, 클라우드 작업과 앱 권한, 데이터 설정과 작업 중지 방법을 정리합니다."
date: 2026-12-04 10:37:19 +0900
categories: [Development, AI]
tags: [ChatGPT, Dot, OpenAI, AI 어시스턴트, 개인정보]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-04-chatgpt-dot-preview-guide-handwritten-hero.webp
  alt: "빛나는 파란 점 주변에 계획 노트와 시계, 설정 스위치가 놓인 손그림"
---

매주 같은 웹페이지를 열어 달라진 내용을 확인하는 일이 있다고 하자. ChatGPT의 **Dot**에 확인할 페이지와 주기, 보고받을 내용을 알려주면 그 일을 반복해서 맡길 수 있다. OpenAI가 2026년 9월 29일 공개한 Dot은 **대화 사이에도 맡은 목표를 이어서 처리하고, 중요한 변화나 사용자의 판단이 필요한 사항을 알려주는 어시스턴트**다. [OpenAI 소개 글](https://openai.com/index/introducing-dots/) · [ChatGPT Learn 작업 안내](https://learn.chatgpt.com/docs/dots/tasks-and-memory)

## 누가 사용할 수 있나?

2026년 12월 4일 기준, OpenAI는 지원 지역의 만 18세 이상 **Plus** 사용자에게 Dot을 순차 제공하고 있다. 지원 지역의 만 18세 이상 **Pro** 사용자도 이용할 수 있다. 12월 2일 릴리스 노트에는 Pro 제공 범위가 유럽경제지역(EEA), 영국, 스위스로도 확대됐다고 나와 있다. [ChatGPT 12월 2일 릴리스 노트](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)

**Business Standard·Premium**은 지원 지역과 워크스페이스의 이용 조건에 따라 제공된다. **Enterprise** 사용자는 관리자가 자신의 역할에 Dot을 활성화했는지 확인하면 된다. 개인 계정에서는 로그인한 뒤 데스크톱 브라우저에서 [Dot 시작 페이지](https://chatgpt.com/dots)를 열어 이용 가능 여부를 확인할 수 있다. [OpenAI Dot 시작 가이드](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)

## 대화를 닫으면 Dot은 어디서 일할까?

Dot에는 자체 **클라우드 컴퓨터와 브라우저**가 있다. 클라우드에서 진행하는 조사나 문서 작업은 내 PC를 꺼도 이어질 수 있다. 클라우드 브라우저의 로그인 세션은 개인 브라우저와 별개다. 내 브라우저에 이미 로그인한 사이트라도 Dot의 브라우저에서는 로그인 절차가 필요할 수 있다. [ChatGPT Learn 컴퓨터와 앱 연결 안내](https://learn.chatgpt.com/docs/dots/computers-and-apps#use-the-cloud-computer)

내 PC에 저장된 파일이나 데스크톱 앱을 사용하게 하려면, 해당 PC의 ChatGPT 데스크톱 앱에서 Dot 프로필을 열고 **Computers**에서 접근을 허용한다. 로컬 접근은 기본적으로 꺼져 있다. 연결한 PC에서 작업하려면 PC가 온라인 상태여야 하고 ChatGPT 앱이 실행 중이어야 한다. [OpenAI Dot 시작 가이드](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) · [OpenAI Dot 개인정보 센터](https://openai.com/security-and-privacy/dots-privacy/)

## 백그라운드 조사에서 무엇을 할 수 있나?

Dot은 새 메시지가 없어도 허용된 연결 앱에서 정보를 읽고, 필요한 일을 제안할 수 있다. 이때 사용하는 도구의 권한은 **읽기 전용**이다. 예를 들어 연결된 캘린더에서 일정 충돌을 발견해 알려줄 수 있다. 일정 수정이나 메시지 전송 같은 후속 조치에는 기존 앱 권한과 자동 검토가 적용된다. 검토 결과에 따라 Dot이 진행하거나, 사용자에게 승인을 요청하거나, 사용자가 직접 처리할 단계로 넘긴다. [OpenAI Dot 개인정보 및 안전 FAQ](https://help.openai.com/en/articles/20001529-dots-privacy-security-and-safety-faqs) · [ChatGPT Learn 권한과 승인 안내](https://learn.chatgpt.com/docs/dots/controls#how-action-review-works)

![할 일을 적은 노트와 시계 옆에 사람이 확인할 수 있는 설정 스위치를 그린 설명용 삽화](/assets/img/2026-12-04-chatgpt-dot-preview-guide-settings.webp)

## 첫 작업으로 공개 페이지 확인 맡기기

데스크톱 웹이나 ChatGPT 데스크톱 앱에서 Dot을 설정할 수 있다. 최신 iOS·Android 앱에서는 **Dot** 탭이나 사이드바의 **Dots**에서 시작한다. 모바일에서는 앱을 사용해야 한다. [OpenAI Dot 시작 가이드](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)

예를 들어 매주 ChatGPT 업데이트를 확인하는 일을 맡긴다면, 다음처럼 **출처, 일정, 결과를 받을 곳**을 알려준다.

> 다음 주부터 4주 동안 매주 월요일 오전 9시(한국 시간)에 OpenAI Help Center의 ChatGPT 릴리스 노트를 확인해 줘. 직전 일주일에 Dot 관련 새 공지가 있으면 날짜, 변경 내용, 공식 링크를 이 대화에 남겨 줘. 변경이 없는 주에는 알리지 말고, 지금은 등록한 일정을 알려줘.

등록한 일정과 알림 설정은 **Scheduled**에서 확인한다. 진행 상황이나 결과는 Dot 프로필의 **Activity**에서 해당 작업을 열어 볼 수 있다. Dot 프로필의 **Pause**는 현재 메인 작업을 멈춘다. 위임된 작업은 **Activity**에서, 앞으로 실행될 반복 작업은 **Scheduled**에서 각각 중지한다. [ChatGPT Learn 반복 작업 안내](https://learn.chatgpt.com/docs/dots/tasks-and-memory#recurring-tasks) · [ChatGPT Learn 작업 중지 안내](https://learn.chatgpt.com/docs/dots/controls#stop-work)

## 다음 주에 겹치는 회의 찾기

다음 주 일정을 정리할 때 Dot에 겹치는 회의와 옮길 만한 시간대를 찾아 달라고 할 수 있다. 먼저 ChatGPT의 **Plugins**에서 사용할 캘린더가 연결되어 있고 일정 조회 권한이 있는지 확인한다. [OpenAI Dot 시작 가이드](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) · [ChatGPT 12월 2일 릴리스 노트](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)

> 연결된 업무 캘린더에서 다음 주 월요일부터 금요일까지 시간이 겹치는 회의를 찾아줘. 한국 시간으로 각 회의의 이름과 시작·종료 시간, 실제로 겹치는 구간을 적어줘. 겹친 회의 중 짧은 쪽을 옮길 수 있도록, 같은 날 오전 9시부터 오후 6시 사이에 내 캘린더가 비어 있는 시간대를 최대 두 개 제안해 줘. 캘린더는 조회까지만 하고 결과는 이 대화에 남겨 줘.

예를 들어 화요일 **팀 주간회의(10:00~10:30)**와 **고객 미팅(10:20~11:00)**이 있다면, 결과에는 **10:20~10:30에 10분 겹침**과 팀 주간회의를 옮길 후보 시간인 **11:30~12:00**이 표시될 수 있다. 후보 시간은 내 캘린더 기준이다. 회의 시간을 바꾸기 전에는 참석자도 가능한지 확인한다.

## 모델 개선 설정, 앱 연결, 기억 삭제

| 하고 싶은 일 | 확인할 설정과 적용 범위 |
| --- | --- |
| 개인 계정에서 Dot 작업의 모델 개선 사용 끄기 | ChatGPT의 **설정 → 데이터 제어 → 모두를 위한 모델 개선**을 끈다. 이 설정은 모델 개선에 사용될 수 있는 Dot 대화와 작업에도 적용된다. [ChatGPT 데이터 제어 안내](https://help.openai.com/ko-kr/articles/7730893-data-controls-in-chatgpt) · [OpenAI Dot 개인정보 및 안전 FAQ](https://help.openai.com/en/articles/20001529-dots-privacy-security-and-safety-faqs) |
| 연결한 앱에 대한 접근 끊기 | ChatGPT의 **Plugins**에서 앱 연결을 해제한다. 해당 연결을 통한 새 접근이 중단된다. 이미 Dot의 기억에 반영된 정보는 Dot을 삭제할 때 삭제 절차가 시작된다. [OpenAI Dot 개인정보 및 안전 FAQ](https://help.openai.com/en/articles/20001529-dots-privacy-security-and-safety-faqs) |
| Dot 자체의 기억 지우기 | Dot 프로필의 더보기 메뉴에서 **Delete**를 선택한다. Dot 자체의 저장된 기억에 대한 삭제가 시작된다. Dot이 별도로 만든 Work·Codex 대화는 해당 대화에서 관리하고, 예약은 **Scheduled**에서 확인한다. [OpenAI Dot 시작 가이드](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) |

OpenAI는 Dot이 백그라운드에서 조사한 내용과 비공개 메모를 직접 학습에 사용하지 않는다고 설명한다. 조사 내용이 모델 개선에 사용될 수 있는 대화나 작업에 들어가면 계정의 데이터 설정이 적용된다. Business·Enterprise·Edu의 워크스페이스 데이터는 기본적으로 모델 학습에 사용되지 않는다. [OpenAI Dot 개인정보 및 안전 FAQ](https://help.openai.com/en/articles/20001529-dots-privacy-security-and-safety-faqs)
