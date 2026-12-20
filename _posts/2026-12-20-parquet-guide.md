---
title: "Parquet란? CSV·JSON과의 차이부터 Python으로 읽고 쓰는 방법까지"
description: "Parquet를 CSV·JSON·JSON Lines와 비교하고 열 중심 저장, row group과 통계 기반 건너뛰기를 이해합니다. PyArrow로 저장·열 선택·조건 필터를 실습하고 형식별 선택 기준과 파티션 설계 주의점을 정리합니다."
date: 2026-12-20 09:42:27 +0900
categories: [Development, Data]
tags: [Parquet, Python, PyArrow, 데이터엔지니어링, CSV, JSON, JSONL]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-20-parquet-guide-handwritten-hero.png
  alt: "Parquet 파일에서 필요한 열을 선택하고 통계를 확인한 뒤 Python으로 분석하는 흐름"
---

로그나 분석 데이터를 받았는데 확장자가 `.parquet`이라면 어떻게 열어야 할까? 메모장으로 보면 CSV처럼 표가 보이지 않는다. **Apache Parquet는 분석용 데이터를 열 중심으로 저장하는 바이너리 파일 형식**이다. 파일에 자료형과 구조 정보를 함께 담고, 읽는 도구가 필요한 부분을 골라 접근할 수 있게 설계되어 있다.

이 글에서는 같은 표를 CSV·JSON·Parquet가 어떻게 다루는지 살펴본 뒤, Python으로 파일을 만들고 일부 열과 행을 읽어 본다. 데이터베이스 서버 없이도 실행할 수 있다.

## CSV와 무엇이 다를까?

다음 세 건의 데이터에서 금액 합계만 구한다고 생각해 보자.

```csv
city,amount,memo
Seoul,100,A
Busan,200,B
Seoul,300,C
```

CSV는 행 단위 텍스트이므로 일반적인 리더는 줄을 따라 읽고 구분자를 해석한다. Parquet는 행들을 일정한 묶음으로 나눈 뒤, 그 묶음 안에서 같은 열의 값을 모아 저장한다. 금액만 필요한 분석은 다른 열의 데이터 읽기를 줄일 수 있다.

![같은 세 행을 CSV의 행 방향과 Parquet의 열 방향으로 비교하고 금액 열만 강조한 모습](/assets/img/2026-12-20-parquet-guide-column-reading.png)
_같은 데이터를 저장해도 읽을 열을 선택할 수 있는 구조가 다르다. 그림은 하나의 행 묶음을 단순화했다._

| 비교 항목 | CSV | Parquet |
| --- | --- | --- |
| 표현 | 사람이 읽을 수 있는 텍스트 | 도구로 해석하는 바이너리 |
| 자료형 | 읽을 때 추론하거나 별도 지정 | 스키마에 자료형 기록 |
| 일부 열 분석 | 보통 행의 텍스트를 읽으며 분리 | 필요한 열의 청크 선택 가능 |
| 저장 크기 | 텍스트 표현과 외부 압축에 좌우됨 | 인코딩·압축·데이터 분포에 좌우됨 |
| 주된 용도 | 간단한 교환, 수동 확인 | 반복 집계, 대용량 분석 |

같은 자료형의 값이 모이면 반복값을 사전으로 표현하는 등의 인코딩과 압축을 적용하기 좋다. 다만 작은 파일은 메타데이터 비중이 커서 Parquet가 CSV보다 클 수도 있다. 크기와 속도의 이득은 자신의 데이터로 측정해야 한다.

## JSON·JSON Lines와 비교하면?

JSON도 분석 데이터를 저장할 수 있다. 앞의 세 행을 JSON 배열로 표현하면 다음과 같다.

```json
[
  {"city": "Seoul", "amount": 100, "memo": "A"},
  {"city": "Busan", "amount": 200, "memo": "B"},
  {"city": "Seoul", "amount": 300, "memo": "C"}
]
```

JSON은 객체·배열을 중첩할 수 있어 API 응답이나 설정처럼 구조가 다양한 문서를 표현하기 편하다. 문자열·숫자·불리언·null을 구분하므로 CSV와 달리 값의 기본 타입도 표현한다. 다만 날짜·시간대·고정 소수점의 정밀도 같은 의미는 별도 규약이나 스키마로 정해야 한다. JSON 자체가 모든 레코드에 같은 필드와 타입을 강제하지는 않는다. 기본 문법은 [JSON 공식 설명](https://www.json.org/json-en.html)에서 확인할 수 있다.

**JSON Lines(JSONL)**는 각 줄에 완전한 JSON 값을 하나씩 저장한다. 데이터셋에서는 보통 한 줄을 객체 하나로 쓴다. 위 배열과 같은 레코드를 JSONL로 표현하면 바깥 대괄호와 레코드 사이 쉼표가 사라진다.

```jsonl
{"city": "Seoul", "amount": 100, "memo": "A"}
{"city": "Busan", "amount": 200, "memo": "B"}
{"city": "Seoul", "amount": 300, "memo": "C"}
```

한 줄씩 읽고 처리하거나 새 레코드를 뒤에 붙이기 쉬워 로그와 데이터 교환에 유용하다. 여러 줄의 JSONL 파일 전체를 일반 JSON 문서 하나로 읽을 수는 없다. 각 줄을 따로 해석하는 리더가 필요하다. [JSON Lines 형식 문서](https://jsonlines.org/)는 UTF-8, 줄마다 유효한 JSON 값, 줄 구분 규칙을 설명한다.

| 비교 항목 | JSON 배열 | JSON Lines | Parquet |
| --- | --- | --- | --- |
| 기본 구성 | 파일 전체가 하나의 JSON 값 | 한 줄마다 하나의 JSON 값 | 스키마와 열 중심 데이터 |
| 수동 확인 | 텍스트로 확인 가능 | 줄별로 확인하기 편함 | 전용 리더 필요 |
| 자료형 | JSON 기본 타입, 추가 의미는 규약 필요 | JSON과 같음 | 스키마로 정수·문자열·날짜 등 표현 |
| 중첩 구조 | 객체·배열 지원 | 각 레코드에 객체·배열 지원 | struct·list 등 지원, 도구 호환성 확인 필요 |
| 일부 열 집계 | 일반적으로 텍스트를 스캔하며 해석 | 줄 단위로 처리해도 텍스트 스캔 필요 | 필요한 열의 청크 선택 가능 |
| 레코드 추가 | 배열의 닫는 구분자 처리 필요 | 완전한 한 줄을 뒤에 추가하기 쉬움 | 보통 새 파일이나 관련 묶음을 작성 |
| 적합한 상황 | API 응답, 설정, 작은 문서 | 이벤트 로그, 순차 처리, 데이터 교환 | 스키마가 정리된 데이터의 반복 분석 |

JSON 배열도 스트리밍 파서를 쓰면 전체를 메모리에 올리지 않고 처리할 수 있다. JSONL의 장점은 레코드 경계가 줄로 명확하다는 점이다. 둘 다 일반적인 텍스트 파일만으로는 Parquet의 열 청크 선택이나 row group 통계와 같은 읽기 구조를 제공하지 않는다. 별도 인덱스나 데이터베이스를 사용하면 접근 방식은 달라질 수 있다.

### JSON을 Parquet로 바꾸면 무조건 이득일까?

반복되는 필드명과 유사한 값이 많은 표 형태의 데이터는 Parquet의 인코딩·압축으로 크기가 줄고, 일부 열을 반복 집계할 때 읽기량이 줄어들 수 있다. 그러나 압축한 JSONL도 용량이 크게 줄 수 있으므로 **동일한 데이터와 압축 조건, 실제 쿼리로 비교**해야 한다. JSONL이 gzip으로 작아졌다고 열 단위 선택 읽기가 생기는 것은 아니다.

변환 전에는 `100`과 `"100"`의 혼용, 필드 누락과 명시적 `null`의 구분, 날짜·시간대, 중첩 필드 구조를 먼저 정한다. 예를 들어 누락 필드와 `null`을 모두 하나의 nullable 열의 null로 옮기면 원래 차이를 잃을 수 있다. 차이를 보존해야 한다면 존재 여부 열 등 별도 표현을 설계한다.

실무에서는 **JSONL로 원본 이벤트를 보관하고, 검증·정규화한 데이터를 Parquet로 만들어 분석**하는 흐름도 가능하다. API가 바로 소비할 문서나 자주 직접 고치는 설정이라면 JSON이 편하고, 열 몇 개로 수백만 건을 반복 집계한다면 Parquet를 검토할 수 있다.

## 파일 안의 구조: row group, column chunk, page

Parquet 전체 파일이 열 하나씩만 길게 이어지는 것은 아니다. 계층은 다음과 같다.

```text
파일
├─ row group 0: 첫 번째 행 묶음
│  ├─ id column chunk     → page들
│  ├─ city column chunk   → page들
│  └─ amount column chunk → page들
├─ row group 1: 다음 행 묶음
│  └─ 각 열의 column chunk들
└─ footer: 스키마, 청크 위치 등 파일 메타데이터
```

**Row group**은 행들의 논리적 묶음이고, **column chunk**는 그 묶음에 속한 한 열의 데이터다. 청크 안은 **page**로 나뉘며 인코딩과 압축은 페이지 단위로 다뤄진다. 리더는 파일 끝의 메타데이터를 통해 필요한 청크 위치를 찾는다. 자세한 정의는 [Apache Parquet Concepts](https://parquet.apache.org/docs/concepts/)와 [파일 형식 문서](https://parquet.apache.org/docs/file-format/)에서 확인할 수 있다.

이 구조 덕분에 읽을 열을 줄이는 **projection pushdown**이 가능하다. 조건을 리더 쪽으로 전달하는 **filter pushdown**도 지원 도구에서 활용한다. 예를 들어 `amount >= 400`인데 어떤 row group의 최댓값이 300이라면 그 묶음에는 답이 없으므로 건너뛸 수 있다.

반대로 최솟값이 100이고 최댓값이 600이라면 조건에 맞는 값이 있는지 데이터를 더 확인해야 한다. **필터가 있다고 언제나 대부분의 읽기를 생략하는 것은 아니다.** 통계 유무, 데이터 정렬 상태, 리더의 지원 범위가 영향을 준다. 페이지 단위 건너뛰기를 위한 [page index도 선택적 메타데이터](https://parquet.apache.org/docs/file-format/pageindex/)다.

## Python으로 직접 저장하고 읽기

아래 예제는 Python과 PyArrow를 사용한다. 가상환경을 만든 뒤 설치하면 기존 프로젝트와 의존성을 분리하기 쉽다.

```bash
python -m venv .venv
```

Windows PowerShell에서는 `.venv\Scripts\Activate.ps1`, macOS·Linux에서는 `source .venv/bin/activate`로 활성화한 뒤 설치한다.

```bash
python -m pip install pyarrow
```

다음 코드는 **현재 폴더의 `sales.parquet`를 생성하며, 같은 이름이 있으면 덮어쓴다.** 실습용 빈 폴더에서 실행한다.

```python
import pyarrow as pa
import pyarrow.parquet as pq

table = pa.table({
    "id": [1, 2, 3, 4, 5, 6],
    "city": ["Seoul", "Busan", "Seoul", "Busan", "Seoul", "Busan"],
    "amount": [100, 200, 300, 400, 500, 600],
})

pq.write_table(table, "sales.parquet", compression="snappy", row_group_size=3)

selected = pq.read_table(
    "sales.parquet",
    columns=["id", "amount"],
    filters=[("amount", ">=", 400)],
)
print(selected.to_pydict())
```

```text
{'id': [4, 5, 6], 'amount': [400, 500, 600]}
```

`columns`는 결과에 필요한 열을 지정하고, `filters`는 행 조건을 전달한다. 위 예제는 필터 열도 결과에 포함했지만, 조건 판단에 필요한 열과 결과에 표시할 열은 서로 다를 수 있다. `row_group_size=3`은 구조를 보기 위한 작은 값이지 실무 권장 크기가 아니다. 기본 사용법은 [PyArrow 단일 파일 읽기·쓰기 문서](https://arrow.apache.org/docs/python/parquet/parquet.html)를 참고하자.

### 메타데이터로 행 묶음 확인하기

```python
metadata = pq.ParquetFile("sales.parquet").metadata
print("rows:", metadata.num_rows)
print("row_groups:", metadata.num_row_groups)

for i in range(metadata.num_row_groups):
    stats = metadata.row_group(i).column(2).statistics
    print(f"group {i}: amount min={stats.min}, max={stats.max}")
```

```text
rows: 6
row_groups: 2
group 0: amount min=100, max=300
group 1: amount min=400, max=600
```

여기서 `column(2)`는 세 번째 열인 `amount`다. 임의의 외부 파일을 검사할 때는 열 순서를 확인하고, `statistics`가 없을 가능성도 처리해야 한다. 첫 묶음은 `amount >= 400`을 만족할 수 없다는 것을 통계로 알 수 있다. 이 출력은 통계와 결과를 확인하며, 실제 디스크 읽기량을 측정한 성능 로그는 아니다.

[전체 실행 예제 다운로드](/assets/code/parquet-guide/demo.py)는 임시 폴더를 사용하므로 기존 파일을 덮어쓰지 않는다. 저장 전후 표의 일치와 필터 결과도 검사한다. 이 예제는 Python 3.14와 PyArrow 26.0.1 환경에서 실행해 위 값들을 확인했다.

### pandas를 쓰고 있다면

이미 pandas가 설치되어 있다면 PyArrow 엔진을 명시해 사용할 수 있다.

```python
import pandas as pd

df = pd.read_parquet(
    "sales.parquet", engine="pyarrow",
    columns=["id", "amount"], filters=[("amount", ">=", 400)],
)
df.to_parquet("selected.parquet", engine="pyarrow", index=False)
```

`selected.parquet`도 같은 이름의 파일이 있으면 덮어쓴다. 불필요한 DataFrame 인덱스를 저장하지 않으려면 `index=False`를 지정한다. 이 코드는 위 PyArrow 예제와 별개의 pandas 사용 예시다.

## 파일 하나와 파티션 디렉터리는 다르다

데이터가 커지면 날짜처럼 자주 거르는 기준으로 파일을 나누기도 한다.

```text
sales/
├─ year=2026/month=11/part-0.parquet
└─ year=2026/month=12/part-0.parquet
```

이런 Hive 방식 파티션에서는 지원 리더가 경로의 값을 조건과 비교해 불필요한 파일을 제외할 수 있다. 파일 안의 row group 통계로 건너뛰는 것과는 다른 단계다. 디렉터리의 파티션 해석 방법은 읽는 도구에 맞게 설정해야 한다. [PyArrow의 다중 파일 데이터셋 문서](https://arrow.apache.org/docs/python/parquet/parquet_datasets.html)를 참고하자.

사용자 ID처럼 값 종류가 매우 많은 열로 무조건 나누면 작은 파일이 대량으로 생긴다. 파일 열기, 목록 조회, 메타데이터 처리 비용 때문에 오히려 느려질 수 있다. 실제 조회 조건, 파일 수, 각 파일 크기를 함께 보고 설계한다.

## 선택할 때 자주 생기는 오해

- **Parquet는 데이터베이스인가?** 파일 형식이다. SQL 실행, 인덱스 관리, 여러 사용자의 동시 수정과 트랜잭션을 파일 확장자 하나가 제공하지 않는다. DuckDB 같은 도구로 파일에 SQL을 실행할 수는 있다.
- **한 행만 자주 수정해도 좋은가?** 일반적인 Parquet 작업은 파일이나 관련 데이터 묶음을 다시 쓰는 방식이다. 빈번한 개별 행 갱신이 핵심이면 데이터베이스나 별도의 테이블 관리 계층을 검토한다.
- **읽기만 하면 메모리를 적게 쓰는가?** 압축된 파일 크기와 메모리의 표 크기는 다르다. 전체 파일을 한 번에 읽지 말고 필요한 열과 조건을 먼저 지정한다. 더 큰 데이터는 배치 처리도 고려한다.
- **CSV를 변환하면 자료형 문제가 사라지는가?** 원본의 문자열·숫자 혼합, 날짜 형식, 시간대, null 표현을 먼저 정해야 한다. 잘못 추론한 스키마도 그대로 저장될 수 있다.

간단히 사람이 확인하고 교환할 표라면 CSV가 편하다. 같은 큰 데이터를 반복해서 집계하거나 일부 열만 분석한다면 Parquet를 시험할 만하다. 첫 검증은 파일 크기 경쟁보다 **스키마, 행 수, null, 필터 결과가 원본과 일치하는지 확인하는 것**부터 시작하자.
