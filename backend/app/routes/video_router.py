import logging
import shutil
import tempfile
import uuid
from collections import OrderedDict
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app.core.config import settings
from app.core.uploads import copier
from app.services.video_service import RythmeCommentaires, analyser_frame, extraire_frames

logger = logging.getLogger("f1.video")
router = APIRouter(prefix="/video", tags=["Video"])

JOBS_MAX = 50
SECONDES_PAR_TOUR = 90  # estimation, quand le tour n'est pas lisible à l'écran
jobs: OrderedDict[str, dict] = OrderedDict()


@router.post("/analyze", status_code=202)
def analyze(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    intervalle: int = Form(2, ge=1, le=60),
):
    # Un dossier par analyse : deux vidéos ne peuvent pas écraser leurs images
    dossier = Path(tempfile.mkdtemp(prefix="f1_"))
    video = dossier / f"video{Path(file.filename or '').suffix}"
    try:
        copier(file.file, video, settings.MAX_VIDEO_MB)
    except Exception:
        shutil.rmtree(dossier, ignore_errors=True)
        raise

    job_id = uuid.uuid4().hex
    jobs[job_id] = {"status": "en cours", "resultats": []}
    while len(jobs) > JOBS_MAX:
        jobs.popitem(last=False)
    background_tasks.add_task(_analyser, job_id, video, intervalle)
    return {"job_id": job_id, "message": f"Consulte /video/status/{job_id}"}


@router.get("/status/{job_id}")
def status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job introuvable")
    return jobs[job_id]


def _analyser(job_id: str, video: Path, intervalle: int) -> None:
    job = jobs[job_id]
    try:
        frames = extraire_frames(str(video), str(video.parent), intervalle)
        if not frames:
            raise ValueError("Vidéo illisible")
        rythme = RythmeCommentaires(len(frames))
        total_estime = max(1, len(frames) * intervalle // SECONDES_PAR_TOUR)

        par_tour = {}
        for item in frames:
            resultat = analyser_frame(
                frame=item["frame"],
                lap=item["timestamp"] // SECONDES_PAR_TOUR + 1,
                total_laps=total_estime,
                rythme=rythme,
            )
            resultat["timestamp"] = item["timestamp"]
            par_tour[resultat["lap"]] = resultat
            job["resultats"] = [par_tour[tour] for tour in sorted(par_tour)]
        job["status"] = "terminé"
    except Exception:
        logger.exception("Analyse vidéo impossible")
        message = "L'analyse de la vidéo a échoué"
        jobs[job_id] = {"status": "erreur", "erreur": message, "message": message}
    finally:
        shutil.rmtree(video.parent, ignore_errors=True)
