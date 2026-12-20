---
title: "Python sorted와 list.sort 차이: 원본·반환값·동점 순서까지 확인하기"
description: "sorted()와 list.sort()가 원본 리스트와 반환값을 어떻게 다루는지 비교합니다. key와 reverse, 동점 순서를 유지하는 안정 정렬, 점수 내림차순·이름 오름차순 기준을 실행 예제로 살펴봅니다."
date: 2026-12-20 17:23:25 +0900
categories: [Development, Python]
tags: [Python, sorted, sort, 리스트, 정렬, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-20-python-sorted-sort-guide-handwritten-hero.png
  alt: "원본을 유지할지 결정하고 점수와 이름으로 정렬 기준을 정하는 Python 리스트 정렬 과정"
---

리스트를 정렬하려고 `result = values.sort()`를 썼는데 `result`가 `None`이다. 점수순으로 정렬했더니 동점인 사람들은 이름순으로 바뀌지 않는다. 두 현상 모두 Python의 정렬 규칙에 맞는 결과다.

정렬할 때는 **원본을 바꿀지, 어떤 값을 반환하는지, 같은 키를 가진 항목을 어떻게 다룰지**를 나누어 보면 혼동이 줄어든다. Python 3.10 이상에서 실행할 수 있는 예제로 확인해 보자.

## sorted는 새 리스트를 반환한다

```python
values = [3, 1, 2]
ordered = sorted(values)

print(values)               # [3, 1, 2]
print(ordered)              # [1, 2, 3]
print(ordered is values)    # False
```

`sorted()`는 입력 항목으로 정렬된 **새 리스트**를 만든다. 이 예제에서 원본 `values`의 순서는 유지된다. 리스트뿐 아니라 튜플이나 제너레이터처럼 순회 가능한 입력도 받을 수 있고, 반환형은 리스트다. [sorted 공식 문서](https://docs.python.org/3/library/functions.html#sorted)

## list.sort는 같은 리스트를 바꾸고 None을 반환한다

앞의 코드 다음에 이어서 실행해 보자.

```python
alias = values
result = values.sort()

print(values)    # [1, 2, 3]
print(result)    # None
print(alias)     # [1, 2, 3]
```

`list.sort()`는 그 리스트 자체의 순서를 바꾼다. 정렬된 리스트를 반환하는 방식이 아니므로 `result`는 `None`이다. `alias`도 같은 리스트를 가리키기 때문에 정렬된 순서를 보게 된다. [리스트 메서드와 반환값 설명](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists)

| 선택 | 원본 리스트 순서 | 반환값 |
| --- | --- | --- |
| `ordered = sorted(values)` | 유지 | 새 리스트 |
| `values.sort()` | 변경 | `None` |

따라서 `values = values.sort()`라고 쓰면 변수 `values`에는 리스트 대신 `None`이 연결된다. 원본을 바꾸려면 `values.sort()`만 호출하고, 새 결과를 보관하려면 `ordered = sorted(values)`를 사용하자.

![sorted는 원본 3·1·2를 유지하고 새 목록 1·2·3을 만들며 list.sort는 같은 목록을 정렬하고 None을 반환하는 비교](/assets/img/2026-12-20-python-sorted-sort-guide-mutation.png)
_새 목록이 필요한지, 같은 목록의 순서를 바꿔도 되는지에 따라 선택한다._

## key는 정렬에 사용할 값을 고른다

학생 기록 세 개를 준비하자. 같은 점수의 Bora가 Ara보다 먼저 입력되어 있다.

```python
rows = [
    {"name": "Bora", "score": 90},
    {"name": "Dami", "score": 80},
    {"name": "Ara", "score": 90},
]

ranked = sorted(rows, key=lambda row: row["score"], reverse=True)
print([row["name"] for row in ranked])
# ['Bora', 'Ara', 'Dami']
```

`key`에는 원소 하나를 받아 비교에 사용할 값을 반환하는 함수를 넣는다. 여기서는 각 딕셔너리의 `score`를 꺼낸다. `reverse=True`는 그 키의 큰 값부터 정렬하게 한다. [sorted의 key·reverse 인자](https://docs.python.org/3/library/functions.html#sorted)

딕셔너리 전체를 직접 크기 비교하려고 하기보다 어떤 필드로 정렬할지 지정하는 편이 명확하다. 다만 `score`가 없거나 서로 비교할 수 없는 값이 섞였다면 별도의 데이터 확인이 필요하다. `key`가 잘못된 입력을 자동으로 보정해 주지는 않는다.

## 동점이면 기존 순서를 유지한다

위 결과에서 Bora와 Ara는 둘 다 90점이다. 이름을 정렬 기준에 넣지 않았으므로 Ara가 앞으로 이동하지 않는다.

Python 정렬은 **안정 정렬**을 보장한다. 비교 키가 같은 항목의 상대적인 순서를 보존한다는 뜻이다. `reverse=True`로 내림차순 정렬할 때도 동점 순서가 유지된다. [정렬 안정성](https://docs.python.org/3/library/functions.html#sorted), [reverse와 안정성](https://docs.python.org/3/howto/sorting.html#odds-and-ends)

| 입력 순서 | 점수 내림차순 결과 |
| --- | --- |
| Bora 90 → Dami 80 → Ara 90 | Bora 90 → Ara 90 → Dami 80 |
| Ara 90 → Dami 80 → Bora 90 | Ara 90 → Bora 90 → Dami 80 |

안정 정렬이 동점자를 이름순으로 정한다는 뜻은 아니다. 입력 순서가 매번 달라질 수 있는데 결과를 항상 같은 규칙으로 보여 주어야 한다면, 동점일 때 적용할 기준도 명시해야 한다.

## 점수는 내림차순, 이름은 오름차순으로

이 예제의 점수는 정수이므로 부호를 뒤집어 내림차순을 표현할 수 있다.

```python
by_score_name = sorted(rows, key=lambda row: (-row["score"], row["name"]))
print([row["name"] for row in by_score_name])
# ['Ara', 'Bora', 'Dami']
```

키가 튜플이면 첫 값부터 비교하고, 같으면 다음 값을 비교한다. 90점은 `-90`, 80점은 `-80`이므로 오름차순 비교에서 90점이 먼저 온다. 두 90점 항목은 이름으로 순서가 결정된다. [여러 기준을 사용하는 정렬](https://docs.python.org/3/howto/sorting.html#operator-module-functions-and-partial-function-evaluation)

여기에 단순히 `reverse=True`를 더하면 튜플 전체의 비교 방향이 뒤집힌다. “첫 필드만 내림차순”이라는 뜻으로 사용할 수는 없다. 위 코드에서는 `reverse`의 기본값을 그대로 둔다.

## 새 리스트여도 내부 기록은 공유할 수 있다

```python
print([row["name"] for row in rows])
# ['Bora', 'Dami', 'Ara']
print(ranked[0] is rows[0])
# True
```

원본 `rows`의 순서는 그대로지만, 정렬 결과의 각 딕셔너리를 새로 복제한 것은 아니다. 위 데이터에서는 `ranked[0]`과 `rows[0]`이 같은 Bora 기록이다. 정렬 결과에서 그 딕셔너리의 내용을 바꾸면 원본 쪽에서도 같은 변경을 보게 된다.

**순서가 독립적인 것과 원소까지 독립적인 것은 다르다.** 복제가 필요한 상황은 [얕은 복사와 깊은 복사 글](/posts/python-shallow-deep-copy-guide/)의 기준을 함께 참고하자.

## 실행 파일로 전체 결과 확인하기

[전체 예제 다운로드](/assets/code/python-sorted-sort-guide/sort_demo.py)를 저장한 뒤 실행한다. 별도 패키지는 필요하지 않으며 파일이나 네트워크에 접근하지 않는다.

```powershell
python sort_demo.py
```

```text
sorted original: [3, 1, 2]
sorted result: [1, 2, 3]
new list: True
sort original: [1, 2, 3]
sort return: None
alias sees: [1, 2, 3]
score only: ['Bora', 'Ara', 'Dami']
score then name: ['Ara', 'Bora', 'Dami']
records original: ['Bora', 'Dami', 'Ara']
shared first record: True
```

결과가 예상과 다르면 먼저 `None`을 대입했는지, `key`가 실제로 비교할 값을 반환하는지, 동점 기준을 생략했는지 확인하자. 원본을 보존해야 하는 코드라면 정렬 전후의 **리스트 순서**와 **원소 공유 여부**도 따로 살펴보는 편이 좋다.
