import random

try:
    from programme_6eme_manuel import PROGRAMME_6EME_COMPLET
except ImportError:
    PROGRAMME_6EME_COMPLET = {}

try:
    from programme_5eme_manuel import PROGRAMME_5EME_COMPLET
except ImportError:
    PROGRAMME_5EME_COMPLET = {}

try:
    from programme_4eme_manuel import PROGRAMME_4EME_COMPLET
except ImportError:
    PROGRAMME_4EME_COMPLET = {}

try:
    from programmes_3eme_lycee import PROGRAMME_3EME_COMPLET, PROGRAMME_LYCEE_SOCLE
except ImportError:
    PROGRAMME_3EME_COMPLET = {}
    PROGRAMME_LYCEE_SOCLE = {}

NIVEAUX = ["6ème", "5ème", "4ème", "3ème", "Seconde", "Première", "Terminale"]

THEMES = {
    "Nuit Étoilée": {"bg": "linear-gradient(-45deg, #0F172A, #1E293B, #312E81, #0F172A)"},
    "Aurore Boréale": {"bg": "linear-gradient(-45deg, #064E3B, #0F766E, #1D4ED8, #311068)"},
    "Coucher de Soleil": {"bg": "linear-gradient(-45deg, #7C2D12, #9A3412, #B45309, #4C1D95)"},
    "Océan Profond": {"bg": "linear-gradient(-45deg, #0C4A6E, #0369A1, #1E3A8A, #172554)"},
}

MENTORS = {
    "📐 Mathématiques": {
        "nom": "Prof. Euler",
        "vie_icone": "📐",
        "couleur": "#38BDF8",
        "formules": ["π", "√x", "a²+b²=c²", "Δ", "f'(x)"],
        "citation": "« En mathématiques, on ne comprend pas les choses, on s'y habitue. »",
        "conseil": "Pose toujours tes étapes de calcul sur le brouillon tactile avant de valider.",
    },
    "⚛️ Physique-Chimie": {
        "nom": "Dr. Curie",
        "vie_icone": "⚛️",
        "couleur": "#A855F7",
        "formules": ["U=R×I", "H₂O", "n=m/M", "P=m×g", "Ω"],
        "citation": "« Dans la vie, rien n'est à craindre, tout est à comprendre. »",
        "conseil": "Vérifie bien les unités (Volts, Newtons, Moles, Hertz) avant de répondre.",
    },
    "🪶 Français & Philosophie": {
        "nom": "Maître Hugo",
        "vie_icone": "🪶",
        "couleur": "#F59E0B",
        "formules": ["« »", "Métaphore", "Thèse", "Cogito", "Anaphore"],
        "citation": "« Les mots sont des passants mystérieux de l'âme. »",
        "conseil": "Repère d'abord la structure grammaticale et l'idée directrice du texte.",
    },
    "🏛️ Histoire-Géographie & EMC": {
        "nom": "Prof. Braudel",
        "vie_icone": "🏛️",
        "couleur": "#F97316",
        "formules": ["1789", "1918", "1945", "1958", "République"],
        "citation": "« Le présent s'éclaire toujours à la lumière du passé. »",
        "conseil": "Situe toujours l'événement dans le temps (date repère) et dans l'espace.",
    },
    "🧬 SVT": {
        "nom": "Dr. Pasteur",
        "vie_icone": "🧬",
        "couleur": "#10B981",
        "formules": ["ADN", "ARNm", "Allèle", "Neurone", "Cellule"],
        "citation": "« La science n'a pas de patrie, parce que le savoir est le patrimoine de l'humanité. »",
        "conseil": "Identifie bien le mécanisme biologique (cause ➔ conséquence).",
    },
    "🇬🇧 Anglais": {
        "nom": "Miss Austen",
        "vie_icone": "🇬🇧",
        "couleur": "#EC4899",
        "formules": ["BE", "HAVE GOT", "-ING", "Where?", "Hello!"],
        "citation": "« Practice makes progress every single day! »",
        "conseil": "Repère bien le sujet (I, he/she, they) avant de conjuguer le verbe.",
    },
}


def _get_catalogue_niveau(niveau: str) -> dict:
    """Retourne le dictionnaire de matières/chapitres du niveau demandé."""
    if niveau == "6ème" and PROGRAMME_6EME_COMPLET:
        return PROGRAMME_6EME_COMPLET
    if niveau == "5ème" and PROGRAMME_5EME_COMPLET:
        return PROGRAMME_5EME_COMPLET
    if niveau == "4ème" and PROGRAMME_4EME_COMPLET:
        return PROGRAMME_4EME_COMPLET
    if niveau == "3ème" and PROGRAMME_3EME_COMPLET:
        return PROGRAMME_3EME_COMPLET
    if niveau in ("Seconde", "Première", "Terminale") and PROGRAMME_LYCEE_SOCLE:
        return PROGRAMME_LYCEE_SOCLE
    return PROGRAMME_4EME_COMPLET or PROGRAMME_3EME_COMPLET


def get_matieres_pour_niveau(niveau: str) -> list:
    """Retourne la liste des matières disponibles pour un niveau."""
    catalogue = _get_catalogue_niveau(niveau)
    return list(catalogue.keys())


def get_chapitres(niveau: str, matiere: str) -> list:
    """Retourne la liste des chapitres pour un niveau et une matière donnés."""
    catalogue = _get_catalogue_niveau(niveau)
    if matiere in catalogue:
        return list(catalogue[matiere].keys())
    premiere_mat = next(iter(catalogue))
    return list(catalogue[premiere_mat].keys())


def get_fiche_chapitre(niveau: str, matiere: str, chapitre: str) -> dict:
    """Retourne les compétences et la leçon d'un chapitre."""
    catalogue = _get_catalogue_niveau(niveau)
    mat_data = catalogue.get(matiere, next(iter(catalogue.values())))
    chap_data = mat_data.get(chapitre, next(iter(mat_data.values())))
    return {
        "competences": chap_data.get("competences", "Maîtriser les notions fondamentales du chapitre."),
        "lecon": chap_data.get("lecon", "Relis attentivement les définitions et propriétés clés du cours."),
    }


def _completer_exercices_6_etapes(exercices_base: list, chapitre: str) -> list:
    """
    Garantit qu'un chapitre dispose d'au moins 6 exercices progressifs
    (pour alimenter les 6 étapes de la carte 3D AccoEx sans IndexError).
    """
    if not exercices_base:
        return [
            {
                "question": f"Question de révision sur : {chapitre}",
                "options": ["Réponse A", "Réponse B", "Réponse C", "Réponse D"],
                "bonne": "Réponse A",
                "rappel": "Applique la méthode du cours.",
                "indice": "Consulte la fiche de cours express en bas de la carte.",
                "explication": "C'est la propriété directe du cours.",
                "difficulte": "1 • Bases",
            }
        ] * 6

    etiquettes_etapes = [
        "1 • Bases",
        "2 • Méthode",
        "3 • Application",
        "4 • Problème",
        "5 • Défi",
        "6 • Trophée",
    ]

    resultat = []
    nb_base = len(exercices_base)

    for i in range(max(6, nb_base)):
        source = exercices_base[i % nb_base].copy()
        opts = list(source.get("options", []))
        rng = random.Random(f"{chapitre}_{i}")
        rng.shuffle(opts)
        source["options"] = opts

        if i >= nb_base:
            diff_label = etiquettes_etapes[min(i, 5)]
            source["difficulte"] = diff_label
            source["question"] = f"[Entraînement renforcé] {source['question']}"

        resultat.append(source)

    return resultat


def get_exercices(niveau: str, matiere: str, chapitre: str) -> list:
    """Retourne la liste des exercices (minimum 6) pour le chapitre sélectionné."""
    catalogue = _get_catalogue_niveau(niveau)
    mat_data = catalogue.get(matiere, next(iter(catalogue.values())))
    chap_data = mat_data.get(chapitre, next(iter(mat_data.values())))
    exos_bruts = chap_data.get("exercices", [])
    return _completer_exercices_6_etapes(exos_bruts, chapitre)


def get_svg_figure(matiere: str, chapitre: str) -> str:
    """Retourne un schéma pédagogique SVG adapté au chapitre (ou chaîne vide si non requis)."""
    chap_low = chapitre.lower()

    if "pythagore" in chap_low or "trigonométrie" in chap_low:
        return (
            '<svg viewBox="0 0 260 140" width="100%" style="max-height:130px;display:block;margin:auto;">'
            '<polygon points="45,115 45,30 185,115" fill="rgba(56,189,248,0.15)" stroke="#0284C7" stroke-width="2.5"/>'
            '<polyline points="45,101 59,101 59,115" fill="none" stroke="#EF4444" stroke-width="2"/>'
            '<text x="32" y="26" font-size="12" font-weight="bold" fill="#0F172A">B</text>'
            '<text x="32" y="124" font-size="12" font-weight="bold" fill="#0F172A">A</text>'
            '<text x="192" y="124" font-size="12" font-weight="bold" fill="#0F172A">C</text>'
            '<text x="122" y="65" font-size="11" font-weight="bold" fill="#0369A1">Hypoténuse (BC)</text>'
            '</svg>'
        )

    if "symétrie" in chap_low or "triangle" in chap_low or "parallélogramme" in chap_low:
        return (
            '<svg viewBox="0 0 260 130" width="100%" style="max-height:125px;display:block;margin:auto;">'
            '<polygon points="60,100 100,35 210,35 170,100" fill="rgba(16,185,129,0.15)" stroke="#059669" stroke-width="2.5"/>'
            '<line x1="60" y1="100" x2="210" y2="35" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="4,4"/>'
            '<line x1="100" y1="35" x2="170" y2="100" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="4,4"/>'
            '<circle cx="135" cy="67.5" r="3.5" fill="#EF4444"/>'
            '<text x="135" y="57" text-anchor="middle" font-size="10" font-weight="bold" fill="#0F172A">Centre O</text>'
            '</svg>'
        )

    if "périmètre" in chap_low or "aire" in chap_low:
        return (
            '<svg viewBox="0 0 260 120" width="100%" style="max-height:115px;display:block;margin:auto;">'
            '<rect x="55" y="25" width="150" height="65" fill="rgba(56,189,248,0.15)" stroke="#0284C7" stroke-width="2.5"/>'
            '<text x="130" y="18" text-anchor="middle" font-size="11" font-weight="bold" fill="#0F172A">Longueur (L)</text>'
            '<text x="225" y="60" text-anchor="middle" font-size="11" font-weight="bold" fill="#0F172A">largeur (l)</text>'
            '<text x="130" y="62" text-anchor="middle" font-size="11" font-weight="bold" fill="#0369A1">Aire = L × l</text>'
            '</svg>'
        )

    if "fonction" in chap_low or "vecteur" in chap_low or "dérivation" in chap_low:
        return (
            '<svg viewBox="0 0 260 130" width="100%" style="max-height:125px;display:block;margin:auto;">'
            '<line x1="30" y1="65" x2="230" y2="65" stroke="#64748B" stroke-width="1.5"/>'
            '<line x1="130" y1="15" x2="130" y2="115" stroke="#64748B" stroke-width="1.5"/>'
            '<path d="M 60 22 Q 130 115 200 22" fill="none" stroke="#7C3AED" stroke-width="2.5"/>'
            '<text x="222" y="58" font-size="10" font-weight="bold" fill="#334155">x</text>'
            '<text x="138" y="24" font-size="10" font-weight="bold" fill="#334155">y = f(x)</text>'
            '</svg>'
        )

    if "tension" in chap_low or "ohm" in chap_low or "puissance" in chap_low or "circuit" in chap_low:
        return (
            '<svg viewBox="0 0 260 110" width="100%" style="max-height:105px;display:block;margin:auto;">'
            '<rect x="35" y="25" width="190" height="60" rx="8" fill="none" stroke="#334155" stroke-width="2.5"/>'
            '<circle cx="35" cy="55" r="14" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>'
            '<text x="35" y="59" text-anchor="middle" font-size="12" font-weight="bold" fill="#92400E">G</text>'
            '<rect x="102" y="15" width="56" height="20" rx="4" fill="#EDE9FE" stroke="#7C3AED" stroke-width="2"/>'
            '<text x="130" y="29" text-anchor="middle" font-size="11" font-weight="bold" fill="#5B21B6">Dipôle</text>'
            '<text x="130" y="72" text-anchor="middle" font-size="11" font-weight="bold" fill="#0F172A">Boucle électrique</text>'
            '</svg>'
        )

    if "atome" in chap_low or "molécule" in chap_low:
        return (
            '<svg viewBox="0 0 260 105" width="100%" style="max-height:100px;display:block;margin:auto;">'
            '<circle cx="130" cy="48" r="22" fill="#EF4444" stroke="#991B1B" stroke-width="2"/>'
            '<text x="130" y="53" text-anchor="middle" font-size="13" font-weight="bold" fill="#FFFFFF">O</text>'
            '<circle cx="96" cy="70" r="14" fill="#F8FAFC" stroke="#475569" stroke-width="2"/>'
            '<text x="96" y="74" text-anchor="middle" font-size="11" font-weight="bold" fill="#0F172A">H</text>'
            '<circle cx="164" cy="70" r="14" fill="#F8FAFC" stroke="#475569" stroke-width="2"/>'
            '<text x="164" y="74" text-anchor="middle" font-size="11" font-weight="bold" fill="#0F172A">H</text>'
            '<text x="130" y="98" text-anchor="middle" font-size="10" font-weight="bold" fill="#475569">Modèle moléculaire H₂O</text>'
            '</svg>'
        )

    return ""
