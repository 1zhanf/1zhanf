"""Business logic for handling purchases, sales and inventory."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional
from uuid import uuid4

from .models import InventoryRecord, Transaction, TransactionType
from .storage import AbstractStorage, FileStorage

DEFAULT_DATA_FILE = Path.home() / ".noodle_inventory.json"


class InventoryService:
    """Core inventory management operations."""

    def __init__(self, storage: Optional[AbstractStorage] = None) -> None:
        self._storage = storage or FileStorage(DEFAULT_DATA_FILE)
        raw = self._storage.load()
        self._inventory: Dict[str, InventoryRecord] = {
            name: InventoryRecord.from_dict(payload)
            for name, payload in raw.get("inventory", {}).items()
        }
        self._transactions: List[Transaction] = [
            Transaction.from_dict(payload) for payload in raw.get("transactions", [])
        ]

    def record_purchase(
        self,
        product_name: str,
        quantity: float,
        unit_price: float,
        timestamp: Optional[datetime] = None,
    ) -> Transaction:
        self._validate_quantity(quantity)
        self._validate_unit_price(unit_price)
        record = self._inventory.get(product_name)
        if record is None:
            record = InventoryRecord(product_name, quantity, unit_price)
        else:
            total_cost = record.average_cost * record.quantity + unit_price * quantity
            total_quantity = record.quantity + quantity
            average_cost = total_cost / total_quantity if total_quantity else unit_price
            record = InventoryRecord(product_name, total_quantity, average_cost)
        self._inventory[product_name] = record
        txn = self._create_transaction(
            TransactionType.PURCHASE,
            product_name,
            quantity,
            unit_price,
            timestamp,
        )
        self._transactions.append(txn)
        self._persist()
        return txn

    def record_sale(
        self,
        product_name: str,
        quantity: float,
        unit_price: float,
        timestamp: Optional[datetime] = None,
    ) -> Transaction:
        self._validate_quantity(quantity)
        self._validate_unit_price(unit_price)
        record = self._inventory.get(product_name)
        if record is None or record.quantity < quantity:
            raise ValueError("库存不足，无法完成出货。")
        new_quantity = record.quantity - quantity
        self._inventory[product_name] = InventoryRecord(
            product_name, new_quantity, record.average_cost
        )
        txn = self._create_transaction(
            TransactionType.SALE,
            product_name,
            quantity,
            unit_price,
            timestamp,
        )
        self._transactions.append(txn)
        self._persist()
        return txn

    def list_inventory(self) -> Iterable[InventoryRecord]:
        return sorted(self._inventory.values(), key=lambda record: record.product_name)

    def list_transactions(
        self, product_name: Optional[str] = None
    ) -> Iterable[Transaction]:
        records = self._transactions
        if product_name:
            records = [txn for txn in records if txn.product_name == product_name]
        return sorted(records, key=lambda txn: txn.timestamp)

    def _create_transaction(
        self,
        txn_type: TransactionType,
        product_name: str,
        quantity: float,
        unit_price: float,
        timestamp: Optional[datetime],
    ) -> Transaction:
        return Transaction(
            id=str(uuid4()),
            product_name=product_name,
            quantity=quantity,
            unit_price=unit_price,
            type=txn_type,
            timestamp=timestamp or datetime.utcnow(),
        )

    def _persist(self) -> None:
        data = {
            "inventory": {
                name: record.to_dict() for name, record in self._inventory.items()
            },
            "transactions": [txn.to_dict() for txn in self._transactions],
        }
        self._storage.save(data)

    @staticmethod
    def _validate_quantity(quantity: float) -> None:
        if quantity <= 0:
            raise ValueError("数量必须大于 0。")

    @staticmethod
    def _validate_unit_price(unit_price: float) -> None:
        if unit_price <= 0:
            raise ValueError("单价必须大于 0。")
