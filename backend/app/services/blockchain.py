"""
Blockchain service: hash chaining for vote integrity.
Each vote is a block. Hash = SHA256(anonymous_voter_hash + candidate_id + timestamp + previous_hash).
First block: previous_hash = "GENESIS". Any tampering breaks the chain.
"""
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.utils.security import sha256_hash
from app.models.block import VoteBlock
from app.models.election import Election


GENESIS = "GENESIS"


def _block_content_hash(anonymous_voter_hash: str, candidate_id: int, timestamp: datetime, previous_hash: str) -> str:
    """Compute current_hash for a block. Timestamp as ISO string for determinism."""
    ts_str = timestamp.isoformat() if hasattr(timestamp, "isoformat") else str(timestamp)
    content = f"{anonymous_voter_hash}{candidate_id}{ts_str}{previous_hash}"
    return sha256_hash(content)


def get_last_block_hash(db: Session, election_id: int) -> str:
    """Get current_hash of the last block in chain, or GENESIS if no blocks."""
    last = db.query(VoteBlock).filter(VoteBlock.election_id == election_id).order_by(VoteBlock.block_index.desc()).first()
    return last.current_hash if last else GENESIS


def create_vote_block(
    db: Session,
    election_id: int,
    anonymous_voter_hash: str,
    candidate_id: int,
    timestamp: datetime | None = None,
) -> VoteBlock:
    """
    Append a new vote block to the chain. Used when a voter casts a vote.
    """
    if timestamp is None:
        timestamp = datetime.now(timezone.utc)
    previous_hash = get_last_block_hash(db, election_id)
    current_hash = _block_content_hash(anonymous_voter_hash, candidate_id, timestamp, previous_hash)
    next_index = (
        db.query(VoteBlock).filter(VoteBlock.election_id == election_id).count() + 1
    )
    block = VoteBlock(
        election_id=election_id,
        anonymous_voter_hash=anonymous_voter_hash,
        candidate_id=candidate_id,
        timestamp=timestamp,
        previous_hash=previous_hash,
        current_hash=current_hash,
        block_index=next_index,
    )
    db.add(block)
    db.commit()
    db.refresh(block)
    return block


def verify_chain(db: Session, election_id: int) -> dict:
    """
    Audit: recalculate hashes for all blocks and detect tampering.
    Returns: { "valid": bool, "blocks": [...], "compromised_index": int | None }
    """
    blocks = (
        db.query(VoteBlock)
        .filter(VoteBlock.election_id == election_id)
        .order_by(VoteBlock.block_index)
        .all()
    )
    result_blocks = []
    prev = GENESIS
    compromised_index = None
    for b in blocks:
        expected = _block_content_hash(b.anonymous_voter_hash, b.candidate_id, b.timestamp, prev)
        is_valid = expected == b.current_hash
        result_blocks.append({
            "block_index": b.block_index,
            "current_hash": b.current_hash,
            "previous_hash": b.previous_hash,
            "expected_hash": expected,
            "valid": is_valid,
            "timestamp": b.timestamp.isoformat() if b.timestamp else None,
        })
        if not is_valid and compromised_index is None:
            compromised_index = b.block_index
        prev = b.current_hash
    return {
        "valid": compromised_index is None,
        "status": "VALID" if compromised_index is None else "COMPROMISED",
        "total_blocks": len(blocks),
        "compromised_index": compromised_index,
        "blocks": result_blocks,
    }
