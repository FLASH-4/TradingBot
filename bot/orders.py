"""
Order placement and management module.
"""

from typing import Dict, Any
from decimal import Decimal

from .client import BinanceClient, BinanceClientError
from .validators import OrderSide, OrderType
from .logging_config import logger


class OrderManager:
    """
    Manages order placement and tracking.
    """
    
    def __init__(self, client: BinanceClient):
        """
        Initialize order manager.
        
        Args:
            client: BinanceClient instance
        """
        self.client = client
    
    def place_order(
        self,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: Decimal,
        price: Decimal = None
    ) -> Dict[str, Any]:
        """
        Place an order and return formatted response.
        
        Args:
            symbol: Trading symbol
            side: Order side
            order_type: Order type
            quantity: Order quantity
            price: Order price (required for LIMIT)
        
        Returns:
            Formatted order response
        
        Raises:
            BinanceClientError: If order placement fails
        """
        try:
            logger.info(
                f"OrderManager: Placing {order_type.value} {side.value} order "
                f"for {quantity} {symbol} at price {price}"
            )
            
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price
            )
            
            return self._format_response(response)
        
        except BinanceClientError as e:
            logger.error(f"OrderManager: Failed to place order: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"OrderManager: Unexpected error: {str(e)}")
            raise BinanceClientError(f"Unexpected error: {str(e)}")
    
    @staticmethod
    def _format_response(response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format API response for display.
        
        Args:
            response: Raw API response
        
        Returns:
            Formatted response
        """
        formatted = {
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "quantity": response.get("origQty"),
            "price": response.get("price"),
            "executedQty": response.get("executedQty"),
            "avgPrice": response.get("avgPrice"),
            "commission": response.get("commission"),
            "commissionAsset": response.get("commissionAsset"),
            "createTime": response.get("time"),
            "updateTime": response.get("updateTime"),
        }
        
        return {k: v for k, v in formatted.items() if v is not None}
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of a placed order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Formatted order status
        
        Raises:
            BinanceClientError: If request fails
        """
        try:
            logger.info(f"OrderManager: Fetching status for order {order_id}")
            
            response = self.client.get_order_status(symbol, order_id)
            
            return self._format_response(response)
        
        except BinanceClientError as e:
            logger.error(f"OrderManager: Failed to get order status: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"OrderManager: Unexpected error: {str(e)}")
            raise BinanceClientError(f"Unexpected error: {str(e)}")
