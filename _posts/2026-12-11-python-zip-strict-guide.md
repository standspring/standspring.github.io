---
title: "Python zip에서 마지막 항목이 사라질 때: strict=True와 길이 검사"
description: "길이가 다른 목록을 zip으로 묶을 때 생기는 항목 누락을 확인합니다. strict=True의 오류 발생 시점, 처리 전 목록 준비, zip_longest의 빈칸 채우기를 실행 예제로 비교합니다."
date: 2026-12-11 17:24:04 +0900
categories: [Development, Python]
tags: [Python, zip, 리스트, 이터레이터, 데이터검증, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-11-python-zip-strict-guide-handwritten-hero.png
  alt: "상품 이름 세 개와 수량 두 개를 묶으며 누락을 발견하고 처리 전에 길이를 확인하는 과정"
---

상품 이름은 세 개인데 수량은 두 개다. 두 목록을 `zip()`으로 묶어 출력하면 오류 없이 두 줄만 나온다. 마지막 상품을 빠뜨렸다는 사실을 프로그램이 알려 주지 않는 것이다.

같은 위치의 값끼리 반드시 한 쌍을 이뤄야 한다면 `strict=True`를 사용할 수 있다. 다만 **오류를 발견하는 시점은 순회 중**이다. 이미 처리한 작업까지 취소해 주지는 않는다. Python 3.10 이상에서 실행할 수 있는 작은 상품 목록으로 이 차이를 살펴보자.

## 기본 zip은 짧은 쪽이 끝나면 멈춘다

```python
names = ["pen", "cup", "bag"]
quantities = [2, 1]

print(list(zip(names, quantities)))
```

```text
[('pen', 2), ('cup', 1)]
```

`zip()`은 각 입력에서 같은 순서의 항목을 하나씩 가져와 튜플로 묶는다. 기본 동작에서는 입력 하나가 끝나면 결과도 끝난다. `bag`에 대응하는 수량이 없어도 예외가 발생하지 않는다. 원본 `names` 리스트에서 `bag`가 삭제된 것은 아니며, 묶인 결과에 들어가지 않은 것이다. 이 동작은 [Python zip 공식 문서](https://docs.python.org/3.13/library/functions.html#zip)에 설명되어 있다.

![동일한 상품 이름 세 개와 수량 두 개를 기본 zip과 strict 옵션으로 묶었을 때 두 쌍 이후의 동작 비교](/assets/img/2026-12-11-python-zip-strict-guide-pairing.png)
_두 방식 모두 앞의 두 쌍은 만든다. 기본 방식은 종료하고, strict 옵션은 길이 불일치를 오류로 알린다._

## strict=True는 누락을 오류로 드러낸다

```python
try:
    rows = list(zip(names, quantities, strict=True))
except ValueError:
    print("상품 이름과 수량의 개수가 다릅니다.")
```

```text
상품 이름과 수량의 개수가 다릅니다.
```

`strict=True`는 입력들이 같은 길이로 끝나야 한다는 조건을 추가한다. 이 예에서는 `list()`가 끝까지 순회하는 동안 길이 차이를 발견하여 `ValueError`가 발생한다. `rows`에 완성된 결과가 대입되지는 않는다. 기존에 `rows`가 있었다면 그 값이 자동으로 비워지는 것도 아니다.

이 옵션은 Python 3.10에 도입되었다. 도입 배경과 오류 발생 규칙은 [PEP 618](https://peps.python.org/pep-0618/)에서 확인할 수 있다.

길이가 같으면 정상적으로 세 쌍이 만들어진다.

```python
print(list(zip(names, [2, 1, 3], strict=True)))
```

```text
[('pen', 2), ('cup', 1), ('bag', 3)]
```

## 오류 전에 처리한 항목은 남을 수 있다

`strict=True`를 입력 전체에 대한 사전 검사로 생각하면 곤란하다. 다음 예제는 각 쌍을 처리했다는 표시로 메모리의 리스트에 추가한다.

```python
processed = []

try:
    for row in zip(names, quantities, strict=True):
        processed.append(row)
except ValueError:
    print("길이 불일치 발견")

print(processed)
```

```text
길이 불일치 발견
[('pen', 2), ('cup', 1)]
```

앞의 두 쌍은 반복문 본문에 도달했다. 세 번째 쌍을 만들 수 없다는 사실을 발견해도 `append()` 두 번의 결과가 되돌아가지는 않는다. 파일 저장이나 외부 요청을 반복문 안에서 실행했다면 그 작업 역시 zip이 취소해 주지 않는다.

또한 `zip(...)` 객체를 만들기만 하거나, 앞부분만 꺼내고 `break`로 멈추면 뒤쪽 길이 불일치를 발견하지 못할 수 있다. 입력이 제너레이터라면 순회하면서 값이 소비된다. 검증에 실패한 이터레이터를 처음부터 다시 읽을 수 있다고 가정하지 말자. 이 오류 시점은 [PEP 618의 명세](https://peps.python.org/pep-0618/#specification)와도 일치한다.

## 작은 유한 입력은 먼저 준비하고 나중에 처리한다

앞의 일부 항목만 처리되는 일을 피하려면, 감당할 수 있는 크기의 유한 입력을 먼저 완성된 목록으로 준비할 수 있다.

```python
def make_rows(names, quantities):
    return list(zip(names, quantities, strict=True))


ready = []
try:
    ready = make_rows(names, quantities)
except ValueError:
    print("입력을 고친 뒤 다시 실행하세요.")
else:
    for name, quantity in ready:
        print(name, quantity)  # 실제 처리는 준비에 성공한 뒤 수행
```

길이가 다르면 `make_rows()`가 결과를 반환하지 못하므로 `else` 안의 처리는 시작하지 않는다. 다운로드 예제에서도 실패 후 `ready`는 처음 값인 빈 리스트로 남는다. 이 방식이 되돌려 주는 것은 외부 작업이 아니라, **후속 처리를 시작하기 전에 결과 전체를 얻는 순서**다. 입력 제너레이터 자체가 수행하는 부수 효과까지 막지는 않는다.

`list()`는 모든 결과를 메모리에 보관한다. 큰 입력이나 끝이 없는 입력에 그대로 적용해서는 안 된다. 변경되지 않는 두 리스트처럼 길이를 바로 알 수 있는 입력이라면 다음처럼 먼저 검사할 수도 있다.

```python
if len(names) != len(quantities):
    raise ValueError("상품 이름과 수량의 개수가 다릅니다.")

for name, quantity in zip(names, quantities, strict=True):
    print(name, quantity)
```

일반적인 제너레이터에는 `len()`을 쓸 수 없다. 스트림 처리가 필요하다면 부분 처리 허용 여부와 실패 후 재시도 방식을 별도로 정해야 한다. 데이터베이스 변경의 원자성이 필요할 때는 [트랜잭션의 commit과 rollback](/posts/sqlite-transaction-commit-rollback-guide/)처럼 저장 계층의 기능도 함께 고려한다.

## 길이가 달라도 남은 항목을 보여 주려면 zip_longest

수량이 비어 있는 상품까지 보고서에 표시하려는 경우에는 길이 차이 자체가 오류가 아닐 수 있다. 이때는 빈칸에 무엇을 넣을지 정한다.

```python
from itertools import zip_longest

print(list(zip_longest(names, quantities, fillvalue=None)))
```

```text
[('pen', 2), ('cup', 1), ('bag', None)]
```

`zip_longest()`는 가장 긴 입력이 끝날 때까지 진행하며 부족한 자리를 `fillvalue`로 채운다. 기본값도 `None`이다. 자세한 동작은 [itertools 공식 문서](https://docs.python.org/3.13/library/itertools.html#itertools.zip_longest)를 참고할 수 있다.

여기서 `None`을 수량 0으로 자동 해석해서는 안 된다. 수량 정보가 없는 것과 수량이 실제로 0인 것은 다를 수 있다. 원래 데이터에 `None`도 허용된다면 별도의 표시값을 정해 구분한다.

| 입력에 대한 의도 | 선택 | 길이가 다를 때 |
| --- | --- | --- |
| 겹치는 부분만 필요하다 | `zip(a, b)` | 짧은 입력에서 종료 |
| 반드시 같은 개수여야 한다 | `zip(a, b, strict=True)` | 순회 중 `ValueError` |
| 남은 항목도 표시해야 한다 | `zip_longest(a, b, fillvalue=...)` | 빈자리를 채우며 계속 진행 |

어느 방식도 상품 이름을 검색해 같은 상품끼리 연결하는 조인은 아니다. 길이가 같아도 순서가 어긋나면 잘못된 수량과 묶인다. 위치가 아닌 상품 코드로 연결해야 하는 데이터라면 키를 기준으로 대응 관계를 만들어야 한다.

## 전체 예제 실행하기

[zip 비교 예제 다운로드](/assets/code/python-zip-strict-guide/zip_demo.py)를 저장한 폴더에서 실행한다. 표준 라이브러리만 사용하고 파일이나 외부 시스템을 변경하지 않는다.

```powershell
python .\zip_demo.py
```

예제를 실행해 확인한 출력은 다음과 같다.

```text
default: [('pen', 2), ('cup', 1)]
strict error: ValueError
already processed: [('pen', 2), ('cup', 1)]
prepare error: ValueError
ready after error: []
equal lengths: [('pen', 2), ('cup', 1), ('bag', 3)]
padded: [('pen', 2), ('cup', 1), ('bag', None)]
```

예상보다 처리 건수가 적을 때는 입력 길이와 zip의 종료 조건을 먼저 살펴보자. 반드시 대응해야 하는 입력에는 `strict=True`로 조건을 드러내고, 일부 처리도 허용하지 않는 작업은 처리를 시작하기 전에 입력을 준비하는 단계부터 분리하면 문제를 찾기 쉽다.
