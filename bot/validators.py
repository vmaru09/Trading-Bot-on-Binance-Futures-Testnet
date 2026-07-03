import re

def validate_symbol(symbol: str):
    """Simple check for symbol format (e.g., BTCUSDT)."""
    if not symbol:
        return False, "Symbol cannot be empty."
    if not re.match(r'^[A-Z0-9]+$', symbol.upper()):
        return False, "Invalid symbol format. Symbols must be alphanumeric (e.g., BTCUSDT)."
    return True, ""

def validate_side(side: str):
    if side.upper() not in ['BUY', 'SELL']:
        return False, "Side must be either 'BUY' or 'SELL'."
    return True, ""

def validate_order_type(order_type: str):
    if order_type.upper() not in ['MARKET', 'LIMIT']:
        return False, "Order type must be either 'MARKET' or 'LIMIT'."
    return True, ""

def validate_positive_number(value, name="Value"):
    try:
        val = float(value)
        if val <= 0:
            return False, f"{name} must be a positive number."
        return True, ""
    except (ValueError, TypeError):
        return False, f"{name} must be a numeric value."

def validate_order_request(symbol, side, order_type, quantity, price=None):
    errors = []
    
    s_ok, s_err = validate_symbol(symbol)
    if not s_ok: errors.append(s_err)
    
    sd_ok, sd_err = validate_side(side)
    if not sd_ok: errors.append(sd_err)
    
    t_ok, t_err = validate_order_type(order_type)
    if not t_ok: errors.append(t_err)
    
    q_ok, q_err = validate_positive_number(quantity, "Quantity")
    if not q_ok: errors.append(q_err)
    
    if order_type.upper() == 'LIMIT':
        p_ok, p_err = validate_positive_number(price, "Price")
        if not p_ok: errors.append(p_err)
        
    return len(errors) == 0, errors
