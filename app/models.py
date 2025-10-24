"""Data models for the noodle inventory application."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict


class TransactionType(str, Enum):
    """Types of transactions supported by the system."""

    PURCHASE = "purchase"
    SALE = "sale"


@dataclass(slots=True)
class Transaction:
    """Represents a purchase or sale transaction."""

    id: str
    product_name: str
    quantity: float
    unit_price: float
    type: TransactionType
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, str]:
        return {
            "id": self.id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "type": self.type.value,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, str]) -> "Transaction":
        return cls(
            id=payload["id"],
            product_name=payload["product_name"],
            quantity=float(payload["quantity"]),
            unit_price=float(payload["unit_price"]),
            type=TransactionType(payload["type"]),
            timestamp=datetime.fromisoformat(payload["timestamp"]),
        )


@dataclass(slots=True)
class InventoryRecord:
    """Represents the current status of a SKU in the warehouse."""

    product_name: str
    quantity: float
    average_cost: float

    def to_dict(self) -> Dict[str, str]:
        return {
            "product_name": self.product_name,
            "quantity": self.quantity,
            "average_cost": self.average_cost,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, str]) -> "InventoryRecord":
        return cls(
            product_name=payload["product_name"],
            quantity=float(payload["quantity"]),
            average_cost=float(payload["average_cost"]),
        )
