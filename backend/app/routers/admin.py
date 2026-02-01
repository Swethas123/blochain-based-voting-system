"""
Admin API: login, election lifecycle, voters list, results, blockchain audit.
All endpoints protected by admin JWT except login.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.admin import Admin
from app.models.election import Election, Candidate, ElectionStatus
from app.models.voter import Voter, VoterElectionStatus
from app.models.block import VoteBlock
from app.auth import get_admin_from_token, create_access_token
from app.utils.security import verify_password
from app.schemas.admin import (
    AdminLogin,
    AdminToken,
    ElectionCreate,
    ElectionResponse,
    CandidateCreate,
    CandidateResponse,
    ElectionList,
)
from app.schemas.voter import VoterList, VoterStatus
from app.schemas.blockchain import BlockAudit
from app.services.blockchain import verify_chain
from app.config import get_settings
from datetime import datetime, timezone
from pydantic import BaseModel

router = APIRouter(prefix="/admin", tags=["admin"])
settings = get_settings()


# ---------- Auth ----------
@router.post("/login", response_model=AdminToken)
def admin_login(data: AdminLogin, db: Session = Depends(get_db)):
    """Secure admin login. Returns JWT."""
    admin = db.query(Admin).filter(Admin.username == data.username).first()
    if not admin:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(data.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": admin.username, "role": "admin"})
    return AdminToken(access_token=token, token_type="bearer")


# ---------- Election CRUD & Lifecycle ----------
@router.post("/election/create", response_model=ElectionResponse)
def create_election(
    data: ElectionCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """Create election with candidates. Status = CREATED."""
    election = Election(title=data.title, description=data.description, status=ElectionStatus.CREATED.value)
    db.add(election)
    db.commit()
    db.refresh(election)
    for i, c in enumerate(data.candidates):
        cand = Candidate(
            election_id=election.id,
            name=c.name,
            party_or_independent=c.party_or_independent,
            symbol_or_number=c.symbol_or_number,
            order_index=c.order_index or i,
        )
        db.add(cand)
    db.commit()
    db.refresh(election)
    return election


@router.get("/elections", response_model=list[ElectionList])
def list_elections(
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """List all elections."""
    return db.query(Election).order_by(Election.created_at.desc()).all()


@router.get("/election/{election_id}", response_model=ElectionResponse)
def get_election(
    election_id: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """Get single election with candidates."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    return election


class ElectionIdBody(BaseModel):
    election_id: int


@router.post("/election/start")
def start_election(
    body: ElectionIdBody,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """Transition: CREATED/PAUSED -> STARTED."""
    election_id = body.election_id
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status not in (ElectionStatus.CREATED.value, ElectionStatus.PAUSED.value):
        raise HTTPException(status_code=400, detail=f"Cannot start election in status {election.status}")
    election.status = ElectionStatus.STARTED.value
    election.started_at = election.started_at or datetime.now(timezone.utc)
    db.commit()
    return {"status": "STARTED", "election_id": election_id}


@router.post("/election/pause")
def pause_election(
    body: ElectionIdBody,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """Transition: STARTED -> PAUSED."""
    election_id = body.election_id
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status != ElectionStatus.STARTED.value:
        raise HTTPException(status_code=400, detail=f"Cannot pause election in status {election.status}")
    election.status = ElectionStatus.PAUSED.value
    db.commit()
    return {"status": "PAUSED", "election_id": election_id}


@router.post("/election/end")
def end_election(
    body: ElectionIdBody,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_admin_from_token),
):
    """Transition: STARTED/PAUSED -> ENDED."""
    election_id = body.election_id
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status not in (ElectionStatus.STARTED.value, ElectionStatus.PAUSED.value):
        raise HTTPException(status_code=400, detail=f"Cannot end election in status {election.status}")
    election.status = ElectionStatus.ENDED.value
    election.ended_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "ENDED", "election_id": election_id}


@router.post("/election/{election_id}/candidate", response_model=CandidateResponse)
def add_candidate(
  election_id: int,
  data: CandidateCreate,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """Add candidate to election (only when CREATED or before votes)."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status not in (ElectionStatus.CREATED.value,):
        raise HTTPException(status_code=400, detail="Can add candidates only when election is CREATED")
    cand = Candidate(
        election_id=election_id,
        name=data.name,
        party_or_independent=data.party_or_independent,
        symbol_or_number=data.symbol_or_number,
        order_index=data.order_index,
    )
    db.add(cand)
    db.commit()
    db.refresh(cand)
    return cand


@router.delete("/election/{election_id}/candidate/{candidate_id}")
def remove_candidate(
  election_id: int,
  candidate_id: int,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """Remove candidate (only when CREATED, no votes for this candidate)."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    cand = db.query(Candidate).filter(Candidate.id == candidate_id, Candidate.election_id == election_id).first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if election.status != ElectionStatus.CREATED.value:
        raise HTTPException(status_code=400, detail="Can remove candidates only when election is CREATED")
    vote_count = db.query(VoteBlock).filter(VoteBlock.candidate_id == candidate_id).count()
    if vote_count > 0:
        raise HTTPException(status_code=400, detail="Cannot remove candidate who has received votes")
    db.delete(cand)
    db.commit()
    return {"deleted": candidate_id}


# ---------- Voters ----------
@router.get("/voters", response_model=list[VoterList])
def list_voters(
  election_id: int | None = None,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """List all registered voters. Optionally filter by election_id for voting status."""
    voters = db.query(Voter).order_by(Voter.created_at.desc()).all()
    if election_id is None:
        return voters
    # Attach has_voted for this election
    statuses = {s.voter_id: s for s in db.query(VoterElectionStatus).filter(VoterElectionStatus.election_id == election_id).all()}
    out = []
    for v in voters:
        s = statuses.get(v.id)
        out.append(VoterList(id=v.id, name=v.name, gov_id_hash=v.gov_id_hash, created_at=v.created_at, has_voted=s.has_voted if s else False))
    return out


@router.get("/voters/status", response_model=list[VoterStatus])
def voters_voting_status(
  election_id: int,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """Who has voted and who has not for the given election."""
    voters = db.query(Voter).all()
    statuses = db.query(VoterElectionStatus).filter(VoterElectionStatus.election_id == election_id).all()
    by_voter = {s.voter_id: s for s in statuses}
    return [
        VoterStatus(
            voter_id=v.id,
            name=v.name,
            has_voted=by_voter[v.id].has_voted if v.id in by_voter else False,
            voted_at=by_voter[v.id].voted_at if v.id in by_voter and by_voter[v.id].has_voted else None,
        )
        for v in voters
    ]


# ---------- Results ----------
@router.get("/results")
def get_results(
  election_id: int,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """Real-time vote counts per candidate for an election."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    counts = (
        db.query(VoteBlock.candidate_id, Candidate.name, func.count(VoteBlock.id).label("votes"))
        .join(Candidate, Candidate.id == VoteBlock.candidate_id)
        .filter(VoteBlock.election_id == election_id)
        .group_by(VoteBlock.candidate_id, Candidate.name)
        .all()
    )
    total = sum(c.votes for c in counts)
    return {
        "election_id": election_id,
        "election_title": election.title,
        "total_votes": total,
        "by_candidate": [{"candidate_id": c.candidate_id, "name": c.name, "votes": c.votes} for c in counts],
    }


# ---------- Blockchain Audit ----------
@router.get("/blockchain/audit", response_model=BlockAudit)
def blockchain_audit(
  election_id: int,
  db: Session = Depends(get_db),
  admin: Admin = Depends(get_admin_from_token),
):
    """Run integrity verification: recalculate hashes, detect tampering, return VALID/COMPROMISED."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    result = verify_chain(db, election_id)
    return BlockAudit(**result)
