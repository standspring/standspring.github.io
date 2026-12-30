---
title: "SQLite EXISTS 사용법: 주문이 여러 건이어도 고객을 한 번만 조회하기"
description: "JOIN으로 고객이 중복 조회되는 예제를 EXISTS로 바꾸고, 상관 조건 누락과 NOT EXISTS의 의미를 메모리 SQLite에서 비교합니다."
date: 2026-12-30 17:17:59 +0900
categories: [Development, Database]
tags: [sql, sqlite, exists, join, subquery]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-30-sqlite-exists-join-guide-handwritten-hero.png
  alt: "결제 주문 두 건을 가진 Ada가 JOIN에서는 두 행, EXISTS에서는 한 행으로 조회됨"
---

결제한 고객 목록을 만들었는데 같은 고객이 두 번 나온다면 주문과 고객을 결합하는 방식을 살펴볼 필요가 있습니다. 고객 한 명에게 주문이 여러 건 있으면 `JOIN` 결과도 그만큼 늘어날 수 있습니다.

원하는 것이 주문 상세가 아니라 **결제 주문이 한 건 이상 있는 고객**이라면 `EXISTS`로 존재 여부를 조건으로 삼을 수 있습니다. 작은 데이터로 결과가 어떻게 달라지는지 확인해 보겠습니다.

## 같은 고객이 두 행으로 나오는 이유

실습의 고객은 Ada·Bob·Cleo 세 명입니다. 주문은 다음과 같습니다. `paid`는 결제 완료, `cancelled`는 취소 상태를 뜻하는 예제 값입니다.

| 주문 번호 | 고객 번호 | 상태 |
| --- | --- | --- |
| 101 | 1: Ada | `paid` |
| 102 | 1: Ada | `paid` |
| 103 | 2: Bob | `cancelled` |

Cleo는 주문이 없습니다. 아래 쿼리는 결제 주문과 고객을 결합합니다.

```sql
SELECT c.id, c.name
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
WHERE o.status = 'paid'
ORDER BY c.id, o.id;
```

Ada와 연결되는 결제 주문이 두 건이므로 결과는 `(1, 'Ada')` 두 행입니다. 주문 번호를 출력하지 않아도 결합된 행 두 개가 자동으로 합쳐지지는 않습니다. `JOIN`의 행 결합 규칙은 [SQLite SELECT 문서](https://www.sqlite.org/lang_select.html#determination_of_input_data_from_clause_processing)에서 확인할 수 있습니다.

## EXISTS는 해당 고객의 주문이 있는지 묻는다

```sql
SELECT c.id, c.name
FROM customers AS c
WHERE EXISTS (
    SELECT 1 FROM orders AS o
    WHERE o.customer_id = c.id AND o.status = 'paid'
)
ORDER BY c.id;
```

이번 결과는 `(1, 'Ada')` 한 행입니다. 바깥 쿼리는 고객 목록을 조회하고, 안쪽 쿼리는 현재 고객의 결제 주문이 있는지 확인합니다. 이 예제의 `customers.id`는 기본 키이므로 고객마다 원래 한 행이 있습니다. **`EXISTS` 자체가 바깥 결과의 중복을 제거하는 연산은 아닙니다.**

![Ada의 결제 주문 101과 102가 JOIN에서는 고객 두 행을 만들고 EXISTS에서는 고객 한 행을 남김](/assets/img/2026-12-30-sqlite-exists-join-guide-row-comparison.png)
_같은 고객·주문 데이터에서 결제 주문을 조회 조건으로 사용하는 방식을 비교한 결과입니다._

SQLite의 `EXISTS`는 안쪽 조회가 행을 하나 이상 반환하면 1, 한 행도 반환하지 않으면 0입니다. `SELECT 1`은 그 존재 여부를 묻는 용도이며 주문 개수를 세는 표현이 아닙니다. [공식 EXISTS 설명](https://www.sqlite.org/lang_expr.html#the_exists_operator)

`JOIN`에 `SELECT DISTINCT c.id, c.name`을 적용해도 이 예제에서는 Ada 한 행을 얻습니다. 다만 주문 번호까지 출력하면 각 행이 달라집니다. 주문 상세가 필요한지, 고객의 포함 여부만 필요한지를 먼저 정하면 쿼리의 목적이 분명해집니다.

## 고객을 연결하는 조건을 빠뜨리면

다음 쿼리에는 `o.customer_id = c.id`가 없습니다.

```sql
SELECT c.id, c.name
FROM customers AS c
WHERE EXISTS (SELECT 1 FROM orders AS o WHERE o.status = 'paid')
ORDER BY c.id;
```

이 쿼리는 현재 고객과 관계없이 **전체 주문 중 결제 주문이 있는지** 확인합니다. 실습에는 Ada의 결제 주문이 있으므로 Bob과 Cleo까지 세 명 모두 나옵니다.

안쪽에서 바깥 쿼리의 `c.id`를 참조하는 방식이 상관 서브쿼리입니다. 고객별 존재 여부를 묻는다면 연결 조건과 주문 상태 조건이 함께 있는지 확인해야 합니다. [SQLite 상관 서브쿼리 문서](https://www.sqlite.org/lang_expr.html#correlated_subqueries)

## 결제 주문이 없는 고객은 NOT EXISTS

정상적인 상관 쿼리에서 `WHERE EXISTS (`를 `WHERE NOT EXISTS (`로 바꾸면 Bob과 Cleo가 나옵니다. Bob은 주문은 있지만 결제 주문은 없고, Cleo는 주문 자체가 없습니다. 둘 다 **안쪽 조건을 만족하는 행이 없다**는 점에서 같습니다.

반대로 조건을 `status = 'cancelled'`로 바꾸면 질문도 달라집니다. `NOT EXISTS`를 읽을 때는 단순히 “주문 없음”으로 줄이지 말고, 괄호 안에서 어떤 주문을 찾고 있는지까지 확인하세요.

## 메모리 SQLite에서 직접 실행하기

[전체 실행 파일](/assets/code/sqlite-exists-join-guide/exists_demo.py)은 테이블 생성과 예제 데이터, 네 가지 조회를 포함합니다. Python 3의 표준 `sqlite3` 모듈을 사용하며, 메모리 데이터베이스만 만들어 사용한 뒤 연결을 닫습니다. 기존 데이터베이스 파일은 열지 않습니다.

```console
python exists_demo.py
```

로컬 SQLite 3.50.4에서 실행한 결과입니다.

```text
JOIN [(1, 'Ada'), (1, 'Ada')]
EXISTS [(1, 'Ada')]
UNLINKED [(1, 'Ada'), (2, 'Bob'), (3, 'Cleo')]
NOT EXISTS [(2, 'Bob'), (3, 'Cleo')]
SELECT NULL 1
NO ROWS 0
```

마지막 두 줄은 `SELECT EXISTS(SELECT NULL)`과 `SELECT EXISTS(SELECT 1 WHERE 0)`의 결과입니다. 첫 조회에는 NULL 값을 담은 행이 하나 있고, 두 번째 조회에는 행이 없습니다. `EXISTS`는 행 안의 값이 참인지가 아니라 행이 있는지를 판정합니다.

이 비교는 조회 결과의 의미를 확인하는 예제입니다. 실행 속도는 실제 데이터와 인덱스·실행 계획을 보고 판단해야 합니다. [SQLite 인덱스와 EXPLAIN QUERY PLAN 예제](/posts/sqlite-index-explain-query-plan-guide/)를 참고해 사용 중인 쿼리를 확인할 수 있습니다.
