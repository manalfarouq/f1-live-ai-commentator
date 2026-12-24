import logging
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db, init_db
from app.routes import chat_router, commentary_router, f1_data_router, prediction_router, video_router
from app.services.rag.indexer import indexer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("f1")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    try:
        indexer()
    except Exception:
        # Le chat répondra sans le règlement ; les prédictions et la vidéo n'en ont pas besoin
        logger.exception("Indexation du règlement impossible")
    yield


app = FastAPI(title="F1 Live AI Commentator API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origine.strip() for origine in settings.CORS_ORIGINS.split(",")],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def journaliser(request: Request, call_next):
    """Une ligne par requête, sans son contenu, et aucun détail interne dans une erreur 500."""
    debut = time.perf_counter()
    try:
        reponse = await call_next(request)
    except Exception:
        logger.exception("Erreur non prévue")
        reponse = JSONResponse({"detail": "Erreur interne"}, status_code=500)
    logger.info(
        "method=%s path=%s status=%s duration_ms=%.0f",
        request.method, request.url.path, reponse.status_code, (time.perf_counter() - debut) * 1000,
    )
    return reponse


@app.get("/health", tags=["Système"])
def health(db: Session = Depends(get_db)):
    """L'API répond et la base de données aussi."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


app.include_router(prediction_router)
app.include_router(f1_data_router)
app.include_router(commentary_router)
app.include_router(video_router)
app.include_router(chat_router.router, prefix="/rag")
