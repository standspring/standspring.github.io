---
title: "Python 리스트 복사 후 원본도 바뀌는 이유: 얕은 복사와 deepcopy 비교"
description: "리스트 안에 딕셔너리가 있는 주문 예제로 대입, list.copy, deepcopy를 비교합니다. 바깥 리스트 추가와 안쪽 항목 수정의 차이를 실행하고 is와 ==의 용도를 구분합니다."
date: 2026-12-10 17:18:58 +0900
categories: [Development, Python]
tags: [Python, 리스트, 딕셔너리, deepcopy, 얕은복사, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-10-python-shallow-deep-copy-guide-handwritten-hero.png
  alt: "리스트의 바깥 구조와 안쪽 딕셔너리를 구분해 얕은 복사와 깊은 복사를 비교하는 과정"
---

주문 목록을 복사해서 수량만 바꿨는데 원본 주문의 수량도 바뀐다. `copy()`를 호출했으니 완전히 독립적일 것이라고 생각하면 당황하기 쉽다.

리스트 안에 딕셔너리나 다른 리스트가 있으면 **어느 단계까지 새 객체를 만들었는지** 확인해야 한다. Python 3.10 이상에서 실행할 수 있는 작은 주문 목록으로 대입·얕은 복사·깊은 복사를 비교해 보자. 예제는 메모리 안에서만 동작하며 파일을 변경하지 않는다.

## 대입은 새 이름으로 같은 객체를 가리킨다

```python
original = [{"name": "pen", "quantity": 2}]
alias = original

print(alias is original)
```

```text
True
```

두 이름이 같은 리스트를 가리킨다. 이 상태에서 `alias.append(...)`를 실행하면 `original`로 확인한 목록도 늘어난다. `alias`에 별도의 복사본이 생긴 것은 아니다.

대입과 복사의 기본 구분은 [Python copy 공식 문서](https://docs.python.org/3/library/copy.html)에 설명되어 있다.

## list.copy는 바깥 리스트를 새로 만든다

```python
original = [{"name": "pen", "quantity": 2}]
shallow = original.copy()

print(shallow is original)
print(shallow[0] is original[0])
```

```text
False
True
```

바깥 리스트는 다르지만 첫 번째 항목인 딕셔너리는 같다. 이것이 이 예제에서 확인할 얕은 복사다. `list.copy()`와 전체 슬라이스 `original[:]`의 기본 동작은 [Python 리스트 문서](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists)에서도 확인할 수 있다.

![얕은 복사의 두 리스트가 같은 딕셔너리를 참조하고 깊은 복사의 두 리스트는 이 예제의 항목을 각각 갖는 비교](/assets/img/2026-12-10-python-shallow-deep-copy-guide-nested-objects.png)
_겉의 컨테이너가 다른지와 안쪽 항목이 다른지는 별도로 확인한다._

안쪽 딕셔너리를 수정하면 공유 중인 값이 바뀐다.

```python
shallow[0]["quantity"] = 9
print(original[0]["quantity"])
```

```text
9
```

반면 바깥 리스트에 새 항목을 붙이는 작업은 다르다.

```python
shallow.append({"name": "notebook", "quantity": 1})
print(len(original), len(shallow))
```

```text
1 2
```

`append()`는 새 리스트 쪽의 항목 목록을 바꾼다. 원본 바깥 리스트는 별개이므로 길이가 늘어나지 않는다. “원본이 바뀐다”는 말만 외우기보다 어느 객체를 수정했는지 따라가 보는 편이 정확하다.

## 안쪽 항목도 분리하려면 deepcopy

다음 비교는 앞의 수정 결과와 섞이지 않도록 원본을 새로 만든다.

```python
from copy import deepcopy

original = [{"name": "pen", "quantity": 2}]
deep = deepcopy(original)
deep[0]["quantity"] = 7

print(deep[0] is original[0])
print(original[0]["quantity"], deep[0]["quantity"])
```

```text
False
2 7
```

이 리스트·딕셔너리 구조에서는 안쪽 딕셔너리도 새로 만들어진다. 원본 수량을 유지하면서 복사한 쪽의 수량만 바꿀 수 있다.

다만 `deepcopy()`를 모든 종류의 객체를 완전히 독립적으로 만드는 도구로 생각하지는 않는다. 사용자 정의 클래스는 복사 동작을 정할 수 있고, 파일·소켓 같은 자원은 일반 데이터와 다르게 다뤄야 한다. 복사할 필요가 없는 공유 데이터까지 복제할 수도 있다. 세부 제약은 [copy 문서의 깊은 복사 설명](https://docs.python.org/3/library/copy.html#copy.deepcopy)을 참고한다.

## 값이 같은지와 같은 객체인지는 다르다

```python
original = [{"name": "pen", "quantity": 2}]
copied = deepcopy(original)

print(original == copied)
print(original is copied)
```

```text
True
False
```

`==`는 이 목록의 내용이 같은지 확인하고, `is`는 같은 객체인지 확인한다. 복사 직후 값이 같다는 이유만으로 객체를 공유한다고 판단하지 않는다. 반대로 `is`를 숫자나 문자열 값 비교의 대용으로 쓰지 않는다.

## 한 번에 실행하는 비교 예제

[copy_demo.py 다운로드](/assets/code/python-shallow-deep-copy-guide/copy_demo.py)를 저장하고 PowerShell에서 실행한다.

```powershell
python .\copy_demo.py
```

이 프로그램은 원본 수량이 2일 때 세 방식을 준비한다. 얕은 복사 쪽 항목을 9로 바꾼 다음, 깊은 복사 쪽 항목을 7로 바꾼다.

```text
alias is original: True
shallow is original: False
shallow item is original item: True
deep item is original item: False
after shallow item edit: 9 2
lengths original/shallow/deep: 1 2 1
after deep item edit: 9 7
```

앞의 독립된 코드 조각과 달리 다운로드 예제는 한 실행 안에서 순서대로 비교하므로 마지막 원본 값은 9다. 깊은 복사본은 원본이 2였던 시점에 만들어 두었기 때문에 처음에는 2를 유지한다. 프로그램은 마지막 객체 관계와 값을 검사해 예상과 다르면 예외를 발생시킨다.

## 어떤 복사가 필요한지 정하는 기준

항목 자체는 공유해도 되고 순서나 개수만 따로 편집하려면 얕은 복사가 충분할 수 있다. 중첩된 항목을 원본과 독립적으로 수정해야 한다면 그 단계까지 분리하는 방식을 선택한다.

딕셔너리 항목을 하나씩 `item.copy()`하는 방법도 바깥보다 한 단계 더 분리할 수는 있다. 하지만 그 딕셔너리 안에 또 리스트가 있다면 여전히 공유할 수 있다. 데이터가 몇 단계로 중첩되어 있는지 확인하고 수정할 범위에 맞춰 판단해야 한다.

복사 관련 오류를 좁힐 때는 값 출력만 보지 말고 바깥 리스트와 수정할 안쪽 항목에 각각 `is`를 적용해 보자. 그다음 원본을 새로 만든 작은 예제로 `append()`와 안쪽 값 변경을 나눠 실행하면 공유되는 지점을 찾기 쉽다.
