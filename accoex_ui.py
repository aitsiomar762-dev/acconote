import time
import html
import streamlit as st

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
from stripe_billing import est_utilisateur_premium
from publicite_sponsor import afficher_banniere_pub_non_ciblee, afficher_recharge_vies_sponsorisee

THEMES_ACCOEX = {
    "Indigo Royal (Figma)": {"bg": "linear-gradient(-45deg, #1E1B4B, #311068, #4C1D95, #1E3A8A)"},
    **THEMES,
}

def _afficher_portail_transition_plein_ecran(duree=1.1):
    placeholder = st.empty()
    portail_html = (
        '<div style="background:radial-gradient(circle at 50% 45%,#1E293B 0%,#0F172A 100%);'
        'border:1.5px solid rgba(255,255,255,0.2);border-radius:26px;padding:44px 24px;margin:16px auto;'
        'max-width:460px;text-align:center;color:#FFFFFF;box-shadow:0 20px 45px rgba(2,6,23,0.7);font-family:sans-serif;">'
        '<div style="position:relative;height:90px;display:flex;align-items:center;justify-content:center;margin-bottom:18px;">'
        '<div class="neon-cap" style="position:absolute;font-size:56px;filter:drop-shadow(0 0 16px rgba(255,255,255,0.85));">🎓</div>'
        '<div class="neon-rocket" style="position:absolute;font-size:56px;filter:drop-shadow(0 0 18px rgba(251,191,36,0.9));">🚀</div>'
        '</div>'
        '<div style="height:8px;max-width:260px;margin:0 auto;background:rgba(255,255,255,0.12);'
        'border:1.5px solid rgba(255,255,255,0.65);border-radius:999px;padding:1px;overflow:hidden;">'
        '<div style="height:100%;background:linear-gradient(90deg,#FFFFFF,#FDE047);border-radius:999px;animation:neonBarFill 1.05s ease-out forwards;"></div>'
        '</div>'
        '<style>'
        '@keyframes neonBarFill{0%{width:10%;}100%{width:100%;}}'
        '@keyframes capFade{0%,35%{opacity:1;transform:scale(1);}55%,100%{opacity:0;transform:scale(0.8);}}'
        '@keyframes rocketIn{0%,40%{opacity:0;transform:translateY(10px) scale(0.85);}65%,100%{opacity:1;transform:translateY(0) scale(1.05);}}'
        '.neon-cap{animation:capFade 1.05s ease-in-out forwards;}'
        '.neon-rocket{animation:rocketIn 1.05s ease-out forwards;}'
        '</style></div>'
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
        f'<svg viewBox="0 0 410 495" width="100%" style="max-height:430px; display:block; margin:auto;">'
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
def afficher_module_accoex(profil: dict, moy_affichee: float = 15.85, is_plus_override: bool | None = None):
    if st.session_state.get("jouer_transition_accoex"):
        st.session_state["jouer_transition_accoex"] = False
        _afficher_portail_transition_plein_ecran(duree=1.1)

    is_plus = is_plus_override if is_plus_override is not None else est_utilisateur_premium(profil)
    matieres_dispo = get_matieres_pour_niveau(st.session_state["accoex_niveau"])
    if st.session_state["accoex_matiere"] not in matieres_dispo:
        st.session_state["accoex_matiere"] = matieres_dispo[0]

    if not is_plus and st.session_state["accoex_noeud_actuel"] > 1:
        st.session_state["accoex_noeud_actuel"] = 1

    theme_cfg = THEMES_ACCOEX.get(st.session_state["accoex_theme"], THEMES_ACCOEX["Indigo Royal (Figma)"])
    mentor_cfg = MENTORS.get(st.session_state["accoex_matiere"], list(MENTORS.values())[0])
    note_visee_str = formater_note_fr(float(profil.get("objectif", 17.5)))

    symboles_matiere = mentor_cfg.get("formules", ["π", "√", "Δ"]) + ["✨", "🎓"]
    positions_float = [
        ("8%", "13s", "0s", "1.3rem"), ("24%", "17s", "2s", "1.6rem"),
        ("45%", "15s", "4s", "1.2rem"), ("68%", "19s", "1s", "1.5rem"),
        ("85%", "16s", "3s", "1.4rem"),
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
        '.block-container { max-width: 505px !important; padding-top: 0.75rem !important; padding-bottom: 6.2rem !important; position: relative; z-index: 2; }'
        '@keyframes gradientWave { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }'
        '.floating-sky { position: fixed; inset: 0; pointer-events: none !important; z-index: -1 !important; overflow: hidden; }'
        f'.voltige-sym {{ position: absolute; font-weight: 700; color: rgba(255, 255, 255, 0.22); text-shadow: 0 0 10px {mentor_cfg["couleur"]}; animation: voltigeFloat linear infinite; user-select: none; }}'
        '@keyframes voltigeFloat { 0% { transform: translateY(106vh) rotate(-10deg); opacity: 0; } 20% { opacity: 0.75; } 80% { opacity: 0.7; } 100% { transform: translateY(-14vh) rotate(10deg); opacity: 0; } }'
        '.glass-hud { background: rgba(15, 23, 42, 0.68); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.22); border-radius: 20px; padding: 10px 14px; margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }'
        '.hud-rulers { background: rgba(30, 41, 59, 0.85); border: 1px solid rgba(56, 189, 248, 0.45); border-radius: 999px; padding: 4px 10px; font-size: 0.85rem; }'
        '.hud-gold-pill { background: linear-gradient(135deg, #FBBF24, #D97706); color: #1E1B4B; border-radius: 999px; padding: 4px 11px; font-weight: 800; font-size: 0.75rem; }'
        '.chapter-pill-card { background: rgba(30, 27, 75, 0.72); backdrop-filter: blur(12px); border: 1px solid rgba(196, 181, 253, 0.3); border-radius: 18px; padding: 11px 15px; margin: 4px 0 8px 0; display: flex; align-items: center; justify-content: space-between; }'
        '.exo-sheet { background: #ffffff; color: #0f172a; border-radius: 22px; overflow: hidden; box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38); margin-bottom: 14px; }'
        '.exo-sheet-head { background: linear-gradient(90deg, #311068, #5B21B6); color: #ffffff; padding: 10px 16px; font-size: 0.85rem; font-weight: 700; display: flex; justify-content: space-between; align-items: center; }'
        '.exo-sheet-body { padding: 16px 18px; }'
        '.rappel-box { background: #F5F3FF; border-left: 4px solid #7C3AED; border-radius: 12px; padding: 10px 12px; font-size: 0.84rem; color: #2E1065; }'
        'div.stButton > button { background: linear-gradient(180deg, #312E81, #1E1B4B) !important; color: #FFFFFF !important; border: 1.5px solid #818CF8 !important; border-radius: 15px !important; font-weight: 800 !important; box-shadow: 0 4px 0 #0F172A !important; }'
        'div.stButton > button[kind="primary"] { background: linear-gradient(180deg, #38BDF8, #0284C7) !important; color: #FFFFFF !important; border: 1.5px solid #BAE6FD !important; box-shadow: 0 5px 0 #0369A1 !important; }'
        'label[data-testid="stWidgetLabel"] p { color: #E9D5FF !important; font-weight: 700 !important; font-size: 0.76rem !important; }'
        '</style>'
        f'<div class="floating-sky">{float_items_html}</div>'
    )
    st.markdown(css_accoex, unsafe_allow_html=True)

    vies_str = "∞ 👑" if is_plus else (
        f"{'💙' * st.session_state['accoex_vies']}"
        f"{'🖤' * (st.session_state['accoex_vies_max'] - st.session_state['accoex_vies'])}"
    )

    hud_html = (
        '<div class="glass-hud">'
        '<div style="display:flex; align-items:center; gap:8px; font-weight:800; font-size:1.05rem;">'
        '<span>🚀 AccoEx</span></div>'
        f'<div class="hud-rulers">{vies_str}</div>'
        f'<div class="hud-gold-pill">🎯 {note_visee_str}</div>'
        '</div>'
    )
    st.markdown(hud_html, unsafe_allow_html=True)

    c_s1, c_s2 = st.columns([1, 1.5])
    with c_s1:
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

    with c_s2:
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
        '<div style="background:linear-gradient(135deg,rgba(15,23,42,0.88),rgba(30,27,75,0.9));'
        'border:1.5px solid rgba(255,255,255,0.24);border-radius:20px;padding:12px 15px;margin:8px 0 12px 0;'
        'display:flex;align-items:center;gap:12px;box-shadow:0 8px 22px rgba(0,0,0,0.3);">'
        f'<div style="width:54px;height:54px;border-radius:50%;background:radial-gradient(circle at 35% 30%,{mentor_cfg["couleur"]},#0F172A 80%);'
        f'border:2px solid #FFFFFF;display:flex;align-items:center;justify-content:center;font-size:1.7rem;flex-shrink:0;">{mentor_cfg["vie_icone"]}</div>'
        '<div style="flex:1;">'
        f'<div style="font-weight:800;font-size:0.95rem;color:#FDE047;">{html.escape(mentor_cfg["nom"], quote=False)}</div>'
        f'<div style="font-style:italic;font-size:0.8rem;color:#F8FAFC;margin:2px 0;">« {html.escape(mentor_cfg["citation"], quote=False)} »</div>'
        f'<div style="font-size:0.74rem;color:#CBD5E1;">💡 {html.escape(mentor_cfg["conseil"], quote=False)}</div>'
        '</div></div>'
    )
    st.markdown(mentor_html, unsafe_allow_html=True)

    if st.session_state["show_pub_modal"] and not is_plus:
        afficher_recharge_vies_sponsorisee(is_plus)
    exercices_chap = get_exercices(
        st.session_state["accoex_niveau"],
        st.session_state["accoex_matiere"],
        st.session_state["accoex_chapitre"],
    )

    if st.session_state["accoex_ecran"] == "parcours":
        noeud_act = min(5 if is_plus else 1, max(0, st.session_state["accoex_noeud_actuel"]))
        nb_ok = len([n for n in st.session_state["accoex_noeuds_valides"] if is_plus or n < 2])
        total_etapes_visibles = "6/6 ★" if is_plus else f"{nb_ok}/2"

        chap_card = (
            '<div class="chapter-pill-card"><div>'
            f'<div style="font-size:0.72rem; color:#C4B5FD; font-weight:800;">{html.escape(st.session_state["accoex_niveau"], quote=False)} • Parcours 3D</div>'
            f'<div style="font-size:1.0rem; font-weight:800; color:#FFFFFF; margin-top:2px;">{html.escape(st.session_state["accoex_chapitre"], quote=False)}</div>'
            f'</div><div style="background:rgba(255,255,255,0.14); padding:5px 11px; border-radius:12px; font-weight:800; font-size:0.8rem;">{total_etapes_visibles}</div></div>'
        )
        st.markdown(chap_card, unsafe_allow_html=True)
        st.markdown(_generer_scene_parcours_svg(noeud_act, st.session_state["accoex_noeuds_valides"], is_plus), unsafe_allow_html=True)

        if st.button(f"▶ Commencer l'étape {noeud_act + 1}/{'6' if is_plus else '2'}", type="primary", use_container_width=True):
            if st.session_state["accoex_vies"] <= 0 and not is_plus:
                st.session_state["show_pub_modal"] = True
                st.rerun()
            st.session_state["accoex_index_ex"] = noeud_act
            st.session_state["reponse_validee"] = False
            st.session_state["reponse_choisie"] = None
            st.session_state["afficher_indice"] = False
            st.session_state["accoex_ecran"] = "exercice"
            st.rerun()

        if not is_plus:
            if st.button("🔒 Plus d'exercices (étapes 3 à 6) ? Découvrez Acconote+ 👑  ›", use_container_width=True):
                st.session_state["onglet_mobile"] = "Plus"
                st.rerun()

        fiche = get_fiche_chapitre(
            st.session_state["accoex_niveau"],
            st.session_state["accoex_matiere"],
            st.session_state["accoex_chapitre"],
        )
        with st.expander("📘 Fiche de cours express", expanded=False):
            st.markdown(f"**🎯 Compétences :** {fiche['competences']}")
            if is_plus:
                st.markdown(f"**📖 Méthode complète :** {fiche['lecon']}")
            else:
                st.markdown(f"**📖 Aperçu :** {fiche['lecon'][:95]}...")
                st.caption("Fiche méthode complète incluse dans Acconote+ 👑.")

        afficher_banniere_pub_non_ciblee(is_plus, emplacement="accoex")

    else:
        max_ex_dispo = len(exercices_chap) if is_plus else min(2, len(exercices_chap))
        idx_ex = st.session_state["accoex_index_ex"] % max_ex_dispo
        exo = exercices_chap[idx_ex]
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
                f'<div style="text-align:right; padding-top:8px; font-weight:700; font-size:0.85rem; color:#E9D5FF;">Étape {noeud_act + 1}/{"6" if is_plus else "2"}</div>',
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
            f'<div style="font-size:1.05rem; font-weight:800; color:#0f172a; line-height:1.45; margin-bottom:10px;">{question_txt}</div>'
            f'{svg_block}<div class="rappel-box"><b>📌 Rappel :</b> {rappel_txt}</div>'
            '</div></div>'
        )
        st.markdown(exo_card_html, unsafe_allow_html=True)

        lettres = ["A", "B", "C", "D"]
        options = exo.get("options", [])
        for idx_opt, opt_txt in enumerate(options):
            est_sel = (st.session_state["reponse_choisie"] == idx_opt)
            lettre = lettres[idx_opt] if idx_opt < len(lettres) else "•"
            prefixe = "✅ " if est_sel else f"{lettre}  •  "
            if st.button(f"{prefixe}{opt_txt}", key=f"opt_ex_{idx_ex}_{idx_opt}", type="primary" if est_sel else "secondary", use_container_width=True):
                if not st.session_state["reponse_validee"]:
                    st.session_state["reponse_choisie"] = idx_opt
                    st.rerun()

        if not st.session_state["reponse_validee"]:
            if st.button("Valider  ›", type="primary", use_container_width=True):
                if st.session_state["reponse_choisie"] is None:
                    st.warning("Choisis une réponse avant de valider.")
                else:
                    bonne_rep = options[st.session_state["reponse_choisie"]] == exo.get("reponse")
                    st.session_state["reponse_validee"] = True
                    st.session_state["est_correct"] = bonne_rep
                    if bonne_rep:
                        st.session_state["accoex_xp"] += 25
                        if noeud_act not in st.session_state["accoex_noeuds_valides"]:
                            st.session_state["accoex_noeuds_valides"].append(noeud_act)
                        synchroniser_progres_accoex(st.session_state["accoex_xp"])
                    elif not is_plus:
                        st.session_state["accoex_vies"] = max(0, st.session_state["accoex_vies"] - 1)
                    st.rerun()
        else:
            if st.session_state["est_correct"]:
                st.success(f"🎉 Bravo ! +25 XP — {exo.get('explication', 'Excellente réponse !')}")
            else:
                if is_plus:
                    st.error(f"❌ Bonne réponse : **{exo.get('reponse')}**. {exo.get('explication', '')}")
                else:
                    st.error(f"❌ Bonne réponse : **{exo.get('reponse')}**. (Explication détaillée dans Acconote+ 👑)")

            if st.button("Étape suivante  ›", type="primary", use_container_width=True):
                max_noeud = 5 if is_plus else 1
                if noeud_act < max_noeud:
                    st.session_state["accoex_noeud_actuel"] = noeud_act + 1
                st.session_state["accoex_ecran"] = "parcours"
                st.session_state["reponse_validee"] = False
                st.session_state["reponse_choisie"] = None
                st.session_state["afficher_indice"] = False
                st.rerun()
