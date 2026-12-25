import os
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
from acconote_bridge import (
    charger_donnees_acconote,
    formater_note_fr,
    synchroniser_progres_accoex,
)

st.set_page_config(
    page_title="AccoEx by Acconote",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed",
)
def _afficher_portail_transition_plein_ecran(duree=1.1):
    placeholder = st.empty()
    portail_html = (
        '<div style="background:linear-gradient(145deg,#1E1B4B 0%,#3B1D8C 55%,#1D4ED8 100%);'
        'border:2px solid #38BDF8;border-radius:26px;padding:34px 20px;margin:18px auto;max-width:460px;'
        'text-align:center;color:#FFFFFF;box-shadow:0 18px 40px rgba(15,23,42,0.55);font-family:sans-serif;">'
        '<div style="display:inline-flex;align-items:center;gap:10px;background:rgba(255,255,255,0.12);'
        'border:1px solid rgba(255,255,255,0.28);border-radius:999px;padding:6px 16px;font-size:13px;font-weight:800;margin-bottom:18px;">'
        '<span>🎓 Acconote</span><span style="color:#38BDF8;">➔</span><span>🚀 AccoEx</span></div>'
        '<div style="font-size:48px;margin:6px 0 12px 0;animation:accoPulseIcon 1s ease-in-out infinite;">🚀</div>'
        '<div style="font-size:20px;font-weight:900;margin-bottom:6px;">Ouverture de ton parcours 3D...</div>'
        '<div style="font-size:12.5px;color:#BAE6FD;margin-bottom:18px;">Synchronisation de ta classe, de ta moyenne et de tes défis</div>'
        '<div style="height:10px;background:rgba(15,23,42,0.65);border-radius:999px;overflow:hidden;border:1px solid rgba(167,139,250,0.4);">'
        '<div style="height:100%;width:100%;background:linear-gradient(90deg,#38BDF8,#A855F7,#FBBF24);border-radius:999px;animation:accoLoadSmooth 1.05s ease-out forwards;"></div>'
        '</div>'
        '<style>'
        '@keyframes accoPulseIcon{0%,100%{transform:scale(1);}50%{transform:scale(1.12);}}'
        '@keyframes accoLoadSmooth{0%{width:12%;}100%{width:100%;}}'
        '</style></div>'
    )
    placeholder.markdown(portail_html, unsafe_allow_html=True)
    time.sleep(duree)
    placeholder.empty()

init_state()

def render_html(raw_html: str):
    cleaned = "\n".join(line.lstrip() for line in raw_html.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

THEMES_ETENDUS = {
    "Indigo Royal (Figma)": {"bg": "linear-gradient(-45deg, #1E1B4B, #311068, #4C1D95, #1E3A8A)"},
    **THEMES,
}

theme_cfg = THEMES_ETENDUS.get(st.session_state["theme"], THEMES_ETENDUS["Indigo Royal (Figma)"])
matieres_dispo = get_matieres_pour_niveau(st.session_state["niveau"])
if st.session_state["matiere"] not in matieres_dispo:
    st.session_state["matiere"] = matieres_dispo[0]

mentor_cfg = MENTORS.get(st.session_state["matiere"], list(MENTORS.values())[0])
note_visee_str = formater_note_fr(float(donnees_acconote.get("note_visee", 17.5)))
moyenne_gen_str = formater_note_fr(float(donnees_acconote.get("moyenne_generale", 14.2)))

# Génération des 10 symboles flottants adaptés à la matière choisie
symboles_matiere = mentor_cfg.get("formules", ["π", "√", "Δ"]) + [mentor_cfg["vie_icone"], "✨", "🎓"]
positions_float = [
    ("6%", "12s", "0s", "1.4rem"),
    ("16%", "17s", "2s", "1.8rem"),
    ("28%", "14s", "4s", "1.2rem"),
    ("41%", "19s", "1s", "1.6rem"),
    ("54%", "13s", "3s", "1.3rem"),
    ("66%", "18s", "5s", "1.7rem"),
    ("77%", "15s", "1.5s", "1.4rem"),
    ("86%", "20s", "3.5s", "1.9rem"),
    ("92%", "16s", "0.5s", "1.25rem"),
    ("22%", "21s", "6s", "1.5rem"),
]
float_items_html = ""
for idx_f, (left_p, dur_s, del_s, f_size) in enumerate(positions_float):
    txt_sym = html.escape(symboles_matiere[idx_f % len(symboles_matiere)], quote=False)
    float_items_html += (
        f'<div class="voltige-sym" style="left:{left_p}; animation-duration:{dur_s}; '
        f'animation-delay:{del_s}; font-size:{f_size};">{txt_sym}</div>'
    )

# =====================================================================
# CSS GLOBAL : FOND ANIMÉ + SYMBOLES VOLTIGEANTS + AURA MENTOR
# =====================================================================
render_html(
    f"""
    <style>
    @import url('https://googleapis.com');

    html, body, [data-testid="stAppViewContainer"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        background: {theme_cfg["bg"]};
        background-size: 350% 350%;
        animation: gradientWave 14s ease infinite;
        color: #ffffff;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}

    .block-container {{
        max-width: 510px !important;
        padding-top: 0.85rem !important;
        padding-bottom: 3rem !important;
        position: relative;
        z-index: 2;
    }}

    @keyframes gradientWave {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}

    /* Symboles et icônes qui voltigent et flottent sur tout l'écran */
    .floating-sky {{
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }}
    .voltige-sym {{
        position: absolute;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        color: rgba(255, 255, 255, 0.24);
        text-shadow: 0 0 12px {mentor_cfg["couleur"]};
        animation: voltigeFloat linear infinite;
        user-select: none;
    }}
    @keyframes voltigeFloat {{
        0% {{
            transform: translateY(106vh) translateX(0px) rotate(-12deg) scale(0.8);
            opacity: 0;
        }}
        15% {{ opacity: 0.85; }}
        50% {{
            transform: translateY(50vh) translateX(18px) rotate(14deg) scale(1.08);
        }}
        85% {{ opacity: 0.8; }}
        100% {{
            transform: translateY(-14vh) translateX(-14px) rotate(-10deg) scale(0.9);
            opacity: 0;
        }}
    }}

    /* HUD Glassmorphism supérieur */
    .glass-hud {{
        background: rgba(15, 23, 42, 0.62);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 20px;
        padding: 10px 14px;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
    }}
    .hud-logo {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 1.1rem;
    }}
    .hud-rulers {{
        background: rgba(30, 41, 59, 0.78);
        border: 1px solid rgba(56, 189, 248, 0.4);
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 0.88rem;
        letter-spacing: 1px;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.28);
    }}
    .hud-gold-pill {{
        background: linear-gradient(135deg, #FBBF24, #D97706);
        color: #1E1B4B;
        border: 1.5px solid #FEF3C7;
        border-radius: 999px;
        padding: 4px 11px;
        font-weight: 800;
        font-size: 0.75rem;
        box-shadow: 0 4px 14px rgba(245, 158, 11, 0.45);
    }}

    /* BANDEROLE MENTOR AVEC AURA LUMINEUSE ET SYMBOLE (ÉQUERRE, BÉCHER, PLUME...) */
    .mentor-aura-banner {{
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.84), rgba(30, 27, 75, 0.86));
        backdrop-filter: blur(14px);
        border: 1.5px solid rgba(255, 255, 255, 0.24);
        border-radius: 22px;
        padding: 13px 16px;
        margin: 8px 0 12px 0;
        display: flex;
        align-items: center;
        gap: 14px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35), inset 0 0 24px rgba(255, 255, 255, 0.05);
    }}
    .mentor-aura-ring {{
        position: relative;
        width: 68px;
        height: 68px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 30%, {mentor_cfg["couleur"]}, #0F172A 78%);
        border: 2.5px solid #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.1rem;
        flex-shrink: 0;
        animation: auraPulse 2.6s ease-in-out infinite;
    }}
    .mentor-aura-ring::before {{
        content: "";
        position: absolute;
        inset: -8px;
        border-radius: 50%;
        border: 2px dashed {mentor_cfg["couleur"]};
        opacity: 0.75;
        animation: spinAura 9s linear infinite;
    }}
    @keyframes auraPulse {{
        0%, 100% {{
            transform: scale(1);
            box-shadow: 0 0 16px {mentor_cfg["couleur"]}, 0 0 32px {mentor_cfg["couleur"]};
        }}
        50% {{
            transform: scale(1.06);
            box-shadow: 0 0 24px #FFFFFF, 0 0 46px {mentor_cfg["couleur"]};
        }}
    }}
    @keyframes spinAura {{
        0% {{ transform: rotate(0deg); }}
        100% {{ transform: rotate(360deg); }}
    }}

    /* Carte de chapitre */
    .chapter-pill-card {{
        background: rgba(30, 27, 75, 0.65);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(196, 181, 253, 0.28);
        border-radius: 18px;
        padding: 11px 15px;
        margin: 4px 0 8px 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
    }}

    /* Carte blanche d'exercice */
    .exo-sheet {{
        background: #ffffff;
        color: #0f172a;
        border-radius: 22px;
        overflow: hidden;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38);
        margin-bottom: 14px;
    }}
    .exo-sheet-head {{
        background: linear-gradient(90deg, #311068, #5B21B6);
        color: #ffffff;
        padding: 10px 16px;
        font-size: 0.85rem;
        font-weight: 700;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .exo-sheet-body {{
        padding: 16px 18px;
    }}
    .rappel-box {{
        background: #F5F3FF;
        border-left: 4px solid #7C3AED;
        border-radius: 12px;
        padding: 10px 12px;
        font-size: 0.84rem;
        color: #2E1065;
    }}

    div.stButton > button {{
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        border-radius: 16px !important;
        transition: transform 0.12s ease, box-shadow 0.12s ease !important;
    }}
    div.stButton > button:active {{
        transform: translateY(4px) !important;
    }}

    /* Barre XP bas d'écran */
    .xp-glass-footer {{
        background: rgba(15, 23, 42, 0.68);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.18);
        border-radius: 18px;
        padding: 11px 14px;
        margin-top: 12px;
    }}
    .xp-bar-outer {{
        background: rgba(255, 255, 255, 0.14);
        border-radius: 999px;
        height: 11px;
        margin-top: 6px;
        overflow: hidden;
    }}
    .xp-bar-inner {{
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #38BDF8, #A855F7, #FBBF24);
    }}

    label[data-testid="stWidgetLabel"] p {{
        color: #E9D5FF !important;
        font-weight: 700 !important;
        font-size: 0.76rem !important;
    }}
    </style>

    <div class="floating-sky">
        {float_items_html}
    </div>
    """
)

# =====================================================================
# BARRE SUPÉRIEURE GLASSMORPHISM
# =====================================================================
vies_str = "∞" if st.session_state["acconote_plus"] else (
    f"{mentor_cfg['vie_icone'] * st.session_state['vies']}"
    f"{'🖤' * (st.session_state['vies_max'] - st.session_state['vies'])}"
)

render_html(
    f"""
    <div class="glass-hud">
        <div class="hud-logo">
            <span style="background:#ffffff; color:#1E1B4B; border-radius:9px; padding:2px 6px; font-size:0.95rem;">🎓</span>
            <span>AccoEx</span>
        </div>
        <div class="hud-rulers">{vies_str}</div>
        <div class="hud-gold-pill">Objectif : {note_visee_str}</div>
    </div>
    """
)

# Sélecteurs
c_s1, c_s2, c_s3 = st.columns([1, 1, 1.4])
with c_s1:
    th = st.selectbox("🎨 Thème", list(THEMES_ETENDUS.keys()), index=list(THEMES_ETENDUS.keys()).index(st.session_state["theme"]))
    if th != st.session_state["theme"]:
        st.session_state["theme"] = th
        st.rerun()

with c_s2:
    niv = st.selectbox("🏫 Classe", NIVEAUX, index=NIVEAUX.index(st.session_state["niveau"]))
    if niv != st.session_state["niveau"]:
        st.session_state["niveau"] = niv
        st.session_state["chapitre"] = None
        st.session_state["noeud_actuel"] = 0
        st.session_state["noeuds_valides"] = []
        st.session_state["index_ex"] = 0
        st.session_state["reponse_validee"] = False
        st.rerun()

matieres_dispo = get_matieres_pour_niveau(st.session_state["niveau"])
if st.session_state["matiere"] not in matieres_dispo:
    st.session_state["matiere"] = matieres_dispo[0]

with c_s3:
    mat = st.selectbox("📚 Matière", matieres_dispo, index=matieres_dispo.index(st.session_state["matiere"]))
    if mat != st.session_state["matiere"]:
        st.session_state["matiere"] = mat
        st.session_state["chapitre"] = None
        st.session_state["noeud_actuel"] = 0
        st.session_state["noeuds_valides"] = []
        st.session_state["index_ex"] = 0
        st.session_state["reponse_validee"] = False
        st.rerun()

chapitres_dispo = get_chapitres(st.session_state["niveau"], st.session_state["matiere"])
if st.session_state["chapitre"] not in chapitres_dispo:
    st.session_state["chapitre"] = chapitres_dispo[0]

chap = st.selectbox("📖 Chapitre", chapitres_dispo, index=chapitres_dispo.index(st.session_state["chapitre"]))
if chap != st.session_state["chapitre"]:
    st.session_state["chapitre"] = chap
    st.session_state["noeud_actuel"] = 0
    st.session_state["noeuds_valides"] = []
    st.session_state["index_ex"] = 0
    st.session_state["reponse_validee"] = False
    st.rerun()

mentor_cfg = MENTORS[st.session_state["matiere"]]

# =====================================================================
# BANDEROLE MENTOR AVEC AURA LUMINEUSE & PHRASE MOTIVANTE
# =====================================================================
render_html(
    f"""
    <div class="mentor-aura-banner">
        <div class="mentor-aura-ring">{mentor_cfg["vie_icone"]}</div>
        <div style="flex:1;">
            <div style="display:flex; align-items:center; justify-content:space-between; gap:6px;">
                <span style="font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:0.98rem; color:#FDE047;">
                    {html.escape(mentor_cfg["nom"], quote=False)}
                </span>
                <span style="background:rgba(255,255,255,0.12); padding:2px 8px; border-radius:999px; font-size:0.68rem; color:#E0E7FF;">
                    Mentor actif
                </span>
            </div>
            <div style="font-style:italic; font-size:0.82rem; color:#F8FAFC; margin:3px 0;">
                {html.escape(mentor_cfg["citation"], quote=False)}
            </div>
            <div style="font-size:0.75rem; color:#CBD5E1; line-height:1.3;">
                💡 {html.escape(mentor_cfg["conseil"], quote=False)}
            </div>
        </div>
    </div>
    """
)

# Modal rechargement vies
if st.session_state["show_pub_modal"] and not st.session_state["acconote_plus"]:
    st.warning("💔 Plus de vies ! Patiente 5 secondes ou active **Acconote+**.")
    components.html(
        """
        <div style="background:#0f172a; color:white; padding:12px; border-radius:14px; text-align:center; font-family:sans-serif; border:1px solid #f59e0b;">
            <span style="font-size:14px; font-weight:bold;">⏳ Rechargement : <span id="t5" style="color:#fbbf24; font-size:18px;">5s</span></span>
        </div>
        <script>
            let s = 5;
            const el = document.getElementById('t5');
            const iv = setInterval(() => {
                s--;
                if (s <= 0) { clearInterval(iv); el.innerText = "✅ Prêt !"; el.style.color = "#4ade80"; }
                else { el.innerText = s + "s"; }
            }, 1000);
        </script>
        """,
        height=60,
    )
    cp1, cp2 = st.columns(2)
    with cp1:
        if st.button("💖 Récupérer 5 vies", use_container_width=True):
            st.session_state["vies"] = 5
            st.session_state["show_pub_modal"] = False
            st.rerun()
    with cp2:
        if st.button("👑 Acconote+ (Illimité)", use_container_width=True):
            st.session_state["acconote_plus"] = True
            st.session_state["vies"] = 5
            st.session_state["show_pub_modal"] = False
            st.rerun()

# =====================================================================
# ÉCRAN 1 : SCÈNE SVG DU CHEMIN DORÉ + PIERRES 3D + AVATAR ÉTUDIANT
# =====================================================================
def generer_scene_parcours_svg(noeud_actif: int, noeuds_valides: list) -> str:
    etapes_coords = [
        (180, 445, "1 • Bases"),
        (275, 370, "2 • Méthode"),
        (135, 290, "3 • Application"),
        (255, 210, "4 • Problème"),
        (150, 130, "5 • Défi"),
        (205, 52,  "6 • Trophée"),
    ]

    path_d = "M 180 445 C 240 420, 295 395, 275 370 C 255 345, 115 320, 135 290 C 155 260, 275 235, 255 210 C 235 185, 130 160, 150 130 C 170 100, 205 80, 205 52"

    pierres_svg = ""
    avatar_svg = ""

    for idx, (cx, cy, label) in enumerate(etapes_coords):
        valide = idx in noeuds_valides
        actif = (idx == noeud_actif)
        is_trophy = (idx == 5)

        if is_trophy and not valide and not actif:
            top_col, side_col, stroke_col = "#F59E0B", "#B45309", "#FDE68A"
        elif valide:
            top_col, side_col, stroke_col = "#10B981", "#047857", "#A7F3D0"
        elif actif:
            top_col, side_col, stroke_col = "#38BDF8", "#0284C7", "#E0F2FE"
        else:
            top_col, side_col, stroke_col = "#475569", "#1E293B", "#64748B"

        halo = f'<ellipse cx="{cx}" cy="{cy}" rx="46" ry="25" fill="rgba(56,189,248,0.28)" class="pulse-halo"/>' if actif else ""

        if is_trophy:
            symbole = "🏆"
        elif valide:
            symbole = "★"
        elif actif:
            symbole = "▶"
        else:
            symbole = "🔒"

        pierres_svg += f"""
        <g>
            <ellipse cx="{cx}" cy="{cy + 13}" rx="38" ry="17" fill="rgba(0,0,0,0.45)"/>
            {halo}
            <ellipse cx="{cx}" cy="{cy + 7}" rx="33" ry="16" fill="{side_col}"/>
            <ellipse cx="{cx}" cy="{cy}" rx="33" ry="16" fill="{top_col}" stroke="{stroke_col}" stroke-width="2.5"/>
            <text x="{cx}" y="{cy + 5}" text-anchor="middle" fill="#FFFFFF" font-size="15" font-weight="900" font-family="sans-serif">{symbole}</text>
            <rect x="{cx + 38 if cx < 210 else cx - 114}" y="{cy - 10}" width="76" height="20" rx="10" fill="rgba(15,23,42,0.75)" stroke="rgba(255,255,255,0.2)"/>
            <text x="{cx + 76 if cx < 210 else cx - 76}" y="{cy + 3}" text-anchor="middle" fill="#F8FAFC" font-size="10" font-weight="700" font-family="sans-serif">{label}</text>
        </g>
        """

        if actif:
            avatar_svg = f"""
            <g transform="translate({cx}, {cy - 44})" class="student-bounce">
                <rect x="-13" y="14" width="26" height="22" rx="9" fill="#2563EB" stroke="#FFFFFF" stroke-width="2"/>
                <rect x="-17" y="16" width="6" height="16" rx="3" fill="#F59E0B"/>
                <circle cx="0" cy="2" r="13" fill="#FDE68A" stroke="#FFFFFF" stroke-width="2"/>
                <path d="M -13 0 C -13 -13, 13 -13, 13 0 C 8 -5, -8 -5, -13 0 Z" fill="#1E1B4B"/>
                <circle cx="-4" cy="2" r="1.7" fill="#0F172A"/>
                <circle cx="4" cy="2" r="1.7" fill="#0F172A"/>
                <path d="M -3 6 Q 0 9, 3 6" fill="none" stroke="#0F172A" stroke-width="1.6" stroke-linecap="round"/>
            </g>
            """

    return f"""
    <svg viewBox="0 0 410 490" width="100%" style="max-height:450px; display:block; margin:auto;">
        <defs>
            <filter id="goldGlow" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="4" result="blur"/>
                <feMerge>
                    <feMergeNode in="blur"/>
                    <feMergeNode in="SourceGraphic"/>
                </feMerge>
            </filter>
        </defs>
        <path d="{path_d}" fill="none" stroke="rgba(251,191,36,0.28)" stroke-width="12" stroke-linecap="round"/>
        <path d="{path_d}" fill="none" stroke="#FBBF24" stroke-width="4.5" stroke-dasharray="9,8" stroke-linecap="round" filter="url(#goldGlow)"/>
        {pierres_svg}
        {avatar_svg}
        <style>
            .student-bounce {{ animation: hop 1.7s ease-in-out infinite; }}
            @keyframes hop {{
                0%, 100% {{ transform: translate({etapes_coords[noeud_actif][0]}px, {etapes_coords[noeud_actif][1] - 44}px); }}
                50% {{ transform: translate({etapes_coords[noeud_actif][0]}px, {etapes_coords[noeud_actif][1] - 53}px); }}
            }}
            .pulse-halo {{ animation: haloAnim 2s ease-in-out infinite; }}
            @keyframes haloAnim {{
                0%, 100% {{ opacity: 0.4; }}
                50% {{ opacity: 0.95; }}
            }}
        </style>
    </svg>
    """

if st.session_state["ecran"] == "parcours":
    noeud_act = min(5, max(0, st.session_state["noeud_actuel"]))
    nb_ok = len(st.session_state["noeuds_valides"])

    render_html(
        f"""
        <div class="chapter-pill-card">
            <div>
                <div style="font-size:0.72rem; color:#C4B5FD; font-weight:800; text-transform:uppercase;">
                    {html.escape(st.session_state["niveau"], quote=False)} • Chapitre actif
                </div>
                <div style="font-size:1.0rem; font-weight:800; color:#FFFFFF; margin-top:2px;">
                    {html.escape(st.session_state["chapitre"], quote=False)}
                </div>
            </div>
            <div style="background:rgba(255,255,255,0.14); padding:5px 11px; border-radius:12px; font-weight:800; font-size:0.84rem;">
                {nb_ok}/6 ★
            </div>
        </div>
        """
    )

    scene_svg = generer_scene_parcours_svg(noeud_act, st.session_state["noeuds_valides"])
    render_html(scene_svg)

    if st.button(f"▶ Commencer l'étape {noeud_act + 1}/6", type="primary", use_container_width=True):
        if st.session_state["vies"] <= 0 and not st.session_state["acconote_plus"]:
            st.session_state["show_pub_modal"] = True
            st.rerun()
        st.session_state["index_ex"] = (noeud_act * 3) % 20
        st.session_state["reponse_validee"] = False
        st.session_state["reponse_choisie"] = None
        st.session_state["afficher_indice"] = False
        st.session_state["ecran"] = "exercice"
        st.rerun()

    fiche = get_fiche_chapitre(st.session_state["niveau"], st.session_state["matiere"], st.session_state["chapitre"])
    with st.expander("📘 Fiche de cours express & Compétences", expanded=False):
        st.markdown(f"**🎯 Compétences :** {fiche['competences']}")
        st.markdown(f"**📖 Méthode :** {fiche['lecon']}")

# =====================================================================
# ÉCRAN 2 : EXERCICE PLAYABLE
# =====================================================================
else:
    exercices = get_exercices(st.session_state["niveau"], st.session_state["matiere"], st.session_state["chapitre"])
    total_ex = len(exercices)
    idx_ex = st.session_state["index_ex"] % total_ex
    exo = exercices[idx_ex]
    noeud_act = min(5, max(0, st.session_state["noeud_actuel"]))

    c_nav1, c_nav2 = st.columns([1.3, 2.7])
    with c_nav1:
        if st.button("⬅️ Carte", use_container_width=True):
            st.session_state["ecran"] = "parcours"
            st.session_state["reponse_validee"] = False
            st.session_state["afficher_indice"] = False
            st.rerun()
    with c_nav2:
        render_html(
            f'<div style="text-align:right; padding-top:8px; font-weight:700; font-size:0.85rem; color:#E9D5FF;">Étape {noeud_act + 1}/6 • Question {idx_ex + 1}/{total_ex}</div>'
        )

    svg_code = exo.get("svg") or get_svg_figure(st.session_state["matiere"], st.session_state["chapitre"])
    rappel_txt = html.escape(exo.get("rappel", "Applique la méthode du cours."), quote=False)
    question_txt = html.escape(exo.get("question", ""), quote=False)

    svg_block = (
        f'<div style="margin:10px 0; background:#f8fafc; border-radius:12px; padding:8px; border:1px solid #e2e8f0;">{svg_code}</div>'
        if svg_code.strip()
        else ""
    )

    render_html(
        f"""
        <div class="exo-sheet">
            <div class="exo-sheet-head">
                <span>{mentor_cfg["vie_icone"]} {html.escape(st.session_state["chapitre"], quote=False)}</span>
                <span style="background:rgba(255,255,255,0.18); padding:2px 10px; border-radius:999px; font-size:0.75rem;">
                    {html.escape(exo.get("difficulte", "Progressif"), quote=False)}
                </span>
            </div>
            <div class="exo-sheet-body">
                <div style="font-size:1.02rem; font-weight:800; color:#0f172a; line-height:1.45; margin-bottom:10px;">
                    {question_txt}
                </div>
                {svg_block}
                <div class="rappel-box">
                    <b>📌 Rappel :</b> {rappel_txt}
                </div>
            </div>
        </div>
        """
    )

    if st.button("💡 Indice méthodologique", use_container_width=True):
        st.session_state["afficher_indice"] = not st.session_state["afficher_indice"]
        st.rerun()

    if st.session_state["afficher_indice"]:
        st.info(f"🔎 {exo.get('indice', 'Relis le rappel ci-dessus.')}")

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
                        st.session_state["xp"] += 50
                        if noeud_act not in st.session_state["noeuds_valides"]:
                            st.session_state["noeuds_valides"].append(noeud_act)
                        if st.session_state["noeud_actuel"] < 5:
                            st.session_state["noeud_actuel"] += 1
                        chap_ok = (
                            f"{st.session_state['niveau']} - {st.session_state['chapitre']}"
                            if len(st.session_state["noeuds_valides"]) >= 6
                            else None
                        )
                        synchroniser_progres_accoex(st.session_state["xp"], chap_ok)
                    else:
                        st.session_state["est_correct"] = False
                        if not st.session_state["acconote_plus"]:
                            st.session_state["vies"] = max(0, st.session_state["vies"] - 1)
                            if st.session_state["vies"] == 0:
                                st.session_state["show_pub_modal"] = True
                    st.rerun()

    if st.session_state["reponse_validee"]:
        if st.session_state["est_correct"]:
            st.success(f"🎉 Bravo ! Ton personnage avance à l'étape {st.session_state['noeud_actuel'] + 1}/6 (+50 XP) !")
        else:
            st.error(f"❌ La bonne réponse était : **{exo.get('bonne')}**")

        st.info(f"📘 **Correction :** {exo.get('explication', '')}")

        c_n1, c_n2 = st.columns(2)
        with c_n1:
            if st.button("🗺️ Retour à la carte", type="primary", use_container_width=True):
                st.session_state["ecran"] = "parcours"
                st.session_state["reponse_validee"] = False
                st.session_state["afficher_indice"] = False
                st.rerun()
        with c_n2:
            if st.button("➡️ Question suivante", use_container_width=True):
                if st.session_state["vies"] <= 0 and not st.session_state["acconote_plus"]:
                    st.session_state["show_pub_modal"] = True
                    st.rerun()
                st.session_state["index_ex"] = (st.session_state["index_ex"] + 1) % total_ex
                st.session_state["reponse_validee"] = False
                st.session_state["reponse_choisie"] = None
                st.session_state["afficher_indice"] = False
                st.rerun()

# =====================================================================
# BARRE XP EN BAS & ACCONOTE+
# =====================================================================
xp_val = st.session_state["xp"]
niv_xp = (xp_val // 1000) + 12
xp_mod = xp_val % 1000
pct_xp = int((xp_mod / 1000) * 100)

render_html(
    f"""
    <div class="xp-glass-footer">
        <div style="display:flex; justify-content:space-between; font-size:0.82rem; font-weight:700;">
            <span>Niveau {niv_xp} • {xp_mod}/1000 XP</span>
            <span style="color:#FBBF24;">Moyenne Acconote : {moyenne_gen_str}</span>
        </div>
        <div class="xp-bar-outer">
            <div class="xp-bar-inner" style="width:{pct_xp}%;"></div>
        </div>
    </div>
    """
)

if st.button("👑 Acconote+ (Aperçu Vies ∞)", use_container_width=True):
    st.session_state["acconote_plus"] = not st.session_state["acconote_plus"]
    if st.session_state["acconote_plus"]:
        st.session_state["vies"] = 5
        st.session_state["show_pub_modal"] = False
    st.rerun()
