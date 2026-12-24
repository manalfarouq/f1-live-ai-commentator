# backend/app/services/rag/augment.py
import json
import logging
from collections.abc import Iterator

from google import genai

from app.core.config import settings
from app.services.rag.retriever import retriever

logger = logging.getLogger("f1.rag")
client = genai.Client(api_key=settings.GEMINI_API_KEY)

PERSONAS = {
    "journaliste": "Tu es un commentateur F1 passionné et dramatique. Tu racontes la course comme une histoire.",
    "professeur" : "Tu es un prof qui explique la F1 simplement, avec des mots faciles pour les débutants.",
    "ingenieur"  : "Tu es un ingénieur de course. Tu analyses les stratégies et les données techniques.",
    "fan"        : "Tu es un fan de F1 très enthousiaste. Tu réagis avec émotion à chaque événement.",
}


def _contexte(question: str) -> str:
    """Extraits du règlement ; sans eux, le commentaire continue au lieu d'échouer."""
    try:
        chunks = retriever(question)
    except Exception as e:
        logger.warning("Règlement inaccessible : %s", type(e).__name__)
        chunks = []
    return "\n\n".join(chunks) or "Aucun contexte disponible."


# ─── Chat RAG — réponse complète (existant, inchangé) ────────────────────────

def repondre_chat(question: str) -> dict:
    """Flow RAG simple : question → chunks PDF → Gemini → réponse."""
    contexte = _contexte(question)

    prompt = f"""Tu es un expert en Formula 1.

Contexte :
{contexte}

Question : {question}

Instructions :
- Réponds clairement et simplement
- Utilise le contexte en priorité
- Si le contexte n'est pas suffisant, utilise tes connaissances générales
- Réponse courte (2 à 4 phrases)
- N'invente pas d'informations

Réponse :"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"max_output_tokens": 200},
        )
        answer = response.text.strip()
    except Exception as e:
        logger.warning("Erreur Gemini chat : %s", type(e).__name__)
        answer = "Désolé, je ne peux pas répondre pour le moment."

    return {"question": question, "answer": answer}


# ─── Chat RAG — streaming SSE (nouveau) ──────────────────────────────────────

def repondre_chat_stream(question: str) -> Iterator[str]:
    """
    Même RAG que repondre_chat(), mais stream les tokens en SSE.

    Format de sortie (compatible avec le frontend React) :
        data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"..."}}
        data: [DONE]
    """
    contexte = _contexte(question)

    prompt = f"""Tu es un expert en Formula 1.

Contexte :
{contexte}

Question : {question}

Instructions :
- Réponds clairement et simplement
- Utilise le contexte en priorité
- Si le contexte n'est pas suffisant, utilise tes connaissances générales
- Réponse courte (2 à 4 phrases)
- N'invente pas d'informations

Réponse :"""

    try:
        # generate_content_stream retourne un itérateur synchrone de chunks
        stream = client.models.generate_content_stream(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"max_output_tokens": 200},
        )

        for chunk in stream:
            # Chaque chunk peut contenir du texte partiel
            text = getattr(chunk, "text", None)
            if text:
                event = {
                    "type" : "content_block_delta",
                    "delta": {"type": "text_delta", "text": text},
                }
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    except Exception as e:
        logger.warning("Erreur Gemini stream : %s", type(e).__name__)
        # On envoie l'erreur au front comme dernier message
        event = {
            "type" : "content_block_delta",
            "delta": {"type": "text_delta", "text": "Désolé, je ne peux pas répondre pour le moment."},
        }
        yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    finally:
        yield "data: [DONE]\n\n"


# ─── Commentaire live (inchangé) ──────────────────────────────────────────────

def generer_commentaire(race_data: dict, persona: str = "journaliste") -> dict:
    """Génère un commentaire de course selon le persona choisi."""
    question = f"{race_data.get('event', '')} {race_data.get('flag_type', '')} {race_data.get('tyre_type', '')}"
    contexte = _contexte(question.strip() or "règle F1 course")

    prompt = f"""{PERSONAS.get(persona, PERSONAS['journaliste'])}

Données de course : {json.dumps(race_data, ensure_ascii=False)}

Contexte réglementaire :
{contexte}

Instructions : 2 phrases maximum, français, style oral, pas de markdown.

Commentaire :"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"max_output_tokens": 80},
        )
        texte = response.text.strip()
    except Exception as e:
        logger.warning("Erreur Gemini commentaire : %s", type(e).__name__)
        texte = "La course continue, restez connectés !"

    return {"commentaire": texte, "persona": persona}


def generer_tous_personas(race_data: dict) -> dict:
    """Génère un commentaire pour chaque persona."""
    return {p: generer_commentaire(race_data, p) for p in PERSONAS}
