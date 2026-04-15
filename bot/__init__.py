"""
Trading Bot - A Python application for placing orders on Binance Futures Testnet.
"""

__version__ = "1.0.0"

from .client import BinanceClient, BinanceClientError
from .orders import OrderManager
from .validators import (
    OrderSide,
    OrderType,
    ValidationError,
    validate_order_params,
)

__all__ = [
    "BinanceClient",
    "BinanceClientError",
    "OrderManager",
    "OrderSide",
    "OrderType",
    "ValidationError",
    "validate_order_params",
]
