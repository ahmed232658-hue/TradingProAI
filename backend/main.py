
"""TradingProAI bridge prototype. PAPER/DEMO only; live execution disabled."""
import os
import time
from typing import Literal, Optional
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

APP_TOKEN = os.environ.get("TRADINGPROAI_TOKEN", "")
LIVE_ENABLED = False

app = FastAPI(title="TradingProAI Multi-MT5 Bridge", version="0.2.0")

BROKERS = {"Switch Markets", "Deriv", "OneRoyal", "Headway"}
ACCOUNTS = {}

def auth(authorization: Optional[str]):
    if not APP_TOKEN:
        raise HTTPException(503, "Server token is not configured")
    if authorization != f"Bearer {APP_TOKEN}":
        raise HTTPException(401, "Unauthorized")

class Register(BaseModel):
    account_id: str = Field(min_length=3, max_length=80)
    broker: str
    login: str = Field(min_length=1, max_length=40)
    server: str
    platform: Literal["MT5"] = "MT5"
    environment: Literal["demo", "real"] = "demo"
    symbol: str = "XAUUSD"

class Heartbeat(BaseModel):
    account_id: str
    balance: float
    equity: float
    currency: str
    terminal_connected: bool
    symbol: str

class OrderRequest(BaseModel):
    account_id: str
    action: Literal["BUY", "SELL", "CLOSE_ALL"]
    symbol: str
    volume: float = Field(gt=0, le=0.01)
    environment: Literal["demo", "real"] = "demo"

@app.get("/health")
def health():
    return {
        "status": "ok",
        "mode": "PAPER/DEMO",
        "live_enabled": LIVE_ENABLED
    }

@app.post("/v1/accounts/register")
def register(b: Register, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    if b.broker not in BROKERS:
        raise HTTPException(400, "Broker not allowed")
    if b.environment == "real" and not LIVE_ENABLED:
        raise HTTPException(403, "Live trading disabled")
    ACCOUNTS[b.account_id] = {
        **b.model_dump(),
        "connected": False,
        "last_seen": None
    }
    return {
        "accepted": True,
        "account_id": b.account_id,
        "execution": "disabled"
    }

@app.post("/v1/mt5/heartbeat")
def heartbeat(b: Heartbeat, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    if b.account_id not in ACCOUNTS:
        raise HTTPException(404, "Account not registered")
    ACCOUNTS[b.account_id].update({
        "connected": b.terminal_connected,
        "balance": b.balance,
        "equity": b.equity,
        "currency": b.currency,
        "symbol": b.symbol,
        "last_seen": int(time.time())
    })
    return {"received": True}

@app.get("/v1/mt5/next-command")
def next_command(account_id: str, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    return {
        "command": None,
        "mode": "PAPER/DEMO",
        "message": "No executable commands in prototype"
    }

@app.post("/v1/commands")
def commands(b: OrderRequest, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    if b.account_id not in ACCOUNTS:
        raise HTTPException(404, "Unknown account")
    raise HTTPException(501, "Order routing is not implemented; no order was sent")

@app.get("/v1/accounts")
def accounts(authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    return {
        "accounts": list(ACCOUNTS.values()),
        "live_enabled": LIVE_ENABLED
    }
