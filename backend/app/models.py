from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class Wallet(Base):
    __tablename__ = "wallets"

    id = Column(Integer, primary_key=True, index=True)
    wallet_address = Column(String(66), unique=True, index=True, nullable=False)
    tier = Column(String(10), default="free")  # "free" | "pro"
    expires_at = Column(DateTime(timezone=True), nullable=True)
    telegram_chat_id = Column(String(50), nullable=True)
    alert_settings = Column(Text, nullable=True)  # JSON string of thresholds
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    tx_hash = Column(String(66), unique=True, index=True, nullable=False)
    wallet_address = Column(String(66), nullable=False, index=True)
    amount_usdc = Column(Float, nullable=False)
    status = Column(String(20), default="verified")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    market_id = Column(String(100), index=True, nullable=False)
    platform = Column(String(30), nullable=False)  # "polymarket" | "kalshi"
    probability = Column(Float, nullable=False)
    volume_24h = Column(Float, nullable=True)
    liquidity = Column(Float, nullable=True)
    edge_score = Column(Float, nullable=True)


class AlertCooldown(Base):
    __tablename__ = "alert_cooldowns"

    id = Column(Integer, primary_key=True, index=True)
    market_id = Column(String(100), index=True, nullable=False)
    chat_id = Column(String(50), nullable=True)
    last_sent = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
