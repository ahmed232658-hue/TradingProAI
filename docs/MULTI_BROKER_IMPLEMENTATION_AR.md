
# TradingProAI - Multi-Broker Implementation

## 1. Supported Brokers

The prototype is designed for MT5 accounts with:

- Switch Markets
- Deriv
- OneRoyal
- Headway

## 2. Current Architecture

The project contains:

- Android application interface.
- FastAPI backend prototype.
- MT5 telemetry bridge.
- Multi-account data structure.

## 3. Current Capabilities

The backend currently supports:

- Health status endpoint.
- MT5 account registration.
- Account heartbeat.
- Account balance and equity reporting.
- Account listing.

## 4. Important Limitations

This is a prototype, not a production trading system.

- Live trading is disabled.
- Order execution is not implemented.
- Account data is stored in memory only.
- A deployed HTTPS backend is required.
- Authentication token must be configured securely.
- Demo testing is required before any production use.

## 5. MT5 Bridge Setup

1. Compile TradingProAI_Bridge.mq5 in MetaEditor.
2. Deploy the backend on a secure HTTPS server.
3. Configure the API URL and token.
4. Add the server URL to MT5 WebRequest allowed URLs.
5. Attach the EA to a demo chart.
6. Verify heartbeat requests and account status.

## 6. Security

Never upload broker passwords, API secrets, or private account credentials to GitHub.

## 7. Future Development

- Persistent database.
- Secure multi-account management.
- Broker connection monitoring.
- Risk management engine.
- Demo order execution and testing.
- Production security review.
