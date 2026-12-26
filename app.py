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
    afficher_bandeau_conversion_doux,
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
        "bg": "linear-gradient(-45deg, #DDD6FE, #E0E7FF, #FEF3C7, #EDE9FE)",
        "symboles": ["🎓", "🏆", "⭐", "🎯", "📈", "✨"],
        "devise": "Avance à ton rythme, chaque étape compte.",
    },
    "🌿 Sérénité & Concentration": {
        "bg": "linear-gradient(-45deg, #D1FAE5, #E0F2FE, #ECFDF5, #DBEAFE)",
        "symboles": ["🧠", "📖", "🌿", "💡", "✍️", "✨"],
        "devise": "Calme, méthode et confiance en soi.",
    },
    "🔥 Persévérance & Énergie 👑": {
        "bg": "linear-gradient(-45deg, #FFEDD5, #FED7AA, #FEF08A, #FCE7F3)",
        "symboles": ["🚀", "⚡", "🔥", "💪", "🏅", "✨"],
        "devise": "La régularité transforme l'effort en réussite.",
    },
    "🌌 Horizon & Découverte 👑": {
        "bg": "linear-gradient(-45deg, #DBEAFE, #C7D2FE, #E0E7FF, #BAE6FD)",
        "symboles": ["🔭", "🌍", "🧭", "🪐", "💫", "🎓"],
        "devise": "Explore tes talents et construis ton avenir.",
    },
    "👑 Prestige Académique 👑": {
        "bg": "linear-gradient(-45deg, #F5F3FF, #FAE8FF, #FEF3C7, #E0E7FF)",
        "symboles": ["🏛️", "📜", "⚖️", "🖋️", "🎖️", "👑"],
        "devise": "Rigueur, savoir et dépassement de soi.",
    },
    "🌅 Aube de Réussite 👑": {
        "bg": "linear-gradient(-45deg, #FCE7F3, #FDE68A, #DDD6FE, #FFEDD5)",
        "symboles": ["☀️", "🌈", "🎓", "🌟", "🦋", "✨"],
        "devise": "Chaque jour est une nouvelle chance de progresser.",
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

def obtenir_appreciation_bienveillante(moyenne):
    if moyenne is None:
        return "Prêt à démarrer 🌱", "#6D28D9"
    if moyenne >= 16.0:
        return "Très bel élan 🌟", "#059669"
    if moyenne >= 13.5:
        return "Belle dynamique 📈", "#2563EB"
    if moyenne >= 11.0:
        return "En progression 🌱", "#D97706"
    return "Cap à consolider 💪", "#7C3AED"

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
    "outil_ouvert": None,
    "jouer_transition_accoex": False,
    "afficher_tutoriel": True,
    "tuto_etape": 0,
    "afficher_ecran_bienvenue_plus": True,
    "emploi_du_temps": generer_edt_exemple(),
    "competences_eleve": generer_competences_exemple(),
    "pronote_connecte": bool(profil.get("ent_nom")) if profil else False,
    "afficher_charte_modale": False,
    "code_recup_affiche": None,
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
        '<div style="background:linear-gradient(135deg,#4C1D95,#6D28D9,#2563EB);border-radius:24px;padding:20px;color:white;text-align:center;margin-bottom:14px;">'
        '<div style="font-size:38px;">🎓</div>'
        '<div style="font-size:21px;font-weight:800;">Bienvenue sur Acconote & AccoEx</div>'
        '<div style="font-size:12.5px;opacity:0.92;">Crée ton compte sécurisé ou connecte-toi à ton espace</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    tab_creer, tab_login, tab_oubli = st.tabs(["🆕 Créer mon compte", "🔑 Se connecter", "🔄 Mot de passe oublié"])

    with tab_creer:
        with st.form("onboarding_complet_ent"):
            st.markdown("#### 👤 1. Ton profil & mot de passe Acconote")
            prenom = st.text_input("Ton prénom :", placeholder="Ex : Léo, Yasmine, Lucas...")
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
            st.markdown("#### 🦋 2. Connexion ENT / Pronote (façon Papillon)")
            st.caption("Choisis simplement ton ENT et entre tes identifiants. Ton mot de passe ENT n'est jamais enregistré.")
            ent_choisi_init = st.selectbox("Ton ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c_pr_i1, c_pr_i2 = st.columns(2)
            with c_pr_i1:
                id_pronote_init = st.text_input("Identifiant ENT :")
            with c_pr_i2:
                mdp_pronote_init = st.text_input("Mot de passe ENT :", type="password")

            c_sub1, c_sub2 = st.columns(2)
            with c_sub1:
                valider_espace = st.form_submit_button("🚀 Créer & Connecter", type="primary", use_container_width=True)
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
                        else:
                            st.warning(f"Compte créé, mais liaison ENT reportée : {msg_p[:140]}")

                    sauvegarder_profil(nouveau_profil)
                    enregistrer_compte_email(email_eleve, mdp_acconote, nouveau_profil, charger_donnees())
                    st.session_state["accoex_niveau"] = classe
                    st.session_state["afficher_ecran_bienvenue_plus"] = True
                    st.session_state["afficher_tutoriel"] = True
                    st.session_state["tuto_etape"] = 0
                    synchroniser_vers_accoex(nouveau_profil, charger_donnees(), calculer_moyenne_generale(charger_donnees()))
                    st.rerun()

    with tab_login:
        with st.form("form_login_acconote"):
            email_log = st.text_input("Ton adresse e-mail Acconote :", placeholder="exemple@email.com")
            mdp_log = st.text_input("Ton mot de passe Acconote :", type="password")
            if st.form_submit_button("🔓 Se connecter à mon espace", type="primary", use_container_width=True):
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
                        st.session_state["afficher_ecran_bienvenue_plus"] = True
                        st.rerun()
                    else:
                        enregistrer_echec_login(email_log)
                        st.error(msg_l)

    with tab_oubli:
        st.markdown("#### 🦋 Récupération instantanée via ton ENT / Pronote")
        st.caption("Prouve ton identité avec tes identifiants ENT pour choisir un nouveau mot de passe Acconote (ton mot de passe ENT n'est jamais enregistré).")
        with st.form("form_reset_via_ent"):
            email_ent_res = st.text_input("Ton e-mail Acconote :", placeholder="exemple@email.com")
            ent_recup = st.selectbox("Ton ENT :", list(CATALOGUE_ENT_PAPILLON.keys()))
            c_re1, c_re2 = st.columns(2)
            with c_re1:
                id_ent_res = st.text_input("Identifiant ENT :")
            with c_re2:
                mdp_ent_res = st.text_input("Mot de passe ENT :", type="password")
            nouv_mdp_ent_res = st.text_input("Nouveau mot de passe Acconote (6 car., lettres + chiffres) :", type="password")

            if st.form_submit_button("🦋 Vérifier mon ENT & changer mon mot de passe", type="primary", use_container_width=True):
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
if st.session_state.get("afficher_ecran_bienvenue_plus") and not est_utilisateur_premium(profil):
    st.session_state["afficher_tutoriel"] = True
    st.session_state["tuto_etape"] = 0
    afficher_boutique_acconote_plus(profil, mode_ecran_connexion=True)
    st.stop()

is_plus = est_utilisateur_premium(profil)

if profil.get("lycee_vise") not in BASE_ORIENTATION:
    profil["lycee_vise"] = list(BASE_ORIENTATION.keys())[0]
profil.setdefault("avatar", "🧑‍🎓")
profil.setdefault("xp", 150)

amb_dispo_acconote = list(AMBIANCES_ACCONOTE.keys()) if is_plus else list(AMBIANCES_ACCONOTE.keys())[:2]
if st.session_state["ambiance_acconote"] not in amb_dispo_acconote:
    st.session_state["ambiance_acconote"] = amb_dispo_acconote[0]

moy_gen = calculer_moyenne_generale(donnees)
bridge_data = synchroniser_vers_accoex(profil, donnees, moy_gen)
xp_total = profil["xp"] + int(st.session_state["accoex_xp"])
niveau_xp, titre_rang, badge_rang = calculer_rang_avatar(xp_total)
moy_affichee = moy_gen if moy_gen is not None else 15.85

if st.session_state.onglet_mobile != "AccoEx":
    amb_cfg = AMBIANCES_ACCONOTE.get(st.session_state["ambiance_acconote"], AMBIANCES_ACCONOTE["🏆 Excellence & Ambition"])
    syms = amb_cfg["symboles"]
    pos_amb = [
        ("7%", "14s", "0s", "1.4rem"),
        ("20%", "18s", "2s", "1.7rem"),
        ("36%", "15s", "4s", "1.3rem"),
        ("52%", "19s", "1s", "1.6rem"),
        ("70%", "16s", "3s", "1.5rem"),
        ("86%", "20s", "5s", "1.8rem"),
    ]
    float_amb_html = "".join(
        f'<div class="acconote-float-sym" style="left:{lp};animation-duration:{ds};animation-delay:{dl};font-size:{fs};">{syms[i % len(syms)]}</div>'
        for i, (lp, ds, dl, fs) in enumerate(pos_amb)
    )

    css_acconote = (
        '<style>'
        f'html, body, [data-testid="stAppViewContainer"] {{ background: {amb_cfg["bg"]} !important; background-size: 300% 300% !important; animation: accoBgWave 15s ease infinite !important; color: #1E1B4B; }}'
        '@keyframes accoBgWave { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }'
        '.acconote-sky { position: fixed; inset: 0; pointer-events: none !important; z-index: -1 !important; overflow: hidden; }'
        '.acconote-float-sym { position: absolute; opacity: 0.28; animation: accoFloatSym linear infinite; user-select: none; }'
        '@keyframes accoFloatSym { 0% { transform: translateY(105vh) rotate(-10deg) scale(0.85); opacity: 0; } 20% { opacity: 0.35; } 80% { opacity: 0.3; } 100% { transform: translateY(-12vh) rotate(12deg) scale(1.05); opacity: 0; } }'
        '[data-testid="stHeader"] { background: transparent !important; }'
        '.block-container { max-width: 515px !important; padding-top: 0.85rem !important; padding-bottom: 4rem !important; position: relative; z-index: 2; }'
        'div[data-testid="stHorizontalBlock"] { position: relative; z-index: 25 !important; }'
        '.acconote-mobile-header { background: linear-gradient(135deg, #4C1D95 0%, #6D28D9 55%, #2563EB 100%); border-radius: 24px; padding: 16px 18px; color: #FFFFFF; box-shadow: 0 12px 28px rgba(76, 29, 149, 0.32); border: 1.5px solid rgba(255, 255, 255, 0.35); margin-bottom: 12px; }'
        '.coach-card-visible { background: linear-gradient(135deg, #1E1B4B 0%, #311068 60%, #4C1D95 100%); border: 2px solid #38BDF8; border-radius: 22px; padding: 14px 16px; color: #FFFFFF; box-shadow: 0 10px 24px rgba(30, 27, 75, 0.25); margin-bottom: 12px; }'
        '.acconote-card { background: rgba(255, 255, 255, 0.94); border-radius: 22px; padding: 15px 18px; box-shadow: 0 6px 18px rgba(30, 27, 75, 0.08); border: 1.5px solid #DDD6FE; margin-bottom: 12px; }'
        'div.stButton > button { border-radius: 14px !important; font-weight: 700 !important; border: 1.5px solid #C4B5FD !important; background-color: #FFFFFF !important; color: #4C1D95 !important; font-size: 0.85rem !important; }'
        'div.stButton > button[kind="primary"] { background: linear-gradient(135deg, #5B21B6, #7C3AED) !important; color: #FFFFFF !important; border: none !important; }'
        '</style>'
        f'<div class="acconote-sky">{float_amb_html}</div>'
    )
    st.markdown(css_acconote, unsafe_allow_html=True)

st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"]:first-of-type button {
        padding: 6px 2px !important;
        font-size: 1.25rem !important;
        min-height: 44px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
nav_cols = st.columns(6, gap="small")
onglets_cfg = [
    ("🏠", "Accueil", "Accueil"),
    ("🕒", "EDT", "Emploi du temps"),
    ("📅", "Planning", "Coach & Simulation"),
    ("📝", "Notes", "Notes & Compétences"),
    ("🚀", "AccoEx", "Parcours 3D AccoEx"),
    ("👤", "Profil", "Profil & Acconote+ 👑"),
]
for idx, (icone_tab, code_tab, info_tab) in enumerate(onglets_cfg):
    with nav_cols[idx]:
        if st.button(
            icone_tab,
            key=f"mob_nav_{code_tab}",
            help=info_tab,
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
    amb_cfg = AMBIANCES_ACCONOTE.get(st.session_state["ambiance_acconote"], AMBIANCES_ACCONOTE["🏆 Excellence & Ambition"])
    obj_str = str(profil["objectif"]).replace(".", ",")
    badge_plus = "👑 Acconote+" if is_plus else "🆓 Avant-goût"
    pronote_tag = "🟢 ENT relié" if st.session_state.get("pronote_connecte") else "🦋 ENT non relié"

    header_html = (
        f'<div class="acconote-mobile-header">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">'
        f'<div style="display:flex; align-items:center; gap:10px;">'
        f'<div style="background:rgba(255,255,255,0.22); border-radius:12px; width:36px; height:36px; display:flex; align-items:center; justify-content:center; font-size:18px;">🎓</div>'
        f'<div><div style="font-weight:800; font-size:18px;">Acconote</div><div style="font-size:11px; opacity:0.9;">{html.escape(profil["classe"])} • {badge_plus} • {pronote_tag}</div></div>'
        f'</div>'
        f'<div style="background:#FFF; color:#5B21B6; border-radius:50%; width:36px; height:36px; display:flex; align-items:center; justify-content:center; font-size:18px;">{profil["avatar"]}</div>'
        f'</div>'
        f'<div style="font-size:20px; font-weight:800;">Bonjour, {html.escape(profil["prenom"])} 👋</div>'
        f'<div style="font-size:12.5px; opacity:0.95; margin-top:2px;">Cap visé : <b>{html.escape(profil["lycee_vise"])}</b></div>'
        f'<div style="font-size:11.5px; color:#FDE047; font-weight:700; margin-top:4px;">✨ {html.escape(amb_cfg["devise"])}</div>'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

    ent_liste = list(CATALOGUE_ENT_PAPILLON.keys())
    ent_actuel_nom = profil.get("ent_nom", "")

    if st.session_state.get("pronote_connecte") and ent_actuel_nom:
        with st.expander(f"🟢 ENT relié : {ent_actuel_nom} — Changer d'ENT", expanded=False):
            st.caption("Pour passer sur un autre ENT ou sur le compte de ton frère / ta sœur, clique ci-dessous.")
            if st.button("🔄 Changer d'ENT maintenant", key="btn_switch_ent_accueil", use_container_width=True):
                st.session_state["pronote_connecte"] = False
                profil["ent_nom"] = ""
                sauvegarder_profil(profil)
                st.rerun()
    else:
        with st.expander("🦋 Connexion ENT / Pronote (façon Papillon)", expanded=True):
            with st.form("papillon_ent_form"):
                ent_q = st.selectbox("Ton ENT :", ent_liste, index=0, key="select_ent_papillon")
                c_q1, c_q2 = st.columns(2)
                with c_q1:
                    id_q = st.text_input("Identifiant ENT :", key="id_ent_papillon")
                with c_q2:
                    mdp_q = st.text_input("Mot de passe ENT :", type="password", key="mdp_ent_papillon")

                cb_q1, cb_q2 = st.columns(2)
                with cb_q1:
                    btn_connect_ent = st.form_submit_button("🦋 Connecter (C'est plié !)", type="primary", use_container_width=True)
                with cb_q2:
                    btn_simu_ent = st.form_submit_button("⚡ Tester démo ENT", use_container_width=True)

                if btn_simu_ent:
                    notes_d, edt_d, comp_d = simuler_import_pronote()
                    sauvegarder_donnees(notes_d)
                    st.session_state["emploi_du_temps"] = edt_d
                    st.session_state["competences_eleve"] = comp_d
                    st.session_state["pronote_connecte"] = True
                    profil["ent_nom"] = ent_q
                    sauvegarder_profil(profil)
                    synchroniser_vers_accoex(profil, notes_d, calculer_moyenne_generale(notes_d))
                    st.rerun()

                if btn_connect_ent:
                    if not id_q.strip() or not mdp_q.strip():
                        st.warning("Entre ton identifiant et ton mot de passe ENT.")
                    else:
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
                            synchroniser_vers_accoex(profil, charger_donnees(), calculer_moyenne_generale(charger_donnees()))
                            st.rerun()
                        else:
                            st.error(msg_p[:160])

    mat_prio = bridge_data.get("matiere_prioritaire", "📐 Mathématiques")
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_actuel = jours_semaine[min(4, datetime.now().weekday())]
    cours_jour = st.session_state["emploi_du_temps"].get(jour_actuel, [])
    prochain_cours_txt = f"{cours_jour[0]['matiere']} ({cours_jour[0]['heure']})" if cours_jour else mat_prio

    coach_banner_html = (
        '<div class="coach-card-visible">'
        '<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">'
        '<span style="background:rgba(56,189,248,0.2); border:1px solid #38BDF8; color:#BAE6FD; padding:2px 10px; border-radius:999px; font-size:11px; font-weight:800;">🎯 COACH DU JOUR</span>'
        f'<span style="font-size:11.5px; color:#FDE047; font-weight:800;">{badge_rang} {html.escape(titre_rang)} ({xp_total} XP)</span>'
        '</div>'
        f'<div style="font-size:13px; line-height:1.45;">Prochain cours : <b>{html.escape(prochain_cours_txt)}</b><br>'
        f'Priorité AccoEx : <b>{html.escape(mat_prio)}</b></div>'
        '</div>'
    )
    st.markdown(coach_banner_html, unsafe_allow_html=True)

    apprec_txt, apprec_col = obtenir_appreciation_bienveillante(moy_gen)
    moy_str = str(round(moy_affichee, 2)).replace(".", ",")
    st.markdown(
        f'<div class="acconote-card">'
        f'<div style="display:flex; justify-content:space-between; align-items:center;">'
        f'<div><div style="font-size:12px; color:#64748B; font-weight:700;">MOYENNE GÉNÉRALE</div>'
        f'<div style="font-size:32px; font-weight:900; color:#1E1B4B;">{moy_str}<span style="font-size:16px; color:#64748B;">/20</span></div></div>'
        f'<div style="text-align:right;"><div style="background:{apprec_col}18; color:{apprec_col}; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:800;">{apprec_txt}</div>'
        f'<div style="font-size:11.5px; color:#64748B; margin-top:4px;">Objectif : <b>{obj_str}/20</b></div></div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    afficher_graphique_bourse(donnees, moy_affichee, float(profil["objectif"]))

    afficher_banniere_pub_non_ciblee(is_plus, emplacement="accueil")

    if not is_plus:
        afficher_bandeau_conversion_doux()

    c_act1, c_act2 = st.columns(2)
    with c_act1:
        if st.button("🚀 Lancer mon parcours AccoEx", type="primary", use_container_width=True):
            st.session_state["jouer_transition_accoex"] = True
            st.session_state.onglet_mobile = "AccoEx"
            st.rerun()
    with c_act2:
        if st.button("🔮 Simulation rapide & stats 👑", use_container_width=True):
            st.session_state.onglet_mobile = "Planning"
            st.rerun()

elif st.session_state.onglet_mobile == "EDT":
    st.markdown("### 🕒 Emploi du temps")
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_defaut = jours_semaine[min(4, datetime.now().weekday())]

    if is_plus:
        jour_sel = st.radio("Jour de la semaine (👑 Semaine complète) :", jours_semaine, index=jours_semaine.index(jour_defaut), horizontal=True)
    else:
        st.info(f"📅 Affichage du jour (**{jour_defaut}**). Passe à **👑 Acconote+** dans l'onglet Profil pour voir toute la semaine.")
        jour_sel = jour_defaut

    cours_liste = st.session_state["emploi_du_temps"].get(jour_sel, [])
    if not cours_liste:
        st.caption("Aucun cours enregistré pour ce jour.")
    else:
        for c in cours_liste:
            st.markdown(
                f'<div class="acconote-card" style="padding:11px 14px; margin-bottom:8px;">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<div><b>{html.escape(c.get("matiere", ""))}</b><div style="font-size:12px; color:#64748B;">Salle {html.escape(str(c.get("salle", "—")))}</div></div>'
                f'<div style="background:#EDE9FE; color:#5B21B6; font-weight:800; padding:4px 10px; border-radius:10px; font-size:12px;">{html.escape(c.get("heure", ""))}</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

elif st.session_state.onglet_mobile == "Planning":
    st.markdown("### 📅 Coach IA, Orientation & Simulation")
    afficher_simulateur_et_stats_avances(donnees, profil)

    st.markdown("---")
    st.markdown("#### 🎓 Cap & Orientation")
    _, statut_ori, detail_ori = analyser_adequation_etablissement(
        profil["lycee_vise"], moy_gen, donnees, calculer_moyenne_matiere
    )
    st.info(f"**{statut_ori}**\n\n{detail_ori}")

elif st.session_state.onglet_mobile == "Notes":
    st.markdown("### 📝 Notes & Compétences")
    tab_n, tab_c = st.tabs(["📊 Mes Notes", "🎯 Mes Compétences"])

    with tab_n:
        with st.expander("➕ Ajouter une note", expanded=False):
            with st.form("form_ajout_note"):
                mat_sel = st.selectbox("Matière :", list(donnees.keys()))
                c_n1, c_n2 = st.columns(2)
                with c_n1:
                    val_note = st.number_input("Note (/20) :", 0.0, 20.0, 15.0, 0.25)
                with c_n2:
                    coef_note = st.number_input("Coefficient :", 0.5, 10.0, 1.0, 0.5)
                titre_note = st.text_input("Intitulé (ex : DS Fractions) :", placeholder="Devoir surveillé")

                if st.form_submit_button("✅ Enregistrer la note", type="primary", use_container_width=True):
                    nb_notes_mat = len(donnees[mat_sel].get("notes", []))
                    if not is_plus and nb_notes_mat >= 3:
                        st.warning("👑 Limite de 3 notes par matière atteinte en gratuit. Débloque les notes illimitées avec **👑 Acconote+** !")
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
            limite_tag = "" if is_plus else f" ({len(inf.get('notes', []))}/3 gratuit • 👑 illimité)"
            with st.expander(f"{mat_nom} — Moyenne : {m_txt}{limite_tag}", expanded=False):
                for idx_n, n_item in enumerate(inf.get("notes", [])):
                    col_n_txt, col_n_del = st.columns([4, 1])
                    with col_n_txt:
                        st.write(f"**{n_item['note']}/20** (coef {n_item['coef']}) — {n_item.get('titre', 'Devoir')}")
                    with col_n_del:
                        if st.button("🗑️", key=f"del_n_{mat_nom}_{idx_n}"):
                            inf["notes"].pop(idx_n)
                            sauvegarder_donnees(donnees)
                            st.rerun()

    with tab_c:
        comps = st.session_state.get("competences_eleve", [])
        bilan_c = calculer_bilan_competences(comps)
        st.caption(f"Bilan compétences : {bilan_c}")
        max_c = len(comps) if is_plus else min(3, len(comps))
        for c_item in comps[:max_c]:
            st.markdown(f"- **{c_item.get('matiere', '')}** — {c_item.get('intitule', '')} : `{c_item.get('niveau', 'Acquis')}`")
        if not is_plus and len(comps) > 3:
            st.info(f"👑 +{len(comps) - 3} autres compétences disponibles avec **👑 Acconote+** !")

elif st.session_state.onglet_mobile == "AccoEx":
    afficher_module_accoex(profil, moy_affichee, is_plus)

elif st.session_state.onglet_mobile == "Profil":
    st.markdown("### 👤 Mon Profil & 👑 Acconote+")
    afficher_boutique_acconote_plus(profil)

    st.markdown("---")
    st.markdown("#### 🎨 Personnalisation & Ambiance")
    st.caption("Les ambiances marquées 👑 font partie d'Acconote+.")
    choix_amb = st.selectbox(
        "Ambiance visuelle :",
        amb_dispo_acconote,
        index=amb_dispo_acconote.index(st.session_state["ambiance_acconote"]),
    )
    if choix_amb != st.session_state["ambiance_acconote"]:
        st.session_state["ambiance_acconote"] = choix_amb
        profil["banniere"] = choix_amb
        sauvegarder_profil(profil)
        st.rerun()

    with st.form("form_edit_profil"):
        nouv_prenom = st.text_input("Prénom :", value=profil.get("prenom", ""))
        nouv_classe = st.selectbox("Classe :", NIVEAUX, index=NIVEAUX.index(profil.get("classe", "4ème")) if profil.get("classe") in NIVEAUX else 2)
        nouv_obj = st.number_input("Objectif moyenne (/20) :", 10.0, 20.0, float(profil.get("objectif", 16.5)), 0.5)
        nouv_lycee = st.selectbox("Cap / Établissement visé :", list(BASE_ORIENTATION.keys()), index=list(BASE_ORIENTATION.keys()).index(profil["lycee_vise"]))
        if st.form_submit_button("💾 Enregistrer mes modifications", type="primary", use_container_width=True):
            profil["prenom"] = nettoyer_texte(nouv_prenom, 40) or profil["prenom"]
            profil["classe"] = nouv_classe
            profil["objectif"] = float(nouv_obj)
            profil["lycee_vise"] = nouv_lycee
            st.session_state["accoex_niveau"] = nouv_classe
            sauvegarder_profil(profil)
            st.success("✅ Profil mis à jour !")
            st.rerun()

    with st.expander("🛡️ Charte RGPD & Déconnexion"):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)
        if st.button("🚪 Se déconnecter de mon compte", use_container_width=True):
            for k_reset in ["profil", "notes_utilisateur"]:
                st.session_state.pop(k_reset, None)
            sauvegarder_profil(None)
            st.rerun()

