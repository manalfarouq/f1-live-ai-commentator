"""Classement F1 TV : une ligne par pilote, reconstruite à partir des mots reconnus et de leur place à l'écran."""

import re
from statistics import median

from .team_mapper import DRIVER_NAMES, DRIVER_TEAMS

NOM_VERS_CODE = {nom.upper(): code for code, nom in DRIVER_NAMES.items()}
POSITION_MAX = 22


def _centre_y(cadre) -> float:
    return sum(point[1] for point in cadre) / len(cadre)


def _pilote(texte: str) -> tuple[str, str, str] | None:
    """(ce qui précède, code du pilote, ce qui suit), ou None. Le O est souvent lu 0."""
    for mot in re.finditer(r"[A-Za-z0-9]{3,}", texte):
        lu = mot.group().upper().replace("0", "O")
        code = lu if lu in DRIVER_TEAMS else NOM_VERS_CODE.get(lu)
        if code:
            return texte[: mot.start()], code, texte[mot.end():]
    return None


def _numero(texte: str) -> int | None:
    trouve = re.match(r"\s*(\d{1,2})(?!\d)", texte)
    numero = int(trouve.group(1)) if trouve else 0
    return numero if 1 <= numero <= POSITION_MAX else None


def _ecart(texte: str) -> str | None:
    """'+1.760', 'out' ou 'in pit'. La lettre du pneu, collée à l'écart, est laissée de côté."""
    trouve = re.search(r"\+\s*(\d+)(?:[.,](\d+))?", texte)
    if trouve:
        entier, decimales = trouve.groups()
        if decimales is None and len(entier) >= 2:  # le point n'a pas été lu
            coupe = -3 if len(entier) >= 4 else -1  # +1367 pour +1.367, +24 pour +2.4
            entier, decimales = entier[:coupe], entier[coupe:]
        return f"+{entier}.{decimales}" if decimales else f"+{entier}"
    statut = re.sub(r"[^a-z ]", "", texte.lower()).strip()
    if re.search(r"\bin\s*p", statut):
        return "in pit"
    # "Out Lap" (tour de sortie des stands) n'est pas un abandon
    if re.search(r"\bout\b(?!\s*lap)", statut):
        return "out"
    return next((mot for mot in ("dnf", "dns", "dsq") if mot in statut.split()), None)


def _numeros_coherents(numeros: list[int | None]) -> list[int | None]:
    """Garde la plus longue suite de numéros qui peut exister, et efface les erreurs de lecture.

    De haut en bas, le numéro augmente d'au moins un par ligne.
    """
    suites: list[list[int]] = []
    for i, numero in enumerate(numeros):
        if numero is None or numero < i + 1:
            suites.append([])
            continue
        precedentes = [s for j, s in enumerate(suites) if s and numero - numeros[j] >= i - j]
        suites.append(max(precedentes, key=len, default=[]) + [i])
    gardes = set(max(suites, key=len, default=[]))
    return [numero if i in gardes else None for i, numero in enumerate(numeros)]


def _positions(numeros: list[int | None], hauteurs: list[float]) -> list[int]:
    """Complète les numéros non lus. Un trou de deux lignes compte pour un pilote non lu."""
    numeros = _numeros_coherents(numeros)
    ecarts = [b - a for a, b in zip(hauteurs, hauteurs[1:], strict=False)]
    pas = median(ecarts) if ecarts else 1

    def saut(i: int) -> int:
        return 2 if 1.7 < ecarts[i] / pas < 2.4 else 1

    positions = list(numeros)
    premier = next((i for i, numero in enumerate(numeros) if numero), None)
    if premier is None:
        positions[0], premier = 1, 0
    for i in range(premier - 1, -1, -1):
        positions[i] = max(i + 1, positions[i + 1] - saut(i))
    for i in range(premier + 1, len(positions)):
        if positions[i] is not None:
            continue
        positions[i] = positions[i - 1] + saut(i - 1)
        suivant = next((j for j in range(i + 1, len(numeros)) if numeros[j]), None)
        if suivant is not None:
            positions[i] = min(positions[i], numeros[suivant] - (suivant - i))
    return positions


def parse_driver_data(ocr_results: list) -> list[dict]:
    """Un dictionnaire par pilote : position, driver, team, y et, s'il est lu, interval."""
    lignes, vus = [], set()
    for cadre, texte, _ in sorted(ocr_results, key=lambda mot: _centre_y(mot[0])):
        lu = _pilote(texte)
        if lu and lu[1] not in vus:
            avant, code, apres = lu
            vus.add(code)
            lignes.append({
                "driver": code, "y": _centre_y(cadre), "x": cadre[0][0],
                "numero": _numero(avant), "suite": [apres],
            })
    if not lignes:
        return []

    hauteurs = [ligne["y"] for ligne in lignes]
    ecarts = [b - a for a, b in zip(hauteurs, hauteurs[1:], strict=False)]
    tolerance = 0.45 * median(ecarts) if ecarts else 10

    for cadre, texte, _ in sorted(ocr_results, key=lambda mot: mot[0][0][0]):
        if _pilote(texte):
            continue
        y, x = _centre_y(cadre), cadre[0][0]
        ligne = min(lignes, key=lambda ligne: abs(ligne["y"] - y))
        if abs(ligne["y"] - y) > tolerance:
            continue
        if x < ligne["x"]:
            ligne["numero"] = ligne["numero"] or _numero(texte)
        else:
            ligne["suite"].append(texte)

    positions = _positions([ligne["numero"] for ligne in lignes], hauteurs)
    pilotes = []
    for ligne, position in zip(lignes, positions, strict=True):
        if position > POSITION_MAX:
            break
        pilote = {
            "position": position,
            "driver": ligne["driver"],
            "team": DRIVER_TEAMS[ligne["driver"]],
            "y": ligne["y"],
        }
        ecart = _ecart(" ".join(ligne["suite"]))
        if ecart:
            pilote["interval"] = ecart
        pilotes.append(pilote)
    return pilotes
