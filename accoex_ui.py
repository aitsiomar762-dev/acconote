import time
import html
import streamlit as st
import streamlit.components.v1 as components

from exercices_db import (
    THEMES,
    NIVEAUX,
    MENTORS,
    get_matieres_pour_niveau,
    get_chapitres,
    get_exercices,
    get_fiche_chapitre,
    get_svg_figure,
)
from acconote_bridge import formater_note_fr, synchroniser_progres_accoex
from stripe_billing import (
    est_utilisateur_premium,
    afficher_boutique_acconote_plus,
    afficher_bandeau_conversion_doux,
)

THEMES_ACCOEX = {
    "Indigo Royal (Figma)": {"bg": "linear-gradient(-45deg, #1E1B4B, #311068, #4C1D95, #1E3A8A)"},
    **THEMES,
}

def _afficher_portail_transition_plein_ecran(duree=2.2):
    placeholder = st.empty()
    portail_html = (
        '<div id="acco-portal-overlay" style="position:fixed;inset:0;z-index:999999;background:radial-gradient(circle at 50% 42%, #3B1D8C 0%, #1E1B4B 55%, #0F0D2E 100%);'
        'display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:34px 20px 0 20px;overflow:hidden;font-family:sans-serif;color:#FFFFFF;">'
        '<div style="background:rgba(30,27,75,0.85);border:1.5px solid rgba(167,139,250,0.55);border-radius:999px;padding:8px 20px;'
        'display:flex;align-items:center;gap:10px;box-shadow:0 0 24px rgba(124,58,237,0.45);animation:floatBadge 2.4s ease-in-out infinite;z-index:3;">'
        '<span style="font-size:18px;">🎓</span><span style="font-weight:800;font-size:15px;">Acconote</span>'
        '<span style="color:#38BDF8;font-weight:900;font-size:16px;">➔</span>'
        '<span style="font-size:18px;">🚀</span><span style="font-weight:800;font-size:15px;">AccoEx</span></div>'
        '<div style="position:relative;width:250px;height:250px;display:flex;align-items:center;justify-content:center;z-index:2;">'
        '<svg viewBox="0 0 260 260" width="250" height="250" style="overflow:visible;">'
        '<defs>'
        '<linearGradient id="ringCyan" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#818CF8"/></linearGradient>'
        '<linearGradient id="ringGold" x1="100%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stop-color="#FBBF24"/><stop offset="100%" stop-color="#F97316"/></linearGradient>'
        '</defs>'
        '<g style="transform-origin:130px 130px;animation:spinCw 6s linear infinite;"><ellipse cx="130" cy="130" rx="102" ry="92" fill="none" stroke="url(#ringCyan)" stroke-width="4"/></g>'
        '<g style="transform-origin:130px 130px;animation:spinCcw 4.5s linear infinite;"><ellipse cx="130" cy="130" rx="90" ry="100" fill="none" stroke="url(#ringGold)" stroke-width="3.5" stroke-dasharray="140 45"/></g>'
        '<g style="animation:floatCap 2.2s ease-in-out infinite;"><polygon points="92,102 128,116 92,130 56,116" fill="#FFFFFF"/><path d="M 70 123 L 70 137 Q 92 146, 114 137 L 114 123" fill="#CBD5E1"/></g>'
        '<g style="animation:floatRocket 1.8s ease-in-out infinite;"><g transform="translate(172, 86) rotate(42)"><path d="M 0 -28 C 14 -12, 14 12, 10 22 L -10 22 C -14 12, -14 -12, 0 -28 Z" fill="#F8FAFC"/><circle cx="0" cy="3" r="6" fill="#38BDF8"/><polygon points="-6,22 0,36 6,22" fill="#FDE047"/></g></g>'
        '</svg></div>'
        '<div style="text-align:center;width:100%;max-width:360px;z-index:3;margin-bottom:28px;">'
        '<div style="font-size:23px;font-weight:800;margin-bottom:8px;">Préparation de ton parcours...</div>'
        '<div style="font-size:13px;color:#38BDF8;font-weight:600;margin-bottom:16px;">Synchronisation de ta moyenne et de tes défis</div>'
        '<div style="height:14px;background:rgba(15,23,42,0.75);border:1.5px solid rgba(167,139,250,0.5);border-radius:999px;padding:2px;overflow:hidden;">'
        '<div style="height:100%;width:100%;background:linear-gradient(90deg,#7C3AED,#F97316,#FBBF24);border-radius:999px;animation:fillBar 2s ease-out forwards;"></div>'
        '</div></div>'
        '<style>@keyframes spinCw{to{transform:rotate(360deg);}}@keyframes spinCcw{to{transform:rotate(-360deg);}}@keyframes floatBadge{0%,100%{transform:translateY(0);}50%{transform:translateY(-6px);}}@keyframes floatCap{0%,100%{transform:translateY(0);}50%{transform:translateY(-8px);}}@keyframes floatRocket{0%,100%{transform:translate(0,0);}50%{transform:translate(5px,-7px);}}@keyframes fillBar{0%{width:15%;}100%{width:100%;}}</style></div>'
    )
    placeholder.markdown(portail_html, unsafe_allow_html=True)
    time.sleep(duree)
    placeholder.empty()

def _generer_scene_parcours_svg(noeud_actif: int, noeuds_valides: list, is_plus: bool) -> str:
    etapes_coords = [
        (180, 445, "1 • Bases"),
        (275, 370, "2 • Méthode"),
        (135, 290, "3 • Application 👑"),
        (255, 210, "4 • Problème 👑"),
        (150, 130, "5 • Défi 👑"),
        (205, 58, "6 • Trophée 👑"),
    ]
    path_d = "M 180 445 C 240 420, 295 395, 275 370 C 255 345, 115 320, 135 290 C 155 260, 275 235, 255 210 C 235 185, 130 160, 150 130 C 170 100, 205 85, 205 58"
    ax, ay = etapes_coords[noeud_actif][0], etapes_coords[noeud_actif][1]

    pierres_svg = ""
    avatar_svg = ""

    for idx, (cx, cy, label) in enumerate(etapes_coords):
        verrou_plus = (idx >= 2 and not is_plus)
        valide = (idx in noeuds_valides) and not verrou_plus
        actif = (idx == noeud_actif) and not verrou_plus
        is_trophy = (idx == 5)

        if verrou_plus:
            top_col, side_col, stroke_col = "#311068", "#1E1B4B", "#FBBF24"
            symbole = "👑"
        elif is_trophy and not valide and not actif:
            top_col, side_col, stroke_col = "#F59E0B", "#B45309", "#FDE68A"
            symbole = "🏆"
        elif valide:
            top_col, side_col, stroke_col = "#10B981", "#047857", "#A7F3D0"
            symbole = "★"
        elif actif:
            top_col, side_col, stroke_col = "#38BDF8", "#0284C7", "#E0F2FE"
            symbole = "▶"
        else:
            top_col, side_col, stroke_col = "#475569", "#1E293B", "#64748B"
            symbole = "🔒"

        halo = f'<ellipse cx="{cx}" cy="{cy}" rx="48" ry="26" fill="rgba(56,189,248,0.32)" class="pulse-halo"/>' if actif else ""
        rx_lbl = cx + 38 if cx < 210 else cx - 128
        tx_lbl = cx + 83 if cx < 210 else cx - 83

        pierres_svg += (
            f'<g>'
            f'<ellipse cx="{cx}" cy="{cy + 13}" rx="38" ry="17" fill="rgba(0,0,0,0.45)"/>'
            f'{halo}'
            f'<ellipse cx="{cx}" cy="{cy + 7}" rx="33" ry="16" fill="{side_col}"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="33" ry="16" fill="{top_col}" stroke="{stroke_col}" stroke-width="2.5"/>'
            f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" fill="#FFFFFF" font-size="15" font-weight="900" font-family="sans-serif">{symbole}</text>'
            f'<rect x="{rx_lbl}" y="{cy - 10}" width="90" height="20" rx="10" fill="rgba(15,23,42,0.85)" stroke="rgba(255,255,255,0.25)"/>'
            f'<text x="{tx_lbl}" y="{cy + 3}" text-anchor="middle" fill="#F8FAFC" font-size="9.5" font-weight="700" font-family="sans-serif">{label}</text>'
            f'</g>'
        )

        if actif:
            avatar_svg = (
                f'<g transform="translate({cx}, {cy - 44})" class="student-bounce">'
                f'<rect x="-13" y="14" width="26" height="22" rx="9" fill="#2563EB" stroke="#FFFFFF" stroke-width="2"/>'
                f'<rect x="-17" y="16" width="6" height="16" rx="3" fill="#F59E0B"/>'
                f'<circle cx="0" cy="2" r="13" fill="#FDE68A" stroke="#FFFFFF" stroke-width="2"/>'
                f'<path d="M -13 0 C -13 -13, 13 -13, 13 0 C 8 -5, -8 -5, -13 0 Z" fill="#1E1B4B"/>'
                f'<circle cx="-4" cy="2" r="1.7" fill="#0F172A"/>'
                f'<circle cx="4" cy="2" r="1.7" fill="#0F172A"/>'
                f'<path d="M -3 6 Q 0 9, 3 6" fill="none" stroke="#0F172A" stroke-width="1.6" stroke-linecap="round"/>'
                f'</g>'
            )

    svg_scene = (
        f'<svg viewBox="0 0 410 495" width="100%" style="max-height:450px; display:block; margin:auto;">'
        f'<defs>'
        f'<filter id="goldGlow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<marker id="goldArrowHead" viewBox="0 0 12 12" refX="6" refY="6" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 1 1 L 11 6 L 1 11 L 3.5 6 Z" fill="#FBBF24" stroke="#FEF08A" stroke-width="1"/></marker>'
        f'</defs>'
        f'<path d="{path_d}" fill="none" stroke="rgba(251,191,36,0.26)" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="{path_d}" fill="none" stroke="#FBBF24" stroke-width="4.5" stroke-dasharray="10,7" stroke-linecap="round" marker-end="url(#goldArrowHead)" filter="url(#goldGlow)" class="gold-flow-path"/>'
        f'{pierres_svg}{avatar_svg}'
        f'<style>'
        f'.gold-flow-path {{ animation: dashAdvance 1.6s linear infinite; }}'
        f'@keyframes dashAdvance {{ from {{ stroke-dashoffset: 34; }} to {{ stroke-dashoffset: 0; }} }}'
        f'.student-bounce {{ animation: hop 1.6s ease-in-out infinite; }}'
        f'@keyframes hop {{ 0%, 100% {{ transform: translate({ax}px, {ay - 44}px); }} 50% {{ transform: translate({ax}px, {ay - 54}px); }} }}'
        f'.pulse-halo {{ animation: haloAnim 1.8s ease-in-out infinite; }}'
        f'@keyframes haloAnim {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 0.95; }} }}'
        f'</style></svg>'
    )
    return svg_scene

def afficher_module_accoex(profil: dict, moy_affichee: float):
    if st.session_state.get("jouer_transition_accoex"):
        st.session_state["jouer_transition_accoex"] = False
        _afficher_portail_transition_plein_ecran(duree=2.2)

    is_plus = est_utilisateur_premium(profil)
    matieres_dispo = get_matieres_pour_niveau(st.session_state["accoex_niveau"])
    if st.session_state["accoex_matiere"] not in matieres_dispo:
        st.session_state["accoex_matiere"] = matieres_dispo[0]

    # En mode gratuit, limiter l'étape active à 0 ou 1 (les étapes 3 à 6 sont réservées à Acconote+)
    if not is_plus and st.session_state["accoex_noeud_actuel"] > 1:
        st.session_state["accoex_noeud_actuel"] = 1

    theme_cfg = THEMES_ACCOEX.get(st.session_state["accoex_theme"], THEMES_ACCOEX["Indigo Royal (Figma)"])
    mentor_cfg = MENTORS.get(st.session_state["accoex_matiere"], list(MENTORS.values())[0])
    note_visee_str = formater_note_fr(float(profil.get("objectif", 17.5)))
    moyenne_gen_str = formater_note_fr(float(moy_affichee))

    symboles_matiere = mentor_cfg.get("formules", ["π", "√", "Δ"]) + [mentor_cfg["vie_icone"], "✨", "🎓"]
    positions_float = [
        ("6%", "12s", "0s", "1.4rem"), ("16%", "17s", "2s", "1.8rem"),
        ("28%", "14s", "4s", "1.2rem"), ("41%", "19s", "1s", "1.6rem"),
        ("54%", "13s", "3s", "1.3rem"), ("66%", "18s", "5s", "1.7rem"),
        ("77%", "15s", "1.5s", "1.4rem"), ("86%", "20s", "3.5s", "1.9rem"),
    ]
    float_items_html = "".join(
        f'<div class="voltige-sym" style="left:{lp}; animation-duration:{ds}; animation-delay:{dl}; font-size:{fs};">'
        f'{html.escape(symboles_matiere[idx_f % len(symboles_matiere)], quote=False)}</div>'
        for idx_f, (lp, ds, dl, fs) in enumerate(positions_float)
    )

    css_accoex = (
        '<style>'
        f'html, body, [data-testid="stAppViewContainer"] {{ background: {theme_cfg["bg"]} !important; background-size: 350% 350% !important; animation: gradientWave 14s ease infinite; color: #ffffff; }}'
        '[data-testid="stHeader"] { background: transparent !important; }'
        '.block-container { max-width: 505px !important; padding-top: 0.85rem !important; padding-bottom: 4rem !important; position: relative; z-index: 2; }'
        '@keyframes gradientWave { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }'
        '.floating-sky { position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }'
        f'.voltige-sym {{ position: absolute; font-weight: 700; color: rgba(255, 255, 255, 0.24); text-shadow: 0 0 12px {mentor_cfg["couleur"]}; animation: voltigeFloat linear infinite; user-select: none; }}'
        '@keyframes voltigeFloat { 0% { transform: translateY(106vh) translateX(0px) rotate(-12deg) scale(0.8); opacity: 0; } 15% { opacity: 0.85; } 50% { transform: translateY(50vh) translateX(18px) rotate(14deg) scale(1.08); } 85% { opacity: 0.8; } 100% { transform: translateY(-14vh) translateX(-14px) rotate(-10deg) scale(0.9); opacity: 0; } }'
        '.glass-hud { background: rgba(15, 23, 42, 0.68); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.22); border-radius: 20px; padding: 10px 14px; margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between; gap: 8px; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32); }'
        '.hud-rulers { background: rgba(30, 41, 59, 0.85); border: 1px solid rgba(56, 189, 248, 0.45); border-radius: 999px; padding: 4px 10px; font-size: 0.88rem; letter-spacing: 1px; }'
        '.hud-gold-pill { background: linear-gradient(135deg, #FBBF24, #D97706); color: #1E1B4B; border: 1.5px solid #FEF3C7; border-radius: 999px; padding: 4px 11px; font-weight: 800; font-size: 0.75rem; }'
        '.mentor-aura-banner { position: relative; overflow: hidden; background: linear-gradient(135deg, rgba(15, 23, 42, 0.86), rgba(30, 27, 75, 0.88)); backdrop-filter: blur(14px); border: 1.5px solid rgba(255, 255, 255, 0.25); border-radius: 22px; padding: 13px 16px; margin: 8px 0 12px 0; display: flex; align-items: center; gap: 14px; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35); }'
        f'.mentor-aura-ring {{ position: relative; width: 66px; height: 66px; border-radius: 50%; background: radial-gradient(circle at 35% 30%, {mentor_cfg["couleur"]}, #0F172A 78%); border: 2.5px solid #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 2.05rem; flex-shrink: 0; animation: auraPulse 2.6s ease-in-out infinite; }}'
        f'.mentor-aura-ring::before {{ content: ""; position: absolute; inset: -8px; border-radius: 50%; border: 2px dashed {mentor_cfg["couleur"]}; opacity: 0.75; animation: spinAura 9s linear infinite; }}'
        f'@keyframes auraPulse {{ 0%, 100% {{ transform: scale(1); box-shadow: 0 0 16px {mentor_cfg["couleur"]}, 0 0 30px {mentor_cfg["couleur"]}; }} 50% {{ transform: scale(1.06); box-shadow: 0 0 24px #FFFFFF, 0 0 44px {mentor_cfg["couleur"]}; }} }}'
        '@keyframes spinAura { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }'
        '.chapter-pill-card { background: rgba(30, 27, 75, 0.72); backdrop-filter: blur(12px); border: 1px solid rgba(196, 181, 253, 0.3); border-radius: 18px; padding: 11px 15px; margin: 4px 0 8px 0; display: flex; align-items: center; justify-content: space-between; }'
        '.exo-sheet { background: #ffffff; color: #0f172a; border-radius: 22px; overflow: hidden; box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38); margin-bottom: 14px; }'
        '.exo-sheet-head { background: linear-gradient(90deg, #311068, #5B21B6); color: #ffffff; padding: 10px 16px; font-size: 0.85rem; font-weight: 700; display: flex; justify-content: space-between; align-items: center; }'
        '.exo-sheet-body { padding: 16px 18px; }'
        '.rappel-box { background: #F5F3FF; border-left: 4px solid #7C3AED; border-radius: 12px; padding: 10px 12px; font-size: 0.84rem; color: #2E1065; }'
        'div.stButton > button { background: linear-gradient(180deg, #312E81, #1E1B4B) !important; color: #FFFFFF !important; border: 1.5px solid #818CF8 !important; border-radius: 15px !important; font-weight: 800 !important; box-shadow: 0 4px 0 #0F172A !important; }'
        'div.stButton > button:hover { background: linear-gradient(180deg, #4338CA, #312E81) !important; border-color: #C7D2FE !important; }'
        'div.stButton > button[kind="primary"] { background: linear-gradient(180deg, #38BDF8, #0284C7) !important; color: #FFFFFF !important; border: 1.5px solid #BAE6FD !important; box-shadow: 0 5px 0 #0369A1 !important; }'
        'div.stButton > button p { color: #FFFFFF !important; }'
        '.xp-glass-footer { background: rgba(15, 23, 42, 0.76); backdrop-filter: blur(14px); border: 1px solid rgba(255, 255, 255, 0.22); border-radius: 18px; padding: 11px 14px; margin-top: 12px; }'
        '.xp-bar-outer { background: rgba(255, 255, 255, 0.14); border-radius: 999px; height: 11px; margin-top: 6px; overflow: hidden; }'
        '.xp-bar-inner { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #38BDF8, #A855F7, #FBBF24); }'
        'label[data-testid="stWidgetLabel"] p { color: #E9D5FF !important; font-weight: 700 !important; font-size: 0.76rem !important; }'
        '</style>'
        f'<div class="floating-sky">{float_items_html}</div>'
    )
    st.markdown(css_accoex, unsafe_allow_html=True)

    vies_str = "∞ 👑" if is_plus else (
        f"{mentor_cfg['vie_icone'] * st.session_state['accoex_vies']}"
        f"{'🖤' * (st.session_state['accoex_vies_max'] - st.session_state['accoex_vies'])}"
    )

    hud_html = (
        '<div class="glass-hud">'
        '<div style="display:flex; align-items:center; gap:8px; font-weight:800; font-size:1.1rem;">'
        '<span style="background:#ffffff; color:#1E1B4B; border-radius:9px; padding:2px 6px; font-size:0.95rem;">🎓</span>'
        '<span>AccoEx</span></div>'
        f'<div class="hud-rulers">{vies_str}</div>'
        f'<div class="hud-gold-pill">Objectif : {note_visee_str}</div>'
        '</div>'
    )
    st.markdown(hud_html, unsafe_allow_html=True)

    themes_dispo = list(THEMES_ACCOEX.keys()) if is_plus else list(THEMES_ACCOEX.keys())[:2]
    if st.session_state["accoex_theme"] not in themes_dispo:
        st.session_state["accoex_theme"] = themes_dispo[0]

    c_s1, c_s2, c_s3 = st.columns([1, 1, 1.4])
    with c_s1:
        th = st.selectbox("🎨 Thème", themes_dispo, index=themes_dispo.index(st.session_state["accoex_theme"]))
        if th != st.session_state["accoex_theme"]:
            st.session_state["accoex_theme"] = th
            st.rerun()

    with c_s2:
        niv = st.selectbox("🏫 Classe", NIVEAUX, index=NIVEAUX.index(st.session_state["accoex_niveau"]))
        if niv != st.session_state["accoex_niveau"]:
            st.session_state["accoex_niveau"] = niv
            st.session_state["accoex_chapitre"] = None
            st.session_state["accoex_noeud_actuel"] = 0
            st.session_state["accoex_noeuds_valides"] = []
            st.session_state["accoex_index_ex"] = 0
            st.session_state["reponse_validee"] = False
            st.rerun()

    matieres_dispo = get_matieres_pour_niveau(st.session_state["accoex_niveau"])
    if st.session_state["accoex_matiere"] not in matieres_dispo:
        st.session_state["accoex_matiere"] = matieres_dispo[0]

    with c_s3:
        mat = st.selectbox("📚 Matière", matieres_dispo, index=matieres_dispo.index(st.session_state["accoex_matiere"]))
        if mat != st.session_state["accoex_matiere"]:
            st.session_state["accoex_matiere"] = mat
            st.session_state["accoex_chapitre"] = None
            st.session_state["accoex_noeud_actuel"] = 0
            st.session_state["accoex_noeuds_valides"] = []
            st.session_state["accoex_index_ex"] = 0
            st.session_state["reponse_validee"] = False
            st.rerun()

    chapitres_dispo = get_chapitres(st.session_state["accoex_niveau"], st.session_state["accoex_matiere"])
    if st.session_state["accoex_chapitre"] not in chapitres_dispo:
        st.session_state["accoex_chapitre"] = chapitres_dispo[0]

    chap = st.selectbox("📖 Chapitre", chapitres_dispo, index=chapitres_dispo.index(st.session_state["accoex_chapitre"]))
    if chap != st.session_state["accoex_chapitre"]:
        st.session_state["accoex_chapitre"] = chap
        st.session_state["accoex_noeud_actuel"] = 0
        st.session_state["accoex_noeuds_valides"] = []
        st.session_state["accoex_index_ex"] = 0
        st.session_state["reponse_validee"] = False
        st.rerun()

    mentor_cfg = MENTORS[st.session_state["accoex_matiere"]]

    mentor_html = (
        '<div class="mentor-aura-banner">'
        f'<div class="mentor-aura-ring">{mentor_cfg["vie_icone"]}</div>'
        '<div style="flex:1;">'
        '<div style="display:flex; align-items:center; justify-content:space-between; gap:6px;">'
        f'<span style="font-weight:800; font-size:0.98rem; color:#FDE047;">{html.escape(mentor_cfg["nom"], quote=False)}</span>'
        '<span style="background:rgba(255,255,255,0.12); padding:2px 8px; border-radius:999px; font-size:0.68rem; color:#E0E7FF;">Mentor actif</span>'
        '</div>'
        f'<div style="font-style:italic; font-size:0.82rem; color:#F8FAFC; margin:3px 0;">{html.escape(mentor_cfg["citation"], quote=False)}</div>'
        f'<div style="font-size:0.75rem; color:#CBD5E1; line-height:1.3;">💡 {html.escape(mentor_cfg["conseil"], quote=False)}</div>'
        '</div></div>'
    )
    st.markdown(mentor_html, unsafe_allow_html=True)

    # Rappel pédagogique honnête et bienveillant sur le rôle des exercices
    st.markdown(
        '<div style="background:rgba(30,27,75,0.82);border:1.5px solid #FBBF24;border-radius:16px;padding:10px 14px;margin-bottom:10px;font-size:12px;color:#FEF3C7;line-height:1.4;">'
        '📚 <b>Bon à savoir :</b> Ces exercices sont conçus pour entraîner tes connaissances de base. Ils ne suffisent pas encore à eux seuls pour préparer une évaluation complète — nous enrichissons régulièrement AccoEx avec de nouveaux chapitres et exercices pour le rendre toujours plus complet !'
        '</div>',
        unsafe_allow_html=True,
    )

    if st.session_state["show_pub_modal"] and not is_plus:
        st.warning("💔 Plus de vies ! Patiente 5s ou active tes 7 jours gratuits Acconote+.")
        components.html(
            '<div style="background:#0f172a; color:white; padding:12px; border-radius:14px; text-align:center; font-family:sans-serif; border:1px solid #f59e0b;">'
            '<span style="font-size:14px; font-weight:bold;">⏳ Recharge gratuite dans : <span id="t5" style="color:#fbbf24; font-size:18px;">5s</span></span></div>'
            '<script>let s=5;const el=document.getElementById("t5");const iv=setInterval(()=>{s--;if(s<=0){clearInterval(iv);el.innerText="✅ Prêt !";el.style.color="#4ade80";}else{el.innerText=s+"s";}},1000);</script>',
            height=60,
        )
        cp1, cp2 = st.columns(2)
        with cp1:
            if st.button("💖 Recharger 5 vies", use_container_width=True):
                st.session_state["accoex_vies"] = 5
                st.session_state["show_pub_modal"] = False
                st.rerun()
        with cp2:
            if st.button("🎁 Essai 7j (Vies ∞)", type="primary", use_container_width=True):
                st.session_state["ouvrir_boutique_accoex"] = True
                st.rerun()

    if st.session_state["accoex_ecran"] == "parcours":
        noeud_act = min(5 if is_plus else 1, max(0, st.session_state["accoex_noeud_actuel"]))
        nb_ok = len([n for n in st.session_state["accoex_noeuds_valides"] if is_plus or n < 2])
        total_etapes_visibles = "6/6 ★" if is_plus else f"{nb_ok}/2 (Avant-goût)"

        chap_card = (
            '<div class="chapter-pill-card"><div>'
            f'<div style="font-size:0.72rem; color:#C4B5FD; font-weight:800; text-transform:uppercase;">{html.escape(st.session_state["accoex_niveau"], quote=False)} • Chapitre actif</div>'
            f'<div style="font-size:1.0rem; font-weight:800; color:#FFFFFF; margin-top:2px;">{html.escape(st.session_state["accoex_chapitre"], quote=False)}</div>'
            f'</div><div style="background:rgba(255,255,255,0.14); padding:5px 11px; border-radius:12px; font-weight:800; font-size:0.8rem;">{total_etapes_visibles}</div></div>'
        )
        st.markdown(chap_card, unsafe_allow_html=True)
        st.markdown(_generer_scene_parcours_svg(noeud_act, st.session_state["accoex_noeuds_valides"], is_plus), unsafe_allow_html=True)

        if not is_plus:
            afficher_bandeau_conversion_doux(
                "Mode Avant-goût : les étapes 1 et 2 sont offertes ! Débloque les étapes 3 à 6 (Problèmes, Défis & Trophée 🏆) avec tes 7 jours gratuits Acconote+.",
                cle_unique="carte_avant_gout",
            )

        if st.button(f"▶ Commencer l'étape {noeud_act + 1}/{'6' if is_plus else '2'}", type="primary", use_container_width=True):
            if st.session_state["accoex_vies"] <= 0 and not is_plus:
                st.session_state["show_pub_modal"] = True
                st.rerun()
            st.session_state["accoex_index_ex"] = (noeud_act * 3) % (20 if is_plus else 6)
            st.session_state["reponse_validee"] = False
            st.session_state["reponse_choisie"] = None
            st.session_state["afficher_indice"] = False
            st.session_state["accoex_ecran"] = "exercice"
            st.rerun()

        fiche = get_fiche_chapitre(
            st.session_state["accoex_niveau"],
            st.session_state["accoex_matiere"],
            st.session_state["accoex_chapitre"],
        )
        with st.expander("📘 Fiche de cours express & Compétences", expanded=False):
            st.markdown(f"**🎯 Compétences :** {fiche['competences']}")
            if is_plus:
                st.markdown(f"**📖 Méthode complète :** {fiche['lecon']}")
            else:
                st.markdown(f"**📖 Aperçu méthode :** {fiche['lecon'][:95]}...")
                st.caption("👑 Débloque la fiche méthode complète avec l'essai gratuit 7 jours Acconote+.")

    else:
        exercices = get_exercices(
            st.session_state["accoex_niveau"],
            st.session_state["accoex_matiere"],
            st.session_state["accoex_chapitre"],
        )
        max_ex_dispo = len(exercices) if is_plus else min(6, len(exercices))
        idx_ex = st.session_state["accoex_index_ex"] % max_ex_dispo
        exo = exercices[idx_ex]
        noeud_act = min(5 if is_plus else 1, max(0, st.session_state["accoex_noeud_actuel"]))

        c_nav1, c_nav2 = st.columns([1.3, 2.7])
        with c_nav1:
            if st.button("⬅️ Carte", use_container_width=True):
                st.session_state["accoex_ecran"] = "parcours"
                st.session_state["reponse_validee"] = False
                st.session_state["afficher_indice"] = False
                st.rerun()
        with c_nav2:
            st.markdown(
                f'<div style="text-align:right; padding-top:8px; font-weight:700; font-size:0.85rem; color:#E9D5FF;">Étape {noeud_act + 1}/{"6" if is_plus else "2"} • Question {idx_ex + 1}/{max_ex_dispo}</div>',
                unsafe_allow_html=True,
            )

        svg_code = exo.get("svg") or get_svg_figure(st.session_state["accoex_matiere"], st.session_state["accoex_chapitre"])
        rappel_txt = html.escape(exo.get("rappel", "Applique la méthode du cours."), quote=False)
        question_txt = html.escape(exo.get("question", ""), quote=False)
        svg_block = f'<div style="margin:10px 0; background:#f8fafc; border-radius:12px; padding:8px; border:1px solid #e2e8f0;">{svg_code}</div>' if svg_code.strip() else ""

        exo_card_html = (
            '<div class="exo-sheet"><div class="exo-sheet-head">'
            f'<span>{mentor_cfg["vie_icone"]} {html.escape(st.session_state["accoex_chapitre"], quote=False)}</span>'
            f'<span style="background:rgba(255,255,255,0.18); padding:2px 10px; border-radius:999px; font-size:0.75rem;">{html.escape(exo.get("difficulte", "Progressif"), quote=False)}</span>'
            '</div><div class="exo-sheet-body">'
            f'<div style="font-size:1.02rem; font-weight:800; color:#0f172a; line-height:1.45; margin-bottom:10px;">{question_txt}</div>'
            f'{svg_block}<div class="rappel-box"><b>📌 Rappel :</b> {rappel_txt}</div>'
            '</div></div>'
        )
        st.markdown(exo_card_html, unsafe_allow_html=True)

        if st.button("💡 Indice méthodologique", use_container_width=True):
            st.session_state["afficher_indice"] = not st.session_state["afficher_indice"]
            st.rerun()

        if st.session_state["afficher_indice"]:
            if is_plus:
                st.info(f"🔎 {exo.get('indice', 'Relis le rappel ci-dessus.')}")
            else:
                st.info("👑 Les indices méthodologiques pas-à-pas sont inclus dans **Acconote+** (7 jours gratuits).")

        options = exo.get("options", [])
        while len(options) < 4:
            options.append(f"Option {len(options) + 1}")

        lettres = ["A", "B", "C", "D"]
        for row in range(2):
            cols = st.columns(2)
            for col_i in range(2):
                idx_opt = row * 2 + col_i
                opt_val = options[idx_opt]
                with cols[col_i]:
                    if st.button(
                        f"{lettres[idx_opt]}. {opt_val}",
                        key=f"rep_{idx_ex}_{idx_opt}",
                        use_container_width=True,
                        disabled=st.session_state["reponse_validee"],
                    ):
                        st.session_state["reponse_choisie"] = opt_val
                        st.session_state["reponse_validee"] = True
                        bonne = exo.get("bonne", "")
                        if opt_val.strip() == bonne.strip():
                            st.session_state["est_correct"] = True
                            st.session_state["accoex_xp"] += 50
                            if noeud_act not in st.session_state["accoex_noeuds_valides"]:
                                st.session_state["accoex_noeuds_valides"].append(noeud_act)
                            max_noeud = 5 if is_plus else 1
                            if st.session_state["accoex_noeud_actuel"] < max_noeud:
                                st.session_state["accoex_noeud_actuel"] += 1
                            chap_ok = (
                                f"{st.session_state['accoex_niveau']} - {st.session_state['accoex_chapitre']}"
                                if len(st.session_state["accoex_noeuds_valides"]) >= 6
                                else None
                            )
                            synchroniser_progres_accoex(st.session_state["accoex_xp"], chap_ok)
                        else:
                            st.session_state["est_correct"] = False
                            if not is_plus:
                                st.session_state["accoex_vies"] = max(0, st.session_state["accoex_vies"] - 1)
                                if st.session_state["accoex_vies"] == 0:
                                    st.session_state["show_pub_modal"] = True
                        st.rerun()

        if st.session_state["reponse_validee"]:
            if st.session_state["est_correct"]:
                st.success("🎉 Bravo ! Bonne réponse (+50 XP) !")
            else:
                st.error(f"❌ La bonne réponse était : **{exo.get('bonne')}**")

            if is_plus:
                st.info(f"📘 **Correction détaillée :** {exo.get('explication', '')}")
            else:
                st.caption("👑 Passe à Acconote+ (7j gratuits) pour afficher l'explication complète étape par étape.")

            c_n1, c_n2 = st.columns(2)
            with c_n1:
                if st.button("🗺️ Retour à la carte", type="primary", use_container_width=True):
                    st.session_state["accoex_ecran"] = "parcours"
                    st.session_state["reponse_validee"] = False
                    st.session_state["afficher_indice"] = False
                    st.rerun()
            with c_n2:
                if st.button("➡️ Question suivante", use_container_width=True):
                    if st.session_state["accoex_vies"] <= 0 and not is_plus:
                        st.session_state["show_pub_modal"] = True
                        st.rerun()
                    st.session_state["accoex_index_ex"] = (st.session_state["accoex_index_ex"] + 1) % max_ex_dispo
                    st.session_state["reponse_validee"] = False
                    st.session_state["reponse_choisie"] = None
                    st.session_state["afficher_indice"] = False
                    st.rerun()

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    ct1, ct2 = st.columns(2)
    with ct1:
        label_calc = "🧮 Calculatrice" if is_plus else "🧮 Calculatrice 👑"
        if st.button(label_calc, use_container_width=True):
            if is_plus:
                st.session_state["outil_ouvert"] = None if st.session_state["outil_ouvert"] == "calc" else "calc"
                st.rerun()
            else:
                st.session_state["ouvrir_boutique_accoex"] = True
                st.rerun()
    with ct2:
        if st.button("✍️ Brouillon (Gratuit)", use_container_width=True):
            st.session_state["outil_ouvert"] = None if st.session_state["outil_ouvert"] == "brouillon" else "brouillon"
            st.rerun()

    if st.session_state["outil_ouvert"] == "calc" and is_plus:
        calc_html = (
            '<div style="background:#0f172a; padding:12px; border-radius:16px; border:1px solid #38bdf8; max-width:320px; margin:auto; font-family:sans-serif;">'
            '<input id="cdisp" type="text" readonly value="0" style="width:100%; box-sizing:border-box; padding:8px; font-size:19px; text-align:right; border-radius:10px; border:none; background:#1e293b; color:#38bdf8; font-weight:bold; margin-bottom:8px;"/>'
            '<div style="display:grid; grid-template-columns:repeat(4,1fr); gap:5px;">'
            '<button onclick="af(\'Math.sin(\')" style="padding:7px; border-radius:8px; background:#334155; color:white; border:none;">sin</button>'
            '<button onclick="af(\'Math.cos(\')" style="padding:7px; border-radius:8px; background:#334155; color:white; border:none;">cos</button>'
            '<button onclick="af(\'Math.sqrt(\')" style="padding:7px; border-radius:8px; background:#334155; color:white; border:none;">√</button>'
            '<button onclick="cl()" style="padding:7px; border-radius:8px; background:#dc2626; color:white; border:none; font-weight:bold;">C</button>'
            '<button onclick="af(\'7\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">7</button>'
            '<button onclick="af(\'8\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">8</button>'
            '<button onclick="af(\'9\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">9</button>'
            '<button onclick="af(\'/\')" style="padding:7px; border-radius:8px; background:#2563eb; color:white; border:none;">÷</button>'
            '<button onclick="af(\'4\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">4</button>'
            '<button onclick="af(\'5\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">5</button>'
            '<button onclick="af(\'6\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">6</button>'
            '<button onclick="af(\'*\')" style="padding:7px; border-radius:8px; background:#2563eb; color:white; border:none;">×</button>'
            '<button onclick="af(\'1\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">1</button>'
            '<button onclick="af(\'2\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">2</button>'
            '<button onclick="af(\'3\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">3</button>'
            '<button onclick="af(\'-\')" style="padding:7px; border-radius:8px; background:#2563eb; color:white; border:none;">−</button>'
            '<button onclick="af(\'0\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">0</button>'
            '<button onclick="af(\'.\')" style="padding:7px; border-radius:8px; background:#1e293b; color:white; border:none;">.</button>'
            '<button onclick="af(\')\')" style="padding:7px; border-radius:8px; background:#334155; color:white; border:none;">)</button>'
            '<button onclick="eq()" style="padding:7px; border-radius:8px; background:#16a34a; color:white; border:none; font-weight:bold;">=</button>'
            '</div></div>'
            '<script>let ex="";const d=document.getElementById("cdisp");function af(v){ex+=v;d.value=ex;}function cl(){ex="";d.value="0";}function eq(){if(!/^[0-9+\\-*/().Mathsincoqrt\\s]+$/.test(ex)){d.value="Erreur";ex="";return;}try{const r=Function(\'"use strict";return (\'+ex+\')\')();d.value=Number.isFinite(r)?Math.round(r*1e8)/1e8:"Erreur";ex=String(d.value);}catch(e){d.value="Erreur";ex="";}}</script>'
        )
        components.html(calc_html, height=245)

    elif st.session_state["outil_ouvert"] == "brouillon":
        pad_html = (
            '<div style="background:#ffffff; padding:8px; border-radius:16px; border:1.5px solid #38bdf8; font-family:sans-serif;">'
            '<div style="display:flex; justify-content:space-between; margin-bottom:6px;"><span style="font-weight:bold; color:#0f172a; font-size:12px;">✍️ Brouillon</span>'
            '<div><button onclick="sc(\'#0f172a\')" style="background:#0f172a; color:white; border:none; border-radius:5px; padding:3px 7px;">Noir</button> '
            '<button onclick="sc(\'#2563eb\')" style="background:#2563eb; color:white; border:none; border-radius:5px; padding:3px 7px;">Bleu</button> '
            '<button onclick="sc(\'#dc2626\')" style="background:#dc2626; color:white; border:none; border-radius:5px; padding:3px 7px;">Rouge</button> '
            '<button onclick="cp()" style="background:#e2e8f0; color:#0f172a; border:none; border-radius:5px; padding:3px 7px; font-weight:bold;">Effacer</button></div></div>'
            '<canvas id="pad" width="480" height="170" style="width:100%; height:170px; background:#f8fafc; border:1px dashed #94a3b8; border-radius:10px; touch-action:none;"></canvas></div>'
            '<script>const c=document.getElementById("pad"),ctx=c.getContext("2d");let dr=false;ctx.lineWidth=2.5;ctx.lineCap="round";function sc(col){ctx.strokeStyle=col;}function cp(){ctx.clearRect(0,0,c.width,c.height);}function gp(e){const r=c.getBoundingClientRect();return{x:(e.clientX-r.left)*(c.width/r.width),y:(e.clientY-r.top)*(c.height/r.height)};}c.addEventListener("pointerdown",e=>{dr=true;const p=gp(e);ctx.beginPath();ctx.moveTo(p.x,p.y);});c.addEventListener("pointermove",e=>{if(!dr)return;const p=gp(e);ctx.lineTo(p.x,p.y);ctx.stroke();});window.addEventListener("pointerup",()=>dr=false);</script>'
        )
        components.html(pad_html, height=225)

    xp_val = st.session_state["accoex_xp"]
    niv_xp = (xp_val // 1000) + 12
    xp_mod = xp_val % 1000
    pct_xp = int((xp_mod / 1000) * 100)

    xp_footer = (
        '<div class="xp-glass-footer">'
        '<div style="display:flex; justify-content:space-between; font-size:0.82rem; font-weight:700;">'
        f'<span>Niveau {niv_xp} • {xp_mod}/1000 XP</span>'
        f'<span style="color:#FBBF24;">Moyenne Acconote : {moyenne_gen_str}</span></div>'
        f'<div class="xp-bar-outer"><div class="xp-bar-inner" style="width:{pct_xp}%;"></div></div></div>'
    )
    st.markdown(xp_footer, unsafe_allow_html=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    if st.button("🎁 Essayer Acconote+ gratuitement (7 jours)" if not is_plus else "👑 Gérer mon abonnement Acconote+", use_container_width=True):
        st.session_state["ouvrir_boutique_accoex"] = not st.session_state.get("ouvrir_boutique_accoex", False)
        st.rerun()

    if st.session_state.get("ouvrir_boutique_accoex"):
        afficher_boutique_acconote_plus(profil, mode_ecran_connexion=False)
