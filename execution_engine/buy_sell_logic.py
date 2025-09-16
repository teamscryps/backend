# with/without MTF
#zerodha Buy
def zerodha_buy(trade_type, ticker, quantity):
    """
    takes trade type: MTF true or not
    ticker: symbol for stock
    quantity: number of equity stocks

    returns:
    sucess or fail status
    orderID

    """
    pass
#zerodha sell

# with/without MTF
#angelone_buy
def angelone_buy(trade_type, ticker, quantity, api_key, client_code, pin, totp_token):
    """
    Angel One buy function

    Args:
        trade_type: MTF true or false
        ticker: symbol for stock
        quantity: number of equity stocks
        api_key: Angel One API key
        client_code: Angel One client code
        pin: Angel One PIN
        totp_token: Angel One TOTP token

    Returns:
        dict: success status and order ID
    """
    try:
        from SmartApi import SmartConnect
        import pyotp

        # Initialize SmartAPI
        smart_api = SmartConnect(api_key)

        # Generate TOTP
        totp = pyotp.TOTP(totp_token).now()

        # Generate session
        session_data = smart_api.generateSession(client_code, pin, totp)

        if session_data.get('status') == False:
            return {
                "success": False,
                "order_id": None,
                "message": f"Angel One session generation failed: {session_data.get('message')}"
            }

        # Determine product type based on MTF
        product = "MARGIN" if trade_type else "DELIVERY"

        # Place order
        order_payload = {
            "variety": "NORMAL",
            "tradingsymbol": ticker,
            "symboltoken": ticker,  # This should be the actual token, but using symbol for now
            "transactiontype": "BUY",
            "exchange": "NSE",
            "ordertype": "MARKET",
            "producttype": product,
            "duration": "DAY",
            "quantity": str(quantity)
        }

        order_response = smart_api.placeOrder(order_payload)

        if order_response.get('status'):
            return {
                "success": True,
                "order_id": order_response.get('data', {}).get('orderid'),
                "message": "Angel One buy order placed successfully"
            }
        else:
            return {
                "success": False,
                "order_id": None,
                "message": f"Angel One buy order failed: {order_response.get('message')}"
            }

    except Exception as e:
        return {
            "success": False,
            "order_id": None,
            "message": f"Angel One buy order failed: {str(e)}"
        }

#angelone_sell
def angelone_sell(trade_type, ticker, quantity, api_key, client_code, pin, totp_token):
    """
    Angel One sell function

    Args:
        trade_type: MTF true or false
        ticker: symbol for stock
        quantity: number of equity stocks
        api_key: Angel One API key
        client_code: Angel One client code
        pin: Angel One PIN
        totp_token: Angel One TOTP token

    Returns:
        dict: success status and order ID
    """
    try:
        from SmartApi import SmartConnect
        import pyotp

        # Initialize SmartAPI
        smart_api = SmartConnect(api_key)

        # Generate TOTP
        totp = pyotp.TOTP(totp_token).now()

        # Generate session
        session_data = smart_api.generateSession(client_code, pin, totp)

        if session_data.get('status') == False:
            return {
                "success": False,
                "order_id": None,
                "message": f"Angel One session generation failed: {session_data.get('message')}"
            }

        # Determine product type based on MTF
        product = "MARGIN" if trade_type else "DELIVERY"

        # Place order
        order_payload = {
            "variety": "NORMAL",
            "tradingsymbol": ticker,
            "symboltoken": ticker,  # This should be the actual token, but using symbol for now
            "transactiontype": "SELL",
            "exchange": "NSE",
            "ordertype": "MARKET",
            "producttype": product,
            "duration": "DAY",
            "quantity": str(quantity)
        }

        order_response = smart_api.placeOrder(order_payload)

        if order_response.get('status'):
            return {
                "success": True,
                "order_id": order_response.get('data', {}).get('orderid'),
                "message": "Angel One sell order placed successfully"
            }
        else:
            return {
                "success": False,
                "order_id": None,
                "message": f"Angel One sell order failed: {order_response.get('message')}"
            }

    except Exception as e:
        return {
            "success": False,
            "order_id": None,
            "message": f"Angel One sell order failed: {str(e)}"
        }

# with/without MTF
# groww buy
# groww sell

# with/without MTF
# icici direct buy
def icici_buy(trade_type, ticker, quantity, api_key, api_secret, access_token):
    """
    ICICI buy function

    Args:
        trade_type: MTF true or false
        ticker: symbol for stock
        quantity: number of equity stocks
        api_key: ICICI API key
        api_secret: ICICI API secret
        access_token: ICICI access token

    Returns:
        dict: success status and order ID
    """
    try:
        from icici_client import ICICIAPIClient

        icici = ICICIAPIClient(api_key, api_secret, access_token)

        # Determine product type based on MTF
        product = "MTF" if trade_type else "CNC"

        order_response = icici.place_order(
            symbol=ticker,
            side="BUY",
            quantity=quantity,
            order_type="MARKET",
            product=product,
            exchange="NSE"
        )

        return {
            "success": True,
            "order_id": order_response.get("order_id"),
            "message": "ICICI buy order placed successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "order_id": None,
            "message": f"ICICI buy order failed: {str(e)}"
        }

# icici direct sell
def icici_sell(trade_type, ticker, quantity, api_key, api_secret, access_token):
    """
    ICICI sell function

    Args:
        trade_type: MTF true or false
        ticker: symbol for stock
        quantity: number of equity stocks
        api_key: ICICI API key
        api_secret: ICICI API secret
        access_token: ICICI access token

    Returns:
        dict: success status and order ID
    """
    try:
        from icici_client import ICICIAPIClient

        icici = ICICIAPIClient(api_key, api_secret, access_token)

        # Determine product type based on MTF
        product = "MTF" if trade_type else "CNC"

        order_response = icici.place_order(
            symbol=ticker,
            side="SELL",
            quantity=quantity,
            order_type="MARKET",
            product=product,
            exchange="NSE"
        )

        return {
            "success": True,
            "order_id": order_response.get("order_id"),
            "message": "ICICI sell order placed successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "order_id": None,
            "message": f"ICICI sell order failed: {str(e)}"
        }

