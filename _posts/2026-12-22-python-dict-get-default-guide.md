---
title: "Python dict.get 기본값: None·0·빈 문자열을 구분해서 읽기"
description: "dict.get의 기본값은 키가 없을 때만 적용됩니다. or로 0을 덮어쓰는 실수를 막고, None 처리와 기본값 함수의 실행 시점을 예제로 확인합니다."
date: 2026-12-22 17:20:08 +0900
categories: [Development, Python]
tags: [python, dictionary, none, configuration]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-22-python-dict-get-default-guide-handwritten-hero.png
  alt: "키 없음과 None 및 0을 구분하는 Python 딕셔너리 기본값 선택"
---

재시도 횟수 설정에서 `0`을 '재시도하지 않음'으로 쓰기로 했다고 가정해 봅시다. 설정을 읽는 코드가 `config.get("retries") or 3`이면 사용자가 넣은 0이 3으로 바뀝니다. 반대로 `config.get("retries", 3)`은 값이 `None`일 때 3을 주지 않습니다.

두 식이 고장 난 것은 아닙니다. **키가 없는 경우와 값이 거짓으로 판단되는 경우를 서로 다른 기준으로 처리**하기 때문입니다. 이 글의 코드는 일반적인 내장 `dict`를 사용합니다.

## get의 기본값은 키가 없을 때만 적용된다

```python
print({}.get("retries", 3))
print({"retries": None}.get("retries", 3))
print({"retries": 0}.get("retries", 3))
print({"retries": ""}.get("retries", 3))
```

```text
3
None
0

```

마지막 출력은 빈 줄입니다. 키가 있으면 저장된 값이 `None`이든 0이든 빈 문자열이든 그대로 반환합니다. 두 번째 인수를 생략하면 키가 없을 때의 기본값은 `None`입니다. [Python의 dict.get 문서](https://docs.python.org/3/library/stdtypes.html#dict.get)가 이 동작을 정의합니다.

`get()`으로 읽는 것만으로 딕셔너리에 기본값이 저장되지는 않습니다.

```python
config = {}
print(config.get("retries", 3))
print(config)
```

```text
3
{}
```

따라서 나중에 `config["retries"]`로 접근하면 여전히 `KeyError`가 납니다. 필수 항목이 빠진 것을 오류로 처리해야 한다면 처음부터 `config["retries"]`를 사용하는 편이 의도를 드러냅니다.

## or를 붙이면 0도 기본값으로 바뀐다

![키가 없으면 get이 3을 반환하고 저장된 0은 유지하지만 or는 0을 3으로 바꿈](/assets/img/2026-12-22-python-dict-get-default-guide-missing-zero.png)
_get은 키의 존재 여부를 보고, or는 왼쪽 값의 참·거짓을 봅니다._

`x or 3`은 `x`가 참이면 `x`를, 거짓이면 3을 반환합니다. `None`, `False`, 숫자 0, 빈 문자열과 빈 컨테이너는 거짓으로 판단됩니다. 자세한 규칙은 [참값 검사와 불리언 연산 문서](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)에 있습니다.

다음 표는 같은 입력을 세 가지 정책으로 읽은 결과입니다. `None만 대체` 열은 바로 다음 절의 함수를 사용합니다.

| 설정 | `get("retries", 3)` | `get("retries") or 3` | None만 대체 |
| --- | --- | --- | --- |
| 키 없음 | `3` | `3` | `3` |
| `None` | `None` | `3` | `3` |
| `0` | `0` | `3` | `0` |
| `""` | `""` | `3` | `""` |
| `False` | `False` | `3` | `False` |
| `2` | `2` | `2` | `2` |

빈 문자열을 '설명 표시 안 함'으로 쓰거나 `False`를 '기능 비활성화'로 쓴다면, `or`로 기본값을 붙이는 순간 그 의도가 사라질 수 있습니다. 거짓으로 판단되는 값을 모두 대체하겠다는 정책일 때 `or`가 적합합니다.

## 키 없음과 None만 대체하려면 명시적으로 비교하기

```python
def retries_or_default(config, default=3):
    value = config.get("retries")
    return default if value is None else value
```

이 함수는 키가 없거나 값이 `None`일 때만 기본값을 반환합니다. 0·빈 문자열·`False`는 보존합니다. 여기서는 기본값 선택만 하므로, 빈 문자열 등을 유효한 재시도 횟수로 인정한다는 뜻은 아닙니다. 실제 설정 처리에서는 그 뒤에 필요한 타입과 범위를 검사해야 합니다.

키 누락과 명시적인 `None` 자체를 구분해야 할 때는 멤버십 검사가 간단합니다.

```python
config = {"retries": None}
print("retries" in config)
print(config.get("retries"))
```

```text
True
None
```

`get()`의 반환값이 `None`이라는 사실만으로 키가 없다고 판단하면 안 됩니다.

## 기본값에 넣은 함수는 키가 있어도 실행된다

`config.get("retries", build_default())`에서 함수 호출은 '필요하면 실행할 작업'으로 전달되지 않습니다. 먼저 `build_default()`를 실행하고 그 반환값을 두 번째 인수로 전달합니다. 함수 호출 전에 인수 식을 평가하는 규칙은 [Python 호출 표현식 문서](https://docs.python.org/3/reference/expressions.html#calls)에 설명되어 있습니다.

```python
calls = []

def build_default():
    calls.append("built")
    return 3

config = {"retries": 0}
result = config.get("retries", build_default())
print(result, calls)
```

```text
0 ['built']
```

저장된 0을 반환했지만 기본값 함수도 실행되었습니다. 파일 읽기처럼 비용이 있거나 부수 효과가 있는 기본값은, 키가 없을 때만 실행하도록 분기할 수 있습니다.

```python
calls.clear()
if "retries" in config:
    result = config["retries"]
else:
    result = build_default()
print(result, calls)
```

```text
0 []
```

이 분기는 **키 누락만 대체**하는 정책입니다. 앞 절의 '키 누락 또는 None 대체'와 구분해서 선택하면 됩니다.

## 전체 예제 실행하기

[실행 파일 다운로드](/assets/code/python-dict-get-default-guide/get_demo.py)를 저장한 폴더에서 아래 명령을 실행합니다. Python 표준 기능만 사용하므로 추가 패키지가 필요 없습니다.

```console
python get_demo.py
```

각 데이터 행은 차례대로 `get(키, 3)`, `get(키) or 3`, `None만 대체`의 결과입니다. `repr()`로 출력해 빈 문자열과 `False`도 구별할 수 있게 했습니다.

```text
missing 3 3 3
none None 3 3
zero 0 3 0
empty '' 3 ''
false False 3 False
two 2 2 2
read 3 {}
present True
eager 0 ['built']
conditional 0 []
```

기본값을 정하기 전에는 '없다'의 의미부터 결정해 보세요. 키 누락만 뜻한다면 `get(키, 기본값)`, 누락과 `None`을 함께 뜻한다면 `is None` 검사, 거짓으로 판단되는 모든 값을 뜻한다면 `or`가 각각 그 의도를 나타냅니다.
