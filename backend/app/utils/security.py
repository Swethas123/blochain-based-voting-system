"""
Security utilities: hashing (SHA-256 for blockchain, bcrypt for passwords).
Government ID and face hashes use SHA-256 for consistency and auditability.
Uses bcrypt package directly to avoid passlib/bcrypt version compatibility issues.
"""
import hashlib
import bcrypt


def hash_password(plain: str) -> str:
    """Hash password with bcrypt. Use for admin and voter passwords."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def sha256_hash(data: str) -> str:
    """SHA-256 hash for Gov-ID, face image hash, and blockchain."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def hash_gov_id(gov_id: str) -> str:
    """Hash government ID for storage and for anonymous_voter_hash in blocks."""
    return sha256_hash(gov_id.strip().upper())
