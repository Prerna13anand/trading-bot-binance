"""
Command-line interface for the trading bot.
"""
import argparse
import sys
from pathlib import Path

# Add parent directory to path to import bot module
sys.path.insert(0, str(Path(__file__).parent))

from bot.client import BinanceFuturesClient
from bot.orders import Order
from bot.validators import Validator, ValidationError
from bot.logging_config import logger


def create_parser() -> argparse.ArgumentParser:
    """
    Create and return the argument parser.
    
    Returns:
        ArgumentParser: Configured argument parser
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET buy order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1
  
  # Place a LIMIT sell order
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.0 --price 2000
  
  # View account information
  python cli.py --account
  
  # Get open orders
  python cli.py --open-orders --symbol BTCUSDT
        """,
    )
    
    # Account operations
    account_group = parser.add_argument_group("Account Operations")
    account_group.add_argument(
        "--account",
        action="store_true",
        help="Show account information and balances",
    )
    account_group.add_argument(
        "--balance",
        metavar="ASSET",
        default=None,
        help="Get balance for a specific asset (default: USDT)",
    )
    
    # Order operations
    order_group = parser.add_argument_group("Order Operations")
    order_group.add_argument(
        "--symbol",
        type=str,
        metavar="SYMBOL",
        help="Trading symbol (e.g., BTCUSDT, ETHUSDT)",
    )
    order_group.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL"],
        help="Order side",
    )
    order_group.add_argument(
        "--type",
        type=str,
        dest="order_type",
        choices=["MARKET", "LIMIT"],
        help="Order type",
    )
    order_group.add_argument(
        "--quantity",
        type=float,
        metavar="QTY",
        help="Order quantity",
    )
    order_group.add_argument(
        "--price",
        type=float,
        metavar="PRICE",
        help="Order price (required for LIMIT orders)",
    )
    order_group.add_argument(
        "--leverage",
        type=int,
        default=1,
        metavar="LEVERAGE",
        help="Leverage multiplier (default: 1, max: 125)",
    )
    
    # Query operations
    query_group = parser.add_argument_group("Query Operations")
    query_group.add_argument(
        "--ticker",
        metavar="SYMBOL",
        help="Get 24hr ticker information for a symbol",
    )
    query_group.add_argument(
        "--open-orders",
        action="store_true",
        help="Get all open orders",
    )
    query_group.add_argument(
        "--exchange-info",
        action="store_true",
        help="Get exchange information",
    )
    
    return parser


def validate_order_args(args: argparse.Namespace) -> bool:
    """
    Validate that all required order arguments are provided.
    
    Args:
        args: Parsed arguments
    
    Returns:
        bool: True if all required arguments are present
    """
    required_fields = ["symbol", "side", "order_type", "quantity"]
    
    for field in required_fields:
        if getattr(args, field, None) is None:
            print(f"Error: --{field} is required for order placement")
            return False
    
    if args.order_type == "LIMIT" and args.price is None:
        print("Error: --price is required for LIMIT orders")
        return False
    
    return True


def handle_order_placement(client: BinanceFuturesClient, args: argparse.Namespace):
    """
    Handle order placement.
    
    Args:
        client: Binance Futures client
        args: Parsed arguments
    """
    try:
        # Validate inputs
        symbol, side, order_type, quantity, price, leverage = Validator.validate_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            leverage=args.leverage,
        )
        
        # Create order
        order = Order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            leverage=leverage,
        )
        
        # Place order
        result = client.place_order(order)
        
        if result.success:
            print(f"\n✓ {result.message}")
        else:
            print(f"\n✗ {result.message}")
            sys.exit(1)
    
    except ValidationError as e:
        print(f"\n✗ Validation Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        logger.exception("Unexpected error during order placement")
        sys.exit(1)


def handle_account_info(client: BinanceFuturesClient):
    """
    Handle account information request.
    
    Args:
        client: Binance Futures client
    """
    try:
        account = client.get_account_info()
        
        print("\n" + "="*60)
        print("ACCOUNT INFORMATION")
        print("="*60)
        print(f"Total Wallet Balance: {account.get('totalWalletBalance', 'N/A')} USDT")
        print(f"Total Unrealized PnL: {account.get('totalUnrealizedProfit', 'N/A')} USDT")
        print(f"Total Margin Balance: {account.get('totalMarginBalance', 'N/A')} USDT")
        
        print("\nAssets:")
        for asset in account.get("assets", []):
            if float(asset.get("walletBalance", 0)) > 0:
                print(
                    f"  {asset['asset']}: "
                    f"{asset.get('availableBalance', 'N/A')} "
                    f"(Total: {asset.get('walletBalance', 'N/A')})"
                )
        
        print("="*60 + "\n")
    
    except Exception as e:
        print(f"\n✗ Error fetching account information: {e}")
        logger.exception("Error fetching account info")
        sys.exit(1)


def handle_balance(client: BinanceFuturesClient, asset: str = "USDT"):
    """
    Handle balance request.
    
    Args:
        client: Binance Futures client
        asset: Asset symbol
    """
    try:
        balance = client.get_balance(asset)
        print(f"\n{asset} Balance: {balance}\n")
    except Exception as e:
        print(f"\n✗ Error fetching balance: {e}")
        logger.exception("Error fetching balance")
        sys.exit(1)


def handle_ticker(client: BinanceFuturesClient, symbol: str):
    """
    Handle ticker request.
    
    Args:
        client: Binance Futures client
        symbol: Trading symbol
    """
    try:
        symbol = Validator.validate_symbol(symbol)
        ticker = client.get_ticker(symbol)
        
        print("\n" + "="*60)
        print(f"TICKER: {symbol}")
        print("="*60)
        print(f"Last Price:      {ticker.get('lastPrice', 'N/A')}")
        print(f"Bid Price:       {ticker.get('bidPrice', 'N/A')}")
        print(f"Ask Price:       {ticker.get('askPrice', 'N/A')}")
        print(f"High Price:      {ticker.get('highPrice', 'N/A')}")
        print(f"Low Price:       {ticker.get('lowPrice', 'N/A')}")
        print(f"Volume (Base):   {ticker.get('volume', 'N/A')}")
        print(f"Volume (Quote):  {ticker.get('quoteAssetVolume', 'N/A')}")
        print(f"Price Change %:  {ticker.get('priceChangePercent', 'N/A')}%")
        print("="*60 + "\n")
    
    except ValidationError as e:
        print(f"\n✗ Validation Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error fetching ticker: {e}")
        logger.exception("Error fetching ticker")
        sys.exit(1)


def handle_open_orders(client: BinanceFuturesClient, symbol: str = None):
    """
    Handle open orders request.
    
    Args:
        client: Binance Futures client
        symbol: Optional trading symbol to filter
    """
    try:
        orders = client.get_open_orders(symbol)
        
        print("\n" + "="*60)
        print("OPEN ORDERS")
        print("="*60)
        
        if not orders:
            print("No open orders found")
        else:
            for order in orders:
                print(f"\nOrder ID:        {order.get('orderId')}")
                print(f"Symbol:          {order.get('symbol')}")
                print(f"Side:            {order.get('side')}")
                print(f"Type:            {order.get('type')}")
                print(f"Price:           {order.get('price')}")
                print(f"Quantity:        {order.get('origQty')}")
                print(f"Executed:        {order.get('executedQty')}")
                print(f"Status:          {order.get('status')}")
                print(f"Time:            {order.get('time')}")
        
        print("\n" + "="*60 + "\n")
    
    except Exception as e:
        print(f"\n✗ Error fetching open orders: {e}")
        logger.exception("Error fetching open orders")
        sys.exit(1)


def handle_exchange_info(client: BinanceFuturesClient):
    """
    Handle exchange info request.
    
    Args:
        client: Binance Futures client
    """
    try:
        info = client.get_exchange_info()
        
        print("\n" + "="*60)
        print("EXCHANGE INFORMATION")
        print("="*60)
        print(f"Timezone:        {info.get('timezone')}")
        print(f"Server Time:     {info.get('serverTime')}")
        print(f"Total Symbols:   {len(info.get('symbols', []))}")
        print("="*60 + "\n")
    
    except Exception as e:
        print(f"\n✗ Error fetching exchange info: {e}")
        logger.exception("Error fetching exchange info")
        sys.exit(1)


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Check if any action was specified
    if not any([
        args.account,
        args.balance,
        args.symbol,
        args.ticker,
        args.open_orders,
        args.exchange_info,
    ]):
        parser.print_help()
        return
    
    try:
        with BinanceFuturesClient() as client:
            # Handle different operations
            if args.account:
                handle_account_info(client)
            
            if args.balance:
                handle_balance(client, args.balance)
            
            if args.ticker:
                handle_ticker(client, args.ticker)
            
            if args.open_orders:
                handle_open_orders(client, args.symbol)
            
            if args.exchange_info:
                handle_exchange_info(client)
            
            # Place order if all required arguments are provided
            if args.symbol:
                if args.side or args.order_type or args.quantity:
                    if validate_order_args(args):
                        handle_order_placement(client, args)
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Fatal Error: {e}")
        logger.exception("Fatal error in main")
        sys.exit(1)


if __name__ == "__main__":
    main()
