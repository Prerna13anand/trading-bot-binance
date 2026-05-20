"""
Binance Futures REST API client for the trading bot.
"""
import os
import hashlib
import hmac
import time
import requests
from typing import Dict, Optional, Any
from urllib.parse import urlencode

from .logging_config import logger
from .orders import Order, OrderResult
from .validators import ValidationError


class BinanceFuturesClient:
    """Client for Binance Futures Testnet REST API."""
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key (if None, read from environment)
            api_secret: Binance API secret (if None, read from environment)
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not provided. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables or pass them as parameters."
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
    
    def _generate_signature(self, query_string: str) -> str:
        """
        Generate HMAC SHA256 signature for request.
        
        Args:
            query_string: URL-encoded query string
        
        Returns:
            str: Signature hex string
        """
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
    
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        """
        Make a request to the Binance API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., "/fapi/v1/order")
            params: Request parameters
            signed: Whether the request needs to be signed
        
        Returns:
            Dict: JSON response from the API
        
        Raises:
            Exception: If the request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}
        
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            query_string = urlencode(params)
            params["signature"] = self._generate_signature(query_string)
        
        logger.debug(f"Request: {method} {endpoint}")
        logger.debug(f"Params: {params}")
        
        try:
            response = self.session.request(method, url, params=params)
            response.raise_for_status()
            
            result = response.json()
            logger.debug(f"Response: {result}")
            return result
        
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error: {e.response.status_code} - {e.response.text}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request Error: {e}")
            raise
        except ValueError as e:
            logger.error(f"JSON Decode Error: {e}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Dict: Account information
        """
        logger.info("Fetching account information...")
        result = self._request("GET", "/fapi/v1/account", signed=True)
        logger.info(f"Account balance: {result.get('totalWalletBalance', 'N/A')} USDT")
        return result
    
    def get_balance(self, asset: str = "USDT") -> float:
        """
        Get balance for a specific asset.
        
        Args:
            asset: Asset symbol (default: USDT)
        
        Returns:
            float: Available balance
        """
        try:
            account = self.get_account_info()
            for asset_info in account.get("assets", []):
                if asset_info["asset"] == asset:
                    return float(asset_info["availableBalance"])
            return 0.0
        except Exception as e:
            logger.error(f"Failed to get balance: {e}")
            return 0.0
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange information and trading rules.
        
        Args:
            symbol: Optional symbol to filter results
        
        Returns:
            Dict: Exchange information
        """
        logger.info("Fetching exchange information...")
        result = self._request("GET", "/fapi/v1/exchangeInfo")
        
        if symbol:
            result["symbols"] = [s for s in result["symbols"] if s["symbol"] == symbol]
        
        return result
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get trading rules for a specific symbol.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
        
        Returns:
            Dict: Symbol information or None if not found
        """
        try:
            exchange_info = self.get_exchange_info(symbol)
            symbols = exchange_info.get("symbols", [])
            return symbols[0] if symbols else None
        except Exception as e:
            logger.error(f"Failed to get symbol info for {symbol}: {e}")
            return None
    
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """
        Get 24hr ticker price change statistics.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
        
        Returns:
            Dict: Ticker information
        """
        logger.info(f"Fetching ticker for {symbol}...")
        result = self._request(
            "GET",
            "/fapi/v1/ticker/24hr",
            params={"symbol": symbol},
        )
        logger.info(f"{symbol} - Last Price: {result.get('lastPrice', 'N/A')}")
        return result
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders.
        
        Args:
            symbol: Optional symbol to filter results
        
        Returns:
            list: List of open orders
        """
        logger.info("Fetching open orders...")
        params = {}
        if symbol:
            params["symbol"] = symbol
        
        result = self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)
        logger.info(f"Found {len(result)} open order(s)")
        return result
    
    def place_order(
        self,
        order: Order,
    ) -> OrderResult:
        """
        Place an order on Binance Futures.
        
        Args:
            order: Order object
        
        Returns:
            OrderResult: Result of order placement
        """
        try:
            logger.info(f"Placing order: {order}")
            
            # Print request summary
            print("\n" + "="*60)
            print("ORDER REQUEST SUMMARY")
            print("="*60)
            print(f"Symbol:       {order.symbol}")
            print(f"Side:         {order.side}")
            print(f"Type:         {order.order_type}")
            print(f"Quantity:     {order.quantity}")
            if order.price:
                print(f"Price:        {order.price}")
            print(f"Leverage:     {order.leverage}x")
            print("="*60 + "\n")
            
            params = {
                "symbol": order.symbol,
                "side": order.side,
                "type": order.order_type,
                "quantity": order.quantity,
            }
            
            if order.order_type == "LIMIT" and order.price:
                params["price"] = order.price
                params["timeInForce"] = "GTC"
            
            response = self._request(
                "POST",
                "/fapi/v1/order",
                params=params,
                signed=True,
            )
            
            order.response = response
            
            # Print response details
            print("\n" + "="*60)
            print("ORDER RESPONSE")
            print("="*60)
            print(f"Order ID:     {response.get('orderId', 'N/A')}")
            print(f"Status:       {response.get('status', 'N/A')}")
            print(f"Client Order: {response.get('clientOrderId', 'N/A')}")
            print(f"Executed QTY: {response.get('executedQty', 'N/A')}")
            print(f"Cum. Quote:   {response.get('cumQuote', 'N/A')}")
            print("="*60 + "\n")
            
            logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
            
            return OrderResult(
                success=True,
                message=f"Order placed successfully. Order ID: {response.get('orderId')}",
                data=response,
            )
        
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP Error: {e.response.status_code}"
            try:
                error_data = e.response.json()
                error_msg = error_data.get("msg", error_msg)
            except:
                error_msg += f" - {e.response.text}"
            
            logger.error(f"Failed to place order: {error_msg}")
            return OrderResult(
                success=False,
                message=f"Failed to place order: {error_msg}",
                data={"error": error_msg},
            )
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Failed to place order: {error_msg}")
            return OrderResult(
                success=False,
                message=f"Failed to place order: {error_msg}",
                data={"error": error_msg},
            )
    
    def cancel_order(self, symbol: str, order_id: Optional[int] = None) -> OrderResult:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to cancel
        
        Returns:
            OrderResult: Result of cancellation
        """
        try:
            if not order_id:
                raise ValueError("Order ID is required")
            
            logger.info(f"Cancelling order {order_id} for {symbol}...")
            
            params = {
                "symbol": symbol,
                "orderId": order_id,
            }
            
            response = self._request(
                "DELETE",
                "/fapi/v1/order",
                params=params,
                signed=True,
            )
            
            logger.info(f"Order {order_id} cancelled successfully")
            
            return OrderResult(
                success=True,
                message=f"Order {order_id} cancelled successfully",
                data=response,
            )
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Failed to cancel order: {error_msg}")
            return OrderResult(
                success=False,
                message=f"Failed to cancel order: {error_msg}",
                data={"error": error_msg},
            )
    
    def close(self):
        """Close the session."""
        self.session.close()
        logger.info("Client session closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
