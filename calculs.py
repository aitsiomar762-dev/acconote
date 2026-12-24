VALEURS_NIVEAUX_COMPETENCES = {
    "++": 4,  # Maîtrise très satisfaisante (Vert foncé +)
    "+": 3,   # Maîtrise satisfaisante (Vert)
    "~": 2,   # Maîtrise fragile (Jaune)
    "-": 1,   # Maîtrise insuffisante (Rouge)
}

def _niveau_dominant_depuis_score(score_moyen: float) -> str:
    if score_moyen >= 3.5:
        return "🟢+ Maîtrise très satisfaisante"
    if score_moyen >= 2.5:
        return "🟢 Maîtrise satisfaisante"
    if score_moyen >= 1.5:
        return "🟡 Maîtrise fragile"
    return "🔴 Maîtrise insuffisante"

def calculer_moyenne_matiere(liste_notes: list):
    """Calcule la moyenne pondérée d'une matière notée sur 20."""
    if not liste_notes:
        return None
    total_points = 0.0
    total_coefs = 0.0
    for item in liste_notes:
        note = float(item["note"]) if isinstance(item, dict) else float(item)
        coef = float(item.get("coef", 1.0)) if isinstance(item, dict) else 1.0
        total_points += note * coef
        total_coefs += coef
    if total_coefs == 0:
        return None
    return round(total_points / total_coefs, 2)

def calculer_moyenne_generale(donnees: dict):
    """Calcule la moyenne générale pondérée des matières notées sur 20."""
    if not donnees:
        return None
    total_points = 0.0
    total_coefs = 0.0
    for inf in donnees.values():
        moy_m = calculer_moyenne_matiere(inf.get("notes", []))
        if moy_m is not None:
            coef_m = float(inf.get("coef", 1.0))
            total_points += moy_m * coef_m
            total_coefs += coef_m
    if total_coefs == 0:
        return None
    return round(total_points / total_coefs, 2)

def detecter_systeme_evaluation(donnees_notes: dict, competences_eleve: list) -> str:
    """Localise automatiquement le mode de l'élève : 'notes', 'competences' ou 'mixte'."""
    a_des_notes = any(len(inf.get("notes", [])) > 0 for inf in donnees_notes.values())
    a_des_comps = len(competences_eleve) > 0
    if a_des_notes and a_des_comps:
        return "mixte"
    if a_des_comps and not a_des_notes:
        return "competences"
    return "notes"

def calculer_bilan_competences(competences_eleve: list) -> dict:
    """Calcule le bilan officiel en pastilles de compétences Pronote (sans pourcentage ni note sur 20)."""
    if not competences_eleve:
        return {
            "niveau_global": None,
            "total": 0,
            "tres_bon": 0,
            "satisfaisant": 0,
            "fragile": 0,
            "insuffisant": 0,
            "par_matiere": {},
        }

    total_score = 0.0
    counts = {"++": 0, "+": 0, "~": 0, "-": 0}
    par_mat = {}

    for item in competences_eleve:
        mat = item.get("matiere", "📐 Mathématiques")
        code = item.get("code_pastille")
        if not code:
            niv = str(item.get("niveau", "")).upper()
            if "TRÈS" in niv or "TRES" in niv or "++" in niv:
                code = "++"
            elif "SATISFAISANT" in niv or "+" in niv:
                code = "+"
            elif "FRAGILE" in niv or "~" in niv:
                code = "~"
            else:
                code = "-"

        val_niv = VALEURS_NIVEAUX_COMPETENCES.get(code, 3)
        counts[code] = counts.get(code, 0) + 1
        total_score += val_niv

        par_mat.setdefault(mat, {"score": 0.0, "nb": 0, "++": 0, "+": 0, "~": 0, "-": 0})
        par_mat[mat]["score"] += val_niv
        par_mat[mat]["nb"] += 1
        par_mat[mat][code] = par_mat[mat].get(code, 0) + 1

    bilan_matieres = {}
    for mat, inf in par_mat.items():
        score_m = inf["score"] / inf["nb"]
        resume_pastilles = []
        if inf["++"] > 0:
            resume_pastilles.append(f"{inf['++']} 🟢+")
        if inf["+"] > 0:
            resume_pastilles.append(f"{inf['+']} 🟢")
        if inf["~"] > 0:
            resume_pastilles.append(f"{inf['~']} 🟡")
        if inf["-"] > 0:
            resume_pastilles.append(f"{inf['-']} 🔴")

        bilan_matieres[mat] = {
            "niveau_matiere": _niveau_dominant_depuis_score(score_m),
            "resume_pastilles": " • ".join(resume_pastilles),
            "jauge_pct": int((score_m / 4.0) * 100),
            "nb": inf["nb"],
            "++": inf["++"],
            "+": inf["+"],
            "~": inf["~"],
            "-": inf["-"],
        }

    score_global = total_score / len(competences_eleve)
    return {
        "niveau_global": _niveau_dominant_depuis_score(score_global),
        "total": len(competences_eleve),
        "tres_bon": counts["++"],
        "satisfaisant": counts["+"],
        "fragile": counts["~"],
        "insuffisant": counts["-"],
        "par_matiere": bilan_matieres,
    }
