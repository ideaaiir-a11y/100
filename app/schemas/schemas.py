from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List, Any

class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: UUID
    role: str
    creativity_score: float
    wallet_balance: int
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    sub: Optional[str] = None

class InteractionBase(BaseModel):
    input_text: str
    input_type: str = "text"

class InteractionCreate(InteractionBase):
    session_id: Optional[UUID] = None

class InteractionOut(InteractionBase):
    id: UUID
    user_id: UUID
    output_text: Optional[str]
    output_type: str
    level: Optional[str]
    net_value: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True

class MasterpieceBase(BaseModel):
    title: str
    description: Optional[str] = None
    is_public: bool = True

class MasterpieceCreate(MasterpieceBase):
    interaction_id: UUID

class MasterpieceOut(MasterpieceBase):
    id: UUID
    user_id: UUID
    content_type: str
    content_hash: Optional[str]
    nft_token_id: Optional[str]
    value: float
    created_at: datetime

    class Config:
        from_attributes = True

class WalletTransactionOut(BaseModel):
    id: UUID
    amount: int
    type: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
