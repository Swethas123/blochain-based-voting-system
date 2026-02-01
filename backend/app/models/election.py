"""
Election and Candidate models.
Election lifecycle: CREATED → STARTED → PAUSED → ENDED
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class ElectionStatus(str, enum.Enum):
    CREATED = "CREATED"
    STARTED = "STARTED"
    PAUSED = "PAUSED"
    ENDED = "ENDED"


class Election(Base):
    __tablename__ = "elections"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(String(1024), nullable=True)
    status = Column(String(20), default=ElectionStatus.CREATED.value, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    candidates = relationship("Candidate", back_populates="election", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    name = Column(String(255), nullable=False)
    party_or_independent = Column(String(128), nullable=True)  # Party name or "Independent"
    symbol_or_number = Column(String(32), nullable=True)  # For accessibility: symbol/number display
    order_index = Column(Integer, default=0)  # Display order
    election = relationship("Election", back_populates="candidates")
