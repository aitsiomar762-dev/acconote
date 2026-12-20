def valider_note(note, coef=1.0):
    """Vérifie qu'une note est entre 0 et 20 et que le coefficient est positif."""
    if not (0 <= note <= 20):
        return False, "La note doit être comprise entre 0 et 20."
    if coef <= 0:
        return False, "Le coefficient doit être strictement positif."
    return True, "OK"

def calculer_moyenne_matiere(liste_notes):
    """Calcule la moyenne pondérée d'une matière."""
    if not liste_notes:
        return None
    total_points = sum(item["note"] * item.get("coef", 1) for item in liste_notes)
    total_coefs = sum(item.get("coef", 1) for item in liste_notes)
    if total_coefs == 0:
        return None
    return round(total_points / total_coefs, 2)

def calculer_moyenne_generale(donnees_matieres):
    """Calcule la moyenne générale pondérée sur toutes les matières ayant des notes."""
    total_points = 0.0
    total_coefs = 0.0
    for matiere, infos in donnees_matieres.items():
        notes = infos["notes"] if isinstance(infos, dict) else infos
        coef_matiere = infos.get("coef", 1) if isinstance(infos, dict) else 1
        moy = calculer_moyenne_matiere(notes)
        if moy is not None:
            total_points += moy * coef_matiere
            total_coefs += coef_matiere
    if total_coefs == 0:
        return None
    return round(total_points / total_coefs, 2)

def calculer_note_necessaire(liste_notes, objectif, coef_prochain=1.0):
    """Calcule la note à obtenir au prochain contrôle pour atteindre l'objectif."""
    if not liste_notes:
        return round(objectif, 2)
    total_actuel = sum(item["note"] * item.get("coef", 1) for item in liste_notes)
    coefs_actuels = sum(item.get("coef", 1) for item in liste_notes)
    note_visee = (objectif * (coefs_actuels + coef_prochain) - total_actuel) / coef_prochain
    return round(note_visee, 2)

def obtenir_verdict_et_couleur(moyenne):
    """Renvoie l'appréciation et la couleur (avec le palier Excellent à partir de 18)."""
    if moyenne is None:
        return "Aucune note", "#64748B"
    if moyenne >= 18:
        return "Excellent 🏆", "#10B981"
    elif moyenne >= 15:
        return "Très bien 🔥", "#3B82F6"
    elif moyenne >= 12:
        return "Encourageant 👍", "#8B5CF6"
    elif moyenne >= 10:
        return "Fragile ⚠️", "#F59E0B"
    else:
        return "À renforcer 🚨", "#EF4444"
