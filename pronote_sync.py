import json
from datetime import datetime, timedelta

CATALOGUE_ENT_PAPILLON = {
    "🏛️ Oise — OZE Collèges": {"ent_func": "ent_hdf", "url_pronote": "https://index-education.net"},
    "🏛️ Hauts-de-France — ENT HDF / Néo": {"ent_func": "ent_hdf", "url_pronote": "https://enthdf.fr"},
    "🇫🇷 Île-de-France — MonLycée.net / Île-de-France": {"ent_func": "ile_de_france", "url_pronote": "https://iledefrance.fr"},
    "🌲 Grand Est — MonBureauNumérique (MBN)": {"ent_func": "monbureaunumerique", "url_pronote": "https://monbureaunumerique.fr"},
    "🌊 Bretagne — Toutatice": {"ent_func": "toutatice_fr", "url_pronote": "https://toutatice.fr"},
    "☀️ Région Sud (PACA) — Atrium Sud": {"ent_func": "atrium_sud", "url_pronote": "https://atrium-sud.fr"},
    "🏔️ Auvergne-Rhône-Alpes — ENT AURA": {"ent_func": "ent_auvergnerhonealpes", "url_pronote": "https://auvergnerhonealpes.fr"},
    "🍇 Occitanie — Mon ENT Occitanie": {"ent_func": "occitanie_montpellier", "url_pronote": "https://mon-ent-occitanie.fr"},
    "⛵ Normandie — L'Éduc de Normandie": {"ent_func": "l_educ_de_normandie", "url_pronote": "https://normandie.fr"},
    "🏰 Centre-Val de Loire — NetO'Centre": {"ent_func": "netocentre", "url_pronote": "https://netocentre.fr"},
    "🌻 Nouvelle-Aquitaine — Lycée Connecté": {"ent_func": "lyceeconnecte_fr", "url_pronote": "https://lyceeconnecte.fr"},
    "🍷 Bourgogne-Franche-Comté — Éclat-BFC": {"ent_func": "eclat_bfc", "url_pronote": "https://eclat-bfc.fr"},
    "⚓ Pays de la Loire — e-lyco": {"ent_func": "e_lyco", "url_pronote": "https://e-lyco.fr"},
    "📱 QR Code Pronote (Mobile)": {"ent_func": "qrcode", "url_pronote": ""},
    "🔑 Pronote Direct (Sans ENT)": {"ent_func": "direct", "url_pronote": ""},
}

CORRESPONDANCE_MATIERES_PRONOTE = {
    "MATHEMATIQUES": "📐 Mathématiques",
    "MATHS": "📐 Mathématiques",
    "PHYSIQUE-CHIMIE": "⚗️ Physique-Chimie",
    "PHYSIQUE": "⚗️ Physique-Chimie",
    "FRANCAIS": "📚 Français",
    "HISTOIRE-GEOGRAPHIE": "🌍 Histoire-Géographie",
    "HISTOIRE": "🌍 Histoire-Géographie",
    "SVT": "🧬 SVT",
    "SCIENCES VIE TERRE": "🧬 SVT",
    "TECHNOLOGIE": "💻 Technologie",
    "ANGLAIS": "🇬🇧 Anglais",
}

def _normaliser_matiere(nom_brut: str) -> str:
    net = nom_brut.upper().strip()
    for cle, cible in CORRESPONDANCE_MATIERES_PRONOTE.items():
        if cle in net:
            return cible
    return f"📘 {nom_brut.title()}"

def _traduire_niveau_competence(niveau_brut: str) -> tuple[str, str]:
    """Renvoie (code_pastille, libelle_officiel) sans approximation sur 20."""
    val = str(niveau_brut).upper()
    if "TRES" in val or "4" in val or "A+" in val or "++" in val:
        return "++", "🟢+ Maîtrise très satisfaisante"
    if "SATISFAISANT" in val or "3" in val or "A" in val or "+" in val:
        return "+", "🟢 Maîtrise satisfaisante"
    if "FRAGILE" in val or "2" in val or "B" in val or "~" in val:
        return "~", "🟡 Maîtrise fragile"
    return "-", "🔴 Maîtrise insuffisante"

def generer_edt_exemple(classe: str = "4ème") -> dict:
    return {
        "Lundi": [
            {"heure": "08h30 - 09h30", "matiere": "📐 Mathématiques", "salle": "Salle 204", "theme": "Calcul littéral & équations"},
            {"heure": "09h30 - 10h30", "matiere": "📚 Français", "salle": "Salle 112", "theme": "Analyse de texte & figures de style"},
            {"heure": "10h45 - 11h45", "matiere": "🇬🇧 Anglais", "salle": "Salle 305", "theme": "Compréhension orale"},
            {"heure": "14h00 - 15h30", "matiere": "⚗️ Physique-Chimie", "salle": "Labo B", "theme": "Circuits électriques & tension"},
        ],
        "Mardi": [
            {"heure": "08h30 - 10h00", "matiere": "🌍 Histoire-Géographie", "salle": "Salle 108", "theme": "Le XVIIIe siècle et les Lumières"},
            {"heure": "10h15 - 11h15", "matiere": "📐 Mathématiques", "salle": "Salle 204", "theme": "Théorème de Pythagore"},
            {"heure": "13h30 - 15h00", "matiere": "🧬 SVT", "salle": "Labo A", "theme": "Système nerveux & réflexes"},
        ],
        "Mercredi": [
            {"heure": "09h00 - 10h30", "matiere": "💻 Technologie", "salle": "Salle Info 1", "theme": "Algorithmes & programmation Scratch"},
            {"heure": "10h45 - 11h45", "matiere": "📚 Français", "salle": "Salle 112", "theme": "Rédaction argumentée"},
        ],
        "Jeudi": [
            {"heure": "08h30 - 09h30", "matiere": "⚗️ Physique-Chimie", "salle": "Labo B", "theme": "Transformations chimiques"},
            {"heure": "09h30 - 11h00", "matiere": "📐 Mathématiques", "salle": "Salle 204", "theme": "Proportionnalité & pourcentages"},
            {"heure": "14h00 - 15h00", "matiere": "🇬🇧 Anglais", "salle": "Salle 305", "theme": "Expression écrite"},
        ],
        "Vendredi": [
            {"heure": "08h30 - 09h30", "matiere": "🌍 Histoire-Géographie", "salle": "Salle 108", "theme": "Les espaces productifs"},
            {"heure": "09h30 - 10h30", "matiere": "📚 Français", "salle": "Salle 112", "theme": "Grammaire & conjugaison"},
            {"heure": "11h00 - 12h00", "matiere": "📐 Mathématiques", "salle": "Salle 204", "theme": "Bilan hebdomadaire"},
        ],
    }

def generer_competences_exemple() -> list:
    return [
        {"matiere": "📐 Mathématiques", "competence": "Calculer avec des nombres relatifs et des fractions", "code_pastille": "++", "niveau": "🟢+ Maîtrise très satisfaisante"},
        {"matiere": "📐 Mathématiques", "competence": "Modéliser et résoudre un problème géométrique (Pythagore)", "code_pastille": "+", "niveau": "🟢 Maîtrise satisfaisante"},
        {"matiere": "⚗️ Physique-Chimie", "competence": "Pratiquer une démarche expérimentale et mesurer une tension", "code_pastille": "++", "niveau": "🟢+ Maîtrise très satisfaisante"},
        {"matiere": "📚 Français", "competence": "Comprendre, interpréter et rédiger un texte argumenté", "code_pastille": "+", "niveau": "🟢 Maîtrise satisfaisante"},
        {"matiere": "🌍 Histoire-Géographie", "competence": "Se repérer dans le temps et analyser un document historique", "code_pastille": "++", "niveau": "🟢+ Maîtrise très satisfaisante"},
        {"matiere": "🇬🇧 Anglais", "competence": "Comprendre un message oral et s'exprimer en continu", "code_pastille": "+", "niveau": "🟢 Maîtrise satisfaisante"},
    ]

def _extraire_donnees_client_pronote(client):
    """Extrait séparément les vraies notes chiffrées et les pastilles de compétences sans approximation."""
    periode = client.current_period
    notes_importees = {}
    for note in periode.grades:
        mat = _normaliser_matiere(note.subject.name)
        try:
            val_20 = round((float(note.grade.replace(",", ".")) / float(note.out_of.replace(",", "."))) * 20.0, 2)
            coef = float(str(note.coefficient).replace(",", ".")) if note.coefficient else 1.0
            notes_importees.setdefault(mat, {"coef": 3, "notes": []})
            notes_importees[mat]["notes"].append({
                "note": val_20,
                "coef": coef,
                "date": note.date.strftime("%d/%m") if getattr(note, "date", None) else datetime.now().strftime("%d/%m"),
            })
        except Exception:
            continue

    competences_importees = []
    try:
        for eval_comp in periode.evaluations:
            mat = _normaliser_matiere(eval_comp.subject.name)
            for acq in eval_comp.acquisitions:
                code_p, lib_p = _traduire_niveau_competence(acq.level)
                competences_importees.append({
                    "matiere": mat,
                    "competence": acq.name,
                    "code_pastille": code_p,
                    "niveau": lib_p,
                })
    except Exception:
        pass

    jours_fr = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    edt_importe = {j: [] for j in jours_fr}
    lundi = datetime.now() - timedelta(days=datetime.now().weekday())
    vendredi = lundi + timedelta(days=4)
    for c in client.lessons(lundi.date(), vendredi.date()):
        idx_j = c.start.weekday()
        if 0 <= idx_j < 5:
            mat = _normaliser_matiere(c.subject.name)
            edt_importe[jours_fr[idx_j]].append({
                "heure": f"{c.start.strftime('%Hh%M')} - {c.end.strftime('%Hh%M')}",
                "matiere": mat,
                "salle": c.classroom or "Salle",
                "theme": getattr(c, "content", None) or "Séance de cours",
            })

    return notes_importees, edt_importe, competences_importees

def connecter_ent_direct_papillon(nom_ent: str, identifiant: str, mot_de_passe: str):
    """Connecte l'élève via son ENT façon Papillon et importe notes et/ou compétences exactes."""
    try:
        import pronotepy
        from pronotepy import ent as pronote_ent
    except ImportError:
        return (
            False,
            "La bibliothèque `pronotepy` n'est pas installée sur ce PC (`pip install pronotepy`). Utilise « ⚡ Tester démo ENT » en attendant.",
            None,
            None,
            None,
        )

    cfg = CATALOGUE_ENT_PAPILLON.get(nom_ent)
    if not cfg:
        return False, "ENT non reconnu.", None, None, None

    ent_code = cfg["ent_func"]
    cible_url = cfg["url_pronote"]

    try:
        if ent_code == "qrcode":
            qr_data = json.loads(identifiant.strip())
            client = pronotepy.Client.qrcode_login(qr_data, mot_de_passe.strip(), uuid="AcconoteApp")
        elif ent_code == "direct":
            client = pronotepy.Client("https://index-education.net", username=identifiant.strip(), password=mot_de_passe)
        else:
            fonction_ent = getattr(pronote_ent, ent_code, None)
            if fonction_ent is not None:
                client = pronotepy.Client(cible_url, username=identifiant.strip(), password=mot_de_passe, ent=fonction_ent)
            else:
                client = pronotepy.Client(cible_url, username=identifiant.strip(), password=mot_de_passe)

        if not client.logged_in:
            return False, "Connexion ENT refusée. Vérifie ton ENT, ton identifiant et ton mot de passe.", None, None, None

        notes_p, edt_p, comp_p = _extraire_donnees_client_pronote(client)
        return True, f"Connecté à {nom_ent} ! Données importées avec exactitude.", notes_p, edt_p, comp_p
    except Exception as exc:
        return False, f"Erreur ENT ({nom_ent}) : {exc}", None, None, None

def simuler_import_pronote():
    """Simule un import combinant notes chiffrées et pastilles de compétences Pronote."""
    notes_demo = {
        "📐 Mathématiques": {"coef": 4, "notes": [{"note": 16.5, "coef": 2.0, "date": "07/12"}, {"note": 17.5, "coef": 3.0, "date": "16/12"}]},
        "⚗️ Physique-Chimie": {"coef": 3, "notes": [{"note": 16.5, "coef": 2.0, "date": "10/12"}, {"note": 17.0, "coef": 1.0, "date": "18/12"}]},
        "📚 Français": {"coef": 4, "notes": [{"note": 15.0, "coef": 2.0, "date": "12/12"}]},
    }
    return notes_demo, generer_edt_exemple(), generer_competences_exemple()

def simuler_import_competences_seules():
    """Simule un élève évalué uniquement par pastilles de compétences Pronote (zéro note sur 20)."""
    return {}, generer_edt_exemple(), generer_competences_exemple()
