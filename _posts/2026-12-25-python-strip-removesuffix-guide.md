---
title: "Python strip과 removesuffix 차이: report.txt가 repor가 되는 이유"
description: "rstrip은 접미사가 아닌 문자 집합을 제거합니다. 파일명과 접두사 예제로 strip·removeprefix·removesuffix의 동작과 공백 처리 순서를 확인합니다."
date: 2026-12-25 17:22:44 +0900
categories: [Development, Python]
tags: [python, string, strip, removesuffix]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-25-python-strip-removesuffix-guide-handwritten-hero.png
  alt: "report.txt에서 rstrip은 repor를 반환하고 removesuffix는 report를 반환하는 비교"
---

파일명 문자열에서 `.txt`를 빼려고 `name.rstrip(".txt")`를 썼는데 `report.txt`가 `repor`로 바뀌는 경우가 있습니다. 확장자뿐 아니라 이름 끝의 `t`까지 제거된 것입니다.

**strip 계열은 지울 문자들의 집합을 받고, removeprefix와 removesuffix는 정확히 일치하는 접두사·접미사를 받습니다.** 이 차이를 알면 예상보다 많은 글자가 사라지는 문제를 피할 수 있습니다. 두 메서드가 도입된 배경도 [PEP 616](https://peps.python.org/pep-0616/)에 설명되어 있습니다.

이 글은 문자열 처리 예제이며 실제 파일을 바꾸거나 이름을 변경하지 않습니다. `removeprefix()`와 `removesuffix()`는 Python 3.9 이상에서 사용할 수 있습니다.

## rstrip은 오른쪽에서 문자 하나씩 검사한다

```python
name = "report.txt"
print("rstrip", repr(name.rstrip(".txt")))
print("removesuffix", repr(name.removesuffix(".txt")))
print("original", repr(name))
```

```text
rstrip 'repor'
removesuffix 'report'
original 'report.txt'
```

`rstrip(".txt")`에서 제거 대상은 `.`, `t`, `x`입니다. `t`를 두 번 적었다고 두 번만 제거하는 것도 아니고, `.txt`라는 순서를 찾는 것도 아닙니다.

오른쪽에서 `t → x → t → . → t`를 차례대로 제거하고 나면 `r`을 만납니다. `r`은 제거 대상이 아니므로 멈춰서 `repor`가 남습니다. 이 동작은 [Python rstrip 문서](https://docs.python.org/3/library/stdtypes.html#str.rstrip)의 문자 집합 규칙에 해당합니다.

![같은 report.txt 입력에서 rstrip은 끝의 t까지 지우고 removesuffix는 .txt만 제거함](/assets/img/2026-12-25-python-strip-removesuffix-guide-character-set.png)
_오른쪽에서 계속 문자를 제거할지, 끝의 접미사 하나를 제거할지에 따라 결과가 달라집니다._

문자열 메서드의 반환값을 출력했을 뿐이므로 `name`은 여전히 `report.txt`입니다. 결과를 이후 처리에 쓰려면 `stem = name.removesuffix(".txt")`처럼 변수에 받아야 합니다.

## 접두사에서도 같은 실수를 할 수 있다

```python
host = "www.world.com"
print("lstrip", repr(host.lstrip("www.")))
print("removeprefix", repr(host.removeprefix("www.")))
```

```text
lstrip 'orld.com'
removeprefix 'world.com'
```

`lstrip("www.")`은 왼쪽의 `w`와 `.`을 계속 지웁니다. `www.` 뒤에 있는 `world`의 첫 `w`도 같은 문자라서 제거됩니다. 앞의 정확한 `www.`만 한 번 떼려면 `removeprefix("www.")`를 사용합니다.

| 메서드 | 제거 기준 | 검사하는 위치 |
| --- | --- | --- |
| `strip(chars)` | 지정한 문자들의 집합 | 양 끝 |
| `lstrip(chars)` | 지정한 문자들의 집합 | 왼쪽 끝 |
| `rstrip(chars)` | 지정한 문자들의 집합 | 오른쪽 끝 |
| `removeprefix(prefix)` | 일치하는 접두사 하나 | 시작 |
| `removesuffix(suffix)` | 일치하는 접미사 하나 | 끝 |

접두사·접미사의 정확한 정의는 [Python 문자열 메서드 문서](https://docs.python.org/3/library/stdtypes.html#str.removeprefix)에서 확인할 수 있습니다.

## 일치할 때 한 번만 제거하고, 없으면 값을 유지한다

```python
print("once", repr("report.txt.txt".removesuffix(".txt")))
print("missing", repr("report.csv".removesuffix(".txt")))
print("case", repr("report.TXT".removesuffix(".txt")))
```

```text
once 'report.txt'
missing 'report.csv'
case 'report.TXT'
```

끝에 `.txt`가 두 번 붙어 있어도 한 번의 호출에서는 하나만 제거합니다. 접미사가 없으면 예외를 내지 않고 같은 문자열 값을 반환하며, 대소문자도 구분합니다. 중간에 나타난 `.txt`를 모두 지우는 작업과도 다릅니다.

여러 종류의 접미사를 허용하거나 대소문자를 무시할지는 별도의 입력 규칙입니다. 문자열 뒤에 `.txt`가 정확히 붙은 경우만 처리하려는 코드에 임의로 소문자 변환을 넣으면 원래 이름 자체가 바뀔 수 있으므로, 필요한 정책부터 정하는 편이 좋습니다.

## 공백 정리와 접미사 제거는 순서를 구분한다

```python
text = "  report.txt \n"
print("raw_suffix", repr(text.removesuffix(".txt")))
print("strip", repr(text.strip()))
print("normalized", repr(text.strip().removesuffix(".txt")))
```

```text
raw_suffix '  report.txt \n'
strip 'report.txt'
normalized 'report'
```

원래 문자열은 줄바꿈으로 끝나기 때문에 `.txt`가 끝에 있지 않습니다. 인수 없는 `strip()`은 양 끝 공백 문자를 제거하고, 그 결과에 `removesuffix()`를 적용하면 `report`가 됩니다. 여기서 `repr()`는 공백과 줄바꿈을 보이게 하기 위해 사용했습니다.

사용자 입력에서 바깥 공백을 무시하기로 했다면 이 순서가 유용합니다. 반면 공백이 실제 이름의 일부인 데이터라면 먼저 `strip()`을 호출해도 되는지 확인해야 합니다. [strip 공식 문서](https://docs.python.org/3/library/stdtypes.html#str.strip)는 인수를 생략했을 때 공백 문자를 제거한다고 설명합니다.

## 전체 예제 실행하기

[실행 파일 다운로드](/assets/code/python-strip-removesuffix-guide/strip_demo.py)를 저장한 폴더에서 실행합니다. Python 3.9 이상이 필요하고 추가 패키지는 사용하지 않습니다.

```console
python strip_demo.py
```

앞의 코드 블록에서 본 결과를 순서대로 출력합니다.

```text
rstrip 'repor'
removesuffix 'report'
original 'report.txt'
lstrip 'orld.com'
removeprefix 'world.com'
once 'report.txt'
missing 'report.csv'
case 'report.TXT'
raw_suffix '  report.txt \n'
strip 'report.txt'
normalized 'report'
```

문자열 끝의 '여러 문자 중 어느 것이든' 제거하려면 `rstrip`, '이 접미사 하나'를 제거하려면 `removesuffix`가 의도를 드러냅니다. 테스트할 때는 이름 자체가 `t`·`x` 등 제거 대상 문자로 끝나는 사례도 넣어 보면 차이를 쉽게 발견할 수 있습니다.
