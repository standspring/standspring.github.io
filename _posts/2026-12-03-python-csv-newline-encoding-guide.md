---
title: "Python CSV 읽기·쓰기: 쉼표, 줄바꿈, 한글 인코딩을 다루는 기본기"
description: "CSV를 split으로 나눌 때 열이 어긋나는 이유를 설명하고, csv 모듈과 newline·인코딩 설정으로 쉼표·따옴표·필드 안 줄바꿈을 보존하는 예제를 제공합니다."
date: 2026-12-03 17:26:00 +0900
categories: [Development, Python]
tags: [Python, CSV, 인코딩, UTF8, 파일처리, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-03-python-csv-newline-encoding-guide-handwritten-hero.png
  alt: "CSV의 쉼표·따옴표·줄바꿈을 처리하고 다시 읽어 원래 값과 비교하는 과정"
---

주소에 쉼표가 들어가자 열이 하나 늘어난다. 메모에 줄바꿈을 넣으니 다음 행처럼 보인다. CSV를 텍스트 한 줄로 생각하고 직접 나누면 이런 상황을 만나기 쉽다.

CSV에는 값 안의 쉼표와 줄바꿈을 표현하는 규칙이 있다. Python 표준 라이브러리의 `csv`를 사용하면 이 구분을 직접 구현할 필요가 줄어든다. 작은 파일부터 시작해 저장한 데이터를 다시 읽고 원래 값과 비교해 보자.

## split으로 나누면 왜 열이 어긋날까

아래 한 레코드에는 세 필드가 있다.

```text
001,"서울,강남",2
```

쉼표로만 나누면 따옴표 안의 쉼표까지 잘려 네 조각이 된다.

```python
import csv

text = '001,"서울,강남",2'
print(text.split(","))
print(next(csv.reader([text])))
```

```text
['001', '"서울', '강남"', '2']
['001', '서울,강남', '2']
```

![따옴표로 감싼 서울 쉼표 강남을 split은 두 조각으로 나누고 csv.reader는 하나의 값으로 읽는 비교](/assets/img/2026-12-03-python-csv-newline-encoding-guide-fields.png)
_구분 기호인지 값의 일부인지 판단해야 한다. 단순 문자열 분리는 이 규칙을 처리하지 않는다._

## 파일을 열 때 인코딩과 newline을 따로 지정한다

두 설정은 해결하는 문제가 다르다.

| 설정 | 다루는 문제 |
|---|---|
| `encoding="utf-8"` | 파일의 바이트와 한글 같은 문자 사이의 변환 |
| `newline=""` | CSV 모듈이 줄바꿈을 처리하도록 파일 계층의 변환을 제어 |

읽기와 쓰기에 모두 `newline=""`를 지정하는 것이 공식 권장 방식이다. 필드 내부 줄바꿈과 Windows의 줄 끝 처리를 위해 필요하다. [Python CSV 문서의 파일 열기 설명](https://docs.python.org/3/library/csv.html#csv.reader)을 참고할 수 있다.

`utf-8-sig`는 UTF-8의 시작 표식인 BOM을 쓰거나, 읽을 때 파일 맨 앞의 BOM을 건너뛴다. UTF-8 CSV의 첫 헤더 앞에 보이지 않는 문자가 붙는 경우 확인할 설정이다. 일반 UTF-8도 읽을 수 있지만 CP949 같은 다른 인코딩까지 자동 판별하는 기능은 아니다. BOM이 필요한지는 데이터를 받는 프로그램과 정한다. [UTF-8 BOM 코덱 설명](https://docs.python.org/3/library/codecs.html#module-encodings.utf_8_sig)에 동작이 정리되어 있다.

## 필드 이름을 정하고 저장하기

예를 들어 `code`, `place`, `quantity`, `note`를 열 이름으로 사용한다. 아래 예제는 **새 출력 폴더에서 실행**한다. `"x"` 모드는 같은 이름의 파일이 있으면 덮어쓰지 않고 실패한다.

```python
import csv
from pathlib import Path

rows = [
    {"code": "001", "place": "서울,강남", "quantity": "2", "note": '문 앞에 "조심히"'},
    {"code": "002", "place": "부산", "quantity": "3", "note": "첫째 줄\n둘째 줄"},
]
fieldnames = ["code", "place", "quantity", "note"]
path = Path("sample.csv")

with path.open("x", encoding="utf-8", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
```

이 코드는 쉼표, 따옴표, 줄바꿈이 들어간 값을 함께 저장한다. 파일을 편집기로 열면 두 번째 메모가 여러 줄에 걸쳐 보인다. 물리적인 줄 수와 데이터 레코드 수를 같다고 가정하지 않아야 한다.

## 다시 읽어서 값과 자료형을 확인하기

같은 작업 폴더에서 이어서 읽는다.

```python
with path.open("r", encoding="utf-8-sig", newline="") as stream:
    reader = csv.DictReader(stream)
    if reader.fieldnames != fieldnames:
        raise ValueError("예상한 CSV 헤더가 아닙니다")
    loaded = list(reader)

print(loaded == rows)
print(repr(loaded[1]["note"]))
print(sum(int(row["quantity"]) for row in loaded))
```

```text
True
'첫째 줄\n둘째 줄'
5
```

`repr()`로 보면 메모의 줄바꿈을 `\n`으로 구분할 수 있다. 화면의 줄 수를 세는 것보다 원래 값과의 비교가 명확하다.

기본 CSV 읽기에서 값은 문자열이다. 코드 `001`은 문자열로 유지하고 수량은 필요한 시점에 `int()`로 바꾼다. 숫자처럼 보인다는 이유로 모든 열을 숫자로 변환하면 식별자의 앞자리 0을 잃을 수 있다. 수량이 비어 있거나 `두 개`라면 변환 오류가 나므로 업무 규칙에 따라 오류를 보고하거나 별도로 처리한다.

## 한 번에 실행하는 비교 예제

[csv_roundtrip.py 다운로드](/assets/code/python-csv-newline-encoding-guide/csv_roundtrip.py)를 저장하고 PowerShell에서 그 폴더를 연다. Python 3.10 이상이면 추가 패키지 없이 실행할 수 있다.

```powershell
python .\csv_roundtrip.py
```

프로그램은 매번 새 임시 폴더를 만들고 다음 두 파일을 남긴다.

- `plain.csv`: BOM 없는 UTF-8
- `with-bom.csv`: BOM 있는 UTF-8

둘 다 다시 읽어 원본 값과 대조하며, 달라지면 예외를 발생시킨다. 출력 폴더는 첫 줄에 표시한다. 두 파일에서 각각 레코드 2개, 수량 합계 5, 첫 코드 `001`이 나오는지 확인하면 된다. 이 예제는 Python의 저장·읽기 비교이며, 별도 스프레드시트 프로그램에서의 표시 결과를 뜻하지는 않는다.

## 외부에서 받은 CSV가 맞지 않을 때

한글이 깨지면 먼저 파일을 만든 쪽의 인코딩을 확인한다. 오류가 사라질 때까지 여러 인코딩을 임의로 적용하기보다 내보내기 설정을 확인하는 편이 원인을 찾기 쉽다. `errors="ignore"`로 읽으면 문자가 조용히 사라질 수 있다.

열이 하나로 뭉치면 실제 구분자가 쉼표인지 확인한다. 세미콜론 파일이라면 `csv.DictReader(stream, delimiter=";")`처럼 파일 형식에 맞춰 지정한다. 확장자가 `.csv`라는 사실만으로 구분자와 인코딩이 정해지지는 않는다.

헤더가 맞아도 각 행의 필드 개수나 값의 유효성이 자동 보장되는 것은 아니다. 실제 수집 도구에서는 필수 값, 중복 헤더, 여분 필드와 빠진 필드를 데이터 규칙에 맞게 확인한다. CSV 파싱 성공과 업무 데이터 검증 성공을 구분하면 나중에 잘못된 합계를 찾는 시간을 줄일 수 있다.

파일을 찾지 못한다면 인코딩보다 먼저 경로를 확인한다. 실행 위치가 달라지는 경우는 [작업 디렉터리와 pathlib 경로 기준점](/posts/python-pathlib-working-directory-guide/)에서 비교할 수 있다.
