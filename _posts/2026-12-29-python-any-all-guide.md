---
title: "Python any와 all 사용법: 빈 목록 결과와 단락 평가"
description: "any([])는 False, all([])는 True인 이유를 살펴보고, 제너레이터식과 리스트 컴프리헨션의 조건 계산 횟수를 실행 예제로 비교합니다."
date: 2026-12-29 17:25:07 +0900
categories: [Development, Python]
tags: [python, any, all, generator, short-circuit]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-29-python-any-all-guide-handwritten-hero.png
  alt: "빈 입력에서 any는 False, all은 True이며 조건이 결정되면 검사를 멈춤"
---

여러 값 중 하나라도 조건을 만족하는지 확인할 때는 `any()`, 모든 값이 만족하는지 확인할 때는 `all()`을 사용할 수 있습니다. 다만 입력이 비어 있을 때의 결과와 조건식을 언제 계산하는지를 알아야 검증 코드를 의도대로 작성할 수 있습니다.

## 빈 목록에서 any는 False, all은 True

두 함수는 iterable의 원소를 참·거짓으로 판정하고 Boolean 값을 반환합니다. 규칙은 [Python 공식 내장 함수 문서](https://docs.python.org/3/library/functions.html#all)에 정리되어 있습니다.

| 입력 | `any(입력)` | `all(입력)` |
| --- | --- | --- |
| `[False, True]` | `True` | `False` |
| `[True, True]` | `True` | `True` |
| `[False, False]` | `False` | `False` |
| `[]` | `False` | `True` |

`any`는 참인 원소를 만나면 `True`를 반환하고, 끝까지 찾지 못하면 `False`가 됩니다. `all`은 거짓인 원소를 만나면 `False`를 반환하고, 그런 원소 없이 끝나면 `True`가 됩니다. 빈 입력에서는 검사할 원소가 없으므로 각각 마지막 경우에 해당합니다.

따라서 `all(values)`가 참이라는 사실만으로 **검사 대상이 한 개 이상 있었다**고 판단할 수는 없습니다.

## 필수 입력이 하나 이상 있어야 한다면

아래 예제에서는 `fields`를 **문자열을 담은 목록**으로 정합니다. 각 문자열이 비어 있지 않고 목록에도 원소가 있어야 통과하도록 만들겠습니다.

```python
fields = []
valid = bool(fields) and all(fields)
print(valid)  # False
```

`bool(fields)`는 목록 자체가 비어 있는지 확인하고, `all(fields)`는 원소들의 참·거짓을 확인합니다. 문자열 `""`는 거짓이지만 `" "`와 `"False"`는 비어 있지 않아 참입니다. 숫자 `0`과 `None`도 거짓으로 판정됩니다. 이 구분은 [참·거짓 판정 공식 문서](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)에서 확인할 수 있습니다.

공백만 있는 문자열까지 거부하려면 `bool(fields) and all(value.strip() for value in fields)`처럼 업무 조건을 명시해야 합니다. 이 표현은 원소가 모두 문자열이라는 전제이며, 문자열 외의 값이 섞여 있다면 타입과 허용 조건도 따로 정해야 합니다.

## 제너레이터식과 목록은 조건 계산 시점이 다르다

숫자 `[0, 3, 5]`에 `n > 0`을 적용해 보겠습니다. `any(n > 0 for n in numbers)`는 0, 3 순서로 조건을 계산하고 참을 찾으면 멈춥니다. 반면 `any([n > 0 for n in numbers])`는 함수에 넘길 목록을 만들면서 세 조건을 먼저 계산합니다.

![제너레이터식은 0과 3에서 조건을 계산한 뒤 멈추고 목록 방식은 0·3·5의 조건을 먼저 모두 계산함](/assets/img/2026-12-29-python-any-all-guide-evaluation.png)
_비교 조건은 모두 `n > 0`이며, 표시한 검사 횟수는 이 조건식의 계산 횟수입니다._

두 표현에서 `any`의 결과는 같지만 조건 계산 횟수는 다릅니다. `all`도 같은 차이가 있습니다. 이 입력에서 제너레이터식은 첫 값 0에서 거짓이므로 멈추고, 목록 방식은 세 조건을 계산한 뒤 `all`에 전달합니다.

## 실행 로그로 확인하기

[전체 실행 예제](/assets/code/python-any-all-guide/any_all_demo.py)는 조건을 계산할 때마다 숫자를 `seen` 목록에 기록합니다. Python 3에서 별도 패키지 없이 실행할 수 있습니다.

```console
python any_all_demo.py
```

로컬에서 실행한 결과는 다음과 같습니다.

```text
empty any False
empty all True
fields [] all True required False
fields ['Ada', 'Seoul'] all True required True
fields ['Ada', ''] all False required False
any generator True seen [0, 3]
any list True seen [0, 3, 5]
all generator False seen [0]
all list False seen [0, 3, 5]
```

여기서 `seen`은 함수가 방문한 숫자를 관찰하기 위한 기록입니다. 모든 항목의 오류를 모으거나 반드시 수행해야 하는 저장 작업을 `any`·`all` 안에 넣으면, 단락 평가 때문에 뒤쪽 작업이 실행되지 않을 수 있습니다. 그런 작업은 명시적인 반복문으로 수행하고 결과 판정은 별도로 하는 편이 명확합니다.

## 같은 iterator를 다시 쓰면 남은 원소부터 진행한다

목록은 다시 순회할 수 있지만 제너레이터 객체는 이미 소비한 원소를 되돌려 주지 않습니다. 다음 코드는 앞 예제와 별도로 새 제너레이터를 만드는 예입니다.

```python
checks = (n > 0 for n in [0, 3, 5])
print(any(checks))   # True: 0과 3을 소비
print(list(checks))  # [True]: 5의 결과만 남음
```

단락 평가는 남은 원소를 보존할 수 있지만, 처음부터 다시 검사할 수 있게 해 주지는 않습니다. iterator 소비 자체가 낯설다면 [Python 제너레이터를 두 번 순회하면 비는 이유](/posts/python-generator-exhaustion-guide/)도 함께 확인할 수 있습니다.

조건 판정 코드를 작성할 때는 빈 입력을 허용할지, 원소의 어떤 값을 참으로 볼지, 첫 결과가 정해진 뒤 멈춰도 되는지를 차례로 정하면 됩니다.
