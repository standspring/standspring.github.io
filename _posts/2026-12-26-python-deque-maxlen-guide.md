---
title: "Python deque maxlen: 최근 3개만 보관할 때 자동으로 빠지는 항목"
description: "deque(maxlen=3)의 append·appendleft·insert 동작을 실행해 보고, 최근 기록 보관과 작업 큐의 용량 제한이 어떻게 다른지 설명합니다."
date: 2026-12-26 17:17:59 +0900
categories: [Development, Python]
tags: [python, collections, deque, queue]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-26-python-deque-maxlen-guide-handwritten-hero.png
  alt: "A부터 D까지 순서대로 추가한 뒤 deque에 최근 세 항목 B·C·D만 남음"
---

최근 알림 세 개나 마지막 측정값 몇 개만 화면에 보여 주고 싶다면, 새 값이 들어올 때마다 오래된 값을 치워야 합니다. Python의 `collections.deque`에 `maxlen`을 지정하면 이 보관 규칙을 간단히 표현할 수 있습니다.

다만 **가득 찬 deque에 append하면 추가를 거부하는 대신 반대쪽 항목이 자동으로 빠집니다.** 처리 전의 작업을 모두 보존해야 하는 상황에서도 같은 동작을 기대해도 되는지는 별도로 판단해야 합니다.

## maxlen은 현재 길이가 아니라 최대 보관 개수다

다음 코드는 메모리에 문자열을 추가하면서 매번 내용을 출력합니다. `list(recent)`는 deque 안의 순서를 보기 쉽게 리스트로 표시하기 위한 변환입니다.

```python
from collections import deque

recent = deque(maxlen=3)
print("start", list(recent), "length", len(recent), "maxlen", recent.maxlen)
for event in ["A", "B", "C", "D"]:
    recent.append(event)
    print("append", event, list(recent))
```

```text
start [] length 0 maxlen 3
append A ['A']
append B ['A', 'B']
append C ['A', 'B', 'C']
append D ['B', 'C', 'D']
```

처음부터 세 항목이 만들어지는 것은 아닙니다. 시작할 때 현재 길이 `len(recent)`는 0이고, 최대 길이 `recent.maxlen`은 3입니다. A·B·C를 넣은 뒤 D를 오른쪽에 추가하면 왼쪽 A가 빠집니다.

![세 칸의 A·B·C에 D를 오른쪽으로 추가하면 A가 빠지고 B·C·D가 남는 과정](/assets/img/2026-12-26-python-deque-maxlen-guide-opposite-end.png)
_같은 쪽으로 순서대로 추가하면 반대쪽부터 보관 범위에서 제외됩니다._

`append()`는 오른쪽 끝에 추가합니다. 계속 이 방식으로 새 이벤트를 넣으면 왼쪽이 먼저 들어온 항목이고 오른쪽이 나중에 들어온 항목이 됩니다. 최대 길이에 도달하면 반대편 항목을 버리는 규칙은 [Python deque 공식 문서](https://docs.python.org/3/library/collections.html#collections.deque)에 설명되어 있습니다.

이 보관 기준은 시간 자체가 아니라 항목 수입니다. 한 시간 동안 아무것도 추가하지 않아도 시간이 지났다는 이유로 항목이 빠지지는 않습니다. 또한 각 항목의 크기가 다를 수 있으므로 `maxlen=3`을 메모리 바이트 수 제한으로 해석하면 안 됩니다.

## appendleft는 오른쪽 항목을 밀어낸다

앞의 deque에는 B·C·D가 남아 있습니다. 이번에는 왼쪽으로 X를 추가합니다.

```python
recent.appendleft("X")
print("appendleft", list(recent))
```

```text
appendleft ['X', 'B', 'C']
```

X를 왼쪽에 추가했기 때문에 반대쪽 끝 D가 빠집니다. '항상 가장 오래된 것을 찾아 지우는 자료구조'라고 이해하면 이 결과를 놓치기 쉽습니다. deque는 여기에 저장된 값의 시간 정보를 해석하지 않습니다. 최근 기록을 순서대로 유지하려면 어느 쪽으로 새 항목을 추가할지 일관되게 정해야 합니다.

## 가득 찼을 때 insert는 예외가 난다

끝에 추가하는 연산과 중간 삽입은 구분해야 합니다.

```python
try:
    recent.insert(1, "Y")
except IndexError as error:
    print("insert", type(error).__name__)
print("after_insert", list(recent))
```

```text
insert IndexError
after_insert ['X', 'B', 'C']
```

이미 최대 길이인 deque에 `insert()`로 항목을 더 넣으려 하면 `IndexError`가 발생합니다. 예제에서도 기존 세 항목이 유지됩니다. 이 조건은 [deque.insert 문서](https://docs.python.org/3/library/collections.html#collections.deque.insert)에 명시되어 있습니다. 모든 추가 연산이 자동으로 반대쪽을 비우는 것은 아닙니다.

## 작업 큐의 용량 제한과 비교하기

최근 몇 개만 남기는 화면 기록과 모든 항목을 처리해야 하는 작업 대기열은 보관 요구가 다릅니다.

| 가득 찬 상태에서 호출 | 동작 |
| --- | --- |
| `deque(maxlen=3).append(...)` | 새 항목을 넣고 반대쪽 항목을 제외 |
| `queue.Queue(maxsize=3).put(...)`의 기본 설정 | 빈자리가 생길 때까지 대기 |
| `queue.Queue(maxsize=3).put_nowait(...)` | `queue.Full` 발생 |

표의 `queue.Queue` 동작은 [Python queue 문서](https://docs.python.org/3/library/queue.html#queue.Queue.put)에 근거합니다. 자료구조를 고를 때는 가득 찬 경우에 버릴지, 기다릴지, 오류로 알릴지를 먼저 정하면 좋습니다. deque에서 이미 빠진 기록은 그 deque만으로 다시 얻을 수 없습니다.

설정값 0의 의미도 다릅니다. `deque(maxlen=0)`은 추가한 항목을 보관하지 않습니다.

```python
zero = deque(maxlen=0)
zero.append("A")
print("zero", list(zero))
```

```text
zero []
```

deque의 길이 제한을 두지 않으려면 `maxlen`을 생략하거나 `None`으로 지정합니다. 반면 `queue.Queue(maxsize=0)`은 크기 상한을 두지 않는 설정입니다. [Queue 생성자 문서](https://docs.python.org/3/library/queue.html#queue.Queue)를 확인해 설정 이름과 의미를 구분해서 전달하세요.

## 전체 예제 실행하기

[실행 파일 다운로드](/assets/code/python-deque-maxlen-guide/deque_demo.py)를 저장한 폴더에서 실행합니다. Python 표준 라이브러리만 사용하고 파일이나 외부 서비스에는 쓰지 않습니다.

```console
python deque_demo.py
```

앞의 코드 블록 결과를 순서대로 출력합니다.

```text
start [] length 0 maxlen 3
append A ['A']
append B ['A', 'B']
append C ['A', 'B', 'C']
append D ['B', 'C', 'D']
appendleft ['X', 'B', 'C']
insert IndexError
after_insert ['X', 'B', 'C']
zero []
```

최근 N개만 남겨도 되는 데이터라면 `deque(maxlen=N)`과 일정한 방향의 `append()`로 보관 정책을 드러낼 수 있습니다. 모든 기록이 필요한 경우에는 최대 개수뿐 아니라, 그 개수를 넘겼을 때의 처리 방식까지 함께 정해야 합니다.
