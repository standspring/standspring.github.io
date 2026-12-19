---
title: "SQL LEFT JOIN에서 행이 사라지는 이유: WHERE와 ON 조건의 차이"
description: "고객 세 명과 주문 두 건으로 LEFT JOIN의 WHERE·ON 조건을 비교합니다. 오른쪽 열의 WHERE가 고객을 제외하는 이유, OR IS NULL로도 해결되지 않는 경우, 조건에 맞는 주문만 연결하는 방법을 SQLite에서 확인합니다."
date: 2026-12-19 17:23:32 +0900
categories: [Development, Database]
tags: [SQL, SQLite, LEFT-JOIN, NULL, 데이터베이스, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-19-sqlite-left-join-where-on-guide-handwritten-hero.png
  alt: "결제 주문 조건을 WHERE와 ON에 각각 적용했을 때 결과에 남는 고객이 달라지는 모습"
---

주문이 없는 고객도 보려고 `LEFT JOIN`을 썼다. 그런데 결제 완료 주문만 찾는 조건을 추가하자 일부 고객이 결과에서 사라졌다. 왼쪽 테이블을 보존한다는 설명과 모순되는 것일까?

**LEFT JOIN이 만든 행도 뒤의 WHERE 조건에서 제외될 수 있다.** 같은 `status = 'paid'` 조건이라도 어디에 놓는지에 따라 질문 자체가 달라진다. 작은 SQLite 예제로 결과를 비교해 보자.

## 고객 세 명, 주문 두 건으로 시작하기

아래 SQL을 같은 SQLite 연결에서 차례로 실행한다. Python으로 바로 재현할 수 있는 파일은 글 아래에 있다.

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY);
INSERT INTO customers VALUES (1), (2), (3);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    status TEXT NOT NULL
);
INSERT INTO orders VALUES (101, 1, 'paid'), (102, 2, 'pending');
```

| 고객 | 주문 | 상태 |
| --- | --- | --- |
| 1 | 101 | paid: 결제 완료 |
| 2 | 102 | pending: 결제 대기 |
| 3 | 없음 | 주문 자체가 없음 |

우선 고객 번호로만 연결한다.

```sql
SELECT c.id, o.id AS order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
ORDER BY c.id, o.id;
```

| id | order_id | status |
| --- | --- | --- |
| 1 | 101 | paid |
| 2 | 102 | pending |
| 3 | NULL | NULL |

오른쪽에서 일치하는 주문을 찾지 못한 고객 3도 남고, 오른쪽 열이 NULL로 보충된다. 이 보충은 조인 조건에 맞는 행이 없을 때 일어난다. [PostgreSQL 공식 문서의 LEFT OUTER JOIN 설명](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN)

## WHERE에 넣으면 결과 행을 거른다

```sql
SELECT c.id, o.id AS order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
WHERE o.status = 'paid'
ORDER BY c.id, o.id;
```

결과에는 `(1, 101, 'paid')` 한 행만 남는다.

고객 2의 `pending = 'paid'`는 거짓이다. 고객 3의 오른쪽 `status`는 NULL이므로 비교 결과가 참이 아니다. WHERE는 참인 행만 남기므로 둘 다 제외된다. [SQL NULL 비교 글](/posts/sqlite-null-not-in-guide/)에서 살펴본 규칙이 조인 결과에도 적용된다.

SQLite 문서는 **외부 조인의 NULL 보충 행이 ON 처리 뒤, WHERE 처리 전에 추가된다**고 설명한다. 이 순서로 결과의 의미를 이해하면 된다. 실제 엔진이 테이블을 반드시 이 순서대로 물리적으로 읽는다는 뜻은 아니다. [SQLite SELECT 문서](https://www.sqlite.org/lang_select.html#where_clause_filtering)

## ON에 넣으면 연결할 주문을 고른다

“모든 고객을 보여 주되 결제 완료 주문만 연결하라”가 목적이라면 주문 상태를 조인 조건에 포함한다.

```sql
SELECT c.id, o.id AS order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.id AND o.status = 'paid'
ORDER BY c.id, o.id;
```

| id | order_id | status |
| --- | --- | --- |
| 1 | 101 | paid |
| 2 | NULL | NULL |
| 3 | NULL | NULL |

고객 2의 주문 102는 상태 조건을 만족하지 않아 연결되지 않는다. 만족하는 다른 주문도 없으므로 오른쪽 열이 NULL인 행이 만들어진다. 고객 3도 같은 방식으로 남는다.

**여기서 NULL은 “이 조인 조건을 만족하는 주문이 없다”는 뜻이다.** 고객 2에게 주문 자체가 없다는 뜻으로 읽으면 안 된다. WHERE와 ON의 조건 위치가 외부 조인 결과를 바꾸는 예는 [PostgreSQL 공식 문서](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN)에서도 확인할 수 있다.

![같은 세 고객과 두 주문에서 WHERE 조건은 고객 1만 남기고 ON 조건은 세 고객을 모두 유지하며 결제 주문만 연결하는 비교](/assets/img/2026-12-19-sqlite-left-join-where-on-guide-placement.png)
_조건에 맞는 주문만 연결해도 고객은 모두 남길 수 있다. 고객 2의 주문 열이 NULL인 이유는 결제 완료 주문과 연결되지 않았기 때문이다._

## OR o.id IS NULL을 붙이면 같아질까?

다음처럼 NULL인 행을 살리는 방법을 떠올릴 수 있다.

```sql
SELECT c.id, o.id AS order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
WHERE o.status = 'paid' OR o.id IS NULL
ORDER BY c.id, o.id;
```

이 예제의 결과는 고객 **1과 3**이다. 고객 2는 여전히 빠진다.

처음 조인은 고객 번호만 검사하므로 고객 2와 주문 102를 연결한다. 이미 일치하는 행이 있어 NULL 보충 행을 따로 만들지 않는다. 그 뒤 WHERE에서 보면 상태는 `pending`, 주문 번호는 `102`다. 두 조건 모두 거짓이므로 행이 제거된다.

WHERE가 행을 제거한 뒤 LEFT JOIN이 돌아가서 고객 2를 다시 보충해 주지는 않는다. 따라서 이 조건은 앞의 ON 조건과 같은 결과를 보장하지 않는다.

## 어느 쿼리가 맞는지는 원하는 결과에 달렸다

| 필요한 결과 | 이 예제에서 사용할 조건 위치 |
| --- | --- |
| 결제 완료 주문과 연결된 고객·주문 행만 보기 | `WHERE o.status = 'paid'` |
| 모든 고객을 두고 결제 완료 주문만 붙이기 | `ON ... AND o.status = 'paid'` |

모든 조건을 ON으로 옮기는 것이 규칙은 아니다. ON으로 연결 조건을 정했더라도, 뒤에 WHERE로 고객을 제한하면 그 고객은 결과에서 빠질 수 있다. 먼저 **연결할 오른쪽 행의 조건인지, 최종 결과에서 남길 행의 조건인지** 구분하자.

또한 고객에게 결제 완료 주문이 두 건 있으면 두 행이 나온다. LEFT JOIN이 왼쪽 고객마다 반드시 한 행만 만든다고 가정하면 집계에서도 수가 부풀 수 있다. 고객당 한 행이 필요하면 주문을 어떻게 집계하거나 선택할지도 별도로 정해야 한다.

## 실행 파일로 네 결과 확인하기

[전체 예제 다운로드](/assets/code/sqlite-left-join-where-on-guide/join_demo.py)를 저장한 뒤 실행한다. `sqlite3` 모듈이 포함된 Python 3.10 이상을 사용하며, 별도 데이터베이스 서버나 패키지는 필요하지 않다.

```powershell
python join_demo.py
```

메모리 데이터베이스를 새로 만들므로 기존 DB 파일을 변경하지 않는다. 출력은 다음과 같다.

```text
base: [(1, 101, 'paid'), (2, 102, 'pending'), (3, None, None)]
where: [(1, 101, 'paid')]
on: [(1, 101, 'paid'), (2, None, None), (3, None, None)]
where_or_null: [(1, 101, 'paid'), (3, None, None)]
```

Python의 `None`은 이 출력에서 SQL NULL에 대응한다. [Python sqlite3 자료형 대응](https://docs.python.org/3/library/sqlite3.html#sqlite-and-python-types)

실제 쿼리를 고치기 전에는 조건 없는 조인 결과부터 확인하자. **일치하는 주문이 있는 고객, 주문은 있지만 조건에 맞지 않는 고객, 주문이 없는 고객**을 각각 넣어 보면 WHERE로 제외된 것인지, 처음부터 연결되지 않은 것인지 구분하기 쉽다.
