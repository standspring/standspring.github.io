---
title: "SQL COUNT(*)와 COUNT(열) 차이: 주문 없는 고객을 0건으로 집계하기"
description: "COUNT가 세는 대상과 NULL 제외 규칙을 SQLite 예제로 확인하고, LEFT JOIN 뒤 주문 수를 잘못 세는 문제를 해결합니다."
date: 2026-12-21 17:25:17 +0900
categories: [Development, Database]
tags: [sql, sqlite, count, null, left-join]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-21-sql-count-null-left-join-guide-handwritten-hero.png
  alt: "고객별 주문 수 2건, 1건, 0건과 COUNT의 집계 대상 비교"
---

고객별 주문 수를 구하려고 `LEFT JOIN`과 `COUNT(*)`를 함께 썼는데, 주문이 없는 고객도 1건으로 나오는 경우가 있습니다. 조인이 만든 결과 행을 세었기 때문입니다. **행의 수를 셀지, 실제 주문이 있는 행을 셀지**를 정하면 사용할 식도 분명해집니다.

## COUNT가 세는 대상부터 정하기

| 식 | 세는 대상 |
| --- | --- |
| `COUNT(*)` | 집계에 들어온 모든 행 |
| `COUNT(memo)` | `memo`가 `NULL`이 아닌 행 |

`COUNT(열)`은 그 열의 서로 다른 값 개수를 뜻하지 않습니다. 같은 값이 두 번 들어 있어도 둘 다 셉니다. 또한 `NULL`만 제외하므로 빈 문자열 `''`은 집계에 포함됩니다. 이 규칙은 [SQLite COUNT 문서](https://www.sqlite.org/lang_aggfunc.html#count)와 [PostgreSQL 집계 함수 문서](https://www.postgresql.org/docs/current/functions-aggregate.html)에 설명되어 있습니다.

아래 예제는 Python 표준 라이브러리 `sqlite3`의 메모리 데이터베이스로 실행할 수 있습니다. 고객 세 명과 주문 세 건을 준비합니다. 고객 1은 두 건, 고객 2는 한 건을 주문했고 고객 3은 주문이 없습니다.

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    memo TEXT
);
INSERT INTO customers VALUES (1), (2), (3);
INSERT INTO orders VALUES
    (101, 1, 'gift'), (102, 1, NULL), (103, 2, NULL);
```

먼저 주문 테이블만 집계합니다.

```sql
SELECT COUNT(*), COUNT(memo) FROM orders;
```

| COUNT(*) | COUNT(memo) |
| ---: | ---: |
| 3 | 1 |

주문은 세 건이지만 메모가 있는 주문은 한 건입니다. `COUNT(memo)`로 주문 수를 구하면 메모 없이 접수된 주문이 빠집니다.

## LEFT JOIN 뒤에는 주문 없는 고객의 행도 있다

집계하기 전에 조인 결과부터 펼쳐 보면 원인을 찾기 쉽습니다.

```sql
SELECT c.id, o.id, o.memo
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
ORDER BY c.id, o.id;
```

| c.id | o.id | o.memo |
| ---: | ---: | --- |
| 1 | 101 | gift |
| 1 | 102 | NULL |
| 2 | 103 | NULL |
| 3 | NULL | NULL |

마지막 줄은 주문 테이블에 저장된 주문이 아닙니다. `LEFT JOIN`이 대응하는 주문이 없는 고객 3을 결과에 남기면서 오른쪽 열을 `NULL`로 채운 행입니다. 이 동작은 [SQLite의 LEFT JOIN 설명](https://www.sqlite.org/lang_select.html#determination_of_input_data_from_clause_processing)에서 확인할 수 있습니다.

![고객 3의 결과 행 하나는 COUNT(*)에 포함되지만 NULL인 주문 ID는 COUNT에서 제외됨](/assets/img/2026-12-21-sql-count-null-left-join-guide-unmatched-row.png)
_고객을 보존하기 위해 생긴 결과 행과 실제 주문 건수는 서로 다른 대상입니다._

이 한 줄에 `COUNT(*)`를 적용하면 1이 됩니다. `COUNT(o.id)`를 적용하면 주문 ID가 `NULL`이므로 0이 됩니다.

## 주문 수에는 오른쪽 주문 ID를 사용하기

세 가지 식을 같은 쿼리에 놓고 비교합니다.

```sql
SELECT c.id,
       COUNT(*) AS joined_rows,
       COUNT(o.id) AS order_count,
       COUNT(o.memo) AS memo_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id
ORDER BY c.id;
```

| c.id | joined_rows | order_count | memo_count |
| ---: | ---: | ---: | ---: |
| 1 | 2 | 2 | 1 |
| 2 | 1 | 1 | 0 |
| 3 | 1 | 0 | 0 |

`order_count`가 원하는 **2, 1, 0건**입니다. 이 예제의 `orders.id`는 `INTEGER PRIMARY KEY`여서 실제 주문 행에는 ID가 있습니다. 조인에서 상대를 찾지 못한 행에서는 `o.id`가 `NULL`이 되므로, 주문 유무를 구분하는 기준으로 쓸 수 있습니다.

반면 `COUNT(c.id)`는 왼쪽 고객 ID를 세기 때문에 고객 3도 1이 됩니다. `COUNT(o.memo)`는 주문이 있어도 메모가 없으면 제외하므로 고객 2의 주문을 놓칩니다. 실제 스키마에서도 **오른쪽 테이블의 실제 행에서 NULL이 될 수 없는 식별 열**을 고르는 것이 핵심입니다.

이 쿼리는 고객과 주문만 조인해 주문 한 건이 결과 한 행에 대응합니다. 주문 상세 등 다른 일대다 테이블을 추가하면 같은 주문이 여러 행으로 늘어날 수 있으므로, 그때는 먼저 집계 단위를 다시 확인해야 합니다.

## 입력이 아예 없으면 COUNT는 0

주문이 없는 고객의 조인 결과와 입력 행 자체가 없는 경우도 구분할 수 있습니다.

```sql
SELECT COUNT(*), COUNT(memo) FROM orders WHERE 0;
```

| COUNT(*) | COUNT(memo) |
| ---: | ---: |
| 0 | 0 |

이 쿼리는 `GROUP BY` 없는 전체 집계라서 두 개의 0을 담은 결과 한 행을 반환합니다. `COUNT`의 0을 얻기 위해 `COALESCE`로 감쌀 필요는 없습니다. 다만 `GROUP BY`가 있고 입력이 비어 있으면 만들 그룹도 없어 결과 행 자체가 없다는 점은 다릅니다.

## Python으로 같은 결과 실행하기

[전체 실행 파일 다운로드](/assets/code/sql-count-null-left-join-guide/count_demo.py)를 저장한 폴더에서 실행합니다. 파일은 메모리 데이터베이스만 사용하며 별도 패키지를 설치하지 않아도 됩니다.

```console
python count_demo.py
```

실행 결과는 다음과 같습니다. Python의 `None`은 SQL 결과의 `NULL`에 해당합니다.

```text
orders [(3, 1)]
joined [(1, 101, 'gift'), (1, 102, None), (2, 103, None), (3, None, None)]
grouped [(1, 2, 2, 1), (2, 1, 1, 0), (3, 1, 0, 0)]
empty [(0, 0)]
```

집계값이 이상하면 먼저 `GROUP BY`와 `COUNT`를 빼고 조인 결과를 확인해 보세요. 행은 존재하는데 오른쪽 ID만 `NULL`이라면, 그 행을 주문으로 세어야 하는지 바로 판단할 수 있습니다. 조건 위치 때문에 고객이 사라지는 문제는 [LEFT JOIN의 WHERE와 ON 차이](/posts/sqlite-left-join-where-on-guide/)에서 이어서 볼 수 있습니다.
