---
title: "SQLite 외래 키가 작동하지 않을 때: PRAGMA foreign_keys와 연결 초기화"
description: "REFERENCES를 선언했는데 존재하지 않는 고객의 주문이 저장되는 이유를 확인합니다. 연결마다 외래 키 검사를 켜는 방법, 트랜잭션 안에서 설정이 무시되는 경우, 기존 위반 데이터 검사까지 Python 예제로 살펴봅니다."
date: 2026-12-12 17:24:08 +0900
categories: [Development, Database]
tags: [SQLite, Python, SQL, 외래키, 데이터무결성, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-12-sqlite-foreign-keys-guide-handwritten-hero.png
  alt: "고객 등록부와 주문을 대조하며 연결 시작 시 외래 키 검사를 켜는 과정"
---

주문 테이블의 고객 번호에 `REFERENCES customers(id)`를 적었다. 그런데 존재하지 않는 고객 번호 `999`로 주문을 넣어도 저장된다. 선언이 잘못된 것일까?

SQLite에서는 **외래 키의 선언과 현재 연결에서의 검사 활성화**를 함께 확인해야 한다. 설정 명령을 실행했더라도 트랜잭션이 이미 시작된 상태라면 기대한 대로 바뀌지 않을 수 있다. Python 3.12 이상과 표준 라이브러리 `sqlite3`로 원인을 구분해 보자. 예제는 독립된 메모리 DB만 사용하며 기존 DB 파일을 변경하지 않는다.

## REFERENCES는 어떤 관계를 뜻할까

```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id)
);
```

`customers`는 고객을 보관하는 부모 테이블이고, `orders`는 그 고객을 참조하는 자식 테이블이다. 고객 `1`만 존재한다면 주문의 `customer_id=1`은 유효하지만 `999`는 유효하지 않다.

여기서는 고객 없는 주문도 허용하지 않으려고 `NOT NULL`을 함께 적었다. 외래 키 선언만으로 `NULL`까지 금지되는 것은 아니다. 관계의 의미와 NULL 처리 규칙은 [SQLite 외래 키 공식 문서](https://www.sqlite.org/foreignkeys.html)에 설명되어 있다.

![같은 고객 등록부와 주문에서 외래 키 검사 OFF는 고객 999의 주문을 저장하고 ON은 IntegrityError로 거부하는 비교](/assets/img/2026-12-12-sqlite-foreign-keys-guide-enforcement.png)
_두 경우 모두 REFERENCES 선언이 있다. 다른 것은 해당 연결에서 검사가 켜져 있는지 여부다._

## 연결을 연 직후 켜고 다시 읽는다

설정값을 기본 동작에 맡기지 말고, DB 연결을 만드는 곳에서 명시적으로 켜자. 외래 키 검사는 **각 연결에 적용되는 설정**이다. 연결 하나에서 켰다고 다음 연결까지 자동으로 켜지는 것은 아니다. [SQLite의 활성화 안내](https://www.sqlite.org/foreignkeys.html#fk_enable)도 연결마다 설정하도록 설명한다.

```python
import sqlite3

con = sqlite3.connect(":memory:", autocommit=True)
con.execute("PRAGMA foreign_keys = ON")

state = con.execute("PRAGMA foreign_keys").fetchone()
if state != (1,):
    con.close()
    raise RuntimeError("외래 키 검사가 켜지지 않았습니다.")

# 이 뒤에서 테이블 생성과 데이터 처리를 진행한다.
# 작업이 끝나면 con.close()로 연결을 닫는다.
```

조회 결과 `(1,)`은 켜짐, `(0,)`은 꺼짐이다. 결과 행 자체가 없다면 SQLite 빌드의 외래 키 지원 여부도 확인해야 한다. 잘못 쓴 PRAGMA 이름이 조용히 무시되는 경우가 있으므로, 명령 실행이 끝났다는 사실보다 조회한 값을 확인하는 편이 낫다. [PRAGMA 공식 문서](https://www.sqlite.org/pragma.html)에서 설정과 조회의 동작을 확인할 수 있다.

이 글의 `autocommit=True`는 Python 3.12부터 지원되는 인자이며, SQLite 자동 커밋 모드로 연결을 연다. 별도 `BEGIN`을 하지 않으면 문장마다 처리된다. 연결 직후 설정할 때 트랜잭션이 열려 있지 않도록 조건을 분명히 하기 위해 사용했다. 여러 변경을 한 묶음으로 처리하려면 [명시적인 BEGIN·COMMIT·ROLLBACK 예제](/posts/sqlite-transaction-commit-rollback-guide/)를 함께 참고하자. Python 연결 옵션의 의미는 [sqlite3 트랜잭션 제어 문서](https://docs.python.org/3.13/library/sqlite3.html#transaction-control-via-the-autocommit-attribute)에 나와 있다.

## 같은 INSERT가 OFF와 ON에서 어떻게 달라질까

다운로드 예제는 비교 조건을 일정하게 유지하려고 한 메모리 DB에서는 명시적으로 OFF, 다른 메모리 DB에서는 ON을 설정한다. 실행 환경의 기본값이 무엇인지 가정하지 않는다. 두 DB 모두 고객 `1`만 등록한 뒤 같은 주문을 넣는다.

```python
con.execute(
    "INSERT INTO orders (id, customer_id) VALUES (?, ?)",
    (101, 999),
)
```

검사가 꺼진 연결에서는 `(101, 999)`가 저장된다. 켜진 연결에서는 `sqlite3.IntegrityError`가 발생한다. 예제의 일반적인 즉시 검사 제약에서는 이 INSERT가 거부되므로 해당 행은 추가되지 않는다. 이후 존재하는 고객 `1`의 주문 `(102, 1)`은 정상적으로 저장된다.

```text
ON state: 1
missing customer: IntegrityError
ON orders: [(102, 1)]
```

`IntegrityError`는 외래 키뿐 아니라 다른 무결성 제약에서도 발생할 수 있다. 실제 프로그램에서는 오류가 난 SQL과 제약을 함께 확인한다. 예제는 원인을 분리하기 위해 다른 값과 조건을 고정했다.

## BEGIN 뒤에 켜면 오류 없이 그대로일 수 있다

설정이 안 먹는 대표적인 순서는 다음과 같다. 이 코드는 `new_database(False)`로 만든 새 연결, 즉 외래 키 검사를 명시적으로 꺼 둔 메모리 DB에서 실행한다. 함수는 아래 전체 예제에 포함되어 있다.

```python
con.execute("BEGIN")
con.execute("PRAGMA foreign_keys = ON")
print(con.execute("PRAGMA foreign_keys").fetchone())

con.execute("ROLLBACK")
con.execute("PRAGMA foreign_keys = ON")
print(con.execute("PRAGMA foreign_keys").fetchone())
```

```text
(0,)
(1,)
```

트랜잭션 안에서는 외래 키 검사의 ON/OFF 전환이 효력을 내지 않는다. 명령 자체가 예외를 내지 않을 수 있어 더 헷갈린다. 이 규칙은 [PRAGMA foreign_keys 명세](https://www.sqlite.org/pragma.html#pragma_foreign_keys)에 명시되어 있다.

운영 코드에서 이 문제를 만났다고 진행 중인 작업을 무조건 `ROLLBACK`해서는 안 된다. 예제는 버려도 되는 빈 실습 트랜잭션을 종료한 것이다. 실제 코드에서는 연결 초기화 순서를 고치고, 이미 진행 중인 작업의 커밋·취소 여부는 그 작업의 의도에 따라 판단한다.

Python에서 `autocommit=False`로 연결하면 트랜잭션을 유지하는 방식이므로 위 예제의 초기화 코드를 그대로 섞지 말자. 외래 키 설정을 적용한 뒤 원하는 트랜잭션 제어 방식으로 진입하도록 연결 생성 단계를 정리해야 한다.

## 나중에 ON으로 바꿔도 과거 데이터는 고쳐지지 않는다

검사를 끈 상태에서 잘못된 주문을 넣고, 그 뒤 검사를 켜면 어떻게 될까? 켜짐 값이 `1`이어도 이미 저장된 주문은 자동으로 수정되거나 삭제되지 않는다.

```python
con.execute("PRAGMA foreign_keys = ON")
violations = con.execute("PRAGMA foreign_key_check").fetchall()
print(violations)
```

예제에서 확인한 출력은 다음과 같다.

```text
[('orders', 101, 'customers', 0)]
```

이는 `orders` 테이블의 rowid `101`인 행이 `customers` 참조를 위반한다는 뜻이다. 마지막 `0`은 외래 키 식별 번호이며, 누락된 고객 번호나 위반 건수가 아니다. 이 스키마에서는 `id INTEGER PRIMARY KEY`가 rowid와 연결되므로 주문 번호도 `101`이다. 결과 열의 의미는 [foreign_key_check 공식 설명](https://www.sqlite.org/pragma.html#pragma_foreign_key_check)을 참고하자.

위반이 없으면 결과는 `[]`이다. 이 검사는 문제를 보고하며 데이터를 복구하지 않는다. 기존 DB에 적용할 때는 각 주문이 어떤 고객을 가리켜야 하는지 확인한 뒤 데이터를 정정해야 한다.

## 전체 예제로 세 가지 상태 비교하기

[외래 키 비교 예제 다운로드](/assets/code/sqlite-foreign-keys-guide/foreign_keys_demo.py)를 저장한 폴더에서 실행한다. Python 3.12 이상이 필요하며 외부 패키지는 설치하지 않는다.

```powershell
python .\foreign_keys_demo.py
```

서로 독립된 메모리 DB 세 개에서 OFF 후 활성화, 처음부터 ON, 트랜잭션 안팎의 설정 전환을 실행한다. 확인한 전체 출력은 다음과 같다.

```text
OFF orders: [(101, 999)]
enabled later: 1
existing violations: [('orders', 101, 'customers', 0)]
ON state: 1
missing customer: IntegrityError
ON orders: [(102, 1)]
clean check: []
ON inside BEGIN: 0
ON after ROLLBACK: 1
```

외래 키가 작동하지 않을 때는 테이블 정의만 보지 말고, **지금 INSERT를 실행하는 연결의 설정값과 트랜잭션 시작 순서**를 함께 살펴보자. 새 연결마다 초기화하고 기존 데이터는 별도로 검사하면, 선언은 있지만 검사는 빠진 상태를 찾기 쉽다.
