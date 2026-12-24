from fastapi import APIRouter, HTTPException

from app.schemas.RaceDataInput import RaceDataInput
from app.services.rag.augment import generer_commentaire, generer_tous_personas
from app.services.rag.indexer import indexer

router = APIRouter(prefix="/rag", tags=["RAG"])


@router.post("/commentary")
def commentary(data: RaceDataInput):
    """Commentaire d'un événement de course, dans le style d'un persona."""
    course = data.model_dump(exclude_none=True)
    return {"status": "ok", "data": generer_commentaire(course, persona=data.persona)}


@router.post("/commentary/all")
def commentary_all(data: RaceDataInput):
    """Le même événement commenté par les quatre personas."""
    return {"status": "ok", "data": generer_tous_personas(data.model_dump(exclude_none=True))}


@router.post("/index")
def reindex():
    """Indexe le règlement s'il ne l'est pas encore."""
    collection = indexer()
    if collection is None:
        raise HTTPException(status_code=404, detail="PDF du règlement introuvable dans data/rag/")
    return {"status": "ok", "chunks": collection.count()}
