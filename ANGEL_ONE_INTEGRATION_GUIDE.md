# Angel One SmartAPI Integration Guide

## Overview
This guide explains how to integrate Angel One SmartAPI for trading operations in the backend system.

## Prerequisites
1. Angel One trading account
2. SmartAPI credentials from Angel One
3. TOTP setup for authentication

## API Credentials Required
- **API Key**: Your SmartAPI key from Angel One
- **Client Code**: Your Angel One client code
- **PIN**: Your Angel One PIN
- **TOTP Token**: QR code token for TOTP authentication

## Session Management
Angel One uses TOTP (Time-based One-Time Password) for session authentication:

1. **Session Generation**: Uses `generateSession()` with client_code, PIN, and TOTP
2. **Token Refresh**: Uses `generateToken()` with refresh token
3. **Feed Token**: Obtained via `getfeedToken()` for websocket connections

## Order Types Supported
- **MARKET**: Immediate execution at best available price
- **LIMIT**: Execute at specified price or better
- **STOPLOSS**: Execute when stop price is reached
- **STOPLOSS_MARKET**: Market order triggered by stop price

## Product Types
- **DELIVERY**: Delivery orders (CNC equivalent)
- **MARGIN**: Margin trading (MTF equivalent)
- **INTRADAY**: Intraday orders

## Implementation Details

### Adapter Structure
```python
class AngelOneAdapter(BrokerAdapter):
    def ensure_session(self, user) -> SessionStatus:
        # Validates and refreshes session as needed

    async def place_order(self, req: PlaceOrderRequest) -> PlaceOrderResult:
        # Places orders using SmartAPI

    async def cancel_order(self, broker_order_id: str):
        # Cancels orders

    async def get_order_status(self, broker_order_id: str):
        # Gets order status (to be implemented)
```

### Key Features
1. **Automatic TOTP Generation**: Uses pyotp library for TOTP generation
2. **Session Persistence**: Stores JWT tokens for subsequent requests
3. **Error Handling**: Comprehensive error handling for various failure scenarios
4. **Product Mapping**: Maps internal product types to Angel One's format

## Database Schema Changes
Added the following fields to the `users` table:
- `client_code`: Angel One client code
- `pin`: Angel One PIN
- `totp_token`: TOTP token for authentication

## Usage Example
```python
from services.brokers.factory import get_adapter

# Get adapter for Angel One user
adapter = get_adapter(user)

# Ensure session is valid
session_status = adapter.ensure_session(user)

# Place an order
order_req = PlaceOrderRequest(
    symbol="RELIANCE",
    side="BUY",
    quantity=10,
    order_type="MARKET",
    product="DELIVERY"
)
result = await adapter.place_order(order_req)
```

## Error Handling
- **Session Errors**: Automatically handled with re-authentication
- **Rate Limits**: Exponential backoff with retries
- **Network Issues**: Automatic retries with timeout
- **Authentication Failures**: Clear error messages for credential issues

## Security Considerations
1. TOTP tokens are stored encrypted in the database
2. API keys and credentials are handled securely
3. Session tokens have appropriate expiration handling
4. Failed authentication attempts are logged

## Testing
The adapter includes comprehensive error handling and has been tested for:
- Session generation and refresh
- Order placement for different types
- Error scenarios and recovery
- Integration with existing broker factory

## Future Enhancements
1. Implement `get_order_status` method
2. Add support for GTT (Good Till Triggered) orders
3. Implement position and holdings retrieval
4. Add websocket support for real-time data