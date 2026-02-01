from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class VoterRegister(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    gov_id: str = Field(..., min_length=1, max_length=64)  # Aadhaar-like, not real API
    password: str = Field(..., min_length=6)
    face_image_base64: str = Field(..., min_length=1)  # Image as base64; we store only hash


class VoterLogin(BaseModel):
    gov_id: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class FaceVerify(BaseModel):
    face_image_base64: str = Field(..., min_length=1)


class VoterToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    voter_id: int


class VoteCast(BaseModel):
    election_id: int
    candidate_id: int


class VoterList(BaseModel):
    id: int
    name: str
    gov_id_hash: str  # Only hash shown for audit; never plain Gov-ID
    created_at: datetime
    has_voted: Optional[bool] = None  # Filled per election when listing with election_id

    class Config:
        from_attributes = True


class VoterStatus(BaseModel):
    voter_id: int
    name: str
    has_voted: bool
    voted_at: Optional[datetime] = None
