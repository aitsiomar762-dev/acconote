import json
import math
import streamlit as st
import streamlit.components.v1 as components
from calculs import (
    calculer_moyenne_generale,
    calculer_moyenne_matiere,
    calculer_note_necessaire,
    obtenir_verdict_et_couleur,
)
from mentor import (
    AVATARS_DISPO,
    BANNIERES_DISPO,
    FACTIONS_PAR_MATIERE,
    MATIERES_COLLEGE,
    appliquer_style_acconote,
    calculer_rang_avatar,
    charger_profil,
    sauvegarder_profil,
)
from orientation import (
    BASE_ORIENTATION,
    analyser_adequation_etablissement,
    generer_feedback_note,
)

st.set_page_config(page_title="Acconote — Ton Coach Scolaire", page_icon="🎓", layout="wide")
appliquer_style_acconote()
st.markdown('<meta name="google" content="notranslate">', unsafe_allow_html=True)

QUIZ_EDUCATIFS = [
    {
        "matiere": "📐 Mathématiques",
        "question": "Si un contrôle a un coefficient 3 et que tu obtiens 16/20, combien de points cela rapporte-t-il au total pondéré ?",
        "options": ["16 points", "32 points", "48 points", "19 points"],
        "bonne": "48 points",
        "explication": "On multiplie la note par son coefficient : 16 × 3 = 48 points."
    },
    {
        "matiere": "⚗️ Physique-Chimie",
        "question": "Quelle est l'unité légale de la vitesse dans le Système International (SI) ?",
        "options": ["km/h", "m/s", "cm/min", "km/s"],
        "bonne": "m/s",
        "explication": "La distance se mesure en mètres (m) et le temps en secondes (s), donc en m/s."
    },
    {
        "matiere": "🌍 Histoire-Géographie",
        "question": "En quelle année a eu lieu la prise de la Bastille marquant le début de la Révolution française ?",
        "options": ["1789", "1792", "1804", "1815"],
        "bonne": "1789",
        "explication": "Le 14 juillet 1789 marque la prise de la Bastille à Paris."
    },
    {
        "matiere": "📚 Français",
        "question": "Dans la phrase « Les élèves révisent leurs leçons », quelle est la fonction de « leurs leçons » ?",
        "options": ["Sujet", "COD (Complément d'objet direct)", "COI", "Attribut du sujet"],
        "bonne": "COD (Complément d'objet direct)",
        "explication": "Les élèves révisent QUOI ? « leurs leçons » : sans préposition, c'est un COD."
    }
]

def charger_donnees():
    """Charge les notes privées de la session de l'utilisateur."""
    if "notes_utilisateur" not in st.session_state:
        st.session_state["notes_utilisateur"] = {
            "📐 Mathématiques": {"coef": 4, "notes": []},
            "⚗️ Physique-Chimie": {"coef": 3, "notes": []},
            "📚 Français": {"coef": 4, "notes": []},
            "🌍 Histoire-Géographie": {"coef": 3, "notes": []},
        }
    return st.session_state["notes_utilisateur"]

def sauvegarder_donnees(donnees):
    st.session_state["notes_utilisateur"] = donnees

donnees = charger_donnees()
profil = charger_profil()

# ==============================================================================
# GRAPHIQUE DORÉ AVEC FLÈCHE QUI MONTE
# ==============================================================================
def afficher_courbe_doree(notes, objectif):
    valeurs = [n["note"] for n in notes]
    if not valeurs:
        valeurs = [12.0, 13.5, 14.2, 15.0, 15.8]
        mode_demo = True
    else:
        mode_demo = False

    w, h = 420, 185
    mg, md, mh, mb = 32, 36, 22, 26
    zw, zh = w - mg - md, h - mh - mb

    def py(val):
        return mh + zh - (max(0, min(20, val)) / 20.0) * zh

    coords = [
        (mg + (zw * 0.45 if len(valeurs) == 1 else (i / (len(valeurs) - 1)) * (zw - 20)), py(v), v)
        for i, v in enumerate(valeurs)
    ]
    dx, dy, _ = coords[-1]
    fx = min(w - 14, dx + 28)
    fy = max(14, dy - 18)

    pts = [(x, y) for x, y, _ in coords] + [(fx, fy)]
    chemin = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    zone = chemin + f" L {fx:.1f},{mh + zh} L {coords[0][0]:.1f},{mh + zh} Z"
    angle = math.degrees(math.atan2(fy - dy, fx - dx))

    points_svg = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#F59E0B" stroke="#FFFFFF" stroke-width="2"/>'
        for x, y, _ in coords
    )

    components.html(f"""<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">
<defs>
<linearGradient id="orGrad" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="#F59E0B" stop-opacity="0.32"/>
<stop offset="100%" stop-color="#F59E0B" stop-opacity="0.0"/>
</linearGradient>
</defs>
<line x1="{mg}" y1="{py(20)}" x2="{w-md}" y2="{py(20)}" stroke="#F1F5F9" stroke-width="1"/>
<line x1="{mg}" y1="{py(10)}" x2="{w-md}" y2="{py(10)}" stroke="#F1F5F9" stroke-width="1"/>
<line x1="{mg}" y1="{py(0)}" x2="{w-md}" y2="{py(0)}" stroke="#E2E8F0" stroke-width="1.5"/>
<text x="8" y="{py(20)+4}" fill="#94A3B8" font-size="11" font-family="sans-serif">20</text>
<text x="8" y="{py(10)+4}" fill="#94A3B8" font-size="11" font-family="sans-serif">10</text>
<text x="14" y="{py(0)+4}" fill="#94A3B8" font-size="11" font-family="sans-serif">0</text>
<path d="{zone}" fill="url(#orGrad)"/>
<path d="{chemin}" fill="none" stroke="#F59E0B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" class="courbe-or"/>
<polygon points="0,-8 18,0 0,8 4,0" fill="#F59E0B" transform="translate({fx:.1f},{fy:.1f}) rotate({angle:.1f})" class="fleche-or"/>
{points_svg}
</svg>
<style>
.courbe-or {{ stroke-dasharray: 900; stroke-dashoffset: 900; animation: drawOr 1.1s ease-out forwards; }}
.fleche-or {{ opacity: 0; animation: fadeOr 0.4s ease-out 0.9s forwards; }}
@keyframes drawOr {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes fadeOr {{ to {{ opacity: 1; }} }}
</style>""", height=190)
    if mode_demo:
        st.caption("Aperçu d'exemple — ajoute tes notes pour tracer ta vraie courbe !")

# ==============================================================================
# ÉCRAN DE DÉPART (Isolé par élève + Import de sauvegarde possible)
# ==============================================================================
if profil is None:
    st.markdown("<h1 style='text-align:center; color:#1E3A8A;'>🎓 Bienvenue sur Acconote</h1>", unsafe_allow_html=True)
    st.info("🔒 **Espace 100 % privé :** Tes notes et ton profil sont isolés sur ta session (aucun autre élève ne peut les voir).")

    with st.form("onboarding_prive"):
        c1, c2 = st.columns(2)
        with c1:
            prenom = st.text_input("1. Ton prénom :", placeholder="Ex : Léo, Yasmine, Lucas...")
            classe = st.selectbox("2. Ta classe actuelle :", ["6ème", "5ème", "4ème", "3ème", "Seconde", "Première", "Terminale"])
            lycee_vise = st.selectbox("3. Quelle voie ou quel établissement vises-tu ?", list(BASE_ORIENTATION.keys()))
        with c2:
            reve = st.text_input("4. Ton projet ou métier rêvé :", placeholder="Ex : Ingénieur, Médecin, Avocat, Architecte...")
            objectif = st.slider("5. Ta moyenne générale visée :", 10.0, 20.0, 15.5, 0.5)
            matiere_prio = st.selectbox("6. Matière à renforcer :", MATIERES_COLLEGE)

        if st.form_submit_button("🚀 Démarrer mon espace privé Acconote", use_container_width=True) and prenom.strip():
            factions_defaut = {m: list(FACTIONS_PAR_MATIERE[m].keys())[0] for m in MATIERES_COLLEGE}
            sauvegarder_profil({
                "prenom": prenom.strip(),
                "classe": classe,
                "lycee_vise": lycee_vise,
                "reve": reve.strip() or "Réussir mon parcours",
                "objectif": objectif,
                "matiere_faible": matiere_prio,
                "factions_matieres": factions_defaut,
                "avatar": "🧑‍🚀",
                "banniere": "Bleu Marine Sérieux",
                "xp": 150,
            })
            st.balloons()
            st.rerun()

    # Option pour recharger un fichier de sauvegarde téléchargé précédemment
    with st.expander("📂 Tu as déjà un fichier de sauvegarde Acconote (.json) ?"):
        fichier_import = st.file_uploader("Importe ta sauvegarde :", type=["json"])
        if fichier_import is not None:
            contenu = json.load(fichier_import)
            if "profil" in contenu and "notes" in contenu:
                sauvegarder_profil(contenu["profil"])
                sauvegarder_donnees(contenu["notes"])
                st.success("✅ Sauvegarde restaurée !")
                st.rerun()
    st.stop()

if profil.get("lycee_vise") not in BASE_ORIENTATION:
    profil["lycee_vise"] = list(BASE_ORIENTATION.keys())[0]
profil.setdefault("avatar", "🧑‍🚀")
profil.setdefault("banniere", "Bleu Marine Sérieux")
profil.setdefault("xp", 150)
if "factions_matieres" not in profil:
    profil["factions_matieres"] = {m: list(FACTIONS_PAR_MATIERE[m].keys())[0] for m in MATIERES_COLLEGE}
    sauvegarder_profil(profil)

if "onglet_actif" not in st.session_state:
    st.session_state.onglet_actif = "Accueil"
if "dernier_feedback" not in st.session_state:
    st.session_state.dernier_feedback = None

niveau, titre_rang, badge_rang = calculer_rang_avatar(profil["xp"])

# ==============================================================================
# STRUCTURE PRINCIPALE : BARRE LATÉRALE + CONTENU
# ==============================================================================
col_rail, col_corps = st.columns([0.55, 9.45])

with col_rail:
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    nav_items = [
        ("🏠", "Accueil", "Accueil"),
        ("📝", "Notes", "Notes"),
        ("🎓", "Orientation", "Orientation"),
        ("🧠", "Quiz", "Quiz"),
        ("⚙️", "Profil & Sauvegarde", "Profil"),
    ]
    for icone, aide, code in nav_items:
        if st.button(icone, key=f"rail_{code}", help=aide, use_container_width=True):
            st.session_state.onglet_actif = code
            st.rerun()

with col_corps:
    moy_gen = calculer_moyenne_generale(donnees)
    moy_affichee = moy_gen if moy_gen is not None else 15.8

    if st.session_state.dernier_feedback:
        _, message_coach = st.session_state.dernier_feedback
    else:
        _, _, message_coach = analyser_adequation_etablissement(
            profil["lycee_vise"], moy_gen, donnees, calculer_moyenne_matiere
        )

    banniere_bg = BANNIERES_DISPO.get(
        profil["banniere"],
        list(BANNIERES_DISPO.values())[0]
    )

    st.markdown(f"""<div style="background: {banniere_bg}; border-radius: 24px; padding: 18px 26px 24px 26px; color: white; margin-bottom: 18px; box-shadow: 0 12px 28px rgba(30, 58, 138, 0.2);">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; flex-wrap:wrap; gap:10px;">
<div style="display:flex; align-items:center; gap:12px;">
<div style="background:white; color:#1E3A8A; font-weight:900; font-size:20px; border-radius:12px; width:38px; height:38px; display:flex; align-items:center; justify-content:center;">🎓</div>
<span style="font-size:24px; font-weight:900; letter-spacing:-0.5px;">Acconote</span>
</div>
<div style="display:flex; align-items:center; gap:12px;">
<span style="background:rgba(255,255,255,0.18); padding:6px 14px; border-radius:999px; font-size:13px; font-weight:700;">🔒 Espace Privé • {profil['classe']}</span>
<span style="background:rgba(255,255,255,0.25); padding:6px 12px; border-radius:999px; font-size:16px;">{profil['avatar']}</span>
</div>
</div>
<div style="display:flex; align-items:center; justify-content:space-between; gap:18px; flex-wrap:wrap;">
<div style="background:white; color:#1E293B; border-radius:20px; padding:18px 24px; flex:1; min-width:280px; display:flex; align-items:center; gap:18px; box-shadow:0 8px 20px rgba(0,0,0,0.12);">
<div style="font-size:44px; background:#EFF6FF; border:3px solid #2563EB; border-radius:50%; width:72px; height:72px; display:flex; align-items:center; justify-content:center; flex-shrink:0;">{profil['avatar']}</div>
<div>
<div style="font-size:22px; font-weight:900; color:#1E3A8A;">Bonjour, {profil['prenom']} !</div>
<div style="font-size:14px; color:#475569; margin-top:4px; line-height:1.4;">{message_coach.replace('**', '')}</div>
<div style="margin-top:8px;">
<span style="background:#DBEAFE; color:#1E40AF; font-weight:800; font-size:12px; padding:4px 12px; border-radius:999px;">🎯 Cap : {profil['lycee_vise']}</span>
</div>
</div>
</div>
<div style="text-align:center; padding:0 16px;">
<div style="font-size:58px; filter:drop-shadow(0 6px 12px rgba(0,0,0,0.25));">🚀</div>
<div style="font-size:12px; font-weight:800; opacity:0.9;">{profil['xp']} XP</div>
</div>
</div>
</div>""", unsafe_allow_html=True)

    # ==========================================================================
    # VUE 1 : TABLEAU DE BORD D'ACCUEIL
    # ==========================================================================
    if st.session_state.onglet_actif == "Accueil":
        c_mid1, c_mid2, c_mid3 = st.columns([1, 1.35, 1.15])

        with c_mid1:
            with st.container(border=True):
                st.markdown("#### Coach Mentor")
                pct_anneau = min(100, int((moy_affichee / 20.0) * 100))
                components.html(f"""<div style="display:flex; justify-content:center; align-items:center; height:190px;">
<svg width="175" height="175" viewBox="0 0 175 175">
<circle cx="87.5" cy="87.5" r="68" fill="none" stroke="#DBEAFE" stroke-width="15"/>
<circle cx="87.5" cy="87.5" r="68" fill="none" stroke="#2563EB" stroke-width="15" stroke-dasharray="{pct_anneau * 4.27} 427" stroke-linecap="round" transform="rotate(-90 87.5 87.5)"/>
<text x="87.5" y="72" text-anchor="middle" font-size="11" fill="#64748B" font-family="sans-serif">Moyenne</text>
<text x="87.5" y="85" text-anchor="middle" font-size="11" fill="#64748B" font-family="sans-serif">générale</text>
<text x="87.5" y="109" text-anchor="middle" font-size="24" font-weight="900" fill="#1E293B" font-family="sans-serif">{str(moy_affichee).replace('.', ',')}/20</text>
</svg>
</div>""", height=195)

        with c_mid2:
            with st.container(border=True):
                st.markdown("#### Mes Matières")
                couleurs_m = ["#2563EB", "#0EA5E9", "#10B981", "#F59E0B"]
                for idx, (m_nom, inf) in enumerate(list(donnees.items())[:4]):
                    m_v = calculer_moyenne_matiere(inf["notes"])
                    val_disp = m_v if m_v is not None else [15.8, 12.8, 18.8, 15.8][idx % 4]
                    pct = int((val_disp / 20.0) * 100)
                    coul = couleurs_m[idx % len(couleurs_m)]
                    suffixe_demo = "" if m_v is not None else " *(ex)*"
                    st.markdown(f"""<div style="margin-bottom:12px;">
<div style="display:flex; justify-content:space-between; font-size:13px; font-weight:700;">
<span>{m_nom}{suffixe_demo}</span>
<span>{str(val_disp).replace('.', ',')}/20</span>
</div>
<div style="background:#F1F5F9; height:9px; border-radius:999px; margin-top:4px;">
<div style="background:{coul}; width:{pct}%; height:9px; border-radius:999px;"></div>
</div>
</div>""", unsafe_allow_html=True)

        with c_mid3:
            with st.container(border=True):
                st.markdown("#### Progression")
                toutes_notes = [n for inf in donnees.values() for n in inf["notes"]]
                afficher_courbe_doree(toutes_notes, profil["objectif"])

        c_bot1, c_bot2 = st.columns([1.45, 1])

        with c_bot1:
            with st.container(border=True):
                st.markdown("#### Explorateur Orientation")
                st.markdown("""<div style="display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; padding:8px 0;">
<div style="background:#F8FAFC; border:2px solid #E2E8F0; border-radius:16px; padding:12px; text-align:center; flex:1; min-width:110px;">
<div style="font-size:28px;">🏫</div>
<div style="font-weight:800; font-size:14px;">Collège</div>
<span style="background:#1E3A8A; color:white; font-size:11px; padding:2px 10px; border-radius:999px;">Base</span>
</div>
<div style="font-size:20px; color:#94A3B8;">➔</div>
<div style="background:#EFF6FF; border:2px solid #BFDBFE; border-radius:16px; padding:12px; text-align:center; flex:1; min-width:110px;">
<div style="font-size:28px;">🏛️</div>
<div style="font-weight:800; font-size:14px;">Lycée</div>
<span style="background:#0EA5E9; color:white; font-size:11px; padding:2px 10px; border-radius:999px;">Spécialités</span>
</div>
<div style="font-size:20px; color:#94A3B8;">➔</div>
<div style="background:#FEF3C7; border:2px solid #FDE68A; border-radius:16px; padding:12px; text-align:center; flex:1; min-width:110px;">
<div style="font-size:28px;">🎓</div>
<div style="font-weight:800; font-size:14px;">Fac / Prépa</div>
<span style="background:#F59E0B; color:white; font-size:11px; padding:2px 10px; border-radius:999px;">Cap visé</span>
</div>
</div>""", unsafe_allow_html=True)
                b_o1, b_o2 = st.columns(2)
                if b_o1.button("➕ Ajouter & Analyser une note", use_container_width=True):
                    st.session_state.onglet_actif = "Notes"
                    st.rerun()
                if b_o2.button("🎓 Explorer les Lycées & Facs", use_container_width=True):
                    st.session_state.onglet_actif = "Orientation"
                    st.rerun()

        with c_bot2:
            with st.container(border=True):
                st.markdown("#### Quiz & Sauvegarde")
                st.markdown(f"""<div style="background:#F8FAFC; border-radius:14px; padding:10px 14px; margin-bottom:10px; display:flex; align-items:center; justify-content:space-between;">
<div>
<div style="font-weight:800; font-size:14px;">🎯 Mini-Quiz Éducatifs</div>
<div style="font-size:12px; color:#64748B;">Révise tes notions & gagne +30 XP</div>
</div>
<span style="font-size:18px;">⭐⭐⭐</span>
</div>
<div style="background:#F8FAFC; border-radius:14px; padding:10px 14px; margin-bottom:10px; display:flex; align-items:center; justify-content:space-between;">
<div>
<div style="font-weight:800; font-size:14px;">{profil['avatar']} Rang : {titre_rang}</div>
<div style="font-size:12px; color:#64748B;">Niveau {niveau} • {profil['xp']} XP</div>
</div>
<span style="font-size:20px;">{badge_rang}</span>
</div>""", unsafe_allow_html=True)
                if st.button("🧠 Lancer le Mini-Quiz", use_container_width=True):
                    st.session_state.onglet_actif = "Quiz"
                    st.rerun()

    # ==========================================================================
    # VUE 2 : NOTES & ANALYSE PÉDAGOGIQUE
    # ==========================================================================
    elif st.session_state.onglet_actif == "Notes":
        c_ng, c_nd = st.columns([1.2, 2])
        with c_ng:
            with st.container(border=True):
                st.markdown("### ➕ Ajouter & Analyser une note")
                mat_choisie = st.selectbox("Matière :", MATIERES_COLLEGE)
                if mat_choisie not in donnees:
                    donnees[mat_choisie] = {"coef": 3, "notes": []}

                with st.form("ajout_note_form", clear_on_submit=True):
                    note_v = st.number_input("Note (/20) :", 0.0, 20.0, 16.0, 0.5)
                    coef_v = st.selectbox("Coefficient :", [0.5, 1.0, 2.0, 3.0, 4.0], index=1)
                    if st.form_submit_button("✅ Enregistrer (+25 XP)", use_container_width=True):
                        donnees[mat_choisie]["notes"].append({"note": note_v, "coef": coef_v})
                        sauvegarder_donnees(donnees)
                        profil["xp"] += 25
                        sauvegarder_profil(profil)
                        st.session_state.dernier_feedback = generer_feedback_note(
                            mat_choisie, note_v, coef_v, profil["objectif"], profil["lycee_vise"]
                        )
                        if note_v >= profil["objectif"]:
                            st.balloons()
                        st.rerun()

        with c_nd:
            with st.container(border=True):
                st.markdown("### 📚 Suivi détaillé par matière")
                for mat_nom, inf in donnees.items():
                    moy_m = calculer_moyenne_matiere(inf["notes"])
                    verdict_m, _ = obtenir_verdict_et_couleur(moy_m)
                    note_nec = calculer_note_necessaire(inf["notes"], profil["objectif"], 1.0)
                    with st.expander(f"{mat_nom} — {f'{moy_m}/20 ({verdict_m})' if moy_m is not None else 'Aucune note'}", expanded=True):
                        if inf["notes"]:
                            st.write(" • ".join(f"**{n['note']}/20** *(coef {n.get('coef',1)})*" for n in inf["notes"]))
                            if moy_m < profil["objectif"]:
                                st.caption(f"💡 Vise **{min(20.0, note_nec)}/20** au prochain contrôle pour atteindre {profil['objectif']}/20.")
                            if st.button("🧹 Vider", key=f"v_{mat_nom}"):
                                inf["notes"].clear()
                                sauvegarder_donnees(donnees)
                                st.rerun()

    # ==========================================================================
    # VUE 3 : EXPLORATEUR D'ORIENTATION
    # ==========================================================================
    elif st.session_state.onglet_actif == "Orientation":
        with st.container(border=True):
            st.markdown("### 🎓 Explorateur d'Orientation")
            st.caption("⚠️ *Information indicative basée sur les paliers académiques généralement constatés — ne garantit pas l'admission officielle (voir Onisep et votre professeur principal).*")

            categories = ["Toutes les formations"] + sorted(list({v["categorie"] for v in BASE_ORIENTATION.values()}))
            cat_choisie = st.selectbox("Filtrer par catégorie :", categories)
            etabs_filtres = [k for k, v in BASE_ORIENTATION.items() if cat_choisie == "Toutes les formations" or v["categorie"] == cat_choisie]
            idx_def = etabs_filtres.index(profil["lycee_vise"]) if profil["lycee_vise"] in etabs_filtres else 0
            choix_etab = st.selectbox("Établissement ou filière :", etabs_filtres, index=idx_def)

            infos_e = BASE_ORIENTATION[choix_etab]
            _, statut_e, detail_e = analyser_adequation_etablissement(choix_etab, moy_gen, donnees, calculer_moyenne_matiere)

            co1, co2 = st.columns([2, 1])
            with co1:
                st.markdown(f"#### {choix_etab}")
                st.write(f"📍 **Zone :** {infos_e['ville']} | 🏷️ **Type :** {infos_e['categorie']}")
                st.write(f"📚 **Matières clés :** {', '.join(infos_e['matieres_cles'])}")
                st.info(detail_e)
            with co2:
                st.subheader(statut_e)
                if choix_etab != profil["lycee_vise"]:
                    if st.button("🎯 Définir comme mon cap", use_container_width=True):
                        profil["lycee_vise"] = choix_etab
                        sauvegarder_profil(profil)
                        st.rerun()

    # ==========================================================================
    # VUE 4 : MINI-QUIZ RÉINITIALISABLE
    # ==========================================================================
    elif st.session_state.onglet_actif == "Quiz":
        with st.container(border=True):
            cq1, cq2 = st.columns([3, 1.2])
            cq1.markdown("### 🧠 Mini-Quiz Rapide")
            if cq2.button("🔄 Réinitialiser", use_container_width=True):
                for i in range(len(QUIZ_EDUCATIFS)):
                    st.session_state.pop(f"quiz_{i}", None)
                st.rerun()

            for idx, q in enumerate(QUIZ_EDUCATIFS):
                with st.container(border=True):
                    st.markdown(f"**Question {idx+1} ({q['matiere']}) :** {q['question']}")
                    rep_u = st.radio("Réponse :", q["options"], key=f"quiz_{idx}", index=None)
                    if st.button("Vérifier", key=f"btn_q_{idx}"):
                        if rep_u == q["bonne"]:
                            st.success(f"✅ **Bravo !** {q['explication']} (+30 XP)")
                            profil["xp"] += 30
                            sauvegarder_profil(profil)
                        elif rep_u is not None:
                            st.error(f"❌ **Bonne réponse : {q['bonne']}.** {q['explication']}")

    # ==========================================================================
    # VUE 5 : PROFIL, FACTIONS & SAUVEGARDE PRIVÉE
    # ==========================================================================
    elif st.session_state.onglet_actif == "Profil":
        cp1, cp2 = st.columns(2)
        with cp1:
            with st.container(border=True):
                st.markdown("#### ⚙️ Mon Profil")
                nouv_av = st.selectbox("Avatar :", AVATARS_DISPO, index=AVATARS_DISPO.index(profil["avatar"]) if profil["avatar"] in AVATARS_DISPO else 0)
                nouv_ban = st.selectbox("Thème bannière :", list(BANNIERES_DISPO.keys()), index=list(BANNIERES_DISPO.keys()).index(profil["banniere"]) if profil["banniere"] in BANNIERES_DISPO else 0)
                nouv_lyc = st.selectbox("Cap visé :", list(BASE_ORIENTATION.keys()), index=list(BASE_ORIENTATION.keys()).index(profil["lycee_vise"]))
                nouv_obj = st.slider("Moyenne objectif :", 10.0, 20.0, float(profil["objectif"]), 0.5)
                if st.button("💾 Enregistrer", use_container_width=True):
                    profil["avatar"] = nouv_av
                    profil["banniere"] = nouv_ban
                    profil["lycee_vise"] = nouv_lyc
                    profil["objectif"] = nouv_obj
                    sauvegarder_profil(profil)
                    st.rerun()

                st.divider()
                st.markdown("#### 🔒 Sauvegarde personnelle")
                donnees_export = json.dumps({"profil": profil, "notes": donnees}, ensure_ascii=False, indent=2)
                st.download_button(
                    label="📥 Télécharger mes notes (.json)",
                    data=donnees_export,
                    file_name=f"sauvegarde_acconote_{profil['prenom']}.json",
                    mime="application/json",
                    use_container_width=True
                )

                if st.button("🔄 Déconnexion / Nouveau départ", use_container_width=True):
                    st.session_state.clear()
                    st.rerun()

        with cp2:
            with st.container(border=True):
                st.markdown("#### ⚔️ Bonus : Mes Factions par matière")
                for mat_s in ["📐 Mathématiques", "📚 Français", "🌍 Histoire-Géographie", "⚗️ Physique-Chimie"]:
                    facs = list(FACTIONS_PAR_MATIERE[mat_s].keys())
                    act = profil["factions_matieres"].get(mat_s, facs[0])
                    cf = st.selectbox(mat_s, facs, index=facs.index(act) if act in facs else 0, key=f"pf_{mat_s}")
                    if cf != act:
                        profil["factions_matieres"][mat_s] = cf
                        sauvegarder_profil(profil)
                        st.rerun()

