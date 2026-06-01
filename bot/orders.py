"""
orders.py
Order placement orchestration layer.
Sits between the CLI and the raw API client — formats output, logs results.
"""

from typing import Optional

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger("orders")


def _print_separator(char: str = "─", width: int = 52):
    print(char * width)


def _format_order_summary(params: dict) -> None:
    """Print a clean summary of what's about to be submitted."""
    _print_separator()
    print("  ORDER REQUEST SUMMARY")
    _print_separator()
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params.get("price"):
        print(f"  Price      : {params['price']}")
    _print_separator()


def _format_order_response(response: dict) -> None:
    """Print key fields from the Binance order response."""
    print("  ORDER RESPONSE")
    _print_separator()
    print(f"  Order ID   : {response.get('orderId', 'N/A')}")
    print(f"  Status     : {response.get('status', 'N/A')}")
    print(f"  Symbol     : {response.get('symbol', 'N/A')}")
    print(f"  Side       : {response.get('side', 'N/A')}")
    print(f"  Type       : {response.get('type', 'N/A')}")
    print(f"  Quantity   : {response.get('origQty', 'N/A')}")
    print(f"  Executed   : {response.get('executedQty', 'N/A')}")

    avg_price = response.get("avgPrice") or response.get("price")
    if avg_price:
        print(f"  Avg Price  : {avg_price}")

    print(f"  Time       : {response.get('updateTime', 'N/A')}")
    _print_separator()


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Orchestrate a single order: log intent, call the API, log + print result.

    Returns:
        The raw Binance order response dict on success.

    Raises:
        BinanceAPIError, ConnectionError, TimeoutError on failure.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
    }

    _format_order_summary(params)
    logger.info(
        f"Placing {order_type} {side} order | symbol={symbol} qty={quantity}"
        + (f" price={price}" if price else "")
    )

    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except BinanceAPIError as e:
        logger.error(f"API error placing order: {e}")
        print(f"\n  ✗  Order FAILED — {e}\n")
        raise
    except (ConnectionError, TimeoutError) as e:
        logger.error(f"Network error placing order: {e}")
        print(f"\n  ✗  Order FAILED — {e}\n")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error placing order: {e}")
        print(f"\n  ✗  Unexpected error — {e}\n")
        raise

    _format_order_response(response)
    logger.info(
        f"Order placed successfully | orderId={response.get('orderId')} "
        f"status={response.get('status')} executedQty={response.get('executedQty')}"
    )
    print(f"  ✓  Order submitted successfully.\n")

    return response
