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
