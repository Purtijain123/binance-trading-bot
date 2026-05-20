"""
Order orchestration and formatted output.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .client import BinanceFuturesClient, OrderResult


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: Optional[str] = None


class OrderService:
    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def place(self, request: OrderRequest) -> OrderResult:
        return self.client.place_order(
            symbol=request.symbol,
            side=request.side,
            order_type=request.order_type,
            quantity=request.quantity,
            price=request.price,
        )

    @staticmethod
    def format_summary(request: OrderRequest) -> str:
        lines = [
            "Order request summary",
            f"  Symbol:  {request.symbol}",
            f"  Side:    {request.side}",
            f"  Type:    {request.order_type}",
            f"  Qty:     {request.quantity}",
        ]
        if request.price is not None:
            lines.append(f"  Price:   {request.price}")
        return "\n".join(lines)

    @staticmethod
    def format_result(result: OrderResult) -> str:
        lines = [
            "Order response details",
            f"  orderId:     {result.order_id}",
            f"  status:      {result.status}",
            f"  executedQty: {result.executed_qty}",
            f"  avgPrice:    {result.avg_price if result.avg_price is not None else 'N/A'}",
        ]
        return "\n".join(lines)
