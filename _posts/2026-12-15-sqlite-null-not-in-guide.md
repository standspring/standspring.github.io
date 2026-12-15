---
title: "SQL NULL 때문에 조회 결과가 사라질 때: IS NULL과 NOT IN의 함정"
description: "SQLite 실행 예제로 NULL과 빈 문자열의 차이, WHERE의 세 가지 논리값, NOT IN 서브쿼리의 NULL 문제를 확인합니다. NULL을 제외하거나 NOT EXISTS로 바꿀 때 필요한 조건도 살펴봅니다."
date: 2026-12-15 17:22:19 +0900
categories: [Development, Database]
tags: [SQL, SQLite, NULL, NOT-IN, NOT-EXISTS, Python, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-15-sqlite-null-not-in-guide-handwritten-hero.png
  alt: "고객 카드와 차단 목록을 비교하며 NULL이 포함된 NOT IN 조회의 빈 결과를 살펴보는 장면"
---

이메일이 없는 고객을 찾으려고 `WHERE email = NULL`을 썼는데 아무도 나오지 않는다. 차단 고객을 제외하려고 `NOT IN`을 썼더니 이번에는 고객 전체가 결과에서 사라졌다.

두 문제는 **값이 없다는 표시인 `NULL`을 보통 값처럼 비교한 것**에서 시작한다. 작은 고객 목록으로 결과를 직접 확인해 보자. 예제는 Python 3의 `sqlite3` 모듈과 메모리 데이터베이스를 사용하며, 디스크의 기존 데이터는 변경하지 않는다.

## NULL, 빈 문자열, 숫자 0을 구별하자

`NULL`은 값이 없거나 알려지지 않았음을 나타낸다. 빈 문자열 `''`은 길이가 0인 문자열이고, 숫자 `0`도 하나의 값이다. SQLite에서도 NULL, TEXT, INTEGER는 서로 다른 저장 클래스다. [SQLite 자료형 문서](https://www.sqlite.org/datatype3.html#storage_classes_and_datatypes)

아래 SQL을 같은 SQLite 연결에서 차례로 실행한다. Python으로 한 번에 실행하는 파일은 글 아래에 있다.

```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    email TEXT
);
INSERT INTO customers VALUES
    (1, 'one@example.com'),
    (2, NULL),
    (3, '');

CREATE TABLE blocked (customer_id INTEGER);
INSERT INTO blocked VALUES (2), (NULL);
```

| 고객 id | email | 이 예제에서의 의미 |
| --- | --- | --- |
| 1 | `'one@example.com'` | 주소가 입력됨 |
| 2 | `NULL` | 주소가 없음 |
| 3 | `''` | 빈 문자열이 저장됨 |

실제 서비스에서는 미입력과 빈 문자열을 어떻게 저장할지 먼저 정해야 한다. 이 예제는 차이를 보여 주기 위해 두 상태를 모두 넣었다. 테스트 주소에는 예약된 `example.com`을 사용했다.

## NULL을 찾을 때는 IS NULL

```sql
SELECT id FROM customers WHERE email = NULL ORDER BY id;
-- 결과 없음

SELECT id FROM customers WHERE email IS NULL ORDER BY id;
-- 2

SELECT id FROM customers WHERE email = '' ORDER BY id;
-- 3
```

`email = NULL`은 “비어 있는가”라는 검사가 아니다. NULL을 포함한 일반적인 동등 비교의 결과는 NULL, 즉 알 수 없음이다. `NULL = NULL`도 참이 되지 않는다. 없는 값을 찾을 때는 `IS NULL`, 값이 있는 행은 `IS NOT NULL`로 검사한다. [SQLite 비교 연산자](https://www.sqlite.org/lang_expr.html#operators_and_parse_affecting_attributes)

`WHERE`는 조건이 참인 행만 남긴다. 거짓인 행과 NULL인 행은 모두 제외한다. 따라서 결과가 비었다고 해서 조건이 모든 행에서 거짓이었다고 단정할 수 없다. [SQLite WHERE 처리](https://www.sqlite.org/lang_select.html#where_clause_filtering)

![조건이 참인 고객 카드만 결과로 통과하고 거짓과 알 수 없음인 카드는 통과하지 않는 모습](/assets/img/2026-12-15-sqlite-null-not-in-guide-where-gate.png)
_WHERE의 결과에는 참인 행만 들어간다. 알 수 없음은 거짓과 구별되지만, 둘 다 결과에 포함되지 않는다._

다음 조회도 주의하자.

```sql
SELECT id FROM customers WHERE email <> '' ORDER BY id;
-- 1
```

이 쿼리는 “이메일이 빈 문자열이 아닌 고객”을 고른다. 고객 2의 NULL은 비교 결과가 알 수 없음이므로 포함되지 않는다. **빈 문자열과 NULL을 둘 다 찾으려면 조건에 둘 다 적는다.**

```sql
SELECT id FROM customers
WHERE email IS NULL OR email = ''
ORDER BY id;
-- 2, 3
```

## NOT IN 목록에 NULL 하나가 들어가면

차단 목록에는 고객 2와 NULL 한 행이 있다. “차단 목록에 없는 고객”을 찾으려고 다음과 같이 작성할 수 있다.

```sql
SELECT id FROM customers
WHERE id NOT IN (SELECT customer_id FROM blocked)
ORDER BY id;
-- 결과 없음
```

고객 1과 3이 나올 것 같지만, 이 데이터에서는 아무도 나오지 않는다. 이유를 작게 떼어 확인하자.

```sql
SELECT 1 NOT IN (2, NULL), 2 NOT IN (2, NULL);
-- NULL, 0
```

첫 번째 식은 “1은 2도 아니고 NULL도 아닌가”라는 비교로 생각할 수 있다. `1 <> 2`는 참이지만 `1 <> NULL`은 알 수 없다. 그래서 전체 결과도 알 수 없음이다. 반면 2는 목록의 2와 확실히 일치하므로 `NOT IN`이 거짓이다. 이 예제의 모든 고객이 참을 얻지 못해 WHERE에서 빠진다. [SQLite IN·NOT IN 결과표](https://www.sqlite.org/lang_expr.html#the_in_and_not_in_operators)

“NULL이 있으면 SQL의 모든 연산이 항상 NULL”이라고 외우지는 말자. 예를 들어 거짓과 NULL의 AND는 거짓이다. 어떤 연산인지, 다른 피연산자가 무엇인지에 따라 결과가 달라진다. [SQLite NULL 처리 예시](https://www.sqlite.org/nulls.html)

## 원하는 의미에 맞춰 두 가지로 고친다

### 비교 목록에서 NULL을 제외하기

차단 목록의 NULL을 유효한 고객 번호로 취급하지 않는다면 서브쿼리에서 제외한다.

```sql
SELECT id FROM customers
WHERE id NOT IN (
    SELECT customer_id FROM blocked
    WHERE customer_id IS NOT NULL
)
ORDER BY id;
-- 1, 3
```

이 예제의 고객 id는 `INTEGER PRIMARY KEY`여서 저장된 값이 NULL이 아니다. 따라서 왼쪽 비교값까지 따로 다룰 필요가 없다. **왼쪽 열도 NULL을 가질 수 있는 다른 테이블이라면 같은 결론을 그대로 옮기지 말자.**

### 일치하는 차단 행이 존재하지 않는지 검사하기

```sql
SELECT c.id FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1 FROM blocked AS b
    WHERE b.customer_id = c.id
)
ORDER BY c.id;
-- 1, 3
```

각 고객에 대해 번호가 일치하는 차단 행을 찾고, 그런 행이 없으면 남긴다. `EXISTS`는 서브쿼리가 행을 반환하는지 검사한다. 위 쿼리에서는 NULL 번호가 `b.customer_id = c.id`를 참으로 만들지 못하므로 일치 행이 되지 않는다. [SQLite EXISTS 설명](https://www.sqlite.org/lang_expr.html#the_exists_operator)

`NOT EXISTS`를 모든 `NOT IN`에 기계적으로 대입해서는 안 된다. 비교 대상인 왼쪽 값이 NULL이면 두 방식의 결과가 달라질 수 있다. 예를 들어 오른쪽 목록이 `(2)`이고 왼쪽이 NULL일 때 `NOT IN`은 알 수 없음이지만, 위처럼 `=`로 비교하는 `NOT EXISTS`에는 일치 행이 없어 참이 된다. 미확인 번호를 남길지 제외할지 먼저 결정하고 필요한 `IS NOT NULL` 조건을 추가한다.

## 실행 파일로 결과 확인하기

[전체 예제 다운로드](/assets/code/sqlite-null-not-in-guide/null_demo.py)를 저장한 뒤 파일이 있는 폴더에서 실행한다. 별도 패키지는 필요하지 않으며, `sqlite3` 모듈이 포함된 Python 환경을 사용한다.

```powershell
python null_demo.py
```

예제를 실행하면 다음 결과를 확인할 수 있다.

```text
email = NULL: []
email IS NULL: [2]
email = '': [3]
email <> '': [1]
comparison: (None, 0)
NOT IN: []
filtered NOT IN: [1, 3]
NOT EXISTS: [1, 3]
```

SQL의 NULL은 Python `sqlite3`에서 `None`으로, 거짓인 비교 결과는 정수 `0`으로 읽힌다. `None`과 `0`이 같은 출력이 아니라는 점을 확인하자. [Python sqlite3 자료형 대응](https://docs.python.org/3/library/sqlite3.html#sqlite-and-python-types)

조회 결과가 예상과 다르면 먼저 원본 열의 `IS NULL` 건수를 확인하고, `NOT IN`의 서브쿼리도 단독 실행해 보자. 운영 쿼리를 수정하기 전에는 NULL이 있는 경우, 없는 경우, 목록 자체가 빈 경우를 작은 데이터로 나누어 비교하는 것이 도움이 된다.
