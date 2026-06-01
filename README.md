# Binance Futures Testnet — Trading Bot

A clean, structured Python CLI tool for placing Market and Limit orders on the [Binance Futures Testnet](https://testnet.binancefuture.com).

Built as part of the Primetrade.ai Python Developer internship assignment.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (HMAC-SHA256 auth)
│   ├── orders.py          # Order orchestration + formatted output
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # File + console logger setup
├── cli.py                 # Argparse entry point
├── logs/                  # Auto-created; log files written here
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet API credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Register / log in
3. Navigate to **API Management** and generate a key pair

### 5. Set environment variables

```bash
# macOS / Linux
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

---

## How to Run

### Place a MARKET order

```bash
# BUY 0.001 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# SELL 0.01 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
# BUY 0.001 BTC at $60,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000

# SELL 0.01 ETH at $3,200
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3200
```

### CLI help

```bash
python cli.py --help
```

---

## Sample Output

```
────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────
  Order ID   : 3279560501
  Status     : FILLED
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
  Executed   : 0.001
  Avg Price  : 67432.10
  Time       : 1717235182345
────────────────────────────────────────────────────
  ✓  Order submitted successfully.
```

---

## Logging

Each run creates a timestamped log file under `logs/`:

```
logs/trading_bot_20260601_141500.log
```

- **Console** — `INFO` level and above (clean summary)
- **Log file** — `DEBUG` level and above (full request/response traces, signatures redacted)

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing/invalid symbol, side, type, qty | `ValidationError` printed, exits with code 1 |
| Missing price on LIMIT order | `ValidationError` printed, exits with code 1 |
| Binance API error (e.g. insufficient balance) | `BinanceAPIError` printed + logged, exits with code 1 |
| Network failure / timeout | `ConnectionError` / `TimeoutError` printed + logged, exits with code 1 |
| Missing API credentials | `EnvironmentError` printed on startup, exits with code 1 |

---

## Assumptions

- Testnet base URL: `https://testnet.binancefuture.com` (USDT-M Futures)
- Default `timeInForce` for LIMIT orders: `GTC` (Good Till Cancelled)
- API credentials are provided via environment variables (not hardcoded)
- Quantity precision follows Binance's testnet symbol rules — if an order fails due to precision, adjust `--quantity` accordingly (e.g. use `0.001` not `0.0001` for BTCUSDT)

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `requests` | 2.32.3 | HTTP client for Binance REST API |

Python standard library only otherwise (`hmac`, `hashlib`, `argparse`, `logging`, `os`, `time`).
