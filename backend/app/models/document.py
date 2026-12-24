from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from app.utils.validity import validity_status

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    original_url = Column(String(2000), nullable=False, index=True, unique=True)
    source = Column(String(200), nullable=False, index=True)
    publication_date = Column(DateTime(timezone=True), nullable=True)
    deadline = Column(DateTime(timezone=True), nullable=True)
    collection_date = Column(DateTime(timezone=True), server_default=func.now())
    content = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    language = Column(String(10), nullable=True, default="fr")
    category = Column(String(100), nullable=True, index=True)
    region = Column(String(120), nullable=True, index=True)
    keywords_detected = Column(Text, nullable=True)
    relevance_score = Column(Float, default=0.0, nullable=True)
    read_status = Column(Boolean, default=False)
    archived = Column(Boolean, default=False, index=True)
    archived_at = Column(DateTime(timezone=True), nullable=True)
    favorite = Column(Boolean, default=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)

    notes = relationship("DocumentNote", back_populates="document", cascade="all, delete-orphan")

    @property
    def validity_status(self) -> str:
        return validity_status(self.deadline)
