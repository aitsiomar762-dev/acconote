import json
import html
from datetime import datetime
import streamlit as st

from acconote_bridge import charger_donnees_acconote, sauvegarder_donnees_acconote
from calculs import (
    calculer_moyenne_generale,
    calculer_moyenne_matiere,
    detecter_systeme_evaluation,
    calculer_bilan_competences,
)
from mentor import (
    AVATARS_DISPO,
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
    demander_code_recuperation,
    reinitialiser_mot_de_passe,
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
    page_title="Acconote & AccoEx — Coach Scolaire",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed",
)

AMBIANCES_ACCONOTE = {
    "🏆 Excellence & Ambition": {
        "bg": "linear-gradient(180deg, #EEF2FF 0%, #F8FAFC 45%, #EEF2FF 100%)",
        "devise": "Avance à ton rythme, chaque étape compte.",
    },
    "🌿 Sérénité & Concentration": {
        "bg": "linear-gradient(180deg, #ECFDF5 0%, #F8FAFC 45%, #E0F2FE 100%)",
        "devise": "Calme, méthode et confiance en soi.",
    },
    "🔥 Persévérance & Énergie": {
        "bg": "linear-gradient(180deg, #FFF7ED 0%, #F8FAFC 45%, #FEF3C7 100%)",
        "devise": "La régularité transforme l'effort en réussite.",
    },
    "🌌 Horizon & Découverte": {
        "bg": "linear-gradient(180deg, #EFF6FF 0%, #F8FAFC 45%, #E0E7FF 100%)",
        "devise": "Explore tes talents et construis ton avenir.",
    },
}

MAP_MATIERES_ACCOEX = {
    "📐 Mathématiques": "📐 Mathématiques",
    "⚗️ Physique-Chimie": "⚛️ Physique-Chimie",
    "📚 Français": "🪶 Français & Philosophie",
    "🌍 Histoire-Géographie": "🏛️ Histoire-Géographie & EMC",
    "🧬 SVT": "🧬 SVT",
    "💻 Technologie": "⚛️ Physique-Chimie",
    "🇬🇧 Anglais": "🇬🇧 Anglais",
}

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

    if plus_basse_mat:
        bridge["matiere_prioritaire"] = plus_basse_mat
    else:
        mat_faible = profil_actuel.get("matiere_faible", "📐 Mathématiques")
        bridge["matiere_prioritaire"] = MAP_MATIERES_ACCOEX.get(mat_faible, "📐 Mathématiques")

    bridge["notes_par_matiere"] = notes_simplifiees
    sauvegarder_donnees_acconote(bridge)
    return bridge
donnees = charger_donnees()
profil = charger_profil()
bridge_init = charger_donnees_acconote()

verifier_retour_paiement_stripe(profil)

niv_def = bridge_init.get("niveau", "4ème")
if niv_def not in NIVEAUX:
    niv_def = "4ème"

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
    "afficher_ecran_bienvenue_plus": False,
    "emploi_du_temps": generer_edt_exemple(),
    "competences_eleve": generer_competences_exemple(),
    "pronote_connecte": bool(profil.get("ent_nom")) if profil else False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if profil is not None and profil.get("acconote_plus"):
    st.session_state["acconote_plus"] = True

if not st.session_state.get("charte_acceptee"):
    afficher_ecran_acceptation_charte()
    st.stop()

if profil is None:
    st.markdown(
        '<div style="background:linear-gradient(135deg,#3B1D8C,#4F46E5);border-radius:24px;padding:20px;color:white;text-align:center;margin-bottom:14px;">'
        '<div style="font-size:38px;">🎓</div>'
        '<div style="font-size:21px;font-weight:800;">Acconote & AccoEx</div>'
        '<div style="font-size:12.5px;opacity:0.9;">Crée ton compte sécurisé ou connecte-toi</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    tab_creer, tab_login, tab_oubli = st.tabs(["🆕 Créer mon compte", "🔑 Se connecter", "🔄 Mot de passe oublié"])

    with tab_creer:
        with st.form("onboarding_complet_ent"):
            prenom = st.text_input("Ton prénom :", placeholder="Ex : Omar, Léo, Yasmine...")
            c_em1, c_em2 = st.columns(2)
            with c_em1:
                email_eleve = st.text_input("Adresse e-mail :", placeholder="exemple@email.com")
            with c_em2:
                mdp_acconote = st.text_input("Mot de passe Acconote :", type="password", placeholder="6 car. (lettres + chiffres)")
            c_cl1, c_cl2 = st.columns(2)
            with c_cl1:
                classe = st.selectbox("Ta classe :", NIVEAUX, index=2)
            with c_cl2:
                objectif = st.number_input("Objectif moyenne (/20) :", 10.0, 20.0, 16.5, 0.5)
            lycee_vise = st.selectbox("Cap / Établissement visé :", list(BASE_ORIENTATION.keys()))

            st.markdown("---")
            st.markdown("#### 🦋 Liaison ENT / Pronote (optionnel)")
            ent_choisi_init = st.selectbox("Ton ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c_pr_i1, c_pr_i2 = st.columns(2)
            with c_pr_i1:
                id_pronote_init = st.text_input("Identifiant ENT :")
            with c_pr_i2:
                mdp_pronote_init = st.text_input("Mot de passe ENT :", type="password")

            c_sub1, c_sub2 = st.columns(2)
            with c_sub1:
                valider_espace = st.form_submit_button("🚀 Créer mon espace", type="primary", use_container_width=True)
            with c_sub2:
                valider_rapide_email = st.form_submit_button("⚡ Tester démo ENT", use_container_width=True)

            if valider_espace or valider_rapide_email:
                prenom_propre = nettoyer_texte(prenom, 40)
                ok_mdp, msg_mdp = valider_robustesse_mdp(mdp_acconote)
                if not prenom_propre:
                    st.error("Merci d'indiquer ton prénom.")
                elif not valider_email_strict(email_eleve):
                    st.error("Merci d'indiquer une adresse e-mail valide.")
                elif not ok_mdp:
                    st.error(msg_mdp)
                else:
                    factions_defaut = {m: list(FACTIONS_PAR_MATIERE[m].keys())[0] for m in MATIERES_COLLEGE}
                    ent_retenu_init = ent_choisi_init if (valider_rapide_email or id_pronote_init.strip()) else ""

                    nouveau_profil = {
                        "prenom": prenom_propre,
                        "email": email_eleve.strip().lower(),
                        "charte_acceptee": True,
                        "classe": classe,
                        "lycee_vise": lycee_vise,
                        "reve": "Progresser sereinement",
                        "objectif": float(objectif),
                        "matiere_faible": "📐 Mathématiques",
                        "factions_matieres": factions_defaut,
                        "avatar": "🧑‍🎓",
                        "banniere": "🏆 Excellence & Ambition",
                        "xp": 150,
                        "acconote_plus": False,
                        "ent_nom": ent_retenu_init,
                    }

                    if valider_rapide_email:
                        notes_d, edt_d, comp_d = simuler_import_pronote()
                        sauvegarder_donnees(notes_d)
                        st.session_state["emploi_du_temps"] = edt_d
                        st.session_state["competences_eleve"] = comp_d
                        st.session_state["pronote_connecte"] = True
                    elif id_pronote_init.strip() and mdp_pronote_init.strip():
                        ok_p, msg_p, notes_p, edt_p, comp_p = connecter_ent_direct_papillon(
                            ent_choisi_init, id_pronote_init, mdp_pronote_init
                        )
                        if ok_p:
                            if notes_p is not None:
                                sauvegarder_donnees(notes_p)
                            if edt_p:
                                st.session_state["emploi_du_temps"] = edt_p
                            if comp_p:
                                st.session_state["competences_eleve"] = comp_p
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
            email_log = st.text_input("Ton adresse e-mail Acconote :", placeholder="exemple@email.com")
            mdp_log = st.text_input("Ton mot de passe Acconote :", type="password")
            if st.form_submit_button("🔓 Se connecter", type="primary", use_container_width=True):
                bloque, msg_bloque = verifier_blocage_bruteforce(email_log)
                if bloque:
                    st.error(msg_bloque)
                else:
                    ok_l, msg_l, compte_data = verifier_connexion_email(email_log, mdp_log)
                    if ok_l and compte_data:
                        reinitialiser_tentatives_login(email_log)
                        profil_charge = compte_data["profil"]
                        sauvegarder_profil(profil_charge)
                        sauvegarder_donnees(compte_data.get("notes", charger_donnees()))
                        st.session_state["pronote_connecte"] = bool(profil_charge.get("ent_nom"))
                        st.rerun()
                    else:
                        enregistrer_echec_login(email_log)
                        st.error(msg_l)

    with tab_oubli:
        st.caption("Réinitialise ton mot de passe Acconote en confirmant ton identité avec ton ENT.")
        with st.form("form_reset_via_ent"):
            email_ent_res = st.text_input("Ton e-mail Acconote :")
            ent_recup = st.selectbox("Ton ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c_re1, c_re2 = st.columns(2)
            with c_re1:
                id_ent_res = st.text_input("Identifiant ENT :")
            with c_re2:
                mdp_ent_res = st.text_input("Mot de passe ENT :", type="password")
            nouv_mdp_ent_res = st.text_input("Nouveau mot de passe Acconote (6 car., lettres + chiffres) :", type="password")

            if st.form_submit_button("🦋 Vérifier mon ENT & changer le mot de passe", type="primary", use_container_width=True):
                ok_mdp_e, msg_mdp_e = valider_robustesse_mdp(nouv_mdp_ent_res)
                if not ok_mdp_e:
                    st.error(msg_mdp_e)
                else:
                    ok_re, msg_re = reinitialiser_mdp_via_ent(
                        email_ent_res, ent_recup, id_ent_res, mdp_ent_res, nouv_mdp_ent_res
                    )
                    if ok_re:
                        st.success(msg_re)
                    else:
                        st.error(msg_re)

    st.stop()
is_plus = est_utilisateur_premium(profil)

if profil.get("lycee_vise") not in BASE_ORIENTATION:
    profil["lycee_vise"] = list(BASE_ORIENTATION.keys())[0]
profil.setdefault("avatar", "🧑‍🎓")
profil.setdefault("xp", 150)

moy_gen = calculer_moyenne_generale(donnees)
bridge_data = synchroniser_vers_accoex(profil, donnees, moy_gen)
xp_total = profil["xp"] + int(st.session_state["accoex_xp"])
niveau_xp, titre_rang, badge_rang = calculer_rang_avatar(xp_total)
moy_affichee = moy_gen if moy_gen is not None else 16.8

if st.session_state.onglet_mobile != "AccoEx":
    amb_cfg = AMBIANCES_ACCONOTE.get(st.session_state["ambiance_acconote"], AMBIANCES_ACCONOTE["🏆 Excellence & Ambition"])
    st.markdown(
        f"""
        <style>
        html, body, [data-testid="stAppViewContainer"] {{ background: {amb_cfg["bg"]} !important; color: #1E1B4B; }}
        [data-testid="stHeader"] {{ background: transparent !important; }}
        .block-container {{ max-width: 495px !important; padding-top: 0.7rem !important; padding-bottom: 6.2rem !important; }}
        .acconote-top-bar {{ background: linear-gradient(135deg, #3B1D8C 0%, #4F46E5 100%); border-radius: 22px; padding: 14px 16px; color: #FFFFFF; margin-bottom: 10px; box-shadow: 0 8px 22px rgba(59, 29, 140, 0.25); }}
        .moy-hero-card {{ background: linear-gradient(135deg, #2563EB 0%, #4F46E5 55%, #3B82F6 100%); border-radius: 22px; padding: 18px 20px; color: #FFFFFF; margin-bottom: 10px; box-shadow: 0 10px 24px rgba(37, 99, 235, 0.28); }}
        .acconote-card {{ background: #FFFFFF; border-radius: 20px; padding: 13px 16px; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06); border: 1px solid #E2E8F0; margin-bottom: 10px; }}
        div.stButton > button {{ border-radius: 14px !important; font-weight: 700 !important; border: 1px solid #CBD5E1 !important; background-color: #FFFFFF !important; color: #1E1B4B !important; }}
        div.stButton > button[kind="primary"] {{ background: linear-gradient(90deg, #5B21B6, #4F46E5) !important; color: #FFFFFF !important; border: none !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"]:first-of-type {
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 9999 !important;
        background: rgba(255, 255, 255, 0.96) !important;
        backdrop-filter: blur(16px) !important;
        border-top: 1px solid #E2E8F0 !important;
        padding: 6px 8px 10px 8px !important;
        max-width: 515px !important;
        margin: 0 auto !important;
        box-shadow: 0 -6px 20px rgba(15, 23, 42, 0.08) !important;
    }
    div[data-testid="stHorizontalBlock"]:first-of-type button {
        padding: 4px 1px !important;
        font-size: 0.72rem !important;
        line-height: 1.15 !important;
        min-height: 46px !important;
        border: none !important;
        background: transparent !important;
        color: #475569 !important;
        box-shadow: none !important;
    }
    div[data-testid="stHorizontalBlock"]:first-of-type button[kind="primary"] {
        background: #EEF2FF !important;
        color: #4F46E5 !important;
        border-radius: 14px !important;
        font-weight: 800 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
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

if st.session_state.get("afficher_tutoriel") and st.session_state.onglet_mobile != "AccoEx":
    afficher_tutoriel_interactif(profil)

if st.session_state.onglet_mobile == "Accueil":
    st.markdown(
        f'<div class="acconote-top-bar">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;">'
        f'<div style="display:flex;align-items:center;gap:8px;font-weight:900;font-size:19px;"><span>🎓</span><span>Acconote</span></div>'
        f'<div style="background:rgba(255,255,255,0.18);border-radius:999px;padding:4px 11px;font-size:12px;font-weight:700;">'
        f'{profil["avatar"]} {html.escape(profil["prenom"])} • {html.escape(profil["classe"])}</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    moy_str = str(round(moy_affichee, 1)).replace(".", ",")
    obj_str = str(profil["objectif"]).replace(".", ",")
    st.markdown(
        f'<div class="moy-hero-card">'
        f'<div style="font-size:13px;font-weight:700;opacity:0.92;">📊 Moyenne générale</div>'
        f'<div style="display:flex;align-items:baseline;justify-content:space-between;margin-top:4px;">'
        f'<div><span style="font-size:38px;font-weight:900;">{moy_str}</span><span style="font-size:18px;opacity:0.85;"> / 20</span>'
        f'<span style="color:#4ADE80;font-weight:800;font-size:14px;margin-left:8px;">↗ Objectif {obj_str}</span></div>'
        f'<div style="font-size:30px;">📈</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_actuel = jours_semaine[min(4, datetime.now().weekday())]
    cours_jour = st.session_state["emploi_du_temps"].get(jour_actuel, [])
    prochain_mat = cours_jour[0]["matiere"] if cours_jour else "📐 Mathématiques"
    prochain_h = f"{jour_actuel} • {cours_jour[0]['heure']}" if cours_jour else "Demain • 08h00"

    st.markdown(
        f'<div class="acconote-card" style="display:flex;align-items:center;justify-content:space-between;">'
        f'<div style="display:flex;align-items:center;gap:12px;">'
        f'<div style="background:#EEF2FF;border-radius:14px;width:44px;height:44px;display:flex;align-items:center;justify-content:center;font-size:22px;">🧮</div>'
        f'<div><div style="font-size:11.5px;color:#64748B;font-weight:700;">Prochain cours</div>'
        f'<div style="font-size:16px;font-weight:900;color:#1E1B4B;">{html.escape(prochain_mat)}</div>'
        f'<div style="font-size:11.5px;color:#64748B;">{html.escape(prochain_h)}</div></div></div>'
        f'<span style="color:#94A3B8;font-size:20px;font-weight:800;">›</span></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="font-weight:800;font-size:15px;color:#1E1B4B;margin:6px 0;">🎒 Mes matières</div>', unsafe_allow_html=True)
    m_cols = st.columns(3, gap="small")
    cartes_mat = [
        ("📐 Mathématiques", "Maths", "📐", "linear-gradient(135deg,#0284C7,#2563EB)"),
        ("⚗️ Physique-Chimie", "Physique", "⚛️", "linear-gradient(135deg,#0D9488,#059669)"),
        ("📚 Français", "Français", "📖", "linear-gradient(135deg,#7C3AED,#6D28D9)"),
    ]
    for idx_m, (cle_m, nom_c, ico_m, grad_m) in enumerate(cartes_mat):
        mm = calculer_moyenne_matiere(donnees.get(cle_m, {}).get("notes", []))
        mm_txt = str(round(mm, 1)).replace(".", ",") if mm is not None else "—"
        with m_cols[idx_m]:
            st.markdown(
                f'<div style="background:{grad_m};border-radius:18px;padding:12px 8px;color:#FFFFFF;text-align:center;box-shadow:0 6px 14px rgba(15,23,42,0.12);">'
                f'<div style="font-size:22px;margin-bottom:4px;">{ico_m}</div>'
                f'<div style="font-size:12px;font-weight:800;">{nom_c}</div>'
                f'<div style="font-size:14px;font-weight:900;margin-top:2px;">{mm_txt}<span style="font-size:10px;opacity:0.85;"> /20</span></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    if not is_plus:
        if st.button("🔒 Plus de notes et compétences ? Passez à Acconote+ 👑  ›", key="btn_home_plus", use_container_width=True):
            st.session_state["onglet_mobile"] = "Plus"
            st.rerun()

    if st.button("🚀  Accéder à AccoEx  ›", key="btn_home_accoex", type="primary", use_container_width=True):
        st.session_state["jouer_transition_accoex"] = True
        st.session_state["onglet_mobile"] = "AccoEx"
        st.rerun()

    afficher_banniere_pub_non_ciblee(is_plus, emplacement="accueil")

elif st.session_state.onglet_mobile == "EDT":
    st.markdown("### 📅 Emploi du temps")
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_defaut = jours_semaine[min(4, datetime.now().weekday())]

    if is_plus:
        jour_sel = st.radio("Semaine complète 👑 :", jours_semaine, index=jours_semaine.index(jour_defaut), horizontal=True)
    else:
        st.caption(f"Affichage du jour (**{jour_defaut}**). Semaine complète incluse dans Acconote+ 👑.")
        jour_sel = jour_defaut

    for c in st.session_state["emploi_du_temps"].get(jour_sel, []):
        st.markdown(
            f'<div class="acconote-card" style="padding:11px 14px; margin-bottom:8px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center;">'
            f'<div><b>{html.escape(c.get("matiere", ""))}</b><div style="font-size:12px; color:#64748B;">Salle {html.escape(str(c.get("salle", "—")))}</div></div>'
            f'<div style="background:#EEF2FF; color:#4F46E5; font-weight:800; padding:4px 10px; border-radius:10px; font-size:12px;">{html.escape(c.get("heure", ""))}</div>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
elif st.session_state.onglet_mobile == "Notes":
    st.markdown("### 📊 Notes, Simulation & Orientation")
    afficher_graphique_bourse(donnees, moy_affichee, float(profil["objectif"]))

    tab_n, tab_sim, tab_ori = st.tabs(["📝 Notes (3 max gratuit)", "🔮 Simulateur 👑", "🎓 Orientation"])

    with tab_n:
        with st.expander("➕ Ajouter une note", expanded=False):
            with st.form("form_ajout_note"):
                mat_sel = st.selectbox("Matière :", list(donnees.keys()))
                c_n1, c_n2 = st.columns(2)
                with c_n1:
                    val_note = st.number_input("Note (/20) :", 0.0, 20.0, 15.0, 0.25)
                with c_n2:
                    coef_note = st.number_input("Coefficient :", 0.5, 10.0, 1.0, 0.5)
                titre_note = st.text_input("Intitulé :", placeholder="Ex : DS Fractions")

                if st.form_submit_button("✅ Enregistrer", type="primary", use_container_width=True):
                    nb_notes_mat = len(donnees[mat_sel].get("notes", []))
                    if not is_plus and nb_notes_mat >= 3:
                        st.warning("Avant-goût limité à 3 notes par matière. Ouvre l'onglet **👑 Plus** pour débloquer l'illimité !")
                    else:
                        donnees[mat_sel]["notes"].append({
                            "note": float(val_note),
                            "coef": float(coef_note),
                            "titre": nettoyer_texte(titre_note, 40) or "Évaluation",
                            "date": datetime.now().strftime("%d/%m"),
                        })
                        sauvegarder_donnees(donnees)
                        synchroniser_vers_accoex(profil, donnees, calculer_moyenne_generale(donnees))
                        st.rerun()

        for mat_nom, inf in donnees.items():
            m_mat = calculer_moyenne_matiere(inf.get("notes", []))
            m_txt = f"{str(round(m_mat, 2)).replace('.', ',')}/20" if m_mat is not None else "—"
            limite_tag = "" if is_plus else f" ({len(inf.get('notes', []))}/3)"
            with st.expander(f"{mat_nom} — {m_txt}{limite_tag}", expanded=False):
                for idx_n, n_item in enumerate(inf.get("notes", [])):
                    col_n_txt, col_n_del = st.columns([4, 1])
                    with col_n_txt:
                        st.write(f"**{n_item['note']}/20** (coef {n_item['coef']}) — {n_item.get('titre', 'Devoir')}")
                    with col_n_del:
                        if st.button("🗑️", key=f"del_n_{mat_nom}_{idx_n}"):
                            inf["notes"].pop(idx_n)
                            sauvegarder_donnees(donnees)
                            st.rerun()

    with tab_sim:
        afficher_simulateur_et_stats_avances(donnees, profil)

    with tab_ori:
        _, statut_ori, detail_ori = analyser_adequation_etablissement(
            profil["lycee_vise"], moy_gen, donnees, calculer_moyenne_matiere
        )
        st.info(f"**{statut_ori}**\n\n{detail_ori}")

elif st.session_state.onglet_mobile == "AccoEx":
    afficher_module_accoex(profil, moy_affichee, is_plus)

elif st.session_state.onglet_mobile == "Plus":
    afficher_boutique_acconote_plus(profil)

elif st.session_state.onglet_mobile == "Profil":
    st.markdown("### 👤 Mon Profil & ENT")

    with st.expander("🦋 Connexion / Changement ENT (Papillon)", expanded=not st.session_state.get("pronote_connecte")):
        with st.form("papillon_ent_profil"):
            ent_q = st.selectbox("Ton ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c_q1, c_q2 = st.columns(2)
            with c_q1:
                id_q = st.text_input("Identifiant ENT :")
            with c_q2:
                mdp_q = st.text_input("Mot de passe ENT :", type="password")
            cb1, cb2 = st.columns(2)
            with cb1:
                if st.form_submit_button("🦋 Connecter ENT", type="primary", use_container_width=True):
                    ok_p, msg_p, notes_p, edt_p, comp_p = connecter_ent_direct_papillon(ent_q, id_q, mdp_q)
                    if ok_p:
                        if notes_p is not None:
                            sauvegarder_donnees(notes_p)
                        if edt_p:
                            st.session_state["emploi_du_temps"] = edt_p
                        if comp_p:
                            st.session_state["competences_eleve"] = comp_p
                        st.session_state["pronote_connecte"] = True
                        profil["ent_nom"] = ent_q
                        sauvegarder_profil(profil)
                        st.rerun()
                    else:
                        st.error(msg_p[:160])
            with cb2:
                if st.form_submit_button("⚡ Tester démo ENT", use_container_width=True):
                    notes_d, edt_d, comp_d = simuler_import_pronote()
                    sauvegarder_donnees(notes_d)
                    st.session_state["emploi_du_temps"] = edt_d
                    st.session_state["competences_eleve"] = comp_d
                    st.session_state["pronote_connecte"] = True
                    profil["ent_nom"] = ent_q
                    sauvegarder_profil(profil)
                    st.rerun()

    with st.form("form_edit_profil"):
        nouv_prenom = st.text_input("Prénom :", value=profil.get("prenom", ""))
        nouv_classe = st.selectbox("Classe :", NIVEAUX, index=NIVEAUX.index(profil.get("classe", "4ème")) if profil.get("classe") in NIVEAUX else 2)
        nouv_obj = st.number_input("Objectif moyenne (/20) :", 10.0, 20.0, float(profil.get("objectif", 16.5)), 0.5)
        nouv_lycee = st.selectbox("Cap / Établissement visé :", list(BASE_ORIENTATION.keys()), index=list(BASE_ORIENTATION.keys()).index(profil["lycee_vise"]))
        if st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True):
            profil["prenom"] = nettoyer_texte(nouv_prenom, 40) or profil["prenom"]
            profil["classe"] = nouv_classe
            profil["objectif"] = float(nouv_obj)
            profil["lycee_vise"] = nouv_lycee
            st.session_state["accoex_niveau"] = nouv_classe
            sauvegarder_profil(profil)
            st.success("✅ Profil enregistré !")
            st.rerun()

    with st.expander("🛡️ Charte RGPD & Déconnexion"):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)
        if st.button("🚪 Se déconnecter", use_container_width=True):
            for k_reset in ["profil", "notes_utilisateur"]:
                st.session_state.pop(k_reset, None)
            sauvegarder_profil(None)
            st.rerun()
