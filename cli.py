import click
import questionary
import sys
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_order_request
from bot.logging_config import logger

def interactive_prompt():
    """Prompts the user for details if they didn't provide them via CLI args."""
    # Use symbol selection or standard text input
    symbol = questionary.text("Select/Enter Symbol (e.g., BTCUSDT):", default="BTCUSDT").ask()
    side = questionary.select("Select Side:", choices=["BUY", "SELL"]).ask()
    order_type = questionary.select("Select Order Type:", choices=["MARKET", "LIMIT"]).ask()
    quantity = questionary.text("Enter Quantity:").ask()
    
    price = None
    if order_type == "LIMIT":
        price = questionary.text("Enter Limit Price:").ask()
        
    return symbol, side, order_type, quantity, price

@click.command()
@click.option('--symbol', help='Symbol for trading (e.g., BTCUSDT)')
@click.option('--side', type=click.Choice(['BUY', 'SELL'], case_sensitive=False), help='BUY or SELL')
@click.option('--type', 'order_type', type=click.Choice(['MARKET', 'LIMIT'], case_sensitive=False), help='MARKET or LIMIT')
@click.option('--quantity', type=float, help='Quantity of the asset')
@click.option('--price', type=float, help='Price for LIMIT orders')
@click.option('--interactive', is_flag=True, help='Run in interactive mode')
def main(symbol, side, order_type, quantity, price, interactive):
    """
    Binance Futures Simplified Trading Bot
    
    Supports placing Market and Limit orders on the Testnet.
    """
    
    # If interactive is set or if key arguments are missing, switch to interactive mode
    if interactive or not all([symbol, side, order_type, quantity]):
        if not interactive:
            click.echo("Missing arguments. Launching interactive mode...")
        symbol, side, order_type, quantity, price = interactive_prompt()

    # Validate inputs
    is_valid, errors = validate_order_request(symbol, side, order_type, quantity, price)
    if not is_valid:
        click.echo("[-] Input Validation Error:")
        for err in errors:
            click.echo(f"  - {err}")
        sys.exit(1)

    # Initialize client and manager
    try:
        client = BinanceFuturesClient()
        manager = OrderManager(client)
    except Exception as e:
        click.echo(f"[-] Initialization Failed: {e}")
        sys.exit(1)

    # Placing order
    click.echo(f"\n[SIGN] Sending {order_type.upper()} {side.upper()} order for {quantity} {symbol.upper()}...")
    
    result = manager.place_order(symbol, side, order_type, quantity, price)
    
    # Print results
    summary = manager.format_order_summary(result)
    click.echo(summary)

if __name__ == '__main__':
    main()
