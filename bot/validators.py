"""
Input validation module for the trading bot.
"""

from enum import Enum
from typing import Tuple
from decimal import Decimal, InvalidOperation


class OrderSide(Enum):
    """Enum for order sides."""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    """Enum for order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.
    
    Args:
        symbol: Trading symbol (e.g., BTCUSDT)
    
    Returns:
        Validated symbol in uppercase
    
    Raises:
        ValidationError: If symbol is invalid
    """
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be a non-empty string")
    
    symbol = symbol.upper()
    
    # Basic validation: should contain at least 2 characters
    if len(symbol) < 2:
        raise ValidationError("Symbol must be at least 2 characters long")
    
    # Should only contain alphanumeric characters
    if not symbol.isalnum():
        raise ValidationError("Symbol must contain only alphanumeric characters")
    
    return symbol


def validate_side(side: str) -> OrderSide:
    """
    Validate order side.
    
    Args:
        side: Order side (BUY or SELL)
    
    Returns:
        OrderSide enum value
    
    Raises:
        ValidationError: If side is invalid
    """
    if not side or not isinstance(side, str):
        raise ValidationError("Side must be a non-empty string")
    
    side = side.upper()
    
    try:
        return OrderSide[side]
    except KeyError:
        raise ValidationError(f"Side must be BUY or SELL, got: {side}")


def validate_order_type(order_type: str) -> OrderType:
    """
    Validate order type.
    
    Args:
        order_type: Order type (MARKET or LIMIT)
    
    Returns:
        OrderType enum value
    
    Raises:
        ValidationError: If order type is invalid
    """
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type must be a non-empty string")
    
    order_type = order_type.upper()
    
    try:
        return OrderType[order_type]
    except KeyError:
        raise ValidationError(f"Order type must be MARKET or LIMIT, got: {order_type}")


def validate_quantity(quantity: str) -> Decimal:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
    
    Returns:
        Decimal quantity
    
    Raises:
        ValidationError: If quantity is invalid
    """
    if not quantity or not isinstance(quantity, str):
        raise ValidationError("Quantity must be a non-empty string")
    
    try:
        qty = Decimal(quantity)
    except InvalidOperation:
        raise ValidationError(f"Quantity must be a valid number, got: {quantity}")
    
    if qty <= 0:
        raise ValidationError("Quantity must be greater than 0")
    
    return qty


def validate_price(price: str) -> Decimal:
    """
    Validate order price.
    
    Args:
        price: Order price as string
    
    Returns:
        Decimal price
    
    Raises:
        ValidationError: If price is invalid
    """
    if not price or not isinstance(price, str):
        raise ValidationError("Price must be a non-empty string")
    
    try:
        p = Decimal(price)
    except InvalidOperation:
        raise ValidationError(f"Price must be a valid number, got: {price}")
    
    if p <= 0:
        raise ValidationError("Price must be greater than 0")
    
    return p


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str = None
) -> Tuple[str, OrderSide, OrderType, Decimal, Decimal]:
    """
    Validate all order parameters together.
    
    Args:
        symbol: Trading symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (required for LIMIT orders)
    
    Returns:
        Tuple of validated parameters
    
    Raises:
        ValidationError: If any parameter is invalid
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    
    # Price is required for LIMIT orders
    if validated_order_type == OrderType.LIMIT:
        if price is None:
            raise ValidationError("Price is required for LIMIT orders")
        validated_price = validate_price(price)
    else:
        validated_price = None
    
    return validated_symbol, validated_side, validated_order_type, validated_quantity, validated_price
