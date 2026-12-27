---
title: "SQL WHERE와 HAVING 차이: 고객별 합계 100 이상을 고르는 방법"
description: "SQLite 예제로 WHERE의 행 필터와 HAVING의 그룹 필터를 비교하고, 작은 주문 여러 건이 합계 계산에서 빠지는 실수를 확인합니다."
date: 2026-12-27 17:17:55 +0900
categories: [Development, Database]
tags: [sql, sqlite, where, having, group-by]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-27-sql-where-having-guide-handwritten-hero.png
  alt: "결제 완료 주문을 고객별로 합친 뒤 Ada 110과 Bob 120을 남기고 Cleo 70을 제외함"
---

'결제가 끝난 주문의 합계가 100 이상인 고객'을 찾고 싶다고 해 봅시다. `WHERE amount >= 100`을 사용하면 60짜리 주문과 50짜리 주문은 집계 전에 사라집니다. 두 주문을 합쳐 110이 되는 고객도 결과에 나오지 않습니다.

**WHERE는 집계에 넣을 행을 고르고, HAVING은 집계한 그룹을 고릅니다.** 두 조건이 어느 대상을 거르는지 구분하면 쿼리도 자연스럽게 나뉩니다. 이 차이는 [PostgreSQL의 집계 함수 설명](https://www.postgresql.org/docs/current/tutorial-agg.html)에 정리되어 있습니다.

## 결제 완료 주문만 고객별로 합쳐 보기

아래는 SQLite에서 실행할 수 있는 예제입니다. `amount`는 비교를 위한 정수 금액이며, 결제 완료 상태는 `paid`, 취소 상태는 `cancelled`로 표현했습니다.

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT NOT NULL,
    amount INTEGER NOT NULL,
    status TEXT NOT NULL
);
INSERT INTO orders VALUES
    (1, 'Ada', 60, 'paid'),
    (2, 'Ada', 50, 'paid'),
    (3, 'Ada', 100, 'cancelled'),
    (4, 'Bob', 120, 'paid'),
    (5, 'Cleo', 40, 'paid'),
    (6, 'Cleo', 30, 'paid');
```

우선 금액 합계 조건 없이, 결제 완료 주문만 모아 봅니다.

```sql
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY customer
ORDER BY customer;
```

| customer | total_amount |
| --- | ---: |
| Ada | 110 |
| Bob | 120 |
| Cleo | 70 |

Ada의 취소 주문 100은 `WHERE`에서 빠집니다. 집계에 들어간 것은 60과 50이므로 합계는 110입니다. Cleo는 `40 + 30 = 70`입니다.

## 합계 조건은 HAVING에 넣기

앞의 쿼리에 그룹의 합계를 검사하는 조건을 추가합니다.

```sql
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY customer
HAVING SUM(amount) >= 100
ORDER BY customer;
```

| customer | total_amount |
| --- | ---: |
| Ada | 110 |
| Bob | 120 |

이제 합계가 70인 Cleo 그룹은 제외되고 Ada와 Bob이 남습니다. 조건을 읽을 때는 다음처럼 대상을 나눠 보면 됩니다.

| 구문 | 이 예제에서 하는 일 |
| --- | --- |
| `WHERE status = 'paid'` | 결제 완료 주문 행만 집계 대상으로 선택 |
| `GROUP BY customer` | 선택한 행을 고객별로 묶음 |
| `SUM(amount)` | 각 고객 그룹의 금액을 더함 |
| `HAVING SUM(amount) >= 100` | 합계가 100 이상인 고객 그룹만 남김 |

이는 결과를 이해하기 위한 논리적인 설명입니다. 데이터베이스가 선택하는 실제 실행 계획의 물리적 처리 순서까지 고정한다는 뜻은 아닙니다. [SQLite SELECT 문서](https://www.sqlite.org/lang_select.html#simple_select_processing)도 단계별 설명을 같은 관점으로 제시합니다.

## WHERE amount 조건으로 바꾸면 Ada가 사라진다

아래 쿼리는 문법적으로 실행되지만, 처음의 질문과는 다른 결과를 냅니다.

```sql
SELECT customer, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid' AND amount >= 100
GROUP BY customer
ORDER BY customer;
```

| customer | total_amount |
| --- | ---: |
| Bob | 120 |

Ada의 60과 50은 각각 100보다 작아서 `WHERE`를 통과하지 못합니다. Ada 그룹에 합칠 행이 남지 않아 결과에도 Ada가 없습니다. 이 쿼리가 더하는 대상은 **100 이상인 개별 주문들**입니다.

![Ada의 60과 50을 개별 조건으로 거르면 모두 빠지지만 합계 110을 검사하면 고객이 남음](/assets/img/2026-12-27-sql-where-having-guide-row-group.png)
_같은 두 주문도 행 단위로 검사할지 그룹 합계로 검사할지에 따라 결과가 달라집니다._

집계 결과로 그룹을 제한하려고 같은 SELECT 단계의 `WHERE`에 `SUM(amount) >= 100`을 직접 적는 것도 올바른 해결은 아닙니다. 그룹 조건에는 `HAVING`을 사용하세요. 별도 서브쿼리에서 이미 계산한 값을 바깥 쿼리의 `WHERE`로 거르는 구조는 이 경우와 구분해야 합니다.

## HAVING을 넣어도 WHERE의 역할은 남는다

반대로 결제 상태 조건을 빼고 합계만 검사하면 어떨까요?

```sql
SELECT customer, SUM(amount) AS total_amount
FROM orders
GROUP BY customer
HAVING SUM(amount) >= 100
ORDER BY customer;
```

| customer | total_amount |
| --- | ---: |
| Ada | 210 |
| Bob | 120 |

고객 이름은 같지만 Ada의 합계가 210으로 바뀌었습니다. 취소 주문 100까지 집계에 포함됐기 때문입니다. `HAVING`은 해당 그룹의 합계 조건을 검사할 뿐, 취소 주문을 자동으로 알아서 제외하지 않습니다.

처음의 질문에는 두 조건이 모두 필요합니다. **어떤 주문을 더할지**는 `WHERE status = 'paid'`가, **합친 고객 중 누구를 남길지**는 `HAVING SUM(amount) >= 100`이 나타냅니다. 그룹을 조건에 따라 제외하는 상세 규칙은 [SQLite의 그룹 결과 생성 설명](https://www.sqlite.org/lang_select.html#generation_of_the_set_of_result_rows)에서 확인할 수 있습니다.

## 전체 예제 실행하기

[실행 파일 다운로드](/assets/code/sql-where-having-guide/having_demo.py)를 저장한 폴더에서 실행합니다. Python 표준 라이브러리의 메모리 SQLite 데이터베이스만 사용하며, 별도 패키지는 필요 없습니다.

```console
python having_demo.py
```

```text
paid_totals [('Ada', 110), ('Bob', 120), ('Cleo', 70)]
paid_over100 [('Ada', 110), ('Bob', 120)]
row_over100 [('Bob', 120)]
all_over100 [('Ada', 210), ('Bob', 120)]
```

합계 쿼리가 예상과 다르면 먼저 `HAVING`을 빼고 고객별 합계를 확인해 보세요. 합계부터 다르면 집계에 들어간 행을, 합계는 맞는데 고객이 빠지면 그룹을 거르는 조건을 살펴볼 수 있습니다.
