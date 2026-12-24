from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class CollectionResult(Base):
    __tablename__ = "collection_results"
    id = Column(Integer, primary_key=True, index=True)
    collection_id = Column(Integer, ForeignKey("collections.id"), nullable=False, index=True)
    document_id = Column(Integer, nullable=True, index=True)
    title = Column(String(500), nullable=False)
    url = Column(String(2000), nullable=False)
    source = Column(String(200), nullable=False)
    status = Column(String(50), default="new")

    collection = relationship("Collection", back_populates="results")
