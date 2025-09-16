from __future__ import annotations
import asyncio, random
import httpx
from SmartApi import SmartConnect
import pyotp
from logzero import logger
from .base import BrokerAdapter, BrokerSessionError, BrokerTemporaryError, BrokerPermanentError
from .types import PlaceOrderRequest, PlaceOrderResult, OrderStatus, SessionStatus

class AngelOneAdapter(BrokerAdapter):
    BASE_URL = "https://apiconnect.angelbroking.com"

    def __init__(self, user):
        self.user = user
        self.smart_api = None
        self.feed_token = None
        self.refresh_token = None

    def ensure_session(self, user) -> SessionStatus:
        """
        Ensure session is valid for Angel One
        """
        try:
            # Check if we have the necessary credentials
            if not user.api_key or not user.client_code or not user.pin or not user.totp_token:
                return SessionStatus(ok=False, refreshed=False, reason="missing_credentials")

            # Initialize SmartAPI if not already done
            if self.smart_api is None:
                self.smart_api = SmartConnect(user.api_key)

            # Check if we have a valid session
            if not user.session_id:
                # Need to generate new session
                return self._generate_session(user)

            # Try to refresh token if we have refresh token
            if self.refresh_token:
                try:
                    refresh_result = self.smart_api.generateToken(self.refresh_token)
                    if refresh_result.get('status'):
                        user.session_id = refresh_result['data']['jwtToken']
                        return SessionStatus(ok=True, refreshed=True)
                except Exception as e:
                    logger.warning(f"Token refresh failed: {e}")

            # If refresh failed or no refresh token, generate new session
            return self._generate_session(user)

        except Exception as e:
            logger.error(f"Session validation failed: {e}")
            return SessionStatus(ok=False, refreshed=False, reason="session_error")

    def _generate_session(self, user) -> SessionStatus:
        """
        Generate new session using TOTP
        """
        try:
            # Generate TOTP
            totp = pyotp.TOTP(user.totp_token).now()

            # Generate session
            session_data = self.smart_api.generateSession(user.client_code, user.pin, totp)

            if session_data.get('status') == False:
                logger.error(f"Session generation failed: {session_data}")
                return SessionStatus(ok=False, refreshed=False, reason="authentication_failed")

            # Store tokens
            user.session_id = session_data['data']['jwtToken']
            self.refresh_token = session_data['data']['refreshToken']

            # Get feed token
            try:
                self.feed_token = self.smart_api.getfeedToken()
            except Exception as e:
                logger.warning(f"Failed to get feed token: {e}")

            return SessionStatus(ok=True, refreshed=True)

        except Exception as e:
            logger.error(f"Session generation error: {e}")
            return SessionStatus(ok=False, refreshed=False, reason="session_error")

    async def place_order(self, req: PlaceOrderRequest) -> PlaceOrderResult:
        """
        Place order using Angel One SmartAPI
        """
        # Map product types
        product_mapping = {
            "CNC": "DELIVERY",
            "MTF": "MARGIN",
            "DELIVERY": "DELIVERY",
            "INTRADAY": "INTRADAY"
        }

        # Map order types
        order_type_mapping = {
            "MARKET": "MARKET",
            "LIMIT": "LIMIT",
            "SL": "STOPLOSS",
            "SL-M": "STOPLOSS_MARKET"
        }

        payload = {
            "variety": "NORMAL",
            "tradingsymbol": req.symbol,
            "symboltoken": req.symbol,  # This should be the token, but for now using symbol
            "transactiontype": req.side.upper(),
            "exchange": "NSE",
            "ordertype": order_type_mapping.get(req.order_type, "MARKET"),
            "producttype": product_mapping.get(req.product, "DELIVERY"),
            "duration": req.validity,
            "quantity": str(req.quantity)
        }

        if req.order_type in ["LIMIT", "SL"] and req.price is not None:
            payload["price"] = str(req.price)

        if req.order_type in ["SL", "SL-M"] and req.price is not None:
            payload["triggerprice"] = str(req.price)

        attempt = 0
        last_exc = None

        while attempt < 3:
            try:
                # Use SmartAPI placeOrder method
                order_response = self.smart_api.placeOrder(payload)

                if order_response.get('status'):
                    order_id = order_response.get('data', {}).get('orderid')
                    return PlaceOrderResult(
                        status=OrderStatus.ACCEPTED,
                        broker_order_id=order_id,
                        placed_qty=req.quantity,
                        filled_qty=0,
                        avg_fill_price=None,
                        raw=order_response
                    )
                else:
                    # Check for specific error codes
                    error_msg = order_response.get('message', 'Unknown error')
                    if 'session' in error_msg.lower() or 'token' in error_msg.lower():
                        raise BrokerSessionError(f"Session error: {error_msg}")
                    else:
                        raise BrokerPermanentError(f"Order rejected: {error_msg}")

            except BrokerSessionError:
                raise
            except BrokerPermanentError:
                raise
            except Exception as e:
                last_exc = e
                logger.error(f"Order placement attempt {attempt + 1} failed: {e}")
                await asyncio.sleep(0.3 + random.random() * 0.3)
                attempt += 1

        raise BrokerTemporaryError(str(last_exc) if last_exc else "Unknown order placement error")

    async def cancel_order(self, broker_order_id: str):
        """
        Cancel an order
        """
        try:
            cancel_payload = {
                "variety": "NORMAL",
                "orderid": broker_order_id
            }

            cancel_response = self.smart_api.cancelOrder(cancel_payload)

            if cancel_response.get('status'):
                return {"status": "success", "data": cancel_response}
            else:
                error_msg = cancel_response.get('message', 'Cancel failed')
                raise BrokerPermanentError(f"Cancel failed: {error_msg}")

        except Exception as e:
            logger.error(f"Cancel order failed: {e}")
            raise BrokerTemporaryError(f"Cancel failed: {str(e)}")

    async def get_order_status(self, broker_order_id: str):
        """
        Get order status
        """
        try:
            # Angel One doesn't have a direct getOrderStatus method in SmartAPI
            # We would need to implement this using their order book API
            # For now, return not implemented
            return {"status": "NOT_IMPLEMENTED", "message": "Order status check not yet implemented"}

        except Exception as e:
            logger.error(f"Get order status failed: {e}")
            return {"status": "ERROR", "message": str(e)}