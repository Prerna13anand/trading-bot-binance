# Binance Futures Trading Bot

A professional-grade Python trading bot for Binance Futures Testnet, built with a modular architecture and comprehensive error handling.

## Features

- ✅ **REST API Integration**: Direct REST API communication with Binance Futures Testnet
- ✅ **Order Types**: Support for MARKET and LIMIT orders
- ✅ **Order Sides**: BUY and SELL operations
- ✅ **Leverage Trading**: Configurable leverage (1x to 125x)
- ✅ **Input Validation**: Comprehensive validation for all trading parameters
- ✅ **Logging**: Rotating file logging with console output
- ✅ **Exception Handling**: Robust error handling and reporting
- ✅ **CLI Interface**: Full-featured command-line interface with argparse
- ✅ **Account Management**: View account info, balances, and open orders
- ✅ **Market Data**: Fetch ticker prices and exchange information
- ✅ **Request/Response Printing**: Detailed request summaries and response details
- ✅ **Context Manager Support**: Safe resource management

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py              # Package initialization
│   ├── client.py                # Binance Futures API client
│   ├── orders.py                # Order classes and utilities
│   ├── validators.py            # Input validation
│   └── logging_config.py        # Logging configuration
├── logs/                        # Trading logs directory (auto-created)
├── cli.py                       # Command-line interface
├── requirements.txt             # Python dependencies
├── .env.example                 # Example environment variables
├── .env                         # Environment variables (local, not in git)
└── README.md                    # This file
```

## Prerequisites

- **Python 3.7+**: The bot requires Python 3.7 or higher
- **Binance Account**: Create a Binance account (testnet supported)
- **API Keys**: Generate API key and secret from Binance
- **pip**: Python package manager

## Installation

### 1. Clone or Download the Repository

```bash
cd trading_bot
```

### 2. Create Virtual Environment (Optional but Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root with your Binance API credentials:

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your credentials
```

`.env` file template:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
BINANCE_BASE_URL=https://demo-fapi.binance.com
```

**Important**: Never commit the `.env` file to version control. It's added to `.gitignore`.

## Getting API Keys

### For Testnet:

1. Visit: https://testnet.binancefuture.com
2. Sign up or login to your account
3. Go to **Account** → **API Management**
4. Create a new API key
5. Copy the API Key and Secret Key to your `.env` file

## Usage

### Basic Commands

#### 1. View Account Information

```bash
python cli.py --account
```

Output:
```
============================================================
ACCOUNT INFORMATION
============================================================
Total Wallet Balance: 1000.00 USDT
Total Unrealized PnL: 0.00 USDT
Total Margin Balance: 1000.00 USDT

Assets:
  USDT: 1000.00 (Total: 1000.00)
============================================================
```

#### 2. Get USDT Balance

```bash
python cli.py --balance USDT
```

#### 3. Place a MARKET Order

```bash
# Buy 0.1 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1

# Sell 1 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 1.0
```

#### 4. Place a LIMIT Order

```bash
# Buy 0.1 BTC at $40,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.1 --price 40000

# Sell 1 ETH at $2,500
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.0 --price 2500
```

#### 5. Place Order with Leverage

```bash
# Buy 0.1 BTC with 10x leverage
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1 --leverage 10
```

#### 6. Get Ticker Price

```bash
python cli.py --ticker BTCUSDT
```

Output:
```
============================================================
TICKER: BTCUSDT
============================================================
Last Price:      43250.50
Bid Price:       43250.40
Ask Price:       43250.60
High Price:      44000.00
Low Price:       42000.00
Volume (Base):   1234.56
Volume (Quote):  53290000.00
Price Change %:  2.34%
============================================================
```

#### 7. View Open Orders

```bash
# All open orders
python cli.py --open-orders

# Open orders for a specific symbol
python cli.py --open-orders --symbol BTCUSDT
```

#### 8. Get Exchange Information

```bash
python cli.py --exchange-info
```

### Advanced Examples

```bash
# Example 1: Buy BTC with 2x leverage
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.05 --leverage 2

# Example 2: Sell ETH with limit order
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.5 --price 2300

# Example 3: Check account before trading
python cli.py --account
python cli.py --ticker BTCUSDT
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1
```

## Order Output Example

### Request Summary:

```
============================================================
ORDER REQUEST SUMMARY
============================================================
Symbol:       BTCUSDT
Side:         BUY
Type:         MARKET
Quantity:     0.1
Leverage:     1x
============================================================
```

### Response Details:

```
============================================================
ORDER RESPONSE
============================================================
Order ID:     123456789
Status:       FILLED
Client Order: web_1234567890
Executed QTY: 0.1
Cum. Quote:   4325.50
============================================================
```

## Validation

The bot includes comprehensive input validation:

- **Symbol**: Must match pattern (e.g., BTCUSDT, ETHUSDT)
- **Side**: Must be BUY or SELL
- **Order Type**: Must be MARKET or LIMIT
- **Quantity**: Must be positive number
- **Price**: Required for LIMIT orders, must be positive
- **Leverage**: Must be between 1 and 125

### Validation Error Examples:

```bash
# Invalid symbol
$ python cli.py --symbol BTC --side BUY --type MARKET --quantity 0.1
✗ Validation Error: Invalid symbol format: BTC. Expected format: BTCUSDT

# Invalid side
$ python cli.py --symbol BTCUSDT --side LONG --type MARKET --quantity 0.1
✗ Validation Error: Invalid side: LONG. Valid values: BUY, SELL

# Invalid quantity
$ python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity -0.1
✗ Validation Error: Quantity must be positive, got: -0.1

# Missing price for LIMIT order
$ python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.1
Error: --price is required for LIMIT orders
```

## Logging

All activities are logged to `logs/trading_bot.log` with the following levels:

- **INFO**: General information (order placement, account queries)
- **DEBUG**: Detailed request/response information
- **ERROR**: Error conditions and exceptions
- **WARNING**: Warnings and potential issues

### Log File Location:

```
logs/trading_bot.log
```

Logs are automatically rotated:
- Max file size: 5 MB
- Backup count: 5 files
- Format: `YYYY-MM-DD HH:MM:SS - logger_name - level - message`

## Error Handling

The bot handles various error scenarios:

1. **Missing Credentials**: Prompts for API key and secret
2. **Network Errors**: Logs and reports connection issues
3. **Invalid Inputs**: Validates all parameters before sending
4. **API Errors**: Captures and displays Binance error messages
5. **Authentication Errors**: Handles invalid API key/secret
6. **Rate Limiting**: Respects Binance rate limits

## Configuration

### API Endpoints:

- **Base URL**: https://testnet.binancefuture.com
- **Account API**: `/fapi/v1/account`
- **Order API**: `/fapi/v1/order`
- **Ticker API**: `/fapi/v1/ticker/24hr`
- **Exchange Info**: `/fapi/v1/exchangeInfo`

### Request Parameters:

All API requests include:
- Request timestamp (milliseconds)
- HMAC SHA256 signature
- API key in headers
- Proper content-type headers

## Architecture

### Module Overview:

#### `bot/client.py`
- `BinanceFuturesClient`: Main API client class
- Handles authentication and request signing
- Methods for account operations, orders, and market data

#### `bot/orders.py`
- `Order`: Represents a trading order
- `OrderResult`: Represents order placement result
- Order serialization and representation

#### `bot/validators.py`
- `Validator`: Input validation class
- Validates symbols, sides, order types, quantities, prices, leverage
- Custom `ValidationError` exception

#### `bot/logging_config.py`
- `setup_logging()`: Configures logging
- File and console handlers with rotation
- Consistent formatting

#### `cli.py`
- Command-line interface using argparse
- Handles user input and displays results
- Integrates all bot components

## Security Considerations

1. **API Key Storage**: Use `.env` file with environment variables
2. **Never Hardcode Credentials**: Always use environment variables
3. **Rate Limiting**: Implement rate limiting for production use
4. **Input Validation**: All inputs are validated before API calls
5. **Error Messages**: Sensitive data is not exposed in error messages
6. **HTTPS Only**: All API calls use HTTPS

## Troubleshooting

### Issue: "API credentials not provided"

**Solution**: Ensure `.env` file exists with valid credentials:
```bash
cp .env.example .env
# Edit .env with your credentials
```

### Issue: "Invalid signature"

**Solution**: Check that API secret is correct in `.env`

### Issue: "Invalid symbol"

**Solution**: Use correct symbol format (e.g., BTCUSDT, ETHUSDT)

### Issue: "Insufficient balance"

**Solution**: Check account balance:
```bash
python cli.py --account
```

### Issue: "Connection timeout"

**Solution**: Check internet connection and testnet status

## Testing

### Test Account Setup:

1. Create account on https://testnet.binancefuture.com
2. Generate testnet API keys
3. Fund account with testnet USDT (usually available automatically)
4. Run basic commands:
   ```bash
   python cli.py --account
   python cli.py --ticker BTCUSDT
   python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
   ```

## Dependencies

- **requests**: HTTP library for API calls
- **python-dotenv**: Load environment variables from `.env`

See `requirements.txt` for version details.

## Performance Tips

1. **Batch Requests**: Combine multiple queries when possible
2. **Leverage Carefully**: Higher leverage increases risk
3. **Monitor Logs**: Regularly check `logs/trading_bot.log`
4. **Rate Limiting**: Implement delays between requests in production
5. **Position Sizing**: Start with small quantities for testing

## Best Practices

1. **Always Test on Testnet First**: Use testnet before live trading
2. **Validate Inputs**: The bot validates all inputs automatically
3. **Monitor Account**: Check account regularly
4. **Review Logs**: Monitor logs for errors and issues
5. **Use Stop Loss**: Implement risk management strategies
6. **Small Positions**: Start with small quantities
7. **Paper Trading**: Test strategies before real money

## Limitations

- Currently supports MARKET and LIMIT orders only
- Testnet only (not connected to live trading)
- Single-threaded operation
- No advanced strategy support (yet)
- No order modification/update endpoints

## Future Enhancements

- [ ] Stop Loss and Take Profit orders
- [ ] Advanced order types (Trailing Stop, Iceberg, etc.)
- [ ] Position management
- [ ] Performance analytics
- [ ] Strategy backtesting
- [ ] WebSocket integration for real-time data
- [ ] Multi-threading support
- [ ] Live trading support

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:

1. Check the logs: `logs/trading_bot.log`
2. Review the examples above
3. Check Binance API documentation: https://binance-docs.github.io/apidocs/futures/en/
4. Create an issue on GitHub

## References

- [Binance Futures API Documentation](https://binance-docs.github.io/apidocs/futures/en/)
- [Binance Testnet](https://testnet.binancefuture.com)
- [Python Requests Library](https://requests.readthedocs.io/)
- [Python argparse Module](https://docs.python.org/3/library/argparse.html)

## Disclaimer

This bot is for educational purposes only. Trading cryptocurrency involves risk. Always:

- Start with small amounts
- Use testnet for learning
- Implement proper risk management
- Understand the products you're trading
- Never risk money you can't afford to lose

**NOT FINANCIAL ADVICE** - This software is provided as-is without any warranty.
