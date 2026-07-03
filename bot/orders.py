from binance.exceptions import BinanceAPIException
from bot.logging_config import logger
from bot.client import BinanceFuturesClient

class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(self, symbol, side, order_type, quantity, price=None):
        logger.info(f"Preparing to place {order_type} {side} order for {quantity} {symbol}")
        
        # 1. Balance Check (Simplified)
        # In a real bot, we'd check mark price * quantity against available margin.
        # Here we just check if they have > 0 USDT to show the concept.
        balance = self.client.get_balance('USDT')
        if balance <= 0:
            msg = f"Insufficient USDT balance: {balance}. Cannot place order."
            logger.warning(msg)
            return {"success": False, "error": msg}

        # 2. Place Order
        try:
            params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": order_type.upper(),
                "quantity": float(quantity)
            }
            
            if order_type.upper() == 'LIMIT':
                params["price"] = str(price)
                params["timeInForce"] = "GTC" # Good Till Cancel

            logger.info(f"Request: {params}")
            response = self.client.client.futures_create_order(**params)
            logger.info(f"Response: {response}")
            
            return {
                "success": True,
                "data": {
                    "orderId": response.get('orderId'),
                    "status": response.get('status'),
                    "executedQty": response.get('executedQty'),
                    "avgPrice": response.get('avgPrice', '0.0'),
                    "type": response.get('type'),
                    "side": response.get('side'),
                    "symbol": response.get('symbol')
                }
            }

        except BinanceAPIException as e:
            err_msg = f"Binance API Error: {e.status_code} - {e.message}"
            logger.error(err_msg)
            return {"success": False, "error": err_msg}
        except Exception as e:
            err_msg = f"Unexpected Error: {str(e)}"
            logger.error(err_msg)
            return {"success": False, "error": err_msg}

    def format_order_summary(self, result):
        if not result['success']:
            return f"[FAILED] Order Failed: {result['error']}"
        
        d = result['data']
        return (
            f"[SUCCESS] Order Placed Successfully!\n"
            f"---------------------------\n"
            f"Order ID:     {d['orderId']}\n"
            f"Symbol:       {d['symbol']}\n"
            f"Side/Type:    {d['side']} {d['type']}\n"
            f"Status:       {d['status']}\n"
            f"Executed Qty: {d['executedQty']}\n"
            f"Avg Price:    {d['avgPrice']}\n"
            f"---------------------------"
        )
