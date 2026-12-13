---
title: "Python 제너레이터를 두 번 읽으면 비는 이유: 이터레이터 소진 이해하기"
description: "제너레이터를 sum이나 list로 소비한 뒤 두 번째 순회에서 값이 나오지 않는 이유를 설명합니다. next의 부분 소비, 리스트와 이터레이터의 차이, 재생성과 결과 보관 방법을 실행 예제로 비교합니다."
date: 2026-12-13 17:20:39 +0900
categories: [Development, Python]
tags: [Python, 제너레이터, 이터레이터, yield, 리스트, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-13-python-generator-exhaustion-guide-handwritten-hero.png
  alt: "이미 소비한 제너레이터와 새로 만든 제너레이터, 리스트로 보관한 결과를 구분하는 과정"
---

같은 데이터로 합계를 두 번 계산했는데 첫 번째는 `60`, 두 번째는 `0`이 나온다. 원본 숫자가 바뀐 것도 아닌데 무엇이 달라진 것일까?

리스트 대신 제너레이터를 넘겼다면 **이미 값을 모두 소비했는지** 살펴봐야 한다. 제너레이터 객체는 같은 값을 다시 꺼내 주는 저장 목록이 아니라, 다음 값을 얻을 실행 상태를 가진 이터레이터다. Python 3.10 이상에서 실행할 수 있는 작은 예제로 차이를 확인해 보자.

## 합계를 구한 뒤 같은 객체를 다시 사용하면

```python
def numbers():
    for value in (10, 20, 30):
        yield value


g = numbers()
print(sum(g))
print(sum(g))
```

```text
60
0
```

첫 `sum(g)`가 `10`, `20`, `30`을 끝까지 읽었다. 두 번째에는 더 읽을 항목이 없으므로 빈 입력의 합계인 `0`이 나온다. 두 번째 계산이 숫자 세 개를 다시 더한 것이 아니다.

![같은 제너레이터 g의 첫 순회는 10, 20, 30으로 합계 60을 만들고 소진 후 두 번째 순회는 합계 0이 되는 과정](/assets/img/2026-12-13-python-generator-exhaustion-guide-consumption.png)
_변수 이름이 그대로여도 제너레이터의 실행 상태는 앞으로 진행한다. 재사용한다고 처음으로 돌아가지 않는다._

제너레이터 함수 호출은 제너레이터 객체를 만든다. 순회를 시작하면 함수 본문이 실행되고, `yield`에서 값을 내보낸 뒤 중단되었다가 다음 요청에서 이어진다. 이 동작은 [Python 함수형 프로그래밍 HOWTO](https://docs.python.org/3.13/howto/functional.html#generators)에 설명되어 있다.

## 리스트와 리스트의 이터레이터도 구분한다

**iterable**은 순회에 필요한 이터레이터를 얻을 수 있는 객체이고, **iterator**는 다음 항목을 제공하며 진행 상태를 유지하는 객체다. 이터레이터 자신도 iterable이다.

리스트는 다시 순회할 때 새 이터레이터를 얻을 수 있다. 반면 한 번 만든 리스트 이터레이터를 반복해서 쓰면 그 이터레이터도 소진된다.

```python
source = [10, 20, 30]
iterator = iter(source)

print(list(iterator))
print(list(iterator))
print(source)
```

```text
[10, 20, 30]
[]
[10, 20, 30]
```

이터레이터를 소비했다고 원본 리스트의 항목이 삭제되지는 않는다. 리스트에서 새로 시작하려면 `iter(source)`로 새 이터레이터를 만들 수 있다. 리스트와 이터레이터의 관계는 [Python 튜토리얼의 이터레이터 설명](https://docs.python.org/3.13/tutorial/classes.html#iterators)을 참고하자.

제너레이터는 `iter(g)`를 호출해도 새로 시작하지 않는다.

```python
g = numbers()
print(iter(g) is g)
```

```text
True
```

이터레이터의 `__iter__()`는 자기 자신을 반환한다. 소진되어 `StopIteration`을 낸 이터레이터는 이후에도 종료 상태를 유지해야 한다. 이 규칙은 [Python 이터레이터 프로토콜](https://docs.python.org/3.13/library/stdtypes.html#iterator-types)에 명시되어 있다.

## next로 하나 확인해도 그 항목은 소비된다

디버깅하면서 첫 항목만 확인하는 코드도 진행 상태를 바꾼다.

```python
g = numbers()
print(next(g))
print(list(g))
print(list(g))
```

```text
10
[20, 30]
[]
```

`next(g)`가 꺼낸 `10`은 다음 `list(g)`에 다시 들어가지 않는다. 로그 출력을 위해 `list(g)` 전체를 만들어 보는 경우에는 남은 항목이 모두 소비된다. 함수를 여러 개 연결하는 코드에서는 앞의 함수가 얼마나 읽었는지도 확인해야 한다. 앞서 다룬 [zip의 순회 중 길이 검사](/posts/python-zip-strict-guide/)에서도 입력 이터레이터가 소비된다는 점이 중요하다.

## 다시 읽어야 한다면 두 가지를 선택한다

### 입력에서 다시 계산할 수 있으면 새로 만든다

```python
print(sum(numbers()))
print(sum(numbers()))
```

```text
60
60
```

각 호출이 독립된 제너레이터 객체를 만든다. 다만 함수가 내부적으로 같은 외부 이터레이터를 공유하면 새 객체를 만들었어도 입력이 이미 소진되어 있을 수 있다. 입력 파일이나 외부 상태가 바뀌면 다시 읽은 결과도 달라질 수 있다. 이 예제는 함수 안의 고정된 숫자 세 개를 사용하므로 두 번 같은 값을 얻는다.

### 같은 결과를 여러 번 써야 하면 먼저 보관한다

```python
cached = list(numbers())
print(sum(cached))
print(sum(cached))
```

```text
60
60
```

`list()`는 제너레이터가 만든 항목들을 메모리에 보관한다. 이미 소진된 `g`에 나중에 `list(g)`를 호출해서는 지나간 값을 복원할 수 없다. 첫 소비 전에 보관해야 한다.

이 방법에는 메모리 비용이 있다. 큰 입력 전체를 저장할 수 있는지 판단하고, 끝이 없는 제너레이터를 그대로 리스트로 만들지 말자. 필요한 값들을 한 번의 순회에서 함께 계산하는 방법도 있다. 제너레이터와 리스트 컴프리헨션의 선택은 [Python 제너레이터 표현식 튜토리얼](https://docs.python.org/3.13/tutorial/classes.html#generator-expressions)과 연결해서 볼 수 있다.

| 필요한 동작 | 선택 | 확인할 조건 |
| --- | --- | --- |
| 한 번 읽으면서 처리 | 같은 제너레이터를 순회 | 앞 단계가 이미 소비했는지 |
| 입력에서 매번 다시 계산 | 제너레이터 함수를 새로 호출 | 입력 자체도 다시 읽을 수 있는지 |
| 동일한 결과를 반복 사용 | 처음에 리스트 등으로 보관 | 결과 크기가 메모리에 적합한지 |

## if g로 남은 항목을 확인할 수는 없다

리스트는 비어 있으면 거짓이지만, 제너레이터 객체의 참·거짓은 남은 항목 수를 뜻하지 않는다.

```python
g = numbers()
list(g)  # 끝까지 소비
print(bool(g))
print(next(g, "END"))
```

```text
True
END
```

따라서 `if g:`를 ‘아직 값이 남았으면’이라는 뜻으로 쓰지 않는다. 다음 값이 필요하면 `next()`와 종료 처리를 사용하되, 값을 얻는 순간 그 값은 소비된다는 점을 기억하자. 여기서는 예제의 값이 정수뿐이라 문자열 `"END"`로 종료를 구분했다. 일반적인 데이터에서는 정상 값과 겹치지 않는 표시 객체를 정할 수 있다. 참·거짓 판정의 일반 규칙은 [Python 내장 타입 문서](https://docs.python.org/3.13/library/stdtypes.html#truth-value-testing)를 참고하자.

## 전체 예제 실행하기

[제너레이터 소비 비교 예제 다운로드](/assets/code/python-generator-exhaustion-guide/generator_demo.py)를 저장한 폴더에서 실행한다. 표준 라이브러리만 사용하고 메모리 안에서만 동작한다.

```powershell
python .\generator_demo.py
```

실행해 확인한 출력은 다음과 같다.

```text
iter(g) is g: True
first sum: 60
second sum: 0
bool after exhaustion: True
next after exhaustion: END
one item: 10
remaining: [20, 30]
remaining again: []
fresh sums: 60 60
cached sums: 60 60
list iterator first: [10, 20, 30]
list iterator second: []
source unchanged: [10, 20, 30]
```

순회 결과가 예상보다 짧거나 두 번째 처리에서 비어 있다면, 값을 담는 객체와 진행 상태를 가진 객체를 구분해 보자. 어떤 함수가 먼저 소비했는지 찾고, 다시 계산할지 결과를 보관할지 정하면 흐름이 분명해진다.
