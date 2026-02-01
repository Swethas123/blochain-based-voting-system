"""
Voter model: registered voters.
- Government ID stored as hash (anonymous in vote blocks).
- Face image: only image hash stored, never raw image.
- has_voted: once True, voter is permanently locked for that election.
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base


class Voter(Base):
    __tablename__ = "voters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    # Government ID hashed - used for anonymous_voter_hash in blocks
    gov_id_hash = Column(String(64), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    # Only hash of face image stored (MVP: perceptual/content hash)
    face_image_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class VoterElectionStatus(Base):
    """Tracks which voters have voted in which election. Prevents duplicate votes."""
    __tablename__ = "voter_election_status"
    id = Column(Integer, primary_key=True, index=True)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    has_voted = Column(Boolean, default=False, nullable=False)
    voted_at = Column(DateTime(timezone=True), nullable=True)
    __table_args__ = (UniqueConstraint("voter_id", "election_id", name="uq_voter_election"),)
