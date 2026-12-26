import html
from datetime import datetime
import streamlit as st

from acconote_bridge import charger_donnees_acconote, sauvegarder_donnees_acconote
from calculs import (
    calculer_moyenne_generale,
    calculer_moyenne_matiere,
    calculer_bilan_competences,
)
from mentor import (
    FACTIONS_PAR_MATIERE,
    MATIERES_COLLEGE,
    calculer_rang_avatar,
    charger_profil,
    sauvegarder_profil,
)
from orientation import BASE_ORIENTATION, analyser_adequation_etablissement
from exercices_db import NIVEAUX
from accoex_ui import afficher_module_accoex
from tutoriel_ui import afficher_tutoriel_interactif
from stripe_billing import (
    verifier_retour_paiement_stripe,
    afficher_boutique_acconote_plus,
    est_utilisateur_premium,
)
from outils_premium import afficher_simulateur_et_stats_avances
from pronote_sync import (
    CATALOGUE_ENT_PAPILLON,
    generer_edt_exemple,
    generer_competences_exemple,
    connecter_ent_direct_papillon,
    simuler_import_pronote,
)
from charte_rgpd import afficher_ecran_acceptation_charte, TEXTE_POLITIQUE_CONFIDENTIALITE
from graphique_bourse import afficher_graphique_bourse
from auth_acconote import (
    enregistrer_compte_email,
    verifier_connexion_email,
    reinitialiser_mdp_via_ent,
)
from securite import (
    nettoyer_texte,
    valider_email_strict,
    valider_robustesse_mdp,
    verifier_blocage_bruteforce,
    enregistrer_echec_login,
    reinitialiser_tentatives_login,
)
from publicite_sponsor import afficher_banniere_pub_non_ciblee

st.set_page_config(
    page_title="Acconote & AccoEx",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed",
)

MAP_MATIERES_ACCOEX = {
    "📐 Mathématiques": "📐 Mathématiques",
    "⚗️ Physique-Chimie": "⚛️ Physique-Chimie",
    "📚 Français": "🪶 Français & Philosophie",
    "🌍 Histoire-Géographie": "🏛️ Histoire-Géographie & EMC",
    "🧬 SVT": "🧬 SVT",
    "💻 Technologie": "⚛️ Physique-Chimie",
    "🇬🇧 Anglais": "🇬🇧 Anglais",
}

def est_en_vacances_scolaires(date_ref=None) -> tuple[bool, str]:
    d = (date_ref or datetime.now()).date()
    periodes_vacances = [
        (datetime(2025, 10, 18).date(), datetime(2025, 11, 3).date(), "Vacances de la Toussaint 🍂"),
        (datetime(2025, 12, 20).date(), datetime(2026, 1, 5).date(), "Vacances de Noël 🎄"),
        (datetime(2026, 2, 14).date(), datetime(2026, 3, 2).date(), "Vacances d'Hiver ❄️"),
        (datetime(2026, 4, 11).date(), datetime(2026, 4, 27).date(), "Vacances de Printemps 🌸"),
        (datetime(2026, 7, 4).date(), datetime(2026, 9, 1).date(), "Vacances d'Été ☀️"),
        (datetime(2026, 10, 17).date(), datetime(2026, 11, 2).date(), "Vacances de la Toussaint 🍂"),
        (datetime(2026, 12, 19).date(), datetime(2027, 1, 4).date(), "Vacances de Noël 🎄"),
    ]
    for debut, fin, nom_vac in periodes_vacances:
        if debut <= d <= fin:
            return True, nom_vac
    if d.weekday() >= 5:
        return True, "Week-end (pas de cours)"
    return False, ""

def charger_donnees():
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

def synchroniser_vers_accoex(profil_actuel: dict, donnees_notes: dict, moy_generale):
    bridge = charger_donnees_acconote()
    bridge["eleve"] = profil_actuel.get("prenom", "Élève Acconote")
    bridge["niveau"] = profil_actuel.get("classe", "4ème")
    bridge["note_visee"] = float(profil_actuel.get("objectif", 17.5))
    if moy_generale is not None:
        bridge["moyenne_generale"] = float(moy_generale)

    plus_basse_mat = None
    plus_basse_moy = 21.0
    notes_simplifiees = {}

    for mat_nom, inf in donnees_notes.items():
        mat_accoex = MAP_MATIERES_ACCOEX.get(mat_nom, mat_nom)
        liste_n = [float(x["note"]) for x in inf.get("notes", [])]
        notes_simplifiees[mat_accoex] = liste_n
        m_calculee = calculer_moyenne_matiere(inf.get("notes", []))
        if m_calculee is not None and m_calculee < plus_basse_moy:
            plus_basse_moy = m_calculee
            plus_basse_mat = mat_accoex

    bridge["matiere_prioritaire"] = plus_basse_mat or MAP_MATIERES_ACCOEX.get(
        profil_actuel.get("matiere_faible", "📐 Mathématiques"), "📐 Mathématiques"
    )
    bridge["notes_par_matiere"] = notes_simplifiees
    sauvegarder_donnees_acconote(bridge)
    return bridge
donnees = charger_donnees()
profil = charger_profil()
bridge_init = charger_donnees_acconote()
verifier_retour_paiement_stripe(profil)

niv_def = bridge_init.get("niveau", "4ème") if bridge_init.get("niveau") in NIVEAUX else "4ème"
defaults = {
    "charte_acceptee": bool(profil.get("charte_acceptee", False)) if profil else False,
    "onglet_mobile": "Accueil",
    "periode_bourse": "TRIM",
    "ambiance_acconote": "🏆 Excellence & Ambition",
    "accoex_theme": "Indigo Royal (Figma)",
    "accoex_niveau": niv_def,
    "accoex_matiere": bridge_init.get("matiere_prioritaire", "📐 Mathématiques"),
    "accoex_chapitre": None,
    "accoex_ecran": "parcours",
    "accoex_noeud_actuel": 0,
    "accoex_noeuds_valides": [],
    "accoex_index_ex": 0,
    "accoex_vies": 5,
    "accoex_vies_max": 5,
    "accoex_xp": int(bridge_init.get("xp_accoex", 750)),
    "acconote_plus": bool(profil.get("acconote_plus", False)) if profil else False,
    "show_pub_modal": False,
    "reponse_choisie": None,
    "reponse_validee": False,
    "est_correct": False,
    "afficher_indice": False,
    "jouer_transition_accoex": False,
    "afficher_tutoriel": True,
    "tuto_etape": 0,
    "emploi_du_temps": generer_edt_exemple(),
    "competences_eleve": generer_competences_exemple(),
    "pronote_connecte": bool(profil.get("ent_nom")) if profil else False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if not st.session_state.get("charte_acceptee"):
    afficher_ecran_acceptation_charte()
    st.stop()

if profil is None:
    st.markdown(
        '<div style="background:linear-gradient(135deg,#3B1D8C,#4F46E5);border-radius:22px;padding:18px;color:white;text-align:center;margin-bottom:12px;">'
        '<div style="font-size:34px;">🎓</div><div style="font-size:20px;font-weight:800;">Acconote & AccoEx</div></div>',
        unsafe_allow_html=True,
    )
    tab_creer, tab_login, tab_oubli = st.tabs(["🆕 Créer mon compte", "🔑 Se connecter", "🔄 Mot de passe oublié"])
    with tab_creer:
        with st.form("onboarding_complet_ent"):
            prenom = st.text_input("Ton prénom :", placeholder="Ex : Omar, Léo...")
            c1, c2 = st.columns(2)
            with c1:
                email_eleve = st.text_input("E-mail :", placeholder="exemple@email.com")
            with c2:
                mdp_acconote = st.text_input("Mot de passe :", type="password", placeholder="6 car. (lettres + chiffres)")
            c3, c4 = st.columns(2)
            with c3:
                classe = st.selectbox("Classe :", NIVEAUX, index=2)
            with c4:
                objectif = st.number_input("Objectif (/20) :", 10.0, 20.0, 16.5, 0.5)
            lycee_vise = st.selectbox("Cap visé :", list(BASE_ORIENTATION.keys()))
            ent_choisi_init = st.selectbox("ENT (optionnel) :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c5, c6 = st.columns(2)
            with c5:
                id_pronote_init = st.text_input("Identifiant ENT :")
            with c6:
                mdp_pronote_init = st.text_input("Mot de passe ENT :", type="password")
            b1, b2 = st.columns(2)
            with b1:
                valider_espace = st.form_submit_button("🚀 Créer mon compte", type="primary", use_container_width=True)
            with b2:
                valider_demo = st.form_submit_button("⚡ Tester démo ENT", use_container_width=True)
            if valider_espace or valider_demo:
                prenom_propre = nettoyer_texte(prenom, 40)
                ok_mdp, msg_mdp = valider_robustesse_mdp(mdp_acconote)
                if not prenom_propre:
                    st.error("Merci d'indiquer ton prénom.")
                elif not valider_email_strict(email_eleve):
                    st.error("Adresse e-mail invalide.")
                elif not ok_mdp:
                    st.error(msg_mdp)
                else:
                    factions_def = {m: list(FACTIONS_PAR_MATIERE[m].keys())[0] for m in MATIERES_COLLEGE}
                    nouveau_profil = {
                        "prenom": prenom_propre, "email": email_eleve.strip().lower(), "charte_acceptee": True,
                        "classe": classe, "lycee_vise": lycee_vise, "reve": "Progresser", "objectif": float(objectif),
                        "matiere_faible": "📐 Mathématiques", "factions_matieres": factions_def,
                        "avatar": "🧑‍🎓", "xp": 150, "acconote_plus": False,
                        "ent_nom": ent_choisi_init if (valider_demo or id_pronote_init.strip()) else "",
                    }
                    if valider_demo:
                        nd, ed, cd = simuler_import_pronote()
                        sauvegarder_donnees(nd)
                        st.session_state["emploi_du_temps"] = ed
                        st.session_state["competences_eleve"] = cd
                        st.session_state["pronote_connecte"] = True
                    elif id_pronote_init.strip() and mdp_pronote_init.strip():
                        ok_p, _, np, ep, cp = connecter_ent_direct_papillon(ent_choisi_init, id_pronote_init, mdp_pronote_init)
                        if ok_p:
                            if np is not None:
                                sauvegarder_donnees(np)
                            if ep:
                                st.session_state["emploi_du_temps"] = ep
                            if cp:
                                st.session_state["competences_eleve"] = cp
                            st.session_state["pronote_connecte"] = True
                    sauvegarder_profil(nouveau_profil)
                    enregistrer_compte_email(email_eleve, mdp_acconote, nouveau_profil, charger_donnees())
                    st.session_state["accoex_niveau"] = classe
                    st.session_state["afficher_tutoriel"] = True
                    st.session_state["tuto_etape"] = 0
                    synchroniser_vers_accoex(nouveau_profil, charger_donnees(), calculer_moyenne_generale(charger_donnees()))
                    st.rerun()
    with tab_login:
        with st.form("form_login_acconote"):
            email_log = st.text_input("E-mail Acconote :")
            mdp_log = st.text_input("Mot de passe :", type="password")
            if st.form_submit_button("🔓 Se connecter", type="primary", use_container_width=True):
                bloque, msg_b = verifier_blocage_bruteforce(email_log)
                if bloque:
                    st.error(msg_b)
                else:
                    ok_l, msg_l, c_data = verifier_connexion_email(email_log, mdp_log)
                    if ok_l and c_data:
                        reinitialiser_tentatives_login(email_log)
                        sauvegarder_profil(c_data["profil"])
                        sauvegarder_donnees(c_data.get("notes", charger_donnees()))
                        st.session_state["pronote_connecte"] = bool(c_data["profil"].get("ent_nom"))
                        st.rerun()
                    else:
                        enregistrer_echec_login(email_log)
                        st.error(msg_l)
    with tab_oubli:
        with st.form("form_reset_via_ent"):
            email_res = st.text_input("E-mail Acconote :")
            ent_rec = st.selectbox("ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            r1, r2 = st.columns(2)
            with r1:
                id_res = st.text_input("Identifiant ENT :")
            with r2:
                mdp_res = st.text_input("Mot de passe ENT :", type="password")
            nouv_mdp = st.text_input("Nouveau mot de passe Acconote :", type="password")
            if st.form_submit_button("🦋 Réinitialiser via ENT", type="primary", use_container_width=True):
                ok_m, msg_m = valider_robustesse_mdp(nouv_mdp)
                if not ok_m:
                    st.error(msg_m)
                else:
                    ok_r, msg_r = reinitialiser_mdp_via_ent(email_res, ent_rec, id_res, mdp_res, nouv_mdp)
                    st.success(msg_r) if ok_r else st.error(msg_r)
    st.stop()
is_plus = est_utilisateur_premium(profil)
if profil.get("lycee_vise") not in BASE_ORIENTATION:
    profil["lycee_vise"] = list(BASE_ORIENTATION.keys())[0]
profil.setdefault("avatar", "🧑‍🎓")
profil.setdefault("xp", 150)

AMBIANCES_ACCONOTE = {
    "🏆 Excellence & Ambition": {
        "bg": "linear-gradient(-45deg, #EEF2FF, #F8FAFC, #FEF3C7, #E0E7FF)",
        "symboles": ["🎓", "🏆", "⭐", "🎯", "📈", "✨"],
        "devise": "Avance à ton rythme, chaque étape compte ✨",
    },
    "🌿 Sérénité & Concentration": {
        "bg": "linear-gradient(-45deg, #ECFDF5, #F8FAFC, #E0F2FE, #D1FAE5)",
        "symboles": ["🧠", "📖", "🌿", "💡", "✍️", "✨"],
        "devise": "Calme, méthode et confiance en soi 🌿",
    },
    "🔥 Persévérance & Énergie 👑": {
        "bg": "linear-gradient(-45deg, #FFF7ED, #FED7AA, #FEF08A, #FCE7F3)",
        "symboles": ["🚀", "⚡", "🔥", "💪", "🏅", "✨"],
        "devise": "La régularité transforme l'effort en réussite 🚀",
    },
    "🌌 Horizon & Découverte 👑": {
        "bg": "linear-gradient(-45deg, #DBEAFE, #C7D2FE, #E0E7FF, #BAE6FD)",
        "symboles": ["🔭", "🌍", "🧭", "🪐", "💫", "🎓"],
        "devise": "Explore tes talents et construis ton avenir 🔭",
    },
}

amb_dispo = list(AMBIANCES_ACCONOTE.keys()) if is_plus else list(AMBIANCES_ACCONOTE.keys())[:2]
if st.session_state["ambiance_acconote"] not in amb_dispo:
    st.session_state["ambiance_acconote"] = amb_dispo[0]

moy_gen = calculer_moyenne_generale(donnees)
synchroniser_vers_accoex(profil, donnees, moy_gen)
moy_affichee = moy_gen if moy_gen is not None else 14.6

amb_cfg = AMBIANCES_ACCONOTE[st.session_state["ambiance_acconote"]]
syms = amb_cfg["symboles"]
pos_amb = [("7%", "14s", "0s"), ("26%", "18s", "2s"), ("48%", "15s", "4s"), ("70%", "19s", "1s"), ("86%", "16s", "3s")]
float_html = "".join(
    f'<div class="acco-sym" style="left:{lp};animation-duration:{ds};animation-delay:{dl};">{syms[i % len(syms)]}</div>'
    for i, (lp, ds, dl) in enumerate(pos_amb)
)

if st.session_state.onglet_mobile != "AccoEx":
    st.markdown(
        f"""
        <style>
        html, body, [data-testid="stAppViewContainer"] {{
            background: {amb_cfg["bg"]} !important;
            background-size: 300% 300% !important;
            animation: accoBgWave 14s ease infinite !important;
            color: #1E1B4B;
        }}
        @keyframes accoBgWave {{ 0% {{ background-position: 0% 50%; }} 50% {{ background-position: 100% 50%; }} 100% {{ background-position: 0% 50%; }} }}
        .acco-sky {{ position: fixed; inset: 0; pointer-events: none !important; z-index: 0 !important; overflow: hidden; }}
        .acco-sym {{ position: absolute; font-size: 1.45rem; opacity: 0.28; animation: accoFloat linear infinite; }}
        @keyframes accoFloat {{ 0% {{ transform: translateY(105vh) rotate(-10deg); opacity: 0; }} 25% {{ opacity: 0.35; }} 80% {{ opacity: 0.3; }} 100% {{ transform: translateY(-10vh) rotate(12deg); opacity: 0; }} }}
        [data-testid="stHeader"] {{ background: transparent !important; }}
        .block-container {{ max-width: 495px !important; padding-top: 0.65rem !important; padding-bottom: 6.5rem !important; position: relative; z-index: 2; }}
        .acconote-card {{ background: rgba(255,255,255,0.95); border-radius: 18px; padding: 12px 15px; box-shadow: 0 4px 14px rgba(30, 27, 75, 0.06); border: 1px solid #E2E8F0; margin-bottom: 10px; }}
        div.stButton > button {{
            border-radius: 16px !important; font-weight: 800 !important;
            background: linear-gradient(180deg, #FFFFFF 0%, #F5F3FF 100%) !important;
            color: #4C1D95 !important; border: 1.5px solid #C4B5FD !important;
            box-shadow: 0 4px 0 #DDD6FE !important;
        }}
        div.stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #5B21B6 0%, #4F46E5 55%, #3B82F6 100%) !important;
            color: #FFFFFF !important; border: none !important;
            box-shadow: 0 6px 16px rgba(79, 70, 229, 0.32) !important;
        }}
        </style>
        <div class="acco-sky">{float_html}</div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <style>
    div[data-testid="stVerticalBlock"]:has(> div > div > #nav-papillon-anchor) {
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 999999 !important;
        background: rgba(255, 255, 255, 0.97) !important;
        backdrop-filter: blur(16px) !important;
        border-top: 1px solid #E2E8F0 !important;
        padding: 4px 6px 8px 6px !important;
        max-width: 505px !important;
        margin: 0 auto !important;
        box-shadow: 0 -4px 18px rgba(15, 23, 42, 0.08) !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div > div > #nav-papillon-anchor) button {
        padding: 2px 0px !important;
        font-size: 0.65rem !important;
        line-height: 1.1 !important;
        min-height: 40px !important;
        border: none !important;
        background: transparent !important;
        color: #64748B !important;
        box-shadow: none !important;
    }
    div[data-testid="stVerticalBlock"]:has(> div > div > #nav-papillon-anchor) button[kind="primary"] {
        background: #EEF2FF !important;
        color: #4F46E5 !important;
        border-radius: 12px !important;
        font-weight: 900 !important;
        box-shadow: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("afficher_tutoriel") and st.session_state.onglet_mobile != "AccoEx":
    afficher_tutoriel_interactif(profil)

if st.session_state.onglet_mobile == "Accueil":
    st.markdown(
        f'<div style="padding:4px 4px 10px 4px;">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;">'
        f'<div style="font-weight:900;font-size:20px;color:#1E1B4B;display:flex;align-items:center;gap:7px;"><span>🎓</span><span>Acconote</span></div>'
        f'<div style="background:linear-gradient(135deg,#6366F1,#4F46E5);color:#FFFFFF;border-radius:999px;padding:5px 13px;font-size:12px;font-weight:800;">'
        f'{html.escape(profil["prenom"])} • {html.escape(profil["classe"])}</div></div>'
        f'<div style="font-size:11.5px;color:#5B21B6;font-weight:700;margin-top:4px;padding-left:2px;">{html.escape(amb_cfg["devise"])}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    afficher_graphique_bourse(donnees, moy_affichee, float(profil["objectif"]))

    en_vacances, nom_vacances = est_en_vacances_scolaires()
    if en_vacances:
        st.markdown(
            f'<div class="acconote-card" style="display:flex;align-items:center;justify-content:space-between;background:linear-gradient(135deg,#FFFBEB,#FEF3C7);border-color:#FCD34D;">'
            f'<div style="display:flex;align-items:center;gap:11px;">'
            f'<div style="background:#FFFFFF;border-radius:13px;width:40px;height:40px;display:flex;align-items:center;justify-content:center;font-size:20px;">🏖️</div>'
            f'<div><div style="font-size:11px;color:#B45309;font-weight:800;">{html.escape(nom_vacances)}</div>'
            f'<div style="font-size:14.5px;font-weight:900;color:#78350F;">Aucun cours aujourd\'hui</div>'
            f'<div style="font-size:11px;color:#92400E;">Profite pour réviser 10 min sur AccoEx</div></div></div>'
            f'<span style="background:#F59E0B;color:#FFFFFF;font-size:10.5px;font-weight:800;padding:4px 9px;border-radius:999px;">Repos</span></div>',
            unsafe_allow_html=True,
        )
    else:
        jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
        jour_actuel = jours_semaine[min(4, datetime.now().weekday())]
        cours_jour = st.session_state["emploi_du_temps"].get(jour_actuel, [])
        prochain_mat = cours_jour[0]["matiere"] if cours_jour else "📐 Mathématiques"
        prochain_h = f"{cours_jour[0]['heure']} • Salle {cours_jour[0].get('salle', '204')}" if cours_jour else "10h00 – 11h00 • Salle 204"
        badge_jour_style = "background:linear-gradient(135deg,#6366F1,#4F46E5);color:#FFFFFF;font-size:11px;font-weight:800;padding:5px 10px;border-radius:999px;"

        st.markdown(
            f'<div class="acconote-card" style="display:flex;align-items:center;justify-content:space-between;">'
            f'<div style="display:flex;align-items:center;gap:11px;">'
            f'<div style="background:#EEF2FF;border-radius:13px;width:40px;height:40px;display:flex;align-items:center;justify-content:center;font-size:20px;">📖</div>'
            f'<div><div style="font-size:11px;color:#64748B;font-weight:700;">Prochain cours</div>'
            f'<div style="font-size:15px;font-weight:900;color:#1E1B4B;">{html.escape(prochain_mat)}</div>'
            f'<div style="font-size:11px;color:#94A3B8;">{html.escape(prochain_h)}</div></div></div>'
            f'<span style="{badge_jour_style}">{jour_actuel}</span></div>',
            unsafe_allow_html=True,
        )

    m_cols = st.columns(3, gap="small")
    cartes_mat = [
        ("📐 Mathématiques", "Maths", "#ECFDF5", "#059669", "📐"),
        ("⚗️ Physique-Chimie", "Physique", "#EFF6FF", "#2563EB", "⚗️"),
        ("📚 Français", "Français", "#FFF7ED", "#EA580C", "📖"),
    ]
    for idx_m, (cle_m, nom_c, bg_c, txt_c, ico_m) in enumerate(cartes_mat):
        mm = calculer_moyenne_matiere(donnees.get(cle_m, {}).get("notes", []))
        mm_txt = str(round(mm, 1)).replace(".", ",") if mm is not None else "—"
        with m_cols[idx_m]:
            st.markdown(
                f'<div style="background:{bg_c};border:1px solid {txt_c}25;border-radius:18px;padding:11px 8px;text-align:center;">'
                f'<div style="font-size:12px;font-weight:800;color:#1E1B4B;">{nom_c}</div>'
                f'<div style="font-size:18px;font-weight:900;color:{txt_c};margin:3px 0;">{mm_txt}<span style="font-size:11px;color:#64748B;"> /20</span></div>'
                f'<div style="font-size:16px;">{ico_m}</div></div>',
                unsafe_allow_html=True,
            )

    if not is_plus:
        if st.button("👑 Acconote+ — Plus de fonctionnalités, plus de réussite  ›", key="btn_home_plus", use_container_width=True):
            st.session_state["onglet_mobile"] = "Plus"
            st.rerun()

    if st.button("🚀  Accéder à AccoEx  ›", key="btn_home_accoex", type="primary", use_container_width=True):
        st.session_state["jouer_transition_accoex"] = True
        st.session_state["onglet_mobile"] = "AccoEx"
        st.rerun()

    afficher_banniere_pub_non_ciblee(is_plus, emplacement="accueil")

elif st.session_state.onglet_mobile == "EDT":
    st.markdown("### 📅 Emploi du temps")
    en_vacances, nom_vacances = est_en_vacances_scolaires()
    if en_vacances:
        st.info(f"🏖️ **{nom_vacances}** : aucun cours prévu aujourd'hui. Voici ton emploi du temps habituel pour la reprise :")
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_defaut = jours_semaine[min(4, datetime.now().weekday())]
    jour_sel = st.radio("Semaine :", jours_semaine, index=jours_semaine.index(jour_defaut), horizontal=True) if is_plus else jour_defaut
    if not is_plus:
        st.caption(f"Cours du jour (**{jour_defaut}**). Semaine complète dans Acconote+ 👑.")
    for c in st.session_state["emploi_du_temps"].get(jour_sel, []):
        st.markdown(
            f'<div class="acconote-card" style="padding:10px 14px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;">'
            f'<div><b>{html.escape(c.get("matiere", ""))}</b><div style="font-size:11.5px;color:#64748B;">Salle {html.escape(str(c.get("salle", "—")))}</div></div>'
            f'<div style="background:#EEF2FF;color:#4F46E5;font-weight:800;padding:3px 9px;border-radius:9px;font-size:11.5px;">{html.escape(c.get("heure", ""))}</div></div>',
            unsafe_allow_html=True,
        )

elif st.session_state.onglet_mobile == "Notes":
    st.markdown("### 📊 Notes, Simulation & Orientation")
    tab_n, tab_sim, tab_ori = st.tabs(["📝 Notes", "🔮 Simulateur 👑", "🎓 Orientation"])
    with tab_n:
        with st.expander("➕ Ajouter une note", expanded=False):
            with st.form("form_ajout_note"):
                mat_sel = st.selectbox("Matière :", list(donnees.keys()))
                c1, c2 = st.columns(2)
                with c1:
                    val_note = st.number_input("Note (/20) :", 0.0, 20.0, 15.0, 0.25)
                with c2:
                    coef_note = st.number_input("Coefficient :", 0.5, 10.0, 1.0, 0.5)
                titre_note = st.text_input("Intitulé :", placeholder="Ex : DS Fractions")
                if st.form_submit_button("✅ Enregistrer", type="primary", use_container_width=True):
                    if not is_plus and len(donnees[mat_sel].get("notes", [])) >= 3:
                        st.warning("Avant-goût limité à 3 notes par matière. Passe à Acconote+ 👑 pour l'illimité.")
                    else:
                        donnees[mat_sel]["notes"].append({
                            "note": float(val_note), "coef": float(coef_note),
                            "titre": nettoyer_texte(titre_note, 40) or "Devoir", "date": datetime.now().strftime("%d/%m"),
                        })
                        sauvegarder_donnees(donnees)
                        synchroniser_vers_accoex(profil, donnees, calculer_moyenne_generale(donnees))
                        st.rerun()
        for mat_nom, inf in donnees.items():
            m_mat = calculer_moyenne_matiere(inf.get("notes", []))
            m_txt = f"{str(round(m_mat, 2)).replace('.', ',')}/20" if m_mat is not None else "—"
            tag = "" if is_plus else f" ({len(inf.get('notes', []))}/3)"
            with st.expander(f"{mat_nom} — {m_txt}{tag}", expanded=False):
                for idx_n, n_item in enumerate(inf.get("notes", [])):
                    cn1, cn2 = st.columns([4, 1])
                    with cn1:
                        st.write(f"**{n_item['note']}/20** (coef {n_item['coef']}) — {n_item.get('titre', 'Devoir')}")
                    with cn2:
                        if st.button("🗑️", key=f"del_n_{mat_nom}_{idx_n}"):
                            inf["notes"].pop(idx_n)
                            sauvegarder_donnees(donnees)
                            st.rerun()
    with tab_sim:
        afficher_simulateur_et_stats_avances(donnees, profil)
    with tab_ori:
        _, statut_ori, detail_ori = analyser_adequation_etablissement(profil["lycee_vise"], moy_gen, donnees, calculer_moyenne_matiere)
        st.info(f"**{statut_ori}**\n\n{detail_ori}")

elif st.session_state.onglet_mobile == "AccoEx":
    afficher_module_accoex(profil, moy_affichee, is_plus)

elif st.session_state.onglet_mobile == "Plus":
    afficher_boutique_acconote_plus(profil)

elif st.session_state.onglet_mobile == "Profil":
    st.markdown("### 👤 Profil, Ambiance & ENT")
    choix_amb = st.selectbox("🎨 Fond d'écran animé :", amb_dispo, index=amb_dispo.index(st.session_state["ambiance_acconote"]))
    if choix_amb != st.session_state["ambiance_acconote"]:
        st.session_state["ambiance_acconote"] = choix_amb
        st.rerun()

    if st.button("🎓 Revoir le tutoriel visuel guidé", use_container_width=True):
        st.session_state["afficher_tutoriel"] = True
        st.session_state["tuto_etape"] = 0
        st.session_state["onglet_mobile"] = "Accueil"
        st.rerun()

    with st.expander("🦋 Connexion / Changement ENT", expanded=not st.session_state.get("pronote_connecte")):
        with st.form("papillon_ent_profil"):
            ent_q = st.selectbox("ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            q1, q2 = st.columns(2)
            with q1:
                id_q = st.text_input("Identifiant ENT :")
            with q2:
                mdp_q = st.text_input("Mot de passe ENT :", type="password")
            b1, b2 = st.columns(2)
            with b1:
                if st.form_submit_button("🦋 Connecter ENT", type="primary", use_container_width=True):
                    ok_p, msg_p, np, ep, cp = connecter_ent_direct_papillon(ent_q, id_q, mdp_q)
                    if ok_p:
                        if np is not None:
                            sauvegarder_donnees(np)
                        if ep:
                            st.session_state["emploi_du_temps"] = ep
                        if cp:
                            st.session_state["competences_eleve"] = cp
                        st.session_state["pronote_connecte"] = True
                        profil["ent_nom"] = ent_q
                        sauvegarder_profil(profil)
                        st.rerun()
                    else:
                        st.error(msg_p[:160])
            with b2:
                if st.form_submit_button("⚡ Démo ENT", use_container_width=True):
                    nd, ed, cd = simuler_import_pronote()
                    sauvegarder_donnees(nd)
                    st.session_state["emploi_du_temps"] = ed
                    st.session_state["competences_eleve"] = cd
                    st.session_state["pronote_connecte"] = True
                    profil["ent_nom"] = ent_q
                    sauvegarder_profil(profil)
                    st.rerun()
    with st.form("form_edit_profil"):
        nouv_prenom = st.text_input("Prénom :", value=profil.get("prenom", ""))
        nouv_classe = st.selectbox("Classe :", NIVEAUX, index=NIVEAUX.index(profil.get("classe", "4ème")) if profil.get("classe") in NIVEAUX else 2)
        nouv_obj = st.number_input("Objectif (/20) :", 10.0, 20.0, float(profil.get("objectif", 16.5)), 0.5)
        nouv_lycee = st.selectbox("Cap visé :", list(BASE_ORIENTATION.keys()), index=list(BASE_ORIENTATION.keys()).index(profil["lycee_vise"]))
        if st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True):
            profil["prenom"] = nettoyer_texte(nouv_prenom, 40) or profil["prenom"]
            profil["classe"] = nouv_classe
            profil["objectif"] = float(nouv_obj)
            profil["lycee_vise"] = nouv_lycee
            st.session_state["accoex_niveau"] = nouv_classe
            sauvegarder_profil(profil)
            st.rerun()
    with st.expander("🛡️ Charte RGPD & Déconnexion"):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)
        if st.button("🚪 Se déconnecter", use_container_width=True):
            for kr in ["profil", "notes_utilisateur"]:
                st.session_state.pop(kr, None)
            sauvegarder_profil(None)
            st.rerun()

with st.container():
    st.markdown('<div id="nav-papillon-anchor"></div>', unsafe_allow_html=True)
    nav_cols = st.columns(6, gap="small")
    onglets_cfg = [
        ("🏠\nAccueil", "Accueil"),
        ("📅\nEDT", "EDT"),
        ("📊\nNotes", "Notes"),
        ("🚀\nAccoEx", "AccoEx"),
        ("👑\nPlus", "Plus"),
        ("👤\nProfil", "Profil"),
    ]
    for idx, (label_tab, code_tab) in enumerate(onglets_cfg):
        with nav_cols[idx]:
            if st.button(
                label_tab,
                key=f"mob_nav_{code_tab}",
                type="primary" if st.session_state.onglet_mobile == code_tab else "secondary",
                use_container_width=True,
            ):
                if code_tab == "AccoEx" and st.session_state.onglet_mobile != "AccoEx":
                    st.session_state["jouer_transition_accoex"] = True
                st.session_state.onglet_mobile = code_tab
                st.rerun()
