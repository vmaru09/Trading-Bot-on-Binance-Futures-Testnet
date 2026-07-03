from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_order_request
from bot.logging_config import logger as bot_logger
import logging

app = Flask(__name__)
CORS(app)

# Initialize bot components
try:
    client = BinanceFuturesClient()
    order_manager = OrderManager(client)
except Exception as e:
    app.logger.error(f"Failed to initialize bot components: {e}")
    client = None
    order_manager = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/balance', methods=['GET'])
def get_balance():
    if not client:
        return jsonify({"success": False, "error": "Bot client not initialized"}), 500
    try:
        balance = client.get_balance('USDT')
        return jsonify({"success": True, "balance": balance})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/order', methods=['POST'])
def place_order():
    if not order_manager:
        return jsonify({"success": False, "error": "Order manager not initialized"}), 500
    
    data = request.json
    symbol = data.get('symbol')
    side = data.get('side')
    order_type = data.get('type')
    quantity = data.get('quantity')
    price = data.get('price')

    # Validate
    is_valid, errors = validate_order_request(symbol, side, order_type, quantity, price)
    if not is_valid:
        return jsonify({"success": False, "error": ", ".join(errors)}), 400

    # Place order
    result = order_manager.place_order(symbol, side, order_type, quantity, price)
    return jsonify(result)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    try:
        with open('logs/trading_bot.log', 'r') as f:
            # Return last 50 lines
            lines = f.readlines()
            return jsonify({"success": True, "logs": lines[-50:]})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
