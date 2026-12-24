from sqlalchemy.orm import Session

from app.services import document_service


def search_documents(
    db: Session,
    query: str = "",
    skip: int = 0,
    limit: int = 100,
    user_id: int | None = None,
    source: str | None = None,
    category: str | None = None,
    favorite: bool | None = None,
    archived: bool | None = None,
    read_status: bool | None = None,
    sort: str = "pertinence",
):
    return document_service.search_documents(
        db,
        q=query,
        user_id=user_id,
        source=source,
        category=category,
        favorite=favorite,
        archived=archived,
        read_status=read_status,
        sort=sort,
        skip=skip,
        limit=limit,
    )
