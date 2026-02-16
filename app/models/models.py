import uuid
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, ForeignKey, Text, JSON, Numeric, Table, TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses PostgreSQL's UUID type, otherwise uses CHAR(32).
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID())
        else:
            return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if dialect.name == 'postgresql':
            return str(value)
        else:
            if not isinstance(value, uuid.UUID):
                return "%.32x" % uuid.UUID(value).int
            else:
                return "%.32x" % value.int

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if not isinstance(value, uuid.UUID):
            value = uuid.UUID(value)
        return value

# Many-to-Many association table for Masterpieces and Tags
masterpiece_tags = Table(
    "masterpiece_tags",
    Base.metadata,
    Column("masterpiece_id", GUID(), ForeignKey("masterpieces.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", GUID(), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
)

class User(Base):
    __tablename__ = "users"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255))
    auth_provider = Column(String(20))
    auth_provider_id = Column(String(255))
    role = Column(String(20), default="user")
    creativity_score = Column(Float, default=0.0)
    wallet_balance = Column(Numeric(20, 0), default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)

    interactions = relationship("Interaction", back_populates="user")
    masterpieces = relationship("Masterpiece", back_populates="user")
    transactions = relationship("WalletTransaction", back_populates="user")

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(GUID(), index=True)
    input_text = Column(Text, nullable=False)
    input_type = Column(String(20), default="text")
    output_text = Column(Text)
    output_type = Column(String(20), default="text")
    level = Column(String(20), index=True)
    net_value = Column(Float)
    ai_gain = Column(Float)
    user_gain = Column(Float)
    compute_cost = Column(Float)
    ethical_score = Column(Float)
    confidence_scores = Column(JSON)
    embedding_id = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    response_time_ms = Column(Integer)
    user_rating = Column(Integer)

    user = relationship("User", back_populates="interactions")
    masterpieces = relationship("Masterpiece", back_populates="interaction")
    simulations = relationship("Simulation", back_populates="interaction")

class Masterpiece(Base):
    __tablename__ = "masterpieces"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    interaction_id = Column(GUID(), ForeignKey("interactions.id", ondelete="SET NULL"), index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    content_type = Column(String(20), nullable=False)
    content_url = Column(Text)
    content_hash = Column(String(64))
    nft_token_id = Column(String(100))
    blockchain_tx = Column(String(100))
    value = Column(Float, default=0.0)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    published_at = Column(DateTime(timezone=True))

    user = relationship("User", back_populates="masterpieces")
    interaction = relationship("Interaction", back_populates="masterpieces")
    versions = relationship("MasterpieceVersion", back_populates="masterpiece")
    tags = relationship("Tag", secondary=masterpiece_tags, back_populates="masterpieces")

class MasterpieceVersion(Base):
    __tablename__ = "masterpiece_versions"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    masterpiece_id = Column(GUID(), ForeignKey("masterpieces.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(GUID(), ForeignKey("users.id"))

    masterpiece = relationship("Masterpiece", back_populates="versions")

class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    interaction_id = Column(GUID(), ForeignKey("interactions.id", ondelete="SET NULL"))
    amount = Column(Numeric(20, 0), nullable=False)
    type = Column(String(20), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    external_ref = Column(String(255))

    user = relationship("User", back_populates="transactions")

class Tag(Base):
    __tablename__ = "tags"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)

    masterpieces = relationship("Masterpiece", secondary=masterpiece_tags, back_populates="tags")

class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    interaction_id = Column(GUID(), ForeignKey("interactions.id", ondelete="CASCADE"), nullable=False)
    approaches = Column(JSON)
    best_approach = Column(String(100))
    success_rate = Column(Float)
    efficiency = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    interaction = relationship("Interaction", back_populates="simulations")
