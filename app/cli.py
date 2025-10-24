"""Command line interface for the noodle inventory application."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from .service import DEFAULT_DATA_FILE, InventoryService
from .storage import FileStorage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="noodle-inventory",
        description="简易面条进销存管理工具",
    )
    parser.add_argument(
        "--data-file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="数据文件的保存路径 (默认: %(default)s)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    purchase_parser = subparsers.add_parser("purchase", help="记录一笔进货")
    _add_transaction_arguments(purchase_parser)

    sale_parser = subparsers.add_parser("sale", help="记录一笔出货")
    _add_transaction_arguments(sale_parser)

    inventory_parser = subparsers.add_parser("inventory", help="查看当前库存")
    inventory_parser.add_argument(
        "--product",
        help="只查看指定产品的库存",
    )

    transactions_parser = subparsers.add_parser("transactions", help="查看交易记录")
    transactions_parser.add_argument(
        "--product",
        help="只查看指定产品的交易记录",
    )
    return parser


def _add_transaction_arguments(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("product_name", help="产品名称")
    subparser.add_argument("quantity", type=float, help="数量")
    subparser.add_argument("unit_price", type=float, help="单价")


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    storage = FileStorage(args.data_file)
    service = InventoryService(storage)

    if args.command == "purchase":
        txn = service.record_purchase(args.product_name, args.quantity, args.unit_price)
        print(f"✅ 已记录进货：{txn.product_name} x {txn.quantity}，单价 {txn.unit_price}")
    elif args.command == "sale":
        txn = service.record_sale(args.product_name, args.quantity, args.unit_price)
        print(f"✅ 已记录出货：{txn.product_name} x {txn.quantity}，单价 {txn.unit_price}")
    elif args.command == "inventory":
        records = service.list_inventory()
        for record in records:
            if args.product and record.product_name != args.product:
                continue
            print(
                f"📦 {record.product_name}: 库存 {record.quantity}，平均成本 {record.average_cost:.2f}"
            )
    elif args.command == "transactions":
        for txn in service.list_transactions(args.product):
            direction = "进货" if txn.type.value == "purchase" else "出货"
            print(
                f"🧾 [{txn.timestamp:%Y-%m-%d %H:%M}] {direction} {txn.product_name}"
                f" x {txn.quantity}，单价 {txn.unit_price}"
            )


if __name__ == "__main__":
    main()
