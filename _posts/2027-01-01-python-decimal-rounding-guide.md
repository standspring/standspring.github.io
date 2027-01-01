---
title: "Python Decimal로 금액 반올림하기: 문자열 입력과 반올림 시점"
description: "round(2.675, 2)가 2.67이 되는 이유를 확인하고, Decimal 문자열 입력·quantize·반올림 모드·항목별 계산과 합계 계산의 차이를 실행 예제로 비교합니다."
date: 2027-01-01 17:19:55 +0900
categories: [Development, Python]
tags: [python, decimal, 반올림, 금액계산, quantize]
toc: true
toc_sticky: true
image:
  path: /assets/img/2027-01-01-python-decimal-rounding-guide-handwritten-hero.png
  alt: "문자열로 입력한 소수를 Decimal로 계산하고 정해진 시점과 규칙에 따라 반올림하는 과정"
---

금액을 소수 둘째 자리까지 반올림하려고 `round(2.675, 2)`를 실행했는데 `2.67`이 나옵니다. `Decimal(2.675)`로 바꾸기만 하면 해결될까요? **입력값이 이미 `float`라면 Decimal은 그 float 값을 정확히 옮길 뿐, 원래 의도한 십진수로 복구하지 않습니다.**

금액 계산에서는 숫자형 선택과 함께 입력 형식, 반올림 규칙, 반올림 시점을 정해야 합니다. Python 표준 라이브러리 `decimal`로 각각을 구분해 보겠습니다. 아래 금액과 소수 둘째 자리 규칙은 계산 원리를 설명하기 위한 예시이며, 특정 통화나 서비스의 정산 규칙을 전제하지 않습니다.

## Decimal에는 원래 십진수 문자열을 전달하기

```python
from decimal import Decimal, ROUND_HALF_UP

print(round(2.675, 2))
print(Decimal(2.675))
print(Decimal('2.675').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
```

실행 결과입니다.

```text
2.67
2.67499999999999982236431605997495353221893310546875
2.68
```

`float`는 이진 부동소수점입니다. `2.675`라는 십진수를 정확히 표현하지 못하므로, 저장된 값에 반올림을 적용하면 예상과 달라질 수 있습니다. `round()`가 고장 난 것이 아닙니다. 이 사례는 [Python round 공식 문서](https://docs.python.org/3.12/library/functions.html#round)에도 설명되어 있습니다.

`Decimal('2.675')`는 문자열에 적힌 십진수로 시작합니다. 정수도 `Decimal(100)`처럼 전달할 수 있습니다. 반면 `Decimal(2.675)`는 float에 저장된 값을 변환합니다. 생성자의 차이는 [decimal 공식 문서](https://docs.python.org/3.12/library/decimal.html#decimal.Decimal)에서 확인할 수 있습니다.

CSV나 입력 폼에서 받은 원래 숫자 문자열이 있다면, 중간에 `float()`를 거치지 않고 Decimal로 바꾸는 편이 의도를 보존하기 쉽습니다. `Decimal(str(float_value))`도 이미 float 계산에서 잃은 원래 입력이나 계산 정밀도를 되살리는 방법은 아닙니다.

## quantize로 소수 자릿수와 동점 처리 규칙 정하기

`quantize(Decimal('0.01'))`은 결과의 지수를 소수 둘째 자리에 맞춥니다. 반올림 모드도 명시하면 호출 지점에서 규칙을 읽을 수 있습니다.

```python
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP

value = Decimal('2.665')
cent = Decimal('0.01')
print(value.quantize(cent, rounding=ROUND_HALF_UP))
print(value.quantize(cent, rounding=ROUND_HALF_EVEN))
```

```text
2.67
2.66
```

두 후보에 정확히 같은 거리인 경우에 차이가 납니다.

| 모드 | 동점일 때의 선택 | `2.665` → 둘째 자리 | `-2.665` → 둘째 자리 |
| --- | --- | --- | --- |
| `ROUND_HALF_UP` | 0에서 멀어지는 쪽 | `2.67` | `-2.67` |
| `ROUND_HALF_EVEN` | 남는 마지막 숫자가 짝수인 쪽 | `2.66` | `-2.66` |

`ROUND_HALF_UP`의 이름을 보고 음수도 항상 더 큰 수로 보낸다고 해석하면 안 됩니다. 또한 두 모드 모두 가장 가까운 값으로 반올림하며, 위 표의 기준은 **정확한 동점**일 때 적용됩니다. 모드 정의는 [공식 반올림 상수 설명](https://docs.python.org/3.12/library/decimal.html#rounding-modes)을 참고하세요.

기본 Decimal 컨텍스트의 반올림 모드는 `ROUND_HALF_EVEN`입니다. 원하는 규칙이 `ROUND_HALF_UP`이라면 환경의 기본값에 기대지 말고 위처럼 지정합니다.

## 항목마다 반올림할지, 합계를 반올림할지

입력과 모드가 같아도 반올림 시점이 다르면 합계가 달라집니다. 소수 금액 `0.045`가 세 항목 있다고 가정하겠습니다.

```python
from decimal import Decimal, ROUND_HALF_UP

items = [Decimal('0.045')] * 3
cent = Decimal('0.01')

per_item = sum(
    (x.quantize(cent, rounding=ROUND_HALF_UP) for x in items),
    Decimal('0'),
)
raw_total = sum(items, Decimal('0'))
total_once = raw_total.quantize(cent, rounding=ROUND_HALF_UP)
print(raw_total)
print(per_item)
print(total_once)
```

```text
0.135
0.15
0.14
```

항목마다 `0.045`를 `0.05`로 만든 뒤 더하면 `0.15`입니다. 원래 값으로 더한 `0.135`를 마지막에 반올림하면 `0.14`입니다. 어느 쪽이 맞는지는 데이터형이 결정하지 않습니다. 서비스나 계약에서 요구하는 계산 단위를 먼저 확인해야 합니다.

![같은 0.045 세 항목을 각각 0.05로 반올림해 더한 0.15와 원래 합계 0.135를 마지막에 반올림한 0.14 비교](/assets/img/2027-01-01-python-decimal-rounding-guide-rounding-timing.png)
_같은 입력과 같은 HALF_UP 모드를 사용해도, 반올림을 수행하는 위치에 따라 합계가 달라집니다._

중간 단계마다 습관적으로 반올림하거나 출력용으로 만든 값을 다시 계산에 넣으면, 의도와 다른 결과를 만들 수 있습니다. 계산용 값과 표시용 값을 구분하고, 규칙에서 정한 단계에서만 반올림하세요.

## 정밀도와 소수 자릿수는 다른 설정

Decimal도 모든 연산을 무제한 정밀도로 수행하지 않습니다. 컨텍스트의 `prec`는 산술 연산 결과에 사용하는 **유효숫자 수**이며, 고정 소수 자릿수가 아닙니다. 초기 기본값은 28이지만 코드에서 변경할 수 있습니다.

```python
from decimal import Decimal, localcontext

with localcontext() as ctx:
    ctx.prec = 4
    print(Decimal('1') / Decimal('7'))
```

```text
0.1429
```

이 코드는 결과를 소수 넷째 자리로 고정하는 설정이 아닙니다. `1/7`의 결과를 유효숫자 네 자리로 계산한 것입니다. `localcontext()`를 사용하면 블록을 벗어났을 때 이전 컨텍스트로 돌아갑니다. [컨텍스트 공식 설명](https://docs.python.org/3.12/library/decimal.html#decimal.localcontext)

문자열로 Decimal을 생성할 때 입력 자릿수가 곧바로 `prec`에 맞춰 잘리는 것은 아닙니다. 이후 산술 연산에서 정밀도 제한이 적용됩니다. 큰 금액이나 여러 단계의 곱셈·나눗셈을 다룬다면 계산에 필요한 정밀도도 따로 검토해야 합니다. `quantize()` 결과의 유효숫자가 컨텍스트 정밀도를 넘으면 `InvalidOperation`이 발생할 수 있습니다.

또 한 가지 주의할 점은 다음 코드입니다.

```python
print(Decimal('1.03').quantize(Decimal('0.05'), rounding=ROUND_HALF_UP))
# 1.03
```

`quantize`는 두 번째 인자의 **지수**를 맞춥니다. `0.05`의 배수 단위로 반올림하는 명령이 아닙니다. 따라서 이 경우에도 소수 둘째 자리인 `1.03`이 유지됩니다. 정확한 동작은 [quantize 문서](https://docs.python.org/3.12/library/decimal.html#decimal.Decimal.quantize)에 나와 있습니다.

## 전체 예제 실행과 결과 확인

[전체 실행 파일 decimal_demo.py](/assets/code/python-decimal-rounding-guide/decimal_demo.py)를 저장한 폴더에서 다음 명령을 실행합니다. Python 3.10 이상에서 표준 라이브러리만 사용하며, 파일이나 외부 시스템을 변경하지 않습니다.

```console
python decimal_demo.py
```

Python 3.12.14에서 실제 실행하고 주요 결과를 `assert`로 확인한 출력입니다. 전체 예제는 `localcontext()` 안에서 정밀도 28과 `ROUND_HALF_EVEN`을 지정하고, 필요한 `quantize()` 호출에는 반올림 모드를 직접 전달합니다.

```text
float round: 2.67
from float: 2.67499999999999982236431605997495353221893310546875
from string HALF_UP: 2.68
2.665: HALF_UP=2.67, HALF_EVEN=2.66
-2.665: HALF_UP=-2.67, HALF_EVEN=-2.66
raw total: 0.135
round each then sum: 0.15
sum then round: 0.14
quantize 0.05: 1.03
precision 4, 1/7: 0.1429
```

실제 입력을 처리하는 코드로 확장할 때는 숫자 문자열의 문법뿐 아니라 허용 범위와 유한한 값인지도 검사해야 합니다. Decimal은 `NaN`과 `Infinity`도 표현할 수 있으므로, 객체를 만들 수 있다는 것만으로 유효한 금액이 되지는 않습니다. 이 예제는 고정된 정상 입력으로 계산 원리를 확인하는 범위입니다.

금액이 예상과 다르다면 먼저 **원래 입력이 문자열이었는지, 반올림 모드가 무엇인지, 어느 단계에서 반올림했는지**를 순서대로 확인하세요. Decimal을 쓰는 것과 계산 규칙을 정하는 것은 함께 이루어져야 합니다.
