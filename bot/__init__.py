"""
Binance Futures Trading Bot Package

A professional trading bot for Binance Futures Testnet with support for
MARKET and LIMIT orders, leverage trading, and comprehensive logging.
"""

from .client import BinanceFuturesClient
from .orders import Order, OrderResult
from .validators import Validator, ValidationError
from .logging_config import logger, setup_logging

__version__ = "1.0.0"
__author__ = "Trading Bot Developer"
__all__ = [
    "BinanceFuturesClient",
    "Order",
    "OrderResult",
    "Validator",
    "ValidationError",
    "logger",
    "setup_logging",
]
