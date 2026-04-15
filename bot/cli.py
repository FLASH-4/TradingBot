"""
Command-line interface for the trading bot.
"""

import sys
import os
from typing import Optional

import click
from dotenv import load_dotenv

from .client import BinanceClient, BinanceClientError
from .orders import OrderManager
from .validators import (
    validate_order_params,
    ValidationError,
    OrderSide,
    OrderType
)
from .logging_config import logger


# Load environment variables from .env file
load_dotenv()


def get_api_credentials() -> tuple:
    """
    Get API credentials from environment variables.
    
    Returns:
        Tuple of (api_key, api_secret)
    
    Raises:
        click.ClickException: If credentials are missing
    """
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        raise click.ClickException(
            "API credentials not found. Please set BINANCE_API_KEY and "
            "BINANCE_API_SECRET environment variables or create a .env file."
        )
    
    return api_key, api_secret


@click.group()
def cli():
    """
    Trading Bot CLI - Place orders on Binance Futures Testnet.
    """
    pass


@cli.command()
@click.option("--symbol", prompt="Trading symbol (e.g., BTCUSDT)", help="Trading symbol")
@click.option("--side", prompt="Order side (BUY/SELL)", help="Order side")
@click.option("--type", "order_type", prompt="Order type (MARKET/LIMIT)", help="Order type")
@click.option("--quantity", prompt="Order quantity", help="Order quantity")
@click.option("--price", default=None, help="Order price (required for LIMIT orders)")
def order(symbol: str, side: str, order_type: str, quantity: str, price: Optional[str]):
    """
    Place a new order on Binance Futures Testnet.
    
    Example:
        python -m bot.cli order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
        python -m bot.cli order --symbol ETHUSDT --side SELL --type LIMIT --quantity 1 --price 2000
    """
    try:
        # Validate input
        logger.info(f"CLI: Validating order parameters")
        validated_symbol, validated_side, validated_order_type, validated_quantity, validated_price = \
            validate_order_params(symbol, side, order_type, quantity, price)
        
        # Get API credentials
        api_key, api_secret = get_api_credentials()
        
        # Initialize client and order manager
        client = BinanceClient(api_key, api_secret)
        order_manager = OrderManager(client)
        
        # Print order summary
        click.echo("\n" + "="*60)
        click.echo("ORDER REQUEST SUMMARY")
        click.echo("="*60)
        click.echo(f"Symbol:       {validated_symbol}")
        click.echo(f"Side:         {validated_side.value}")
        click.echo(f"Type:         {validated_order_type.value}")
        click.echo(f"Quantity:     {validated_quantity}")
        if validated_price:
            click.echo(f"Price:        {validated_price}")
        click.echo("="*60 + "\n")
        
        # Place order
        logger.info("CLI: Placing order")
        response = order_manager.place_order(
            symbol=validated_symbol,
            side=validated_side,
            order_type=validated_order_type,
            quantity=validated_quantity,
            price=validated_price
        )
        
        # Print response
        click.echo("\n" + "="*60)
        click.echo("ORDER RESPONSE")
        click.echo("="*60)
        for key, value in response.items():
            click.echo(f"{key:20s}: {value}")
        click.echo("="*60)
        
        # Print success message
        status = response.get("status", "UNKNOWN")
        if status in ["NEW", "PARTIALLY_FILLED", "FILLED"]:
            click.secho(
                f"\n✓ Order placed successfully! Order ID: {response.get('orderId')}",
                fg="green",
                bold=True
            )
            logger.info(f"CLI: Order placed successfully with ID {response.get('orderId')}")
        else:
            click.secho(
                f"\n⚠ Order status: {status}",
                fg="yellow",
                bold=True
            )
            logger.warning(f"CLI: Order status is {status}")
    
    except ValidationError as e:
        click.secho(f"\n✗ Validation Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: Validation error: {str(e)}")
        sys.exit(1)
    
    except click.ClickException:
        raise
    
    except BinanceClientError as e:
        click.secho(f"\n✗ API Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: API error: {str(e)}")
        sys.exit(1)
    
    except Exception as e:
        click.secho(f"\n✗ Unexpected Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: Unexpected error: {str(e)}")
        sys.exit(1)


@cli.command()
@click.option("--symbol", prompt="Trading symbol", help="Trading symbol")
@click.option("--order-id", prompt="Order ID", type=int, help="Order ID")
def status(symbol: str, order_id: int):
    """
    Check the status of an existing order.
    
    Example:
        python -m bot.cli status --symbol BTCUSDT --order-id 123456789
    """
    try:
        # Validate symbol
        from .validators import validate_symbol
        validated_symbol = validate_symbol(symbol)
        
        # Get API credentials
        api_key, api_secret = get_api_credentials()
        
        # Initialize client and order manager
        client = BinanceClient(api_key, api_secret)
        order_manager = OrderManager(client)
        
        # Get order status
        logger.info(f"CLI: Checking status for order {order_id}")
        response = order_manager.get_order_status(validated_symbol, order_id)
        
        # Print response
        click.echo("\n" + "="*60)
        click.echo("ORDER STATUS")
        click.echo("="*60)
        for key, value in response.items():
            click.echo(f"{key:20s}: {value}")
        click.echo("="*60 + "\n")
        
        logger.info(f"CLI: Order status retrieved successfully")
    
    except ValidationError as e:
        click.secho(f"\n✗ Validation Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: Validation error: {str(e)}")
        sys.exit(1)
    
    except click.ClickException:
        raise
    
    except BinanceClientError as e:
        click.secho(f"\n✗ API Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: API error: {str(e)}")
        sys.exit(1)
    
    except Exception as e:
        click.secho(f"\n✗ Unexpected Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: Unexpected error: {str(e)}")
        sys.exit(1)


@cli.command()
def account():
    """
    Display account information.
    
    Example:
        python -m bot.cli account
    """
    try:
        # Get API credentials
        api_key, api_secret = get_api_credentials()
        
        # Initialize client
        client = BinanceClient(api_key, api_secret)
        
        # Get account info
        logger.info("CLI: Fetching account information")
        response = client.get_account_info()
        
        # Print response
        click.echo("\n" + "="*60)
        click.echo("ACCOUNT INFORMATION")
        click.echo("="*60)
        click.echo(f"Email:                {response.get('email')}")
        click.echo(f"Can Trade:            {response.get('canTrade')}")
        click.echo(f"Can Withdraw:         {response.get('canWithdraw')}")
        click.echo(f"Can Deposit:          {response.get('canDeposit')}")
        click.echo(f"Maker Commission:     {response.get('makerCommission')}")
        click.echo(f"Taker Commission:     {response.get('takerCommission')}")
        click.echo("="*60 + "\n")
        
        logger.info("CLI: Account information retrieved successfully")
    
    except click.ClickException:
        raise
    
    except BinanceClientError as e:
        click.secho(f"\n✗ API Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: API error: {str(e)}")
        sys.exit(1)
    
    except Exception as e:
        click.secho(f"\n✗ Unexpected Error: {str(e)}", fg="red", bold=True)
        logger.error(f"CLI: Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    cli()
