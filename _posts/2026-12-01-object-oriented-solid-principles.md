---
title: "객체지향 설계의 SOLID 원칙: 주문 서비스 예제로 이해하는 다섯 가지 기준"
description: "SRP, OCP, LSP, ISP, DIP를 주문 서비스의 Python 예제로 설명합니다. 변경 이유, 확장 지점, 행동 계약과 의존성 방향을 구분하고 과도한 추상화를 피하는 적용 기준을 정리합니다."
date: 2026-12-01 08:44:27 +0900
categories: [Development, Architecture]
tags: [SOLID, OOP, 객체지향, 설계원칙, Python]
toc: true
toc_sticky: true
image:
  path: /assets/img/2026-12-01-object-oriented-solid-principles-hero.png
  alt: "변경 이유 분리, 확장, 계약 유지, 역할별 인터페이스, 추상화 의존으로 구성된 SOLID 설계 기준"
---

할인 정책을 하나 추가했는데 주문 저장 코드까지 고쳐야 한다면 어디에서 설계가 꼬인 걸까? 클래스를 나누고 상속을 사용했다고 해서 변경하기 쉬운 객체지향 설계가 완성되지는 않는다. 중요한 것은 **어떤 책임을 함께 두고, 무엇을 계약으로 고정하며, 어느 방향으로 의존하게 할지**다.

SOLID는 이 판단에 활용하는 다섯 가지 설계 원칙이다. 이 글에서는 작은 주문 서비스를 예로 들어 각 원칙이 해결하는 문제와 적용 비용을 살펴본다. 코드는 Python 3.10 이상을 기준으로 하며, 실제 결제나 데이터베이스 연동 대신 메모리 저장소를 사용하는 학습용 예제다.

## SOLID를 한눈에 보기

| 원칙 | 이름 | 설계할 때 던질 질문 |
|---|---|---|
| S | Single Responsibility Principle, 단일 책임 원칙 | 서로 다른 업무상의 이유로 같은 코드가 바뀌는가? |
| O | Open–Closed Principle, 개방·폐쇄 원칙 | 예상하는 종류의 기능을 추가할 때 안정된 처리 흐름을 유지할 수 있는가? |
| L | Liskov Substitution Principle, 리스코프 치환 원칙 | 구현을 바꿔도 호출자가 기대하는 계약이 지켜지는가? |
| I | Interface Segregation Principle, 인터페이스 분리 원칙 | 호출자가 사용하지 않는 기능에 의존하고 있는가? |
| D | Dependency Inversion Principle, 의존성 역전 원칙 | 업무 정책이 저장 기술 같은 세부 구현에 직접 묶여 있는가? |

이 표의 질문은 아래 예제에 원칙을 적용하기 위한 실무적 해석이다. 다섯 원칙은 서로 겹치지만 관심사가 다르다. 책임을 잘 나눠도 구현이 계약을 어길 수 있고, 작은 인터페이스를 만들었어도 업무 로직이 구체적인 데이터베이스 클래스에 묶일 수 있다.

## S: 단일 책임 원칙 — 변경 이유를 분리한다

다음 클래스는 가격 계산, 저장, 안내 문구를 모두 담당한다.

```python
class OrderService:
    def place(self, subtotal: int) -> None:
        total = subtotal * 90 // 100  # 할인 정책
        print(f"INSERT order: {total}")  # 저장을 흉내 낸 출력
        print(f"고객님, 주문 금액은 {total}원입니다.")  # 안내 문구
```

마케팅 부서의 할인 변경, 저장 방식 변경, 고객 안내 문구 변경이 모두 `place()` 수정으로 이어진다. 서로 다른 요구가 같은 코드에 모이므로 수정 범위와 회귀 확인 범위가 함께 커진다.

![가격 계산·저장·알림이 결합된 주문 처리와 책임별로 분리된 구조 비교](/assets/img/2026-12-01-object-oriented-solid-principles-responsibility.png)
_할인 규칙을 바꾸는 작업이 저장 형식과 안내 문구까지 건드리지 않도록 경계를 나눈다._

개선 방향은 계산 정책, 저장소, 알림을 각자의 변경 이유에 맞게 나누고, 주문 서비스가 처리 순서를 조율하도록 하는 것이다. 같은 책임 안에 있는 여러 메서드는 함께 있어도 된다. 클래스를 무조건 작게 쪼개면 파일을 오가며 흐름을 이해하는 비용이 커진다.

Robert C. Martin은 SRP를 설명하며 변경을 요구하는 업무 주체와 기능의 관계를 강조한다. 따라서 책임을 메서드 개수로 판단하기보다 **함께 바뀌는 이유**로 판단하는 편이 유용하다. [원저자의 SRP 설명](https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html)을 참고할 수 있다.

## O: 개방·폐쇄 원칙 — 선택한 변화에 확장 지점을 둔다

할인 종류가 늘어날 때마다 `if member ... elif coupon ...` 분기를 주문 서비스에 추가하면, 할인 추가가 주문 처리 수정으로 이어진다. 할인 정책을 주입받으면 주문 흐름을 유지하면서 새로운 정책을 선택할 수 있다.

```python
from typing import Protocol

class DiscountPolicy(Protocol):
    def total(self, subtotal: int) -> int: ...

class NoDiscount:
    def total(self, subtotal: int) -> int:
        return subtotal

class MemberDiscount:
    def total(self, subtotal: int) -> int:
        return subtotal * 90 // 100

def calculate_total(subtotal: int, policy: DiscountPolicy) -> int:
    return policy.total(subtotal)
```

`Protocol`은 필요한 메서드 모양을 기술한다. 구현 클래스가 이를 명시적으로 상속하지 않아도 정적 타입 검사에서 구조적으로 대응시킬 수 있다. 다만 타입 힌트가 실행 중 계약을 자동 검증해 주지는 않는다.

여기에 새로운 할인 클래스를 추가해도 `calculate_total()`은 유지할 수 있다. 대신 어떤 정책을 사용할지 정하는 조립 코드나 설정은 바뀔 수 있다. **OCP가 모든 기존 파일의 수정을 금지하는 것은 아니다.** 버그 수정과 요구사항 변화에 따른 계약 변경도 필요하다.

이 예제에서 보호하는 변화 축은 ‘할인 알고리즘 추가’다. 주문 입력 구조 자체가 바뀌는 변화까지 같은 추상화가 해결하지는 않는다. 변화가 반복되는 부분에 확장 지점을 두는 것이 핵심이다. 원칙의 배경은 [Martin의 OCP 설명](https://blog.cleancoder.com/uncle-bob/2014/05/12/TheOpenClosedPrinciple.html)에서 확인할 수 있다.

## L: 리스코프 치환 원칙 — 메서드 모양뿐 아니라 행동 계약을 지킨다

위의 `DiscountPolicy`에 다음 계약을 정했다고 하자.

- 입력은 0 이상의 정수 원화 금액이다.
- 결과는 0 이상이며 입력 금액 이하인 정수다.
- 계산은 입력이나 외부 상태를 변경하지 않는다.

다음 구현은 메서드 이름이 같아도 계약을 어긴다.

```python
class MinimumOrderDiscount:
    def total(self, subtotal: int) -> int:
        if subtotal < 10_000:
            raise ValueError("최소 주문 금액 미달")
        return subtotal - 1_000
```

호출자는 5,000원을 전달해도 유효한 금액이 돌아온다고 기대했다. 새 구현은 유효하던 입력을 거부하면서 사전조건을 강화했다. 최소 주문 금액이라는 업무 규칙 자체가 잘못된 것은 아니다. 그 규칙을 현재 할인 계약에 끼워 넣은 것이 문제다. 주문 검증 단계로 분리하거나, 실패를 표현할 수 있도록 공통 계약과 호출자를 함께 설계해야 한다.

![공통 할인 계약에 맞는 정책과 최소 금액 조건으로 유효한 입력을 거부하는 정책 비교](/assets/img/2026-12-01-object-oriented-solid-principles-contract.png)
_같은 입력을 받는 모양이어도 허용 입력과 결과에 대한 약속이 다르면 안전하게 교체할 수 없다._

치환 가능성을 검토할 때는 허용 입력을 좁히는지, 결과 보장을 약하게 만드는지, 객체의 불변조건이나 상태 변화 규칙을 깨는지도 살펴본다. 예외 자체가 언제나 LSP 위반은 아니다. 공통 계약에서 허용한 실패라면 호출자가 그 실패를 처리하도록 설계할 수 있다.

LSP는 상속 문법에만 해당하지 않는다. 이 예제처럼 인터페이스 역할을 하는 타입의 여러 구현에도 같은 기준을 적용할 수 있다. 행동적 하위 타입의 이론적 배경은 [Liskov와 Wing의 논문](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf)에 설명되어 있다.

## I: 인터페이스 분리 원칙 — 사용하는 역할만 의존한다

저장소에 `save()`, `find()`, `export_csv()`, `delete_all()`이 모두 있다고 하자. 주문 접수 서비스는 `save()`만 필요하다. 이 호출자에게 전체 관리 기능을 계약으로 요구하면 테스트 대역도 쓸모없는 메서드를 갖춰야 할 수 있다.

```python
class OrderWriter(Protocol):
    def save(self, order: "Order") -> None: ...

class OrderReader(Protocol):
    def find(self, order_id: str) -> "Order | None": ...
```

주문 접수는 `OrderWriter`, 주문 조회는 `OrderReader`에 의존하도록 한다. 실제 저장소 클래스 하나가 두 인터페이스를 모두 만족해도 괜찮다. 인터페이스를 분리한다고 구현 객체나 데이터베이스까지 반드시 나눌 필요는 없다.

핵심은 **호출자가 사용하는 기능의 묶음**이다. 무조건 메서드 하나당 인터페이스 하나를 만드는 규칙으로 적용하면 타입만 늘고 이해하기 어려워진다. 관련 있는 여러 기능을 한 역할로 묶는 것도 합리적이다.

## D: 의존성 역전 원칙 — 업무 정책이 필요한 계약을 정한다

주문 서비스 내부에서 `SqlOrderRepository()`를 직접 생성하고 SQL 세부 동작까지 알고 있다면, 업무 정책이 특정 저장 기술에 의존한다. 저장 기술을 교체하거나 데이터베이스 없이 주문 흐름을 검증하기 어렵다.

DIP를 적용하면 주문 서비스는 자신이 필요로 하는 `OrderWriter`에 의존하고, 구체 저장소가 그 계약에 맞춘다. 실제 패키지 구조에서도 계약을 업무 계층이나 독립된 경계에 두어, 업무 계층이 인프라 모듈을 가져오지 않게 구성해야 한다.

런타임에는 여전히 주문 서비스가 저장소를 호출한다. 역전되는 것은 이 호출 순서가 아니라 **소스 코드의 의존성 방향**이다. 아래 조립 지점에서 구체 객체를 알고 연결하는 것은 자연스럽다.

```python
service = OrderService(MemberDiscount(), MemoryOrderRepository())
```

생성자로 객체를 전달하는 방법은 의존성 주입(DI)이다. DI는 DIP 구현에 도움이 되지만 둘은 같은 개념이 아니다. 구체 클래스 타입에 묶인 채로 객체만 전달받는 설계도 가능하며, DI 컨테이너를 설치할 필요도 없다. 업무 규칙과 세부 기술의 의존 관계는 [Martin의 아키텍처 설명](https://blog.cleancoder.com/uncle-bob/2016/01/04/ALittleArchitecture.html)에서도 다룬다.

## 함께 실행해 보는 주문 서비스

아래 예제는 가격 정책과 저장 책임을 분리하고, 주문 서비스가 작은 계약에 의존하도록 연결한다. 알림은 범위를 줄이기 위해 생략했다. 금액은 정수 원화로 취급하며, 10% 할인 후 소수 원은 버린다. 세금, 통화별 반올림, 트랜잭션과 재시도는 별도 설계가 필요하다.

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Order:
    order_id: str
    total: int


class DiscountPolicy(Protocol):
    def total(self, subtotal: int) -> int: ...


class OrderWriter(Protocol):
    def save(self, order: Order) -> None: ...


class NoDiscount:
    def total(self, subtotal: int) -> int:
        return subtotal


class MemberDiscount:
    def total(self, subtotal: int) -> int:
        return subtotal * 90 // 100


class MemoryOrderRepository:
    def __init__(self) -> None:
        self.orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self.orders[order.order_id] = order


class OrderService:
    def __init__(self, discount: DiscountPolicy, writer: OrderWriter):
        self.discount = discount
        self.writer = writer

    def place(self, order_id: str, subtotal: int) -> Order:
        if subtotal < 0:
            raise ValueError("주문 금액은 0 이상이어야 합니다.")
        order = Order(order_id, self.discount.total(subtotal))
        self.writer.save(order)
        return order


def main() -> None:
    repository = MemoryOrderRepository()
    service = OrderService(MemberDiscount(), repository)
    order = service.place("order-001", 10_000)
    assert order.total == 9_000
    assert repository.orders["order-001"] == order

    # 경계값을 포함해 두 할인 구현의 공통 계약을 확인한다.
    for policy in (NoDiscount(), MemberDiscount()):
        for subtotal in (0, 1, 9_999, 10_000):
            total = policy.total(subtotal)
            assert isinstance(total, int)
            assert 0 <= total <= subtotal

    try:
        service.place("invalid", -1)
    except ValueError:
        pass
    else:
        raise AssertionError("음수 주문이 거부되어야 합니다.")
    assert "invalid" not in repository.orders
    print(f"{order.order_id}: {order.total}원")


if __name__ == "__main__":
    main()
```

[실행 예제 내려받기](/assets/code/solid-principles/order_service.py)를 저장하고 다음과 같이 실행한다. Windows에서 Python Launcher를 사용하는 환경은 `python` 대신 `py`를 사용할 수 있다.

```shell
python order_service.py
```

예상 출력:

```text
order-001: 9000원
```

예제의 단언문은 저장 결과, 할인 경계값, 잘못된 입력의 거부를 확인한다. 몇 가지 입력에 대한 검사이므로 모든 구현의 치환 가능성을 증명하지는 않는다. 실제 저장소를 추가할 때는 저장 성공·실패의 의미, 중복 주문 ID 처리와 원자성까지 공통 계약에 정하고 구현마다 검증해야 한다. 현재 메모리 저장소는 같은 ID를 다시 저장하면 이전 값을 덮어쓴다.

## 적용 순서와 과도한 설계의 신호

기존 코드를 개선할 때는 다섯 원칙을 한꺼번에 체크하기보다 구체적인 변경 사례에서 출발하는 편이 좋다.

1. 최근 수정에서 함께 고칠 필요가 없었던 코드를 찾고 책임 경계를 나눈다.
2. 반복해서 추가되는 기능에만 작은 확장 지점을 만든다.
3. 허용 입력, 결과, 실패와 부수효과를 계약으로 정한다.
4. 호출자별로 필요한 역할을 드러낸다.
5. 업무 정책이 기술 구현을 직접 가져오는 부분을 줄이고 조립 지점에서 연결한다.

반대로 짧고 안정된 로직에 추상 클래스와 팩터리를 여러 겹 추가하거나, 구현마다 예외를 던지는 빈 메서드를 늘리거나, 단순한 수정에 많은 파일을 열어야 한다면 추상화의 비용을 점검해야 한다. 작은 고정 분기가 명료한 상황에서는 그대로 유지해도 된다. 단순한 할인 계산만 필요한 코드라면 클래스 대신 함수를 전달하는 방법도 가능하다.

리뷰에서는 ‘SOLID를 지켰는가’보다 ‘다음 할인 추가 시 어느 파일을 고치는가’, ‘저장소 교체 시 어떤 계약을 검증하는가’처럼 변경 시나리오를 질문해 보자. 원칙의 가치는 클래스 수보다 **변경 영향과 이해 비용이 함께 줄었는지**에서 확인할 수 있다.
