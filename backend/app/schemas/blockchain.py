from pydantic import BaseModel
from typing import Optional


class BlockAuditItem(BaseModel):
    block_index: int
    current_hash: str
    previous_hash: str
    expected_hash: str
    valid: bool
    timestamp: Optional[str] = None


class BlockAudit(BaseModel):
    valid: bool
    status: str  # VALID | COMPROMISED
    total_blocks: int
    compromised_index: Optional[int] = None
    blocks: list[BlockAuditItem]
