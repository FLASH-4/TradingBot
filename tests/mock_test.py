"""
Mock test script to simulate order placement and generate logs.
This script mocks the Binance API response to demonstrate the bot's functionality
without requiring real API credentials.
"""

import sys
import os
from unittest.mock import MagicMock, patch
from decimal import Decimal

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.validators import OrderSide, OrderType
from bot.logging_config import logger


def run_mock_tests():
    """Run mock tests for MARKET and LIMIT orders."""
    print("\n" + "="*60)
    print("RUNNING MOCK TESTS")
    print("="*60)
    
    # Mock API credentials
    api_key = "mock_api_key"
    api_secret = "mock_api_secret"
    
    # Initialize client and manager
    client = BinanceClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    # 1. Mock MARKET Order
    print("\n--- Testing MARKET Order ---")
    market_response = {
        "orderId": 123456789,
        "symbol": "BTCUSDT",
        "status": "FILLED",
        "clientOrderId": "abc123xyz",
        "price": "0.00",
        "avgPrice": "45000.50",
        "origQty": "0.001",
        "executedQty": "0.001",
        "cumQty": "0.001",
        "cumQuote": "45.0005",
        "timeInForce": "GTC",
        "type": "MARKET",
        "reduceOnly": False,
        "closePosition": False,
        "side": "BUY",
        "positionSide": "BOTH",
        "stopPrice": "0.00",
        "workingType": "CONTRACT_PRICE",
        "priceProtect": False,
        "origType": "MARKET",
        "time": 1672531200000,
        "updateTime": 1672531200000
    }
    
    with patch.object(BinanceClient, '_request', return_value=market_response):
        try:
            result = order_manager.place_order(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=Decimal("0.001")
            )
            print("Market Order Result:")
            for k, v in result.items():
                print(f"  {k:15s}: {v}")
            print("✓ Market order test passed")
        except Exception as e:
            print(f"✗ Market order test failed: {str(e)}")
    
    # 2. Mock LIMIT Order
    print("\n--- Testing LIMIT Order ---")
    limit_response = {
        "orderId": 987654321,
        "symbol": "ETHUSDT",
        "status": "NEW",
        "clientOrderId": "def456uvw",
        "price": "2000.00",
        "avgPrice": "0.00",
        "origQty": "1.0",
        "executedQty": "0.0",
        "cumQty": "0.0",
        "cumQuote": "0.0",
        "timeInForce": "GTC",
        "type": "LIMIT",
        "reduceOnly": False,
        "closePosition": False,
        "side": "SELL",
        "positionSide": "BOTH",
        "stopPrice": "0.00",
        "workingType": "CONTRACT_PRICE",
        "priceProtect": False,
        "origType": "LIMIT",
        "time": 1672531200000,
        "updateTime": 1672531200000
    }
    
    with patch.object(BinanceClient, '_request', return_value=limit_response):
        try:
            result = order_manager.place_order(
                symbol="ETHUSDT",
                side=OrderSide.SELL,
                order_type=OrderType.LIMIT,
                quantity=Decimal("1.0"),
                price=Decimal("2000.00")
            )
            print("Limit Order Result:")
            for k, v in result.items():
                print(f"  {k:15s}: {v}")
            print("✓ Limit order test passed")
        except Exception as e:
            print(f"✗ Limit order test failed: {str(e)}")
    
    # 3. Mock Validation Error
    print("\n--- Testing Validation Error ---")
    from bot.validators import validate_order_params, ValidationError
    try:
        validate_order_params("BTCUSDT", "INVALID", "MARKET", "0.001")
    except ValidationError as e:
        print(f"✓ Caught expected validation error: {str(e)}")
    
    # 4. Mock API Error
    print("\n--- Testing API Error ---")
    from bot.client import BinanceClientError
    with patch.object(BinanceClient, '_request', side_effect=BinanceClientError("API Error 400: Invalid symbol")):
        try:
            order_manager.place_order(
                symbol="INVALID",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=Decimal("0.001")
            )
        except BinanceClientError as e:
            print(f"✓ Caught expected API error: {str(e)}")
    
    print("\n" + "="*60)
    print("MOCK TESTS COMPLETED")
    print("="*60 + "\n")


if __name__ == "__main__":
    # Create tests directory if it doesn't exist
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    run_mock_tests()
