"""Découpage du règlement avant indexation."""
import pytest

from app.services.rag.indexer import decouper


@pytest.mark.parametrize(
    "texte",
    [
        "Article 1\n" + "a" * 600,  # tournait sans fin avant la correction
        "ligne\n" * 400,
        "a" * 2000,
        "court",
    ],
)
def test_decouper_termine_et_garde_tout_le_texte(texte):
    morceaux = decouper(texte)
    assert all(0 < len(m) <= 500 for m in morceaux)
    assert morceaux[0].startswith(texte[:5].strip())
    assert morceaux[-1].endswith(texte.strip()[-5:])
    assert len(morceaux) <= len(texte) // 200 + 1


def test_decouper_texte_vide():
    assert decouper("") == []
