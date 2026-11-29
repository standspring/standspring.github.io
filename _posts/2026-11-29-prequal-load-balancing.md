---
title: "Prequal 로드밸런서: CPU 균등 분산보다 요청 지연을 줄이는 방법"
description: "Google Prequal의 RIF·지연 추정치, hot-cold lexicographic 선택 규칙과 비동기 probe를 살펴보고 Python 예제로 선택 결과를 확인합니다."
date: 2026-11-29 14:53:16 +0900
categories: [Development, Network]
tags: [prequal, load-balancing, distributed-systems, latency, python]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-11-29-prequal-load-balancing-handwritten-hero.png
  alt: "처리 중인 요청 수와 지연을 확인해 서버를 선택하는 Prequal"
---

서버 세 대의 CPU 사용률이 비슷하면 요청도 비슷하게 빨리 끝날까? 운영에서 확인하고 싶은 것은 사용률 그래프의 모양보다 사용자가 기다린 시간이다. 이 차이를 생각하게 하는 로드밸런싱 정책이 **Prequal**이다.

## Prequal의 두 가지 관측값

Prequal은 **Probing to Reduce Queuing and Latency**의 약자다. Google의 Stubby RPC 안에 구현된 정책이며, 2024년 NSDI 논문으로 소개됐다. 서버 성능 차이와 함께 실행되는 다른 작업의 간섭을 고려한다. [Google Research 소개](https://research.google/pubs/load-is-not-what-you-should-balance-introducing-prequal/)

CPU 평균은 순간적인 경쟁을 가릴 수 있다. Prequal은 probe로 **RIF(requests-in-flight)**와 지연 추정치를 얻는다. RIF는 서버가 받은 뒤 아직 응답하지 않은 요청 수다. 지연은 현재 RIF와 비슷한 상태에서 완료된 최근 요청들의 중앙값으로 추정하며, 네트워크 왕복시간을 뜻하지 않는다. [논문 §2·§4](https://www.usenix.org/system/files/nsdi24-wydrowski.pdf)

## HCL: 과밀 여부부터 판단한다

HCL(hot-cold lexicographic)은 최근 probe의 RIF 분포에서 정한 분위수보다 RIF가 크면 hot, 아니면 cold로 분류한다. **cold가 있으면 그중 지연이 가장 낮은 후보**, 모두 hot이면 RIF가 가장 낮은 후보를 고른다. [논문 §4](https://www.usenix.org/system/files/nsdi24-wydrowski.pdf)

![RIF 임계값 10인 예시에서 cold 후보 B와 C 중 지연이 낮은 C를 선택](/assets/img/2026-11-29-prequal-load-balancing-hcl.png)
_같은 후보 집합에서도 최소 RIF 선택과 HCL 선택은 달라질 수 있다._

다음 숫자는 선택 규칙을 설명하기 위해 만든 예시다. 임계값 10도 설명용 상수다. 실제 분포를 추정하는 과정은 생략했다.

| 후보 | RIF | 지연 추정치 | 분류 |
|---|---:|---:|---|
| A | 18 | 8ms | hot |
| B | 3 | 12ms | cold |
| C | 5 | 7ms | cold |

최소 RIF만 보면 B를 고른다. 이 예시의 HCL은 cold인 B와 C를 비교해 C를 선택한다. A는 B보다 지연이 낮아도 cold 후보가 있으므로 선택하지 않는다. 지연과 RIF를 더해서 하나의 점수를 만드는 방식과도 결과가 다를 수 있다.

## 비동기 probe: 관측과 요청 전달을 분리한다

비동기 모드는 이전 요청들이 시작한 probe의 응답을 풀에 보관해 현재 선택에 사용한다. 일부 결과를 재사용하되 RIF를 보정하고, 오래되거나 품질이 나쁜 결과를 제거한다. 무작위 후보 탐색은 특정 서버로의 쏠림도 줄인다. [논문 §4](https://www.usenix.org/system/files/nsdi24-wydrowski.pdf)

예를 들어 요청 N이 도착했을 때 이미 확보한 후보 정보가 있다면, 그 정보로 목적지를 고르고 다음 선택을 위한 관측을 이어갈 수 있다. 이때 설계자가 확인할 질문은 두 가지다. “정보를 얼마나 빨리 가져오는가?”와 “선택 시점까지 그 정보가 유효한가?”다. 관측 호출을 별도 작업으로 옮기는 것만으로 두 번째 문제가 해결되지는 않는다.

## Python으로 선택 규칙 확인하기

아래 예제는 **HCL의 분기만 구현한 학습 코드**다. 서버 연결, probe 풀, 분포 추정, 오류 회피를 구현한 Prequal 제품이나 성능 시뮬레이터는 아니다. `threshold`에는 예시 임계값을 전달한다. 동률이면 Python `min`이 입력에서 먼저 나온 항목을 선택한다.

```python
def choose(candidates, threshold):
    if not candidates:
        raise ValueError("후보가 필요합니다")
    cold = [c for c in candidates if c["rif"] <= threshold]
    if cold:
        return min(cold, key=lambda c: c["latency_ms"])
    return min(candidates, key=lambda c: c["rif"])


candidates = [
    {"name": "A", "rif": 18, "latency_ms": 8},
    {"name": "B", "rif": 3, "latency_ms": 12},
    {"name": "C", "rif": 5, "latency_ms": 7},
]
print(choose(candidates, threshold=10)["name"])
print(choose(candidates, threshold=2)["name"])
```

Python 3에서 파일로 저장해 실행하면 첫 줄은 `C`, 둘째 줄은 `B`다. 둘째 호출에서는 세 후보가 모두 hot이므로 가장 작은 RIF를 가진 B가 선택된다. 실제 서비스의 지연 개선을 증명하는 출력은 아니다.

## 운영 검토에 가져갈 질문

논문은 YouTube에서 개선을 보고하지만, 해당 운영 비교는 **동기 probe**를 사용했다. 비동기 설계의 효과와 동일시하면 안 된다. [논문 §3·§4](https://www.usenix.org/system/files/nsdi24-wydrowski.pdf)

내 서비스에서 비슷한 정책을 검토한다면 다음 비교부터 준비하자. 아래는 이 글의 검토 제안이다.

- 같은 요청 구성과 유입률에서 기존 정책과 비교하고, p50뿐 아니라 p99·p99.9와 오류율을 함께 기록한다.
- 서버별 RIF와 메모리를 확인해 일부 후보로 요청이 집중되는지 본다.
- probe가 추가하는 RPC·CPU 비용과 결과의 나이를 측정한다.
- 빠르게 실패하는 서버가 “빠른 서버”로 선택되지 않도록 성공률과 헬스 판정을 함께 점검한다.
- 후보 정보가 없거나 모두 만료되는 상황, 타임아웃과 재시도가 겹치는 상황을 별도로 시험한다.

CPU 그래프는 용량 계획에 계속 필요하다. 여기에 **요청이 얼마나 쌓였고 얼마나 오래 걸리는지**를 연결하면, 로드밸런서가 무엇을 최적화해야 하는지 더 구체적으로 판단할 수 있다.
