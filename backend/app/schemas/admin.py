from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CandidateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    party_or_independent: Optional[str] = Field(None, max_length=128)
    symbol_or_number: Optional[str] = Field(None, max_length=32)
    order_index: int = 0


class CandidateResponse(BaseModel):
    id: int
    election_id: int
    name: str
    party_or_independent: Optional[str]
    symbol_or_number: Optional[str]
    order_index: int

    class Config:
        from_attributes = True


class ElectionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1024)
    candidates: list[CandidateCreate] = []


class ElectionResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    created_at: datetime
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    candidates: list[CandidateResponse] = []

    class Config:
        from_attributes = True


class ElectionList(BaseModel):
    id: int
    title: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
