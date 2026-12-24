from app.services.classification_service import classify_document
from app.services.relevance_service import compute_relevance

def test_classify():
    assert classify_document("audit securite informatique", ["Audit", "Conformite"]) == "Audit"
    assert classify_document("rien a voir", ["Audit", "Conformite"]) == "Non classifie"

def test_relevance():
    score = compute_relevance("audit securite", ["audit", "securite"])
    assert score == 1.0
    score = compute_relevance("rien", ["audit"])
    assert score == 0.0
