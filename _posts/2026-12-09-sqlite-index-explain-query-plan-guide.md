---
title: "SQLite 인덱스 입문: EXPLAIN QUERY PLAN으로 SCAN과 SEARCH 비교하기"
description: "같은 상품 데이터와 검색 조건에서 인덱스 추가 전후의 SQLite 실행 계획을 비교합니다. Python 메모리 데이터베이스 예제로 SCAN·SEARCH·사용된 인덱스를 읽고 결과가 유지되는지 확인합니다."
date: 2026-12-09 17:24:31 +0900
categories: [Development, Database]
tags: [SQLite, Python, SQL, 인덱스, 실행계획, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-09-sqlite-index-explain-query-plan-guide-handwritten-hero.png
  alt: "같은 조회 결과를 얻으면서 테이블을 훑는 방식과 인덱스로 후보를 찾는 방식을 비교하는 과정"
---

상품 코드 하나로 데이터를 조회하는데, 데이터가 늘수록 접근 방식이 궁금해진다. 인덱스를 만들었다는 사실만으로 검색에 쓰이고 있다고 판단해도 될까?

SQLite의 `EXPLAIN QUERY PLAN`으로 어떤 경로를 선택하는지 살펴보자. Python의 메모리 데이터베이스에 상품 10,000개를 넣고, 같은 검색 조건에서 인덱스 전후의 계획과 결과를 비교한다. 추가 패키지는 필요 없으며 Python 3.10 이상에서 `sqlite3`를 사용할 수 있는 환경을 기준으로 한다.

## 인덱스는 검색할 후보를 찾는 별도 구조다

상품 기록을 코드별로 찾을 수 있는 색인표에 비유해 보자. 조건에 맞는 코드를 찾기 위해 여러 기록을 훑는 대신, 색인에서 후보 위치를 찾아 원래 기록으로 접근할 수 있다.

실제 조회 방법은 SQLite의 쿼리 플래너가 선택한다. 인덱스가 있어도 조건과 데이터에 따라 다른 경로를 선택할 수 있다. 기본 원리는 [SQLite Query Planning 문서](https://www.sqlite.org/queryplanner.html)에 설명되어 있다.

![같은 P04217 상품을 찾기 위해 여러 기록을 훑는 SCAN과 인덱스에서 후보를 좁혀 기록으로 접근하는 SEARCH 비교](/assets/img/2026-12-09-sqlite-index-explain-query-plan-guide-access-paths.png)
_같은 데이터를 같은 조건으로 조회하면서, 어떤 접근 방식이 선택되는지 비교한다._

## 실행 계획에서 먼저 볼 단어

`EXPLAIN QUERY PLAN`은 조회 전략을 설명한다. 이 글의 단일 테이블 예제에서는 다음 항목부터 읽으면 된다.

| 표시 | 읽는 방법 |
|---|---|
| `SCAN products` | products를 훑는 접근 |
| `SEARCH products ...` | 조건에 따라 방문할 행의 범위를 좁히는 접근 |
| `USING INDEX idx_products_code` | 해당 인덱스를 사용하는 계획 |

`SCAN`은 인덱스 순서로 전체를 훑는 경우에도 나타날 수 있다. 따라서 단어 하나만 보고 “인덱스를 전혀 쓰지 않는다”거나 “느리다”고 단정하지 않는다. 의미와 출력 구조는 [EXPLAIN QUERY PLAN 공식 문서](https://www.sqlite.org/eqp.html)에 정리되어 있다.

## 비교할 테이블과 검색 조건

예제의 테이블은 다음 구조다.

```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL
);
```

`id`는 기본 키지만 이번 검색 대상은 `code`다. `id`에 기본 키가 있다는 이유로 다른 열의 검색용 인덱스까지 생기는 것은 아니다. 예제 프로그램은 `P00000`부터 `P09999`까지 코드를 만들고 이름과 수량을 채운다.

조회문은 전후 모두 동일하다.

```sql
SELECT name, quantity FROM products WHERE code = ?;
```

Python에서는 `?`에 `("P04217",)`을 전달한다. 조건 값 하나를 매개변수로 전달하며 인덱스 추가 전후에 조회문을 바꾸지 않는다.

## 인덱스 추가 전후 확인하기

Python 연결 `con`에 데이터가 준비되어 있다고 하면 계획은 다음처럼 조회할 수 있다.

```python
query = "SELECT name, quantity FROM products WHERE code = ?"
parameters = ("P04217",)

for row in con.execute("EXPLAIN QUERY PLAN " + query, parameters):
    print(row[3])
```

여기서 앞에 붙이는 `query`는 코드 안의 고정 SQL이다. 사용자에게 받은 임의 문자열을 이어 붙이는 예제가 아니다.

다음 인덱스를 만든 뒤 통계를 수집하고 같은 조회를 비교한다.

```sql
CREATE INDEX idx_products_code ON products(code);
ANALYZE;
```

`ANALYZE`는 플래너가 참고할 통계를 수집한다. 예제에서는 인덱스 생성 후 한 번 실행한다. 매 조회마다 인덱스를 만들거나 통계를 수집하는 흐름은 아니다. 실제 앱의 통계 유지 방식은 현재 권장되는 `PRAGMA optimize`를 포함해 [ANALYZE 문서](https://www.sqlite.org/lang_analyze.html)의 사용 지침을 확인한다.

위 `CREATE INDEX`는 일반 인덱스다. 코드 중복을 금지하는 규칙이 필요하면 `UNIQUE` 등 별도 설계를 해야 한다. 인덱스 문법과 고유 인덱스의 차이는 [CREATE INDEX 문서](https://www.sqlite.org/lang_createindex.html)를 참고한다.

## 내려받아 실행하는 예제

[index_demo.py 다운로드](/assets/code/sqlite-index-explain-query-plan-guide/index_demo.py)를 저장한 뒤 PowerShell에서 실행한다.

```powershell
python .\index_demo.py
```

데이터베이스는 `:memory:`에만 만들어지며 연결을 닫으면 사라진다. 기존 파일을 열거나 수정하지 않는다. 이 글을 준비하면서 Python 3.14.5·SQLite 3.50.4에서 확인한 출력은 다음과 같다.

```text
SQLite: 3.50.4
rows: 10000
before: SCAN products
after: SEARCH products USING INDEX idx_products_code (code=?)
result: [('Product 04217', 17)]
same result: True
```

실행 환경에 따라 SQLite 버전과 계획 문구는 달라질 수 있다. 프로그램은 조회 결과가 원래 값과 같은지 검사하지만 실행 계획의 전체 문자열을 고정된 정답으로 검사하지는 않는다.

여기서 확인한 것은 이 데이터와 조건에서 접근 계획이 바뀌고 결과가 유지됐다는 사실이다. `EXPLAIN QUERY PLAN` 출력은 실제 경과 시간이나 속도 향상 배수를 알려 주는 측정 결과가 아니다.

## 인덱스를 만들었는데 계획이 예상과 다르다면

먼저 같은 데이터베이스에서 같은 SQL과 매개변수를 비교했는지 확인한다. 조건 열이나 조건식이 달라지면 비교 대상도 달라진다.

그다음 인덱스가 어떤 열로 만들어졌는지 살펴본다. 여러 조건을 섞는 실제 조회는 복합 인덱스나 정렬까지 고려해야 할 수 있다. 이 글의 단일 `code = ?` 결과를 모든 검색 조건에 일반화하지 않는다.

반환할 행이 많거나 테이블이 작다면 전체를 훑는 경로가 적절할 수도 있다. 인덱스는 저장 공간과 데이터 변경 시 유지 비용도 필요하므로 모든 열에 무조건 추가하기보다 실제 조회를 기준으로 검토한다.

마지막으로 계획 출력은 진단용으로 읽는다. SQLite는 이 출력 형식이 버전에 따라 바뀔 수 있다고 안내하므로, 서비스 로직이 특정 문구에 의존하도록 만들지 않는다. 데이터 변경을 함께 저장하거나 취소하는 흐름은 [SQLite COMMIT과 ROLLBACK 비교](/posts/sqlite-transaction-commit-rollback-guide/)에서 이어서 볼 수 있다.
