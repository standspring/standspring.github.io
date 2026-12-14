---
title: "Python 기본 인자에 빈 리스트를 쓰면 값이 쌓이는 이유: None과 default_factory"
description: "함수의 items=[]가 호출 사이에서 같은 리스트를 공유하는 이유를 확인합니다. None으로 새 리스트를 만드는 방법, 직접 전달한 리스트의 변경 여부, dataclass의 default_factory를 실행 예제로 비교합니다."
date: 2026-12-14 17:21:38 +0900
categories: [Development, Python]
tags: [Python, 기본인자, 리스트, 가변객체, dataclass, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-14-python-mutable-default-guide-handwritten-hero.png
  alt: "함수 호출 사이에 공유되는 기본 리스트와 호출 안에서 새로 생성하는 리스트를 비교하는 장면"
---

함수를 호출할 때마다 빈 목록에서 시작하려고 기본 인자에 `[]`를 넣었다. 그런데 두 번째 호출 결과에는 첫 번째 호출의 항목도 들어 있다. 전역 변수를 사용하지 않았는데 왜 값이 남아 있을까?

**Python 함수의 기본값은 함수를 정의할 때 평가된다.** 호출할 때마다 기본값 표현식을 다시 실행하는 것이 아니다. 기본값이 리스트처럼 변경 가능한 객체라면 여러 호출이 같은 객체를 사용할 수 있다. Python 3.10 이상에서 실행할 수 있는 작은 장바구니 예제로 살펴보자.

## 빈 리스트가 호출마다 새로 만들어지는 것은 아니다

다음 예제는 새 Python 실행에서 처음부터 순서대로 실행한다.

```python
def append_bad(item, items=[]):
    items.append(item)
    return items


a = append_bad("pen")
print(a)
b = append_bad("cup")
print(b)
print(a)
print(a is b)
```

```text
['pen']
['pen', 'cup']
['pen', 'cup']
True
```

첫 호출에서 리스트에 `pen`을 추가했다. 둘째 호출은 그 리스트를 그대로 받아 `cup`을 추가했다. `a`와 `b`가 같은 리스트를 가리키므로, 나중에 다시 출력한 `a`에도 두 항목이 보인다.

`[]`가 한 번 평가된다는 말은 프로그램 전체에 리스트가 하나만 있다는 뜻이 아니다. **이 함수 정의에서 만들어진 기본 객체**가 재사용된다는 뜻이다. 같은 `def`가 다시 실행되면 새 함수와 기본값이 만들어질 수 있다. 기본값의 평가 시점은 [Python 함수 정의 튜토리얼](https://docs.python.org/3.13/tutorial/controlflow.html#default-argument-values)에 설명되어 있다.

![items=[]를 사용하는 두 호출이 같은 pen과 cup 리스트를 공유하는 경우와 items=None에서 각각 별도 리스트를 만드는 경우 비교](/assets/img/2026-12-14-python-mutable-default-guide-shared-list.png)
_왼쪽은 두 호출이 끝난 뒤의 공유 리스트다. 오른쪽은 인자를 생략한 각 호출 안에서 새 리스트를 만든다._

## None을 기본값으로 두고 함수 안에서 만든다

호출마다 독립적인 목록이 필요하다면 객체 생성 위치를 함수 본문으로 옮긴다.

```python
def append_good(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items


a = append_good("pen")
b = append_good("cup")
print(a, b)
print(a is b)
```

```text
['pen'] ['cup']
False
```

인자를 생략하면 `items`는 `None`으로 시작한다. 그때 함수 본문에서 `[]`를 실행하므로 새 리스트가 생긴다. 이 API에서는 명시적으로 `None`을 전달한 경우도 같은 방식으로 처리한다. 리스트와 딕셔너리 기본값의 공유 문제 및 수정법은 [Python 프로그래밍 FAQ](https://docs.python.org/3.13/faq/programming.html#why-are-default-values-shared-between-objects)에도 나와 있다.

`if not items:`로 바꾸는 것은 같은 조건이 아니다. 빈 리스트도 거짓이기 때문에 호출자가 직접 전달한 빈 리스트까지 새 리스트로 교체하게 된다. 여기서 확인하려는 것은 ‘비어 있는가’가 아니라 ‘`None`인가’다.

## 직접 넘긴 리스트는 여전히 바뀐다

`None` 수정법이 입력을 자동으로 복사해 주는 것은 아니다.

```python
provided = []
returned = append_good("pen", provided)
print(provided)
print(returned is provided)
```

```text
['pen']
True
```

호출자가 리스트를 전달하면 `items is None` 조건은 거짓이다. 함수는 전달받은 리스트에 직접 추가한다. 따라서 API의 의도를 따로 정해야 한다.

| 원하는 동작 | 구현 방향 |
| --- | --- |
| 인자를 생략했을 때만 새 목록 사용 | `None`을 검사해 새 리스트 생성 |
| 전달한 리스트에 결과를 누적 | 그 리스트에 직접 `append()` |
| 전달한 리스트를 바꾸지 않고 결과 반환 | 새 리스트를 만든 뒤 추가 |

세 번째 방식은 다음처럼 작성할 수 있다.

```python
def append_copy(item, items=None):
    result = [] if items is None else list(items)
    result.append(item)
    return result


provided = ["pen"]
copied = append_copy("cup", provided)
print(copied)
print(provided)
```

```text
['pen', 'cup']
['pen']
```

여기서는 바깥 리스트만 새로 만든다. 안쪽에 딕셔너리나 다른 리스트가 있으면 중첩 객체까지 독립적이라고 보장하지 않는다. 그 차이는 [얕은 복사와 deepcopy 비교 글](/posts/python-shallow-deep-copy-guide/)에서 살펴볼 수 있다.

## dataclass의 리스트 필드에는 default_factory

함수 기본 인자와 비슷한 상황이 dataclass의 필드에서도 나타난다. 인스턴스별로 새 목록이 필요하면 다음과 같이 작성한다.

```python
from dataclasses import dataclass, field


@dataclass
class Basket:
    items: list[str] = field(default_factory=list)


left, right = Basket(), Basket()
left.items.append("pen")
print(left.items, right.items)
print(left.items is right.items)
```

```text
['pen'] []
False
```

`default_factory=list`에는 리스트를 만드는 **호출 가능한 대상**을 전달한다. 기본값이 필요할 때 인자 없이 호출하여 새 리스트를 얻는다. `default_factory=list()`처럼 호출 결과인 빈 리스트를 넘기는 것과 구분하자.

dataclass에서 `items: list[str] = []`를 그대로 쓰면 `ValueError`가 발생한다. 일반 함수의 `items=[]`가 허용되어 조용히 공유되는 경우와 다르다. factory와 가변 기본값의 처리 규칙은 [dataclasses 공식 문서](https://docs.python.org/3.13/library/dataclasses.html#mutable-default-values)를 참고하자.

## 전체 예제 실행하기

[기본 인자 비교 예제 다운로드](/assets/code/python-mutable-default-guide/default_demo.py)를 저장한 폴더에서 실행한다. 표준 라이브러리만 사용하고 파일이나 외부 시스템을 변경하지 않는다.

```powershell
python .\default_demo.py
```

실행해 확인한 전체 출력은 다음과 같다.

```text
bad first: ['pen']
bad second: ['pen', 'cup']
bad first now: ['pen', 'cup']
bad same object: True
good lists: ['pen'] ['cup']
good same object: False
explicit input: ['pen']
returned is input: True
copy result: ['pen', 'cup']
input after copy: ['pen']
dataclass lists: ['pen'] []
dataclass same object: False
```

첫 번째 결과를 저장해 두었다가 다음 호출 뒤에 그 값까지 바뀌었다면, 같은 객체를 공유하고 있는지 확인해 보자. 기본값을 언제 만드는지와 입력 리스트를 변경할지 여부를 나누어 정하면, 호출 사이에 의도하지 않은 상태가 남는 문제를 줄일 수 있다.
