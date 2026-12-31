---
title: "Python urlencode 사용법: +와 &가 들어간 URL 쿼리 만들기"
description: "C++ & Python을 검색어로 전달하는 예제로 urlencode와 parse_qs를 비교하고, 반복 키와 빈 값을 처리하는 방법을 확인합니다."
date: 2026-12-31 17:16:58 +0900
categories: [Development, Python]
tags: [python, urllib, urlencode, query-string, url]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-31-python-urlencode-query-guide-handwritten-hero.png
  alt: "검색어 C++ & Python을 URL 쿼리로 인코딩한 뒤 원래 값으로 복원하는 과정"
---

검색어를 URL 뒤에 그대로 붙이면 영문 단어는 잘 전달되는 것처럼 보여도 `+`나 `&`가 들어간 순간 뜻이 달라질 수 있습니다. `C++ & Python`을 검색어 하나로 보내려는 경우를 살펴보겠습니다.

## 문자열을 그대로 붙였을 때 달라지는 값

```python
from urllib.parse import parse_qs

query = 'q=' + 'C++ & Python'
print(repr(parse_qs(query)['q'][0]))
```

실행 결과는 `'C   '`입니다. C 다음에 공백 세 개가 있고, 원래 검색어의 뒷부분은 사라졌습니다. 이 쿼리 형식에서 `+`는 공백으로 해석되고 `&`는 필드를 나누기 때문입니다. 마지막 ` Python` 조각은 기본 파싱 설정에서 값 없는 필드로 무시됩니다.

값 안의 문자가 쿼리 구조로 읽히지 않도록, 키와 값을 분리한 상태에서 인코딩해야 합니다.

## urlencode에 원래 값을 넘기기

```python
from urllib.parse import urlencode

query = urlencode({'q': 'C++ & Python'})
url = 'https://example.com/search?' + query
print(url)
```

이 예제의 결과는 다음과 같습니다. 주소는 설명용이며 이 코드는 네트워크 요청을 보내지 않습니다.

```text
https://example.com/search?q=C%2B%2B+%26+Python
```

기본 `urlencode`에서는 원래 값의 `+`가 `%2B`, `&`가 `%26`, 공백이 `+`로 표현됩니다. 매개변수 쌍을 쿼리 문자열로 만드는 동작과 기본 `quote_plus` 사용은 [Python 공식 문서](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlencode)에서 확인할 수 있습니다.

![검색어의 더하기 기호와 앰퍼샌드가 쿼리에서는 %2B와 %26으로 표현되고 파싱 후 원래 검색어가 됨](/assets/img/2026-12-31-python-urlencode-query-guide-round-trip.png)
_중간 문자열의 모양은 달라져도, 파싱한 검색어는 원래 값과 같아야 합니다._

`urlencode`에는 `C%2B%2B...`처럼 미리 인코딩한 값을 넣지 않습니다. 예를 들어 원래 문자열로 `'C%2B'`를 전달하면 `%` 자체도 인코딩되어 `q=C%252B`가 됩니다. 원래 값과 전송용 문자열을 구분하면 중복 인코딩을 피할 수 있습니다.

## 같은 키에 여러 값이 필요하다면

태그 두 개를 보낼 때는 `(키, 값)` 쌍을 반복할 수 있습니다.

```python
from urllib.parse import urlencode

print(urlencode([('tag', 'python'), ('tag', 'web')]))
print(urlencode({'tag': ['python', 'web']}, doseq=True))
```

두 줄 모두 `tag=python&tag=web`을 출력합니다. 목록 값을 키별 쌍으로 펼칠 때는 `doseq=True`를 지정합니다. 이 옵션을 생략한 목록 값이 자동으로 반복 키가 된다고 가정하지 마세요.

## 빈 값은 파싱 옵션까지 확인하기

`note=`는 빈 문자열을 값으로 가진 매개변수입니다. `parse_qs`는 기본적으로 빈 값을 제외하므로, 빈 문자열을 보존하려면 `keep_blank_values=True`를 사용합니다. 반환값은 키마다 값의 목록을 담은 딕셔너리입니다. [parse_qs 문서](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.parse_qs)

[전체 실행 예제](/assets/code/python-urlencode-query-guide/query_demo.py)는 잘못 만든 검색어, 올바른 검색어, 반복 태그와 빈 메모를 한 번에 비교합니다. Python 3의 표준 라이브러리만 사용합니다.

```console
python query_demo.py
```

로컬에서 실행한 출력입니다.

```text
raw q 'C   '
url https://example.com/search?q=C%2B%2B+%26+Python
decoded q 'C++ & Python'
round_trip True
multi query q=C%2B%2B+%26+Python&tag=python&tag=web&note=
default parse {'q': ['C++ & Python'], 'tag': ['python', 'web']}
keep blanks {'q': ['C++ & Python'], 'tag': ['python', 'web'], 'note': ['']}
doseq tag=python&tag=web
```

`round_trip True`는 생성한 URL의 쿼리를 다시 파싱했을 때 검색어가 원래 문자열과 같다는 뜻입니다. 특정 서버가 이 매개변수를 지원하거나 요청을 처리했다는 결과는 아닙니다.

예제의 기준 주소에는 기존 쿼리와 `#fragment`가 없습니다. 이미 쿼리가 있는 URL 뒤에 다시 `?`를 붙이는 방식으로 확장해서는 안 됩니다. 또한 `urlencode`는 쿼리의 키·값을 만드는 데 사용하며, 주소 전체나 경로 전체를 한 값처럼 넘기는 용도로 사용하지 않습니다.

URL을 만들 때는 먼저 원래 데이터의 키·값을 정하고, 인코딩한 결과를 파싱해 특수문자·반복 키·빈 값이 의도대로 남는지 확인하면 됩니다.
