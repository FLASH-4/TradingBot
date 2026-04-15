"""
Binance Futures Testnet client wrapper.
"""

import json
import hmac
import hashlib
import time
from typing import Dict, Any, Optional
from decimal import Decimal
from urllib.parse import urlencode

import requests

from .logging_config import logger
from .validators import OrderSide, OrderType


class BinanceClientError(Exception):
    """Custom exception for Binance client errors."""
    pass


class BinanceClient:
    """
    Wrapper for Binance Futures Testnet API.
    
    Uses direct REST API calls instead of python-binance library for more control.
    """
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Binance client.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
        
        Raises:
            BinanceClientError: If credentials are missing
        """
        if not api_key or not api_secret:
            raise BinanceClientError("API key and secret are required")
        
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "TradingBot/1.0",
        })
        
        logger.info("Binance client initialized")
    
    def _get_signature(self, query_string: str) -> str:
        """
        Generate HMAC SHA256 signature for API request.
        
        Args:
            query_string: Query string to sign
        
        Returns:
            Signature hex string
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
    
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Request parameters
            signed: Whether request needs signature
        
        Returns:
            JSON response as dictionary
        
        Raises:
            BinanceClientError: If request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}
        
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            query_string = urlencode(params)
            params["signature"] = self._get_signature(query_string)
            
            self.session.headers.update({
                "X-MBX-APIKEY": self.api_key,
            })
        
        try:
            logger.info(f"API Request: {method} {endpoint} with params: {params}")
            
            response = self.session.request(method, url, params=params, timeout=10)
            
            logger.info(f"API Response Status: {response.status_code}")
            
            if response.status_code != 200:
                error_msg = f"API Error {response.status_code}: {response.text}"
                logger.error(error_msg)
                raise BinanceClientError(error_msg)
            
            data = response.json()
            logger.info(f"API Response Data: {json.dumps(data, indent=2)}")
            
            return data
        
        except requests.exceptions.RequestException as e:
            error_msg = f"Network error: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
        except json.JSONDecodeError as e:
            error_msg = f"Invalid JSON response: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
    
    def place_order(
        self,
        symbol: str,
        side: OrderSide,
        order_type: OrderType,
        quantity: Decimal,
        price: Optional[Decimal] = None
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET or LIMIT)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
        
        Returns:
            Order response from API
        
        Raises:
            BinanceClientError: If order placement fails
        """
        params = {
            "symbol": symbol,
            "side": side.value,
            "type": order_type.value,
            "quantity": str(quantity),
        }
        
        if order_type == OrderType.LIMIT:
            if price is None:
                raise BinanceClientError("Price is required for LIMIT orders")
            params["price"] = str(price)
            params["timeInForce"] = "GTC"  # Good Till Cancel
        
        try:
            logger.info(f"Placing {order_type.value} order: {symbol} {side.value} {quantity}")
            
            response = self._request(
                "POST",
                "/fapi/v1/order",
                params=params,
                signed=True
            )
            
            logger.info(f"Order placed successfully: {response.get('orderId')}")
            
            return response
        
        except BinanceClientError:
            raise
        except Exception as e:
            error_msg = f"Unexpected error placing order: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Account information from API
        
        Raises:
            BinanceClientError: If request fails
        """
        try:
            logger.info("Fetching account information")
            
            response = self._request(
                "GET",
                "/fapi/v2/account",
                signed=True
            )
            
            return response
        
        except BinanceClientError:
            raise
        except Exception as e:
            error_msg = f"Unexpected error fetching account info: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order status.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Order information from API
        
        Raises:
            BinanceClientError: If request fails
        """
        params = {
            "symbol": symbol,
            "orderId": order_id,
        }
        
        try:
            logger.info(f"Fetching order status for {symbol} order {order_id}")
            
            response = self._request(
                "GET",
                "/fapi/v1/order",
                params=params,
                signed=True
            )
            
            return response
        
        except BinanceClientError:
            raise
        except Exception as e:
            error_msg = f"Unexpected error fetching order status: {str(e)}"
            logger.error(error_msg)
            raise BinanceClientError(error_msg)
