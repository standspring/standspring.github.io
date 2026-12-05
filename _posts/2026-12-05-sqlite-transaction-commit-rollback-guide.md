---
title: "SQLite 트랜잭션 입문: COMMIT과 ROLLBACK을 Python으로 비교하기"
description: "재고를 두 위치 사이에서 옮기는 임시 SQLite 예제로 트랜잭션을 설명합니다. 중간 오류가 났을 때의 ROLLBACK과 정상 완료 후 COMMIT, 연결을 다시 열어 저장 값을 확인하는 과정을 비교합니다."
date: 2026-12-05 17:21:55 +0900
categories: [Development, Database]
tags: [SQLite, Python, SQL, 트랜잭션, 데이터베이스, 초보자가이드]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-05-sqlite-transaction-commit-rollback-guide-handwritten-hero.png
  alt: "재고의 두 변경을 함께 확정하는 COMMIT과 오류 시 이전 상태로 되돌리는 ROLLBACK 비교"
---

창고 A에서 재고 30개를 빼고 창고 B에 30개를 더하는 작업을 생각해 보자. 첫 번째 변경만 저장한 뒤 프로그램이 실패하면 전체 재고가 줄어든 것처럼 기록된다. 서로 맞물린 변경에는 **어디부터 어디까지를 한 작업으로 볼지** 정하는 기준이 필요하다.

이 글에서는 Python 3.12 이상의 `sqlite3`와 새 임시 데이터베이스로 트랜잭션을 비교한다. 실제 업무 자료는 사용하지 않는다. 목표는 두 변경을 정상 완료하면 함께 확정하고, 중간에 실패하면 이번 작업의 변경을 취소하는 것이다.

## BEGIN, COMMIT, ROLLBACK의 역할

| SQL 명령 | 이 예제에서의 역할 |
|---|---|
| `BEGIN` | 두 재고 변경을 묶을 트랜잭션 시작 |
| `COMMIT` | 이번 트랜잭션의 변경 확정 |
| `ROLLBACK` | 이번 트랜잭션의 변경 취소 |

트랜잭션을 명시적으로 시작하면 그 경계 안의 여러 SQL 문을 하나의 작업으로 묶을 수 있다. `ROLLBACK`이 이미 확정한 과거 작업까지 되돌려 주는 것은 아니다. 기본 문법은 [SQLite 트랜잭션 문서](https://www.sqlite.org/lang_transaction.html)에 설명되어 있다.

![A 100과 B 50에서 시작해 정상 완료하면 A 70과 B 80이 되고 중간 오류 후 롤백하면 A 100과 B 50으로 복원되는 비교](/assets/img/2026-12-05-sqlite-transaction-commit-rollback-guide-outcomes.png)
_정상 완료에서는 두 변경이 함께 남고, 실패한 시도에서는 원래 값이 유지되어야 한다._

## 예제의 초기 상태 만들기

아래 데이터에서 A와 B는 같은 품목을 보관하는 두 위치다. 수량은 단순한 정수이며 합계는 150이다.

```sql
CREATE TABLE stock (
    name TEXT PRIMARY KEY,
    quantity INTEGER NOT NULL CHECK(quantity >= 0)
);

INSERT INTO stock VALUES ('A', 100), ('B', 50);
```

`CHECK`는 음수 수량을 거절하는 별도의 데이터 규칙이다. 트랜잭션이 작업을 묶는다고 해서 모든 업무 규칙이 자동으로 만들어지는 것은 아니다.

Python 연결은 다음처럼 연다.

```python
import sqlite3

con = sqlite3.connect("demo.sqlite3", autocommit=True)
```

이 글은 **SQL 명령으로 경계를 직접 보여 주기 위해** `autocommit=True`를 선택했다. 이 모드에서 별도의 `BEGIN` 없이 실행한 변경은 여러 문장짜리 작업으로 계속 묶여 있지 않는다. 아래에서는 반드시 `BEGIN`을 실행한 뒤 두 변경을 진행한다.

여기서 `con.commit()`이나 `con.rollback()`을 섞어 쓰지 않는다. 이 모드에서는 해당 Python 메서드가 동작하지 않으므로 `con.execute("COMMIT")`, `con.execute("ROLLBACK")`을 사용한다. `autocommit` 인수는 Python 3.12부터 제공되며, 다른 제어 방식을 쓰는 기존 코드와 혼합하지 않아야 한다. [Python sqlite3 트랜잭션 제어 문서](https://docs.python.org/3/library/sqlite3.html#transaction-control)를 참고할 수 있다.

## 두 변경 사이에서 오류를 발생시키기

핵심 흐름을 줄이면 다음과 같다. 초기 데이터가 준비되어 있고 열린 트랜잭션이 없는 연결에서 실행하는 코드다.

```python
con.execute("BEGIN")
try:
    con.execute(
        "UPDATE stock SET quantity = quantity - ? WHERE name = ?",
        (30, "A"),
    )
    raise RuntimeError("simulated failure")
    # B에 더하는 단계에 도달하기 전에 실패한다.
except RuntimeError:
    con.execute("ROLLBACK")
```

A를 줄인 뒤 의도적으로 예외를 발생시킨다. 이 연결에서 변경한 값이 잠시 보일 수 있어도 아직 확정된 상태는 아니다. 오류 처리에서 `ROLLBACK`을 실행하면 A는 100으로 돌아가고 B는 50으로 남는다.

예외가 났다는 사실만으로 모든 상황에서 전체 트랜잭션이 자동 취소된다고 가정하지 않는다. 다운로드 코드에서는 열린 트랜잭션 여부를 확인하고 명시적으로 취소한 뒤 예외를 다시 전달한다. 바깥쪽에서 오류를 확인할 수 있도록 하는 구조다.

## 정상 완료하면 두 변경을 함께 확정하기

중간 오류 없이 두 `UPDATE`를 실행한 뒤 `COMMIT`하면 결과는 A 70, B 80이다. 다운로드 예제는 각 `UPDATE`가 정확히 한 행을 변경했는지도 확인한다. 이름을 잘못 지정해 0개 행을 변경한 상황은 SQL 문법 오류가 아닐 수 있기 때문이다.

값은 `?` 자리표시자와 매개변수로 전달한다. 문자열을 이어 붙여 SQL을 만들 필요가 없다. 이 예제는 A에서 B로 30개를 옮기는 고정된 실습이며, 실제 재고 도구의 권한·중복 요청·품목 검증을 모두 구현한 프로그램은 아니다.

## 다운로드 예제로 결과 비교하기

[transaction_demo.py 다운로드](/assets/code/sqlite-transaction-commit-rollback-guide/transaction_demo.py)를 저장하고 PowerShell에서 실행한다.

```powershell
python .\transaction_demo.py
```

매번 새 임시 폴더와 `demo.sqlite3`를 만들기 때문에 이전 실습 파일을 덮어쓰지 않는다. 파일 위치는 첫 줄에 표시된다. 이후 비교 출력은 다음과 같다.

```text
before: [('A', 100), ('B', 50)]
caught: simulated failure
after rollback: [('A', 100), ('B', 50)]
after commit: [('A', 70), ('B', 80)]
reopened: [('A', 70), ('B', 80)]
```

먼저 실패하는 시도를 실행하고 원래 수량인지 확인한다. 다음에는 정상 작업을 실행한다. 마지막으로 연결을 닫고 새 연결로 다시 열어 확정한 값이 남았는지 비교한다. 예상 값이 아니면 프로그램이 예외를 발생시킨다.

합계가 150인지 확인하는 것과 A·B 각각의 값이 맞는지 확인하는 일은 다르다. 합계만 같아도 엉뚱한 위치로 이동했을 수 있으므로 예제는 두 행 전체를 비교한다.

## 실제 도구에 적용할 때 확인할 점

트랜잭션 중간에 사용자 입력이나 오래 걸리는 네트워크 응답을 기다리면 데이터베이스를 오래 점유할 수 있다. 필요한 입력을 먼저 준비하고, 함께 저장할 변경만 짧게 묶는 편이 다루기 쉽다. SQLite에서는 동시에 여러 연결이 읽을 수 있지만 동시에 쓰는 트랜잭션은 하나이므로 잠금 오류도 별도로 고려해야 한다.

이미 트랜잭션이 열린 상태에서 `BEGIN`을 다시 실행하면 중첩 작업이 자동으로 만들어지지 않는다. 부분 취소가 필요하면 `SAVEPOINT` 같은 별도 기능을 검토한다. 처음에는 한 함수가 하나의 작업 경계를 책임지도록 정하는 것이 흐름을 이해하기 쉽다.

또한 데이터베이스의 `ROLLBACK`이 파일 삭제나 이메일 발송 같은 외부 작업을 취소하지는 않는다. 데이터 변경과 외부 동작을 함께 설계할 때는 각각의 실패 처리가 필요하다. 이 예제의 연결 재열기 확인은 정상 종료 후 저장 확인이며, 전원 장애나 디스크 고장을 시험한 결과는 아니다.
