"""
Order classes and utilities for the trading bot.
"""
from typing import Optional, Dict, Any
from datetime import datetime


class Order:
    """Represents a trading order."""
    
    def __init__(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        leverage: int = 1,
    ):
        """
        Initialize an order.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET or LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            leverage: Leverage multiplier
        """
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.quantity = quantity
        self.price = price
        self.leverage = leverage
        self.created_at = datetime.now()
        self.response = None
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert order to dictionary for API request.
        
        Returns:
            Dict with order parameters
        """
        order_dict = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
        }
        
        if self.order_type == "LIMIT" and self.price:
            order_dict["price"] = self.price
            order_dict["timeInForce"] = "GTC"  # Good Till Cancel
        
        return order_dict
    
    def __str__(self) -> str:
        """String representation of the order."""
        price_str = f" @ {self.price}" if self.price else ""
        leverage_str = f" (leverage: {self.leverage}x)" if self.leverage > 1 else ""
        return (
            f"{self.side} {self.quantity} {self.symbol} "
            f"({self.order_type}){price_str}{leverage_str}"
        )
    
    def __repr__(self) -> str:
        """Developer-friendly representation of the order."""
        return (
            f"Order(symbol={self.symbol!r}, side={self.side!r}, "
            f"type={self.order_type!r}, quantity={self.quantity}, "
            f"price={self.price}, leverage={self.leverage})"
        )


class OrderResult:
    """Represents the result of an order placement."""
    
    def __init__(self, success: bool, message: str, data: Optional[Dict] = None):
        """
        Initialize an order result.
        
        Args:
            success: Whether the order was successfully placed
            message: Result message
            data: Response data from the API
        """
        self.success = success
        self.message = message
        self.data = data or {}
        self.timestamp = datetime.now()
    
    def __str__(self) -> str:
        """String representation of the result."""
        status = "✓ SUCCESS" if self.success else "✗ FAILED"
        return f"{status}: {self.message}"
    
    def __repr__(self) -> str:
        """Developer-friendly representation of the result."""
        return (
            f"OrderResult(success={self.success!r}, message={self.message!r}, "
            f"data={self.data!r})"
        )
