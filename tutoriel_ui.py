import json
import html
import streamlit as st
import streamlit.components.v1 as components

ETAPES_TUTORIEL = [
    {
        "onglet_cible": "Accueil",
        "col_index": 0,
        "couleur": "#7C3AED",
        "titre": "Bienvenue sur Acconote !",
        "texte": (
            "Ici, suis ta moyenne générale en temps réel, visualise ta courbe fléchée qui monte "
            "et lance AccoEx pour t'entraîner et gagner des XP !"
        ),
        "icone_svg": (
            '<polygon points="32,14 54,23 32,32 10,23" fill="#C4B5FD" stroke="#FFFFFF" stroke-width="1.5"/>'
            '<path d="M 18 27 L 18 36 Q 32 42, 46 36 L 46 27" fill="#6D28D9"/>'
            '<polygon points="32,4 34,10 40,10 35,14 37,20 32,16 27,20 29,14 24,10 30,10" fill="#FBBF24"/>'
        ),
    },
    {
        "onglet_cible": "Accueil",
        "col_index": 0,
        "couleur": "#F97316",
        "titre": "Case 1 • Accueil & Objectif",
        "texte": (
            "La case Accueil compare ta moyenne à ton objectif personnel et repère automatiquement "
            "ta matière la plus fragile pour te guider."
        ),
        "icone_svg": (
            '<path d="M 14 30 L 32 14 L 50 30 L 45 30 L 45 46 L 19 46 L 19 30 Z" fill="#FDBA74" stroke="#FFFFFF" stroke-width="1.5"/>'
            '<rect x="28" y="34" width="8" height="12" rx="2" fill="#9A3412"/>'
        ),
    },
    {
        "onglet_cible": "Planning",
        "col_index": 1,
        "couleur": "#2563EB",
        "titre": "Case 2 • Planning & Orientation",
        "texte": (
            "La case Planning te donne ta priorité de révision de la semaine et vérifie si tes notes "
            "correspondent aux critères de l'établissement ou de la filière que tu vises."
        ),
        "icone_svg": (
            '<rect x="15" y="16" width="34" height="30" rx="6" fill="#93C5FD" stroke="#FFFFFF" stroke-width="1.5"/>'
            '<rect x="15" y="16" width="34" height="9" rx="4" fill="#1D4ED8"/>'
            '<circle cx="25" cy="34" r="3" fill="#FFFFFF"/><circle cx="39" cy="34" r="3" fill="#FBBF24"/>'
        ),
    },
    {
        "onglet_cible": "Notes",
        "col_index": 2,
        "couleur": "#10B981",
        "titre": "Case 3 • Cahier de Notes (+25 XP)",
        "texte": (
            "Dans la case Notes, ajoute chaque contrôle avec son coefficient. "
            "Ta moyenne se recalcule aussitôt et tu gagnes +25 XP à chaque note enregistrée !"
        ),
        "icone_svg": (
            '<rect x="17" y="13" width="30" height="38" rx="5" fill="#6EE7B7" stroke="#FFFFFF" stroke-width="1.5"/>'
            '<line x1="23" y1="23" x2="41" y2="23" stroke="#065F46" stroke-width="2.5" stroke-linecap="round"/>'
            '<line x1="23" y1="31" x2="41" y2="31" stroke="#065F46" stroke-width="2.5" stroke-linecap="round"/>'
            '<line x1="23" y1="39" x2="34" y2="39" stroke="#065F46" stroke-width="2.5" stroke-linecap="round"/>'
        ),
    },
    {
        "onglet_cible": "AccoEx",
        "col_index": 3,
        "couleur": "#38BDF8",
        "titre": "Case 4 • Parcours AccoEx 3D",
        "texte": (
            "La case AccoEx transforme tes chapitres en parcours interactif. Avance de pierre en pierre "
            "jusqu'au trophée avec l'aide du mentor, d'un brouillon et d'une calculatrice."
        ),
        "icone_svg": (
            '<g transform="translate(32,32) rotate(35)">'
            '<path d="M 0 -18 C 9 -8, 9 8, 6 14 L -6 14 C -9 8, -9 -8, 0 -18 Z" fill="#FFFFFF"/>'
            '<polygon points="-6,6 -13,15 -6,12" fill="#F97316"/><polygon points="6,6 13,15 6,12" fill="#F97316"/>'
            '<circle cx="0" cy="0" r="4" fill="#38BDF8"/><polygon points="-4,14 0,23 4,14" fill="#FBBF24"/>'
            '</g>'
        ),
    },
    {
        "onglet_cible": "Profil",
        "col_index": 4,
        "couleur": "#F59E0B",
        "titre": "Case 5 • Profil & Sauvegarde",
        "texte": (
            "Enfin, la case Profil te permet de personnaliser ton avatar, d'ajuster ton objectif "
            "et de télécharger ta sauvegarde (.json) à tout moment. Bonne réussite !"
        ),
        "icone_svg": (
            '<circle cx="32" cy="24" r="8" fill="#FDE68A" stroke="#FFFFFF" stroke-width="1.5"/>'
            '<path d="M 17 46 C 17 36, 47 36, 47 46" fill="#F59E0B" stroke="#FFFFFF" stroke-width="1.5"/>'
        ),
    },
]

def afficher_tutoriel_interactif(profil: dict):
    """Affiche la carte glassmorphism avec emblème 3D soudé en haut à gauche et texte progressif."""
    idx = max(0, min(len(ETAPES_TUTORIEL) - 1, st.session_state.get("tuto_etape", 0)))
    etape = ETAPES_TUTORIEL[idx]
    total = len(ETAPES_TUTORIEL)

    prenom = profil.get("prenom", "Élève")
    titre_perso = etape["titre"].replace("Bienvenue sur Acconote !", f"Bienvenue sur Acconote, {prenom} !")
    texte_js = json.dumps(etape["texte"])
    titre_safe = html.escape(titre_perso)
    couleur = etape["couleur"]
    cible_nom = html.escape(etape["onglet_cible"])

    # Calcul de la position horizontale de la flèche qui pointe vers la case ciblée en bas
    positions_pct = ["10%", "30%", "50%", "70%", "90%"]
    fleche_left = positions_pct[etape["col_index"]]

    dots_html = "".join(
        f'<span style="width:{"26px" if i == idx else "9px"};height:7px;border-radius:999px;'
        f'background:{"#38BDF8" if i == idx else ("#A78BFA" if i < idx else "rgba(255,255,255,0.24)")};'
        f'transition:all 0.3s;"></span>'
        for i in range(total)
    )

    carte_html = (
        '<!DOCTYPE html><html><head><meta charset="UTF-8"><style>'
        '*{box-sizing:border-box;margin:0;padding:0;font-family:sans-serif;}'
        'body{background:transparent;padding:24px 8px 6px 8px;overflow:visible;}'
        '.wrapper{position:relative;max-width:450px;margin:0 auto;}'
        # Emblème 3D soudé sur le coin supérieur gauche de la bulle
        '.emblem-badge{position:absolute;top:-22px;left:12px;width:68px;height:68px;z-index:10;'
        f'border-radius:20px;background:radial-gradient(circle at 30% 25%,{couleur},#1E1B4B 85%);'
        'border:2px solid rgba(255,255,255,0.85);display:flex;align-items:center;justify-content:center;'
        f'box-shadow:0 8px 24px {couleur},inset 0 0 14px rgba(255,255,255,0.35);'
        'animation:emblemFloat 2.4s ease-in-out infinite;}'
        '@keyframes emblemFloat{0%,100%{transform:translateY(0px) rotate(-3deg);}50%{transform:translateY(-5px) rotate(3deg);}}'
        # Carte glassmorphism bordure néon cyan/violette
        '.glass-card{position:relative;background:linear-gradient(145deg,rgba(30,27,75,0.92),rgba(49,16,104,0.88));'
        'backdrop-filter:blur(18px);border-radius:24px;padding:34px 20px 18px 20px;color:#FFFFFF;'
        'border:2px solid rgba(56,189,248,0.65);'
        'box-shadow:0 16px 36px rgba(15,23,42,0.55),inset 0 0 22px rgba(124,58,237,0.35);}'
        '.title{font-size:18px;font-weight:800;color:#FFFFFF;margin-bottom:8px;padding-left:62px;}'
        '.speech{font-size:14px;line-height:1.5;color:#F1F5F9;min-height:68px;margin-bottom:14px;}'
        '.cursor{display:inline-block;width:2.5px;height:16px;background:#38BDF8;margin-left:3px;vertical-align:middle;animation:blink 0.75s infinite;}'
        '@keyframes blink{0%,49%{opacity:1;}50%,100%{opacity:0;}}'
        '.dots-row{display:flex;justify-content:center;gap:6px;margin-bottom:10px;}'
        '.target-hint{display:flex;align-items:center;justify-content:center;gap:6px;font-size:11.5px;font-weight:800;color:#FDE047;'
        'background:rgba(15,23,42,0.55);border:1px solid rgba(251,191,36,0.45);border-radius:999px;padding:4px 12px;width:fit-content;margin:0 auto;}'
        f'.pointer-arrow{{position:relative;left:{fleche_left};transform:translateX(-50%);width:36px;height:28px;margin-top:4px;animation:bounceDown 1.1s ease-in-out infinite;}}'
        '@keyframes bounceDown{0%,100%{transform:translateX(-50%) translateY(0px);}50%{transform:translateX(-50%) translateY(6px);}}'
        '</style></head><body>'
        '<div class="wrapper">'
        '<div class="emblem-badge">'
        '<svg viewBox="0 0 64 64" width="58" height="58">'
        '<ellipse cx="32" cy="34" rx="27" ry="12" fill="none" stroke="#38BDF8" stroke-width="2" stroke-dasharray="32 10" transform="rotate(-18 32 34)"/>'
        f'{etape["icone_svg"]}'
        '</svg></div>'
        '<div class="glass-card">'
        f'<div class="title">{titre_safe}</div>'
        '<div class="speech"><span id="tuto-typed"></span><span class="cursor"></span></div>'
        f'<div class="dots-row">{dots_html}</div>'
        f'<div class="target-hint">🎯 Case mise en avant : {cible_nom} ({idx + 1}/{total})</div>'
        '</div>'
        '<div class="pointer-arrow">'
        '<svg viewBox="0 0 36 28" width="36" height="28">'
        '<path d="M 18 2 L 18 20 M 10 13 L 18 22 L 26 13" fill="none" stroke="#FBBF24" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg></div>'
        '</div>'
        '<script>'
        f'const txt = {texte_js};'
        'const el = document.getElementById("tuto-typed");'
        'let i = 0;'
        'function step() { if (i < txt.length) { el.textContent += txt.charAt(i); i++; setTimeout(step, 20); } }'
        'step();'
        '</script></body></html>'
    )

    components.html(carte_html, height=255, scrolling=False)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Passer", key="tuto_skip_btn", use_container_width=True):
            st.session_state["afficher_tutoriel"] = False
            st.session_state["tuto_etape"] = 0
            st.rerun()
    with c2:
        if idx < total - 1:
            if st.button("Suivant ➔", key="tuto_next_btn", type="primary", use_container_width=True):
                st.session_state["tuto_etape"] = idx + 1
                st.rerun()
        else:
            if st.button("C'est parti ! 🚀", key="tuto_finish_btn", type="primary", use_container_width=True):
                st.session_state["afficher_tutoriel"] = False
                st.session_state["tuto_etape"] = 0
                st.rerun()
