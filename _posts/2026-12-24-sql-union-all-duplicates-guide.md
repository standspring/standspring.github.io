---
title: "SQL UNION과 UNION ALL 차이: 중복 한 행이 합계를 바꾼다"
description: "SQLite 예제로 UNION의 행 전체 중복 제거와 UNION ALL의 행 보존을 비교하고, 품목별 합계를 구할 때 기록이 사라지는 실수를 막습니다."
date: 2026-12-24 17:27:12 +0900
categories: [Development, Database]
tags: [sql, sqlite, union, aggregation]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-24-sql-union-all-duplicates-guide-handwritten-hero.png
  alt: "같은 두 입력에서 UNION ALL은 5행을 보존하고 UNION은 중복을 제거해 4행을 반환함"
---

두 주의 판매 기록을 합친 뒤 수량을 더했는데 원래 합계보다 작아졌다면, 쿼리에 `UNION`을 사용했는지 확인해 보세요. 서로 다른 날에 발생한 판매라도 조회한 값이 모두 같으면 한 행으로 줄어들 수 있습니다.

**UNION ALL은 입력 행을 모두 보존하고, UNION은 결과에서 중복 행을 제거합니다.** 어떤 기록을 보존해야 하는지에 따라 결과의 의미가 달라집니다. [PostgreSQL의 집합 연산 문서](https://www.postgresql.org/docs/current/queries-union.html)에서도 이 차이를 설명합니다.

## 같은 판매처럼 보이는 두 기록 준비하기

Python 표준 라이브러리 `sqlite3`로 실행할 수 있는 예제입니다. 첫째 주에는 두 행, 둘째 주에는 세 행이 있습니다. 여기서는 각 행이 별개의 판매 기록이라는 전제로 시작합니다.

```sql
CREATE TABLE week1 (item TEXT NOT NULL, qty INTEGER NOT NULL);
CREATE TABLE week2 (item TEXT NOT NULL, qty INTEGER NOT NULL);
INSERT INTO week1 VALUES ('apple', 2), ('pear', 1);
INSERT INTO week2 VALUES ('apple', 2), ('apple', 5), ('banana', 3);
```

| 주차 | item | qty |
| --- | --- | ---: |
| 첫째 주 | apple | 2 |
| 첫째 주 | pear | 1 |
| 둘째 주 | apple | 2 |
| 둘째 주 | apple | 5 |
| 둘째 주 | banana | 3 |

`(apple, 2)`가 양쪽에 있지만 두 번 발생한 기록입니다. 수량을 모두 더하면 `2 + 1 + 2 + 5 + 3 = 13`입니다.

## UNION ALL은 다섯 행을 모두 남긴다

```sql
SELECT item, qty FROM week1
UNION ALL
SELECT item, qty FROM week2
ORDER BY item, qty;
```

| item | qty |
| --- | ---: |
| apple | 2 |
| apple | 2 |
| apple | 5 |
| banana | 3 |
| pear | 1 |

두 개의 `(apple, 2)`가 모두 남아서 5행입니다. 이 결과의 수량 합계도 13으로 유지됩니다.

여기서는 비교하기 쉽게 마지막에 `ORDER BY item, qty`를 넣었습니다. 입력 쿼리를 적은 순서가 출력 순서를 보장하지는 않습니다. 정렬이 필요하다면 명시해야 합니다. 이 점 역시 [PostgreSQL 문서](https://www.postgresql.org/docs/current/queries-union.html)에 명시되어 있습니다.

## UNION은 품목 이름이 아니라 행 전체를 비교한다

위 쿼리에서 `ALL`만 빼 봅니다.

```sql
SELECT item, qty FROM week1
UNION
SELECT item, qty FROM week2
ORDER BY item, qty;
```

| item | qty |
| --- | ---: |
| apple | 2 |
| apple | 5 |
| banana | 3 |
| pear | 1 |

두 열이 모두 같은 `(apple, 2)`는 한 번만 남습니다. `(apple, 5)`는 수량이 다르므로 별개의 행으로 남습니다. **UNION이 apple별로 한 행을 고르거나 수량을 더해 주는 것은 아닙니다.**

![apple의 수량 2인 두 행과 수량 5인 한 행을 UNION ALL과 UNION으로 비교](/assets/img/2026-12-24-sql-union-all-duplicates-guide-whole-row.png)
_apple 행만 보면 UNION ALL은 세 행, UNION은 서로 다른 두 행을 남깁니다._

이제 전체 결과는 4행이고 수량 합계는 11입니다. 별개의 판매 한 건을 중복으로 지우면서 수량 2가 빠진 것입니다. 중복 제거는 서로 다른 입력 사이뿐 아니라 최종 결과 전체에 적용됩니다. 한쪽 입력 안에 같은 행이 여러 번 있어도 `UNION` 결과에서는 중복이 제거됩니다. 자세한 동작은 [SQLite의 복합 SELECT 문서](https://www.sqlite.org/lang_select.html#compound_select_statements)를 참고할 수 있습니다.

조회할 열을 바꾸면 중복 판정 대상도 바뀝니다. `item`만 조회하면 두 apple 행은 같은 결과 값이 되고, 주차 열까지 조회하면 첫째 주와 둘째 주의 apple 기록은 서로 다른 행이 됩니다. 실제 레코드의 동일성을 판단해야 한다면 품목·수량만으로 충분한지, 거래 ID 같은 식별자가 필요한지 먼저 정해야 합니다.

## 품목별 판매 합계는 행을 보존한 뒤 집계하기

앞의 전제대로 각 행을 독립적인 판매 기록으로 셀 때는, 먼저 `UNION ALL`로 모은 뒤 `GROUP BY`와 `SUM`으로 품목별 합계를 구할 수 있습니다.

```sql
SELECT item, SUM(qty) AS total_qty
FROM (
    SELECT item, qty FROM week1
    UNION ALL
    SELECT item, qty FROM week2
) AS combined
GROUP BY item
ORDER BY item;
```

| item | total_qty |
| --- | ---: |
| apple | 9 |
| banana | 3 |
| pear | 1 |

apple은 `2 + 2 + 5 = 9`가 됩니다. 반면 양쪽 테이블이 같은 거래를 겹쳐 저장한 자료라면, 모든 행을 더하는 것 역시 잘못된 결과일 수 있습니다. 그 경우에는 거래 식별자를 기준으로 중복 처리 규칙을 정해야 합니다.

쿼리를 작성할 때는 양쪽 `SELECT`의 열 개수와 열의 의미도 맞추세요. 위 예제는 양쪽 모두 `item, qty` 순서입니다. SQLite에서는 복합 SELECT의 열 개수가 같아야 하며, 전체 결과의 `ORDER BY`는 마지막에 둡니다. 관련 문법은 [SQLite 문서](https://www.sqlite.org/lang_select.html#compound_select_statements)에 정리되어 있습니다.

## 전체 예제 실행하기

[실행 파일 다운로드](/assets/code/sql-union-all-duplicates-guide/union_demo.py)를 저장한 폴더에서 실행합니다. 메모리 데이터베이스만 사용하고 추가 패키지는 필요 없습니다.

```console
python union_demo.py
```

```text
UNION ALL [('apple', 2), ('apple', 2), ('apple', 5), ('banana', 3), ('pear', 1)]
rows 5 total_qty 13
UNION [('apple', 2), ('apple', 5), ('banana', 3), ('pear', 1)]
rows 4 total_qty 11
by_item [('apple', 9), ('banana', 3), ('pear', 1)]
```

원하는 결과가 '모든 기록'인지 '서로 다른 값의 조합'인지 먼저 적어 보면 연산자를 고르기 쉽습니다. 그 뒤 행 수와 합계를 함께 비교하면, 중복 제거로 사라진 기록을 발견하는 데 도움이 됩니다.
