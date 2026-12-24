from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base

class Keyword(Base):
    __tablename__ = "keywords"
    __table_args__ = (UniqueConstraint("user_id", "term", name="uq_keywords_user_term"),)
    id = Column(Integer, primary_key=True, index=True)
    term = Column(String(200), nullable=False, index=True)
    category = Column(String(100), nullable=True)
    mandatory = Column(Boolean, default=False)
    excluded = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
