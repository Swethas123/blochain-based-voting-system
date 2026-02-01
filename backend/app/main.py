"""
Blockchain-Based Secure Voting System - FastAPI Backend.
Government-grade hackathon MVP: hash-chained votes, admin control, voter auth, accessibility-ready.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import engine, Base
from app import models  # noqa: F401 - register models with Base
from app.models.voter import VoterElectionStatus  # noqa: F401
from app.routers import admin_router, voter_router, public_router

settings = get_settings()
app = FastAPI(title=settings.APP_NAME, description="Secure voting with blockchain-style hash chaining")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin_router)
app.include_router(voter_router)
app.include_router(public_router)


@app.on_event("startup")
def startup():
    """Create tables and seed default admin if needed."""
    Base.metadata.create_all(bind=engine)
    from app.database import SessionLocal
    from app.models.admin import Admin
    from app.utils.security import hash_password
    db = SessionLocal()
    try:
        if db.query(Admin).filter(Admin.username == "admin").first() is None:
            admin = Admin(username="admin", password_hash=hash_password("admin123"))
            db.add(admin)
            db.commit()
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "Blockchain Voting API", "docs": "/docs"}
