from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable, Sequence


PHONE_PATTERN = re.compile(r"^\+\d-\d{3}-\d{3}-\d{2}-\d{2}$")
VALID_PRIORITIES = {"MAX": 0, "MIDDLE": 1, "LOW": 2}
RUSSIA_NAMES = {"россия", "российская федерация"}


@dataclass(frozen=True)
class Address:
    country: str
    region: str
    city: str
    street: str
    raw: str

    @classmethod
    def parse(cls, raw_value: str) -> Address | None:
        cleaned = raw_value.strip()
        if not cleaned:
            return None
        parts = [part.strip() for part in cleaned.split(".")]
        if len(parts) != 4 or any(not part for part in parts):
            return None
        country, region, city, street = parts
        return cls(country=country, region=region, city=city, street=street, raw=cleaned)

    def format_without_country(self) -> str:
        return f"{self.region}. {self.city}. {self.street}"


@dataclass(frozen=True)
class ValidationErrorRecord:
    order_id: str
    error_type: int  # 1 - адрес, 2 - телефон
    value: str

    def to_line(self) -> str:
        value = self.value.strip() if self.value and self.value.strip() else "no data"
        return f"{self.order_id};{self.error_type};{value}"


@dataclass(frozen=True)
class Order:
    order_id: str
    items: tuple[str, ...]
    customer_name: str
    raw_address: str
    address: Address | None
    phone: str
    priority: str

    def format_items(self) -> str:
        counts: Counter[str] = Counter(self.items)
        formatted: list[str] = []
        for item, count in counts.items():
            formatted.append(f"{item} x{count}" if count > 1 else item)
        return ", ".join(formatted)

    def to_output_line(self) -> str:
        if self.address is None:
            raise ValueError(f"Заказ {self.order_id} не прошёл валидацию адреса")
        return (
            f"{self.order_id};"
            f"{self.format_items()};"
            f"{self.customer_name};"
            f"{self.address.format_without_country()};"
            f"{self.phone};"
            f"{self.priority}"
        )


class OrderValidator:
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        return bool(PHONE_PATTERN.match(phone.strip()))

    def validate(self, order: Order) -> list[ValidationErrorRecord]:
        errors: list[ValidationErrorRecord] = []
        if not self.is_valid_phone(order.phone):
            errors.append(
                ValidationErrorRecord(
                    order_id=order.order_id,
                    error_type=2,
                    value=order.phone,
                )
            )
        if order.address is None:
            errors.append(
                ValidationErrorRecord(
                    order_id=order.order_id,
                    error_type=1,
                    value=order.raw_address,
                )
            )
        return errors


class OrderRepository:
    @staticmethod
    def _clean_priority(raw_priority: str) -> str:
        value = raw_priority.strip()
        # На случай комментариев вида "LOW (невалидный номер телефона)" из примера
        value = re.sub(r"\s*\(.*\)\s*$", "", value).strip()
        if value not in VALID_PRIORITIES:
            raise ValueError(f"Неизвестный приоритет доставки: {raw_priority!r}")
        return value

    @classmethod
    def parse_line(cls, line: str) -> Order:
        parts = [p.strip() for p in line.strip().split(";")]
        if len(parts) != 6:
            raise ValueError(f"Некорректная строка заказа: {line!r}")

        order_id, raw_items, customer_name, raw_address, phone, raw_priority = parts
        if not re.fullmatch(r"\d{5}", order_id):
            raise ValueError(f"Номер заказа должен быть пятизначным: {order_id!r}")
        if not raw_items:
            raise ValueError(f"Пустой набор продуктов в заказе {order_id}")
        if not customer_name:
            raise ValueError(f"Пустое ФИО в заказе {order_id}")

        items = tuple(item.strip() for item in raw_items.split(",") if item.strip())
        address = Address.parse(raw_address)
        priority = cls._clean_priority(raw_priority)

        return Order(
            order_id=order_id,
            items=items,
            customer_name=customer_name,
            raw_address=raw_address,
            address=address,
            phone=phone,
            priority=priority,
        )

    @classmethod
    def load_from_file(cls, path: Path) -> list[Order]:
        orders: list[Order] = []
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            if not raw_line.strip():
                continue
            orders.append(cls.parse_line(raw_line))
        return orders


class OrderProcessingService:
    def __init__(self, validator: OrderValidator | None = None) -> None:
        self._validator = validator or OrderValidator()

    @staticmethod
    def _country_sort_key(order: Order) -> tuple[int, str, int]:
        assert order.address is not None
        country_lower = order.address.country.lower()
        russia_priority = 0 if country_lower in RUSSIA_NAMES else 1
        delivery_priority = VALID_PRIORITIES[order.priority]
        return (russia_priority, country_lower, delivery_priority)

    def process(self, orders: Iterable[Order]) -> tuple[list[Order], list[ValidationErrorRecord]]:
        valid_orders: list[Order] = []
        errors: list[ValidationErrorRecord] = []

        for order in orders:
            order_errors = self._validator.validate(order)
            if order_errors:
                errors.extend(order_errors)
            else:
                valid_orders.append(order)

        valid_orders.sort(key=self._country_sort_key)
        return valid_orders, errors

    @staticmethod
    def write_outputs(
        valid_orders: Sequence[Order],
        errors: Sequence[ValidationErrorRecord],
        valid_output_path: Path,
        invalid_output_path: Path,
    ) -> None:
        valid_lines = [order.to_output_line() for order in valid_orders]
        invalid_lines = [err.to_line() for err in errors]

        valid_output_path.write_text(
            "\n".join(valid_lines) + ("\n" if valid_lines else ""),
            encoding="utf-8",
        )
        invalid_output_path.write_text(
            "\n".join(invalid_lines) + ("\n" if invalid_lines else ""),
            encoding="utf-8",
        )


def main(base_dir: Path | None = None) -> None:
    root = base_dir or Path(__file__).resolve().parent
    orders_path = root / "orders.txt"
    valid_path = root / "order_country.txt"
    invalid_path = root / "non_valid_orders.txt"

    orders = OrderRepository.load_from_file(orders_path)
    service = OrderProcessingService()
    valid_orders, errors = service.process(orders)
    service.write_outputs(valid_orders, errors, valid_path, invalid_path)


if __name__ == "__main__":
    main()
