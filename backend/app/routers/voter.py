"""
Voter API: register, login, face verify, vote.
Vote stored as block in chain. Duplicate voting prevented at API level.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.voter import Voter, VoterElectionStatus
from app.models.election import Election, Candidate, ElectionStatus
from app.models.block import VoteBlock
from app.auth import get_voter_from_token, create_voter_token
from app.schemas.voter import (
    VoterRegister,
    VoterLogin,
    VoterToken,
    FaceVerify,
    VoteCast,
)
from app.utils.security import hash_password, hash_gov_id
from app.utils.image_hash import compute_image_hash_from_base64
from app.services.blockchain import create_vote_block

router = APIRouter(prefix="/voter", tags=["voter"])


def _get_or_create_status(db: Session, voter_id: int, election_id: int) -> VoterElectionStatus:
    s = db.query(VoterElectionStatus).filter(
        VoterElectionStatus.voter_id == voter_id,
        VoterElectionStatus.election_id == election_id,
    ).first()
    if not s:
        s = VoterElectionStatus(voter_id=voter_id, election_id=election_id, has_voted=False)
        db.add(s)
        db.commit()
        db.refresh(s)
    return s


@router.post("/register", response_model=dict)
def voter_register(data: VoterRegister, db: Session = Depends(get_db)):
    """
    Voter registration: name, Gov-ID (Aadhaar-like, NOT real API), password, face image.
    We store ONLY hash of Gov-ID and hash of face image; never raw image.
    """
    gov_hash = hash_gov_id(data.gov_id)
    if db.query(Voter).filter(Voter.gov_id_hash == gov_hash).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Government ID already registered")
    try:
        face_hash = compute_image_hash_from_base64(data.face_image_base64)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    voter = Voter(
        name=data.name,
        gov_id_hash=gov_hash,
        password_hash=hash_password(data.password),
        face_image_hash=face_hash,
    )
    db.add(voter)
    db.commit()
    db.refresh(voter)
    return {"message": "Registration successful", "voter_id": voter.id}


@router.post("/login", response_model=VoterToken)
def voter_login(data: VoterLogin, db: Session = Depends(get_db)):
    """Login with Gov-ID + password. Returns JWT (use after face verify for full access)."""
    from app.utils.security import verify_password
    gov_hash = hash_gov_id(data.gov_id)
    voter = db.query(Voter).filter(Voter.gov_id_hash == gov_hash).first()
    if not voter:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(data.password, voter.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_voter_token(voter.id)
    return VoterToken(access_token=token, token_type="bearer", voter_id=voter.id)


@router.post("/verify-face", response_model=dict)
def verify_face(
    data: FaceVerify,
    db: Session = Depends(get_db),
    voter: Voter = Depends(get_voter_from_token),
):
    """
    Re-upload face image for verification. Match against stored face_image_hash.
    MVP: exact hash match (same image bytes). Future: perceptual hash for tolerance.
    """
    try:
        current_hash = compute_image_hash_from_base64(data.face_image_base64)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    if current_hash != voter.face_image_hash:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Face verification failed")
    return {"verified": True, "message": "Face verified"}


@router.get("/elections")
def list_active_elections(db: Session = Depends(get_db)):
    """List elections (for voter to choose which to vote in). Public-ish; no auth required for listing."""
    elections = db.query(Election).filter(Election.status == ElectionStatus.STARTED.value).order_by(Election.created_at.desc()).all()
    return [{"id": e.id, "title": e.title, "description": e.description, "status": e.status} for e in elections]


@router.get("/election/{election_id}/candidates")
def get_candidates(election_id: int, db: Session = Depends(get_db)):
    """Get candidates for an election (for voting screen)."""
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status != ElectionStatus.STARTED.value:
        raise HTTPException(status_code=400, detail="Election is not open for voting")
    candidates = db.query(Candidate).filter(Candidate.election_id == election_id).order_by(Candidate.order_index, Candidate.id).all()
    return [{"id": c.id, "name": c.name, "party_or_independent": c.party_or_independent, "symbol_or_number": c.symbol_or_number, "order_index": c.order_index} for c in candidates]


@router.post("/vote", response_model=dict)
def cast_vote(
    data: VoteCast,
    db: Session = Depends(get_db),
    voter: Voter = Depends(get_voter_from_token),
):
    """
    Cast one vote. Stored as block in chain. Each voter can vote ONLY ONCE per election.
    After voting, voter is permanently locked for that election. No edit/delete.
    """
    election = db.query(Election).filter(Election.id == data.election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    if election.status != ElectionStatus.STARTED.value:
        raise HTTPException(status_code=400, detail=f"Election is not open for voting (status: {election.status})")
    cand = db.query(Candidate).filter(Candidate.id == data.candidate_id, Candidate.election_id == data.election_id).first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")
    status_row = _get_or_create_status(db, voter.id, data.election_id)
    if status_row.has_voted:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You have already voted in this election")
    # anonymous_voter_hash = gov_id_hash (same as stored in voter) for chain; vote is anonymous to others
    create_vote_block(db, data.election_id, voter.gov_id_hash, data.candidate_id)
    from datetime import datetime, timezone
    status_row.has_voted = True
    status_row.voted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Vote recorded successfully", "election_id": data.election_id}
