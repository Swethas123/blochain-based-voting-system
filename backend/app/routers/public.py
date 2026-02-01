"""
Public API: read-only results and hash chain for transparency.
No auth required.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.election import Election, Candidate
from app.models.block import VoteBlock
from app.services.blockchain import verify_chain

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/elections")
def list_elections_public(db: Session = Depends(get_db)):
    """List all elections (id, title, status) for transparency page."""
    elections = db.query(Election).order_by(Election.created_at.desc()).all()
    return [{"id": e.id, "title": e.title, "status": e.status, "created_at": e.created_at.isoformat() if e.created_at else None} for e in elections]


@router.get("/results/{election_id}")
def get_results_public(election_id: int, db: Session = Depends(get_db)):
    """Read-only vote counts per candidate."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    counts = (
        db.query(VoteBlock.candidate_id, Candidate.name, Candidate.symbol_or_number, func.count(VoteBlock.id).label("votes"))
        .join(Candidate, Candidate.id == VoteBlock.candidate_id)
        .filter(VoteBlock.election_id == election_id)
        .group_by(VoteBlock.candidate_id, Candidate.name, Candidate.symbol_or_number)
        .all()
    )
    total = sum(c.votes for c in counts)
    return {
        "election_id": election_id,
        "election_title": election.title,
        "total_votes": total,
        "by_candidate": [{"candidate_id": c.candidate_id, "name": c.name, "symbol_or_number": c.symbol_or_number, "votes": c.votes} for c in counts],
    }


@router.get("/blockchain/{election_id}")
def get_blockchain_public(election_id: int, db: Session = Depends(get_db)):
    """Read-only hash chain for transparency (hashes only; no voter identity)."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    blocks = db.query(VoteBlock).filter(VoteBlock.election_id == election_id).order_by(VoteBlock.block_index).all()
    chain = [
        {
            "block_index": b.block_index,
            "previous_hash": b.previous_hash,
            "current_hash": b.current_hash,
            "timestamp": b.timestamp.isoformat() if b.timestamp else None,
        }
        for b in blocks
    ]
    audit = verify_chain(db, election_id)
    return {
        "election_id": election_id,
        "election_title": election.title,
        "chain_valid": audit["valid"],
        "status": audit["status"],
        "total_blocks": len(blocks),
        "chain": chain,
    }
