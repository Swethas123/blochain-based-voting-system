"""
Vote block: each vote is one block in the chain.
Hash formula: SHA256(anonymous_voter_hash + candidate_id + timestamp + previous_hash)
First block: previous_hash = "GENESIS"
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class VoteBlock(Base):
    __tablename__ = "vote_blocks"
    id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    # Voter identity hashed - cannot link back to voter in plain
    anonymous_voter_hash = Column(String(64), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    previous_hash = Column(String(64), nullable=False)  # "GENESIS" for first block
    current_hash = Column(String(64), nullable=False, unique=True)  # Chain integrity
    block_index = Column(Integer, nullable=False)  # Order in chain (1-based)
