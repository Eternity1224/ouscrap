from pydantic import BaseModel
from typing import Dict, List, Optional

class DashboardStats(BaseModel):
    total_documents: int
    new_documents: int
    total_sources: int
    total_collections: int
    active_keywords: int
    documents_by_category: Dict[str, int]
    documents_by_region: Dict[str, int] = {}
    documents_by_validity: Dict[str, int] = {}
    average_relevance: float = 0.0
    recent_documents: List[dict] = []
