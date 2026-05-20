"""
Input validators for the trading bot.
"""
import re
from typing import Tuple


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class Validator:
    """Validator class for trading bot inputs."""
    
    VALID_SIDES = ["BUY", "SELL"]
    VALID_ORDER_TYPES = ["MARKET", "LIMIT"]
    SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,}USDT$")
    
    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading pair symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., "BTCUSDT")
        
        Returns:
            str: Validated symbol in uppercase
        
        Raises:
            ValidationError: If symbol is invalid
        """
        if not symbol:
            raise ValidationError("Symbol cannot be empty")
        
        symbol = symbol.upper()
        
        if not Validator.SYMBOL_PATTERN.match(symbol):
            raise ValidationError(
                f"Invalid symbol format: {symbol}. "
                "Expected format: BTCUSDT (currency pairs ending in USDT)"
            )
        
        return symbol
    
    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side.
        
        Args:
            side: Order side (BUY or SELL)
        
        Returns:
            str: Validated side in uppercase
        
        Raises:
            ValidationError: If side is invalid
        """
        if not side:
            raise ValidationError("Side cannot be empty")
        
        side = side.upper()
        
        if side not in Validator.VALID_SIDES:
            raise ValidationError(
                f"Invalid side: {side}. Valid values: {', '.join(Validator.VALID_SIDES)}"
            )
        
        return side
    
    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type.
        
        Args:
            order_type: Order type (MARKET or LIMIT)
        
        Returns:
            str: Validated order type in uppercase
        
        Raises:
            ValidationError: If order type is invalid
        """
        if not order_type:
            raise ValidationError("Order type cannot be empty")
        
        order_type = order_type.upper()
        
        if order_type not in Validator.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type: {order_type}. "
                f"Valid values: {', '.join(Validator.VALID_ORDER_TYPES)}"
            )
        
        return order_type
    
    @staticmethod
    def validate_quantity(quantity: float) -> float:
        """
        Validate order quantity.
        
        Args:
            quantity: Order quantity
        
        Returns:
            float: Validated quantity
        
        Raises:
            ValidationError: If quantity is invalid
        """
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid quantity: {quantity}. Must be a number.")
        
        if qty <= 0:
            raise ValidationError(f"Quantity must be positive, got: {qty}")
        
        return qty
    
    @staticmethod
    def validate_price(price: float) -> float:
        """
        Validate order price (for LIMIT orders).
        
        Args:
            price: Order price
        
        Returns:
            float: Validated price
        
        Raises:
            ValidationError: If price is invalid
        """
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price: {price}. Must be a number.")
        
        if p <= 0:
            raise ValidationError(f"Price must be positive, got: {p}")
        
        return p
    
    @staticmethod
    def validate_leverage(leverage: int) -> int:
        """
        Validate leverage amount.
        
        Args:
            leverage: Leverage multiplier
        
        Returns:
            int: Validated leverage
        
        Raises:
            ValidationError: If leverage is invalid
        """
        try:
            lev = int(leverage)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid leverage: {leverage}. Must be an integer.")
        
        if lev < 1 or lev > 125:
            raise ValidationError(
                f"Leverage must be between 1 and 125, got: {lev}"
            )
        
        return lev
    
    @staticmethod
    def validate_order(
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        leverage: int = 1,
    ) -> Tuple[str, str, str, float, float, int]:
        """
        Validate complete order parameters.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            leverage: Leverage amount
        
        Returns:
            Tuple of validated parameters
        
        Raises:
            ValidationError: If any parameter is invalid
        """
        symbol = Validator.validate_symbol(symbol)
        side = Validator.validate_side(side)
        order_type = Validator.validate_order_type(order_type)
        quantity = Validator.validate_quantity(quantity)
        leverage = Validator.validate_leverage(leverage)
        
        if order_type == "LIMIT":
            if price is None:
                raise ValidationError("Price is required for LIMIT orders")
            price = Validator.validate_price(price)
        else:
            price = None
        
        return symbol, side, order_type, quantity, price, leverage
