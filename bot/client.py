import os
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv
from bot.logging_config import logger

load_dotenv()

class BinanceFuturesClient:
    def __init__(self):
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.api_secret = os.getenv('BINANCE_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            logger.error("API Key or Secret missing in .env file")
            raise ValueError("Credentials missing. Check your .env file.")
        
        try:
            # Initialize for Testnet
            self.client = Client(self.api_key, self.api_secret, testnet=True)
            # Explicitly set testnet URL for futures
            self.client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
            logger.info(f"Binance Futures Client initialized on Testnet: {self.client.FUTURES_URL}")
        except Exception as e:
            logger.error(f"Failed to initialize Binance Client: {e}")
            raise

    def get_account_info(self):
        try:
            return self.client.futures_account()
        except BinanceAPIException as e:
            logger.error(f"API Error fetching account info: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Error fetching account info: {e}")
            raise

    def get_balance(self, asset='USDT'):
        try:
            balances = self.client.futures_account_balance()
            for balance in balances:
                if balance['asset'] == asset:
                    return float(balance['balance'])
            return 0.0
        except Exception as e:
            logger.error(f"Error fetching balance for {asset}: {e}")
            return 0.0
