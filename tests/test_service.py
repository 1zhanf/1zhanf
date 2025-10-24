from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from app.models import InventoryRecord, TransactionType
from app.service import InventoryService
from app.storage import FileStorage


class InMemoryStorage(FileStorage):
    def __init__(self) -> None:
        self._data = {"inventory": {}, "transactions": []}
        self.filepath = Path("/tmp/unused.json")

    def load(self):
        return self._data

    def save(self, data):
        self._data = data


def test_purchase_updates_inventory_and_transactions():
    storage = InMemoryStorage()
    service = InventoryService(storage)

    txn = service.record_purchase("面条", 10, 5.0, datetime(2024, 1, 1))

    inventory = list(service.list_inventory())
    assert inventory == [InventoryRecord("面条", 10, 5.0)]
    assert txn.type is TransactionType.PURCHASE

    transactions = list(service.list_transactions())
    assert len(transactions) == 1
    assert transactions[0].product_name == "面条"


def test_sale_reduces_inventory():
    storage = InMemoryStorage()
    service = InventoryService(storage)
    service.record_purchase("面条", 10, 5.0)

    service.record_sale("面条", 3, 6.0)

    inventory = list(service.list_inventory())
    assert inventory[0].quantity == pytest.approx(7)


def test_sale_cannot_exceed_stock():
    storage = InMemoryStorage()
    service = InventoryService(storage)
    service.record_purchase("面条", 2, 5.0)

    with pytest.raises(ValueError):
        service.record_sale("面条", 3, 6.0)
