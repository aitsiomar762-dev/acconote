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
from mentor import AVATARS_DISPO, FACTIONS_PAR_MATIERE, MATIERES_COLLEGE, calculer_rang_avatar, charger_profil, sauvegarder_profil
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
)
from securite import (
    nettoyer_texte,
    valider_email_strict,
    valider_robustesse_mdp,
    verifier_blocage_bruteforce,
    enregistrer_echec_login,
    reinitialiser_tentatives_login,
)
from emails_coach import (
    generer_email_bilan_coach,
    generer_email_incitation_retour,
    generer_email_mise_a_jour,
    envoyer_email_smtp,
)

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

defaults = {
    "charte_acceptee": bool(profil.get("charte_acceptee", False)) if profil else False,
    "onglet_mobile": "Accueil",
    "periode_bourse": "TRIM",
    "ambiance_acconote": "🏆 Excellence & Ambition",
    "accoex_theme": "Indigo Royal (Figma)",
    "accoex_niveau": bridge_init.get("niveau", "4ème") if bridge_init.get("niveau") in NIVEAUX else "4ème",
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

# ==============================================================================
# ÉTAPE 1 : CHARTE RGPD & ACCORD PARENTAL OBLIGATOIRE AVANT TOUT ACCÈS
# ==============================================================================
if not st.session_state.get("charte_acceptee"):
    afficher_ecran_acceptation_charte()
    st.stop()

# ==============================================================================
# ÉTAPE 2 : CRÉATION DE COMPTE, CONNEXION E-MAIL OU MOT DE PASSE OUBLIÉ
# ==============================================================================
if profil is None:
    st.markdown(
        '<div style="background:linear-gradient(135deg,#4C1D95,#6D28D9,#2563EB);border-radius:24px;padding:20px;color:white;text-align:center;margin-bottom:14px;">'
        '<div style="font-size:38px;">🎓</div>'
        '<div style="font-size:21px;font-weight:800;">Bienvenue sur Acconote & AccoEx</div>'
        '<div style="font-size:12.5px;opacity:0.92;">Crée ton compte sécurisé par e-mail ou connecte-toi à ton espace</div>'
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
            notif_hebdo = st.checkbox("📩 Recevoir chaque semaine mon bilan de progrès et les mises à jour d'Acconote par e-mail", value=True)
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
                        "notif_hebdo": notif_hebdo,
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
                            st.warning(f"Compte créé, mais liaison ENT reportée : {msg_p}")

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
        st.caption("Mot de passe oublié ? Entre ton adresse e-mail pour recevoir un code de réinitialisation à 6 chiffres.")
        with st.form("form_demande_code"):
            email_rec = st.text_input("Ton adresse e-mail enregistrée :", placeholder="exemple@email.com")
            if st.form_submit_button("📩 Envoyer mon code de récupération", use_container_width=True):
                ok_c, msg_c, code_local = demander_code_recuperation(email_rec)
                if ok_c:
                    st.success(msg_c)
                    if code_local:
                        st.session_state["code_recup_affiche"] = code_local
                else:
                    st.error(msg_c)

        if st.session_state.get("code_recup_affiche"):
            st.info(f"🔑 **Code de vérification (aperçu local) :** `{st.session_state['code_recup_affiche']}`")

        with st.form("form_reset_mdp"):
            email_res = st.text_input("Confirme ton adresse e-mail :")
            code_res = st.text_input("Code à 6 chiffres reçu :")
            nouv_mdp_res = st.text_input("Nouveau mot de passe Acconote (6 car., lettres + chiffres) :", type="password")
            if st.form_submit_button("✅ Enregistrer le nouveau mot de passe", type="primary", use_container_width=True):
                ok_mdp_r, msg_mdp_r = valider_robustesse_mdp(nouv_mdp_res)
                if not ok_mdp_r:
                    st.error(msg_mdp_r)
                else:
                    ok_r, msg_r = reinitialiser_mot_de_passe(email_res, code_res, nouv_mdp_res)
                    if ok_r:
                        st.session_state["code_recup_affiche"] = None
                        st.success(msg_r)
                    else:
                        st.error(msg_r)

    st.stop()

# ==============================================================================
# ÉTAPE 3 : PRÉVISUALISATION ACCONOTE+ (7 JOURS GRATUITS) AVANT L'ACCUEIL
# ==============================================================================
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
        '.acconote-sky { position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }'
        '.acconote-float-sym { position: absolute; opacity: 0.28; animation: accoFloatSym linear infinite; user-select: none; }'
        '@keyframes accoFloatSym { 0% { transform: translateY(105vh) rotate(-10deg) scale(0.85); opacity: 0; } 20% { opacity: 0.35; } 80% { opacity: 0.3; } 100% { transform: translateY(-12vh) rotate(12deg) scale(1.05); opacity: 0; } }'
        '[data-testid="stHeader"] { background: transparent !important; }'
        '.block-container { max-width: 515px !important; padding-top: 0.85rem !important; padding-bottom: 4rem !important; position: relative; z-index: 2; }'
        '.acconote-mobile-header { background: linear-gradient(135deg, #4C1D95 0%, #6D28D9 55%, #2563EB 100%); border-radius: 24px; padding: 16px 18px; color: #FFFFFF; box-shadow: 0 12px 28px rgba(76, 29, 149, 0.32); border: 1.5px solid rgba(255, 255, 255, 0.35); margin-bottom: 12px; }'
        '.coach-card-visible { background: linear-gradient(135deg, #1E1B4B 0%, #311068 60%, #4C1D95 100%); border: 2px solid #38BDF8; border-radius: 22px; padding: 14px 16px; color: #FFFFFF; box-shadow: 0 10px 24px rgba(30, 27, 75, 0.25); margin-bottom: 12px; }'
        '.acconote-card { background: rgba(255, 255, 255, 0.94); border-radius: 22px; padding: 15px 18px; box-shadow: 0 6px 18px rgba(30, 27, 75, 0.08); border: 1.5px solid #DDD6FE; margin-bottom: 12px; }'
        'div.stButton > button { border-radius: 14px !important; font-weight: 700 !important; border: 1.5px solid #C4B5FD !important; background-color: #FFFFFF !important; color: #4C1D95 !important; font-size: 0.78rem !important; }'
        'div.stButton > button[kind="primary"] { background: linear-gradient(135deg, #5B21B6, #7C3AED) !important; color: #FFFFFF !important; border: none !important; }'
        '</style>'
        f'<div class="acconote-sky">{float_amb_html}</div>'
    )
    st.markdown(css_acconote, unsafe_allow_html=True)

# ==============================================================================
# BARRE DES 6 ONGLETS BIEN VISIBLE EN HAUT
# ==============================================================================
nav_cols = st.columns(6)
onglets_cfg = [
    ("🏠\nAccueil", "Accueil"),
    ("🕒\nEDT", "EDT"),
    ("📅\nCoach", "Planning"),
    ("📝\nNotes", "Notes"),
    ("🚀\nAccoEx", "AccoEx"),
    ("👤\nProfil", "Profil"),
]
for idx, (label_tab, code_tab) in enumerate(onglets_cfg):
    with nav_cols[idx]:
        if st.button(label_tab, key=f"mob_nav_{code_tab}", type="primary" if st.session_state.onglet_mobile == code_tab else "secondary", use_container_width=True):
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
                            st.error(msg_p)

    mat_prio = bridge_data.get("matiere_prioritaire", "📐 Mathématiques")
    jours_semaine = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_actuel = jours_semaine[min(4, datetime.now().weekday())]
    cours_jour = st.session_state["emploi_du_temps"].get(jour_actuel, [])
    prochain_cours_txt = f"{cours_jour[0]['matiere']} ({cours_jour[0]['heure']})" if cours_jour else mat_prio

    coach_banner_html = (
        '<div class="coach-card-visible">'
        '<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">'
        '<span style="background:rgba(56,189,248,0.2); border:1px solid #38BDF8; color:#BAE6FD; font-size:11px; font-weight:800; padding:3px 10px; border-radius:999px;">🤖 TON COACH DU JOUR • SANS JUGEMENT</span>'
        '<span style="font-size:18px;">💡</span>'
        '</div>'
        f'<div style="font-size:14.5px; font-weight:800; color:#FDE047; margin-bottom:4px;">Prochain cap : {html.escape(prochain_cours_txt)}</div>'
        f'<div style="font-size:12.5px; color:#F1F5F9; line-height:1.45;">'
        f'Avance à ton rythme : 10 minutes d\'entraînement sur <b>{html.escape(mat_prio)}</b> suffisent aujourd\'hui pour entretenir tes bases et te rapprocher de {obj_str}/20.'
        '</div></div>'
    )
    st.markdown(coach_banner_html, unsafe_allow_html=True)

    c_top1, c_top2, c_top3 = st.columns([1.4, 1, 1])
    with c_top1:
        amb_choisie = st.selectbox(
            "🎨 Ambiance",
            amb_dispo_acconote,
            index=amb_dispo_acconote.index(st.session_state["ambiance_acconote"]),
            label_visibility="collapsed",
        )
        if amb_choisie != st.session_state["ambiance_acconote"]:
            st.session_state["ambiance_acconote"] = amb_choisie
            profil["banniere"] = amb_choisie
            sauvegarder_profil(profil)
            st.rerun()
    with c_top2:
        if st.button("🧭 Guide", use_container_width=True):
            st.session_state["afficher_tutoriel"] = True
            st.session_state["tuto_etape"] = 0
            st.rerun()
    with c_top3:
        if st.button("📜 Charte", use_container_width=True):
            st.session_state["afficher_charte_modale"] = not st.session_state.get("afficher_charte_modale", False)
            st.rerun()

    if st.session_state.get("afficher_charte_modale"):
        with st.container(border=True):
            st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)
            if st.button("Fermer la charte", use_container_width=True):
                st.session_state["afficher_charte_modale"] = False
                st.rerun()

    competences_liste = st.session_state.get("competences_eleve", [])
    mode_eval = detecter_systeme_evaluation(donnees, competences_liste)
    bilan_comp = calculer_bilan_competences(competences_liste)

    if mode_eval in ("notes", "mixte"):
        afficher_graphique_bourse(donnees, profil["objectif"], is_plus=is_plus)
        st.caption("📐 **Méthode de calcul (Notes) :** Moyenne pondérée = somme de `(note × coefficient)` divisée par la somme des coefficients.")

    if mode_eval in ("competences", "mixte") and bilan_comp["niveau_global"] is not None:
        card_comp_gen = (
            '<div class="acconote-card" style="background:linear-gradient(135deg,#ECFDF5,#EEF2FF);border:1.5px solid #10B981;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
            '<div>'
            '<div style="font-size:11px;font-weight:800;color:#047857;">BILAN GÉNÉRAL EN COMPÉTENCES</div>'
            f'<div style="font-size:19px;font-weight:900;color:#065F46;margin-top:3px;">{html.escape(bilan_comp["niveau_global"])}</div>'
            '</div>'
            f'<div style="text-align:right;font-size:12px;font-weight:800;color:#1E1B4B;flex-shrink:0;">'
            f'🟢+ : {bilan_comp["tres_bon"]} &nbsp;|&nbsp; 🟢 : {bilan_comp["satisfaisant"]}<br>'
            f'🟡 : {bilan_comp["fragile"]} &nbsp;|&nbsp; 🔴 : {bilan_comp["insuffisant"]}'
            '</div></div>'
            '<div style="font-size:11.5px;color:#334155;margin-top:8px;padding-top:6px;border-top:1px dashed #A7F3D0;">'
            'ℹ️ <b>Échelle officielle :</b> 🟢+ Très satisfaisante • 🟢 Satisfaisante • 🟡 Fragile • 🔴 Insuffisante (zéro note ou pourcentage approximatif).'
            '</div></div>'
        )
        st.markdown(card_comp_gen, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("#### 🎯 Détail de mes Compétences")
            comps_visibles = competences_liste if is_plus else competences_liste[:3]
            for c_item in comps_visibles:
                st.markdown(f"**{c_item['matiere']}** — {c_item['competence']} : **{c_item['niveau']}**")
            if not is_plus and len(competences_liste) > 3:
                st.caption(f"🆓 Avant-goût : 3 compétences affichées sur {len(competences_liste)}. Débloque tout le détail dans Acconote+.")

    st.markdown("#### 📚 Mes matières (Notes & Compétences)")
    couleurs_m = ["#7C3AED", "#F97316", "#10B981", "#2563EB"]
    bilan_comp_matieres = bilan_comp.get("par_matiere", {})
    toutes_matieres = list(dict.fromkeys(list(donnees.keys()) + list(bilan_comp_matieres.keys())))

    for idx, m_nom in enumerate(toutes_matieres):
        inf_note = donnees.get(m_nom, {"notes": []})
        m_v = calculer_moyenne_matiere(inf_note.get("notes", []))
        info_c_mat = bilan_comp_matieres.get(m_nom)
        coul = couleurs_m[idx % 4]

        badges_droite = []
        pct_barre = 0

        if m_v is not None:
            val_str = str(m_v).replace(".", ",")
            badges_droite.append(f'<span style="color:{coul};">📝 {val_str}/20</span>')
            pct_barre = int((m_v / 20.0) * 100)

        if info_c_mat is not None:
            badges_droite.append(f'<span style="color:#059669;">🎯 {info_c_mat["resume_pastilles"]}</span>')
            if m_v is None:
                pct_barre = info_c_mat["jauge_pct"]

        if not badges_droite:
            badges_droite.append('<span style="color:#64748B;">En attente</span>')

        detail_calcul_mat = []
        if m_v is not None:
            detail_calcul_mat.append(f"{len(inf_note['notes'])} note(s) pondérée(s)")
        if info_c_mat is not None:
            detail_calcul_mat.append(f"{info_c_mat['niveau_matiere']} ({info_c_mat['nb']} éval.)")

        card_mat = (
            f'<div class="acconote-card" style="padding:12px 16px; margin-bottom:10px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; font-size:14px; font-weight:800;">'
            f'<span>{html.escape(m_nom)}</span>'
            f'<span>{" &nbsp;•&nbsp; ".join(badges_droite)}</span>'
            f'</div>'
            f'<div style="font-size:11px; color:#64748B; margin-top:3px;">{" | ".join(detail_calcul_mat) if detail_calcul_mat else "Aucune évaluation saisie"}</div>'
            f'<div style="background:#EEF2FF; height:8px; border-radius:999px; margin-top:7px;"><div style="background:{coul}; width:{pct_barre}%; height:8px; border-radius:999px;"></div></div>'
            f'</div>'
        )
        st.markdown(card_mat, unsafe_allow_html=True)

    banner_accoex = (
        f'<div class="acconote-card" style="background:linear-gradient(135deg, #4C1D95, #7C3AED, #F97316); color:white; border:none;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;"><div><div style="font-size:11px; font-weight:800;">ENTRAÎNEMENT AUX CONNAISSANCES</div>'
        f'<div style="font-size:18px; font-weight:800;">🎓 AccoEx by Acconote</div><div style="font-size:12px;">Conseil du coach : <b>{html.escape(mat_prio)}</b> • {st.session_state["accoex_xp"]} XP</div></div><div style="font-size:34px;">🚀</div></div>'
        f'<div style="background:rgba(15,23,42,0.38); border-radius:12px; padding:8px 10px; font-size:11.5px; line-height:1.4; color:#FEF3C7;">'
        f'ℹ️ <b>Note pédagogique :</b> Ces exercices servent à entraîner tes connaissances de base et ne suffisent pas encore à eux seuls pour préparer une évaluation complète. Nous enrichissons régulièrement AccoEx de nouveaux exercices pour le rendre toujours plus complet !'
        f'</div></div>'
    )
    st.markdown(banner_accoex, unsafe_allow_html=True)
    if st.button("🚀 Lancer ma séance d'entraînement sur AccoEx", type="primary", use_container_width=True):
        st.session_state["accoex_matiere"] = mat_prio
        st.session_state["jouer_transition_accoex"] = True
        st.session_state.onglet_mobile = "AccoEx"
        st.rerun()

elif st.session_state.onglet_mobile == "EDT":
    st.markdown("### 🕒 Mon Emploi du Temps")
    jours_liste = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
    jour_defaut = jours_liste[min(4, datetime.now().weekday())]

    if is_plus:
        jour_sel = st.selectbox("Jour de la semaine :", jours_liste, index=jours_liste.index(jour_defaut))
    else:
        jour_sel = jour_defaut
        st.info(f"🆓 **Avant-goût :** Affichage du jour (**{jour_sel}**). Débloque la semaine complète avec Acconote+ (7j gratuits).")

    cours_du_jour = st.session_state["emploi_du_temps"].get(jour_sel, [])
    if not cours_du_jour:
        st.write("Aucun cours prévu sur ce créneau.")
    else:
        for idx_c, cours in enumerate(cours_du_jour):
            mat_c = cours["matiere"]
            card_cours = (
                '<div class="acconote-card" style="padding:13px 16px;margin-bottom:10px;">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<span style="font-size:12px;font-weight:800;color:#6D28D9;">⏰ {html.escape(cours["heure"])}</span>'
                f'<span style="background:#EEF2FF;color:#4C1D95;font-size:11px;font-weight:700;padding:2px 9px;border-radius:999px;">📍 {html.escape(cours["salle"])}</span>'
                f'</div>'
                f'<div style="font-size:16px;font-weight:800;color:#1E1B4B;margin-top:4px;">{html.escape(mat_c)}</div>'
                f'<div style="font-size:12.5px;color:#475569;margin-top:2px;">📖 {html.escape(cours["theme"])}</div>'
                '</div>'
            )
            st.markdown(card_cours, unsafe_allow_html=True)
            if st.button(f"🚀 Réviser {mat_c} sur AccoEx", key=f"edt_go_{jour_sel}_{idx_c}", use_container_width=True):
                st.session_state["accoex_matiere"] = MAP_MATIERES_ACCOEX.get(mat_c, "📐 Mathématiques")
                st.session_state["jouer_transition_accoex"] = True
                st.session_state.onglet_mobile = "AccoEx"
                st.rerun()

elif st.session_state.onglet_mobile == "Planning":
    st.markdown("### 📅 Coaching & Orientation")
    with st.container(border=True):
        choix_etab = st.selectbox("Établissement visé :", list(BASE_ORIENTATION.keys()), index=list(BASE_ORIENTATION.keys()).index(profil["lycee_vise"]))
        infos_e = BASE_ORIENTATION[choix_etab]
        _, _, detail_e = analyser_adequation_etablissement(choix_etab, moy_gen, donnees, calculer_moyenne_matiere)
        appreciation_globale, _ = obtenir_appreciation_bienveillante(moy_gen)
        st.write(f"📍 **{infos_e['ville']}** • {infos_e['categorie']} — **{appreciation_globale}**")
        st.caption(detail_e)
        if choix_etab != profil["lycee_vise"] and st.button("🎯 Définir comme cap", type="primary", use_container_width=True):
            profil["lycee_vise"] = choix_etab
            sauvegarder_profil(profil)
            st.rerun()

    afficher_simulateur_et_stats_avances(profil, donnees)

elif st.session_state.onglet_mobile == "Notes":
    st.markdown("### 📝 Mes Notes & Compétences")
    mode_saisie = st.radio(
        "Type d'évaluation à ajouter :",
        ["🎯 Pastille de Compétence (Pronote)", "🔢 Note chiffrée (/20)"],
        horizontal=True,
    )

    with st.container(border=True):
        mat_choisie = st.selectbox("Matière :", MATIERES_COLLEGE)
        if mat_choisie not in donnees:
            donnees[mat_choisie] = {"coef": 3, "notes": []}

        if mode_saisie == "🎯 Pastille de Compétence (Pronote)":
            st.caption("Échelle officielle Pronote : 🟢+ Très satisfaisante • 🟢 Satisfaisante • 🟡 Fragile • 🔴 Insuffisante")
            with st.form("ajout_competence_pronote", clear_on_submit=True):
                comp_intitule = st.text_input("Intitulé de la compétence :", placeholder="Ex : Utiliser le théorème de Pythagore")
                pastille_choix = st.selectbox(
                    "Pastille obtenue sur Pronote :",
                    [
                        "++ | 🟢+ Maîtrise très satisfaisante",
                        "+ | 🟢 Maîtrise satisfaisante",
                        "~ | 🟡 Maîtrise fragile",
                        "- | 🔴 Maîtrise insuffisante",
                    ],
                )
                if st.form_submit_button("✅ Enregistrer la compétence (+25 XP)", type="primary", use_container_width=True):
                    code_p, lib_p = pastille_choix.split(" | ", 1)
                    st.session_state["competences_eleve"].insert(0, {
                        "matiere": mat_choisie,
                        "competence": nettoyer_texte(comp_intitule, 100) or "Compétence évaluée",
                        "code_pastille": code_p.strip(),
                        "niveau": lib_p.strip(),
                    })
                    profil["xp"] += 25
                    sauvegarder_profil(profil)
                    st.rerun()
        else:
            nb_notes_actuelles = len(donnees[mat_choisie]["notes"])
            limite_atteinte = (not is_plus) and (nb_notes_actuelles >= 3)

            if limite_atteinte:
                st.info("🆓 **Limite de l'avant-goût atteinte (3 notes par matière).** Passe à Acconote+ (7j gratuits) pour ajouter toutes tes notes !")
                afficher_bandeau_conversion_doux("Enregistre toutes tes notes de l'année sans limite avec Acconote+.", cle_unique="limite_notes")
            else:
                with st.form("ajout_note_mobile", clear_on_submit=True):
                    c_n1, c_n2 = st.columns(2)
                    note_v = c_n1.number_input("Note (/20) :", 0.0, 20.0, 16.0, 0.5)
                    coef_v = c_n2.selectbox("Coefficient :", [0.5, 1.0, 2.0, 3.0, 4.0], index=1)
                    if st.form_submit_button("✅ Enregistrer la note (+25 XP)", type="primary", use_container_width=True):
                        donnees[mat_choisie]["notes"].append({
                            "note": note_v,
                            "coef": coef_v,
                            "date": datetime.now().strftime("%d/%m"),
                        })
                        sauvegarder_donnees(donnees)
                        profil["xp"] += 25
                        sauvegarder_profil(profil)
                        synchroniser_vers_accoex(profil, donnees, calculer_moyenne_generale(donnees))
                        st.rerun()

    bilan_c_notes = calculer_bilan_competences(st.session_state.get("competences_eleve", [])).get("par_matiere", {})
    toutes_mat_notes = list(dict.fromkeys(list(donnees.keys()) + list(bilan_c_notes.keys())))
    for mat_nom in toutes_mat_notes:
        inf = donnees.get(mat_nom, {"notes": []})
        moy_m = calculer_moyenne_matiere(inf.get("notes", []))
        comp_m = bilan_c_notes.get(mat_nom)
        titre_parts = [mat_nom]
        if moy_m is not None:
            titre_parts.append(f"📝 {moy_m}/20")
        if comp_m is not None:
            titre_parts.append(f"🎯 {comp_m['resume_pastilles']}")

        with st.expander(" • ".join(titre_parts), expanded=True):
            if inf.get("notes"):
                st.write("**Notes :** " + " • ".join(f"**{n['note']}/20** *(coef {n.get('coef',1)})*" for n in inf["notes"]))
            if comp_m is not None:
                st.write(f"**Compétences ({comp_m['niveau_matiere']}) :** {comp_m['resume_pastilles']}")
            if st.button("🚀 Consolider sur AccoEx", key=f"go_ex_{mat_nom}"):
                st.session_state["accoex_matiere"] = MAP_MATIERES_ACCOEX.get(mat_nom, mat_nom)
                st.session_state["jouer_transition_accoex"] = True
                st.session_state.onglet_mobile = "AccoEx"
                st.rerun()

elif st.session_state.onglet_mobile == "AccoEx":
    afficher_module_accoex(profil, moy_affichee)

elif st.session_state.onglet_mobile == "Profil":
    afficher_boutique_acconote_plus(profil, mode_ecran_connexion=False)

    st.markdown("### 🦋 Mon ENT / Pronote")
    with st.container(border=True):
        ent_courant = profil.get("ent_nom") or "Aucun ENT connecté"
        st.write(f"ENT actuel : **{ent_courant}**")
        nouvel_ent = st.selectbox("Changer d'ENT :", list(CATALOGUE_ENT_PAPILLON.keys()), key="profil_switch_ent")
        c_pe1, c_pe2 = st.columns(2)
        with c_pe1:
            nouvel_id_ent = st.text_input("Identifiant ENT :", key="profil_id_ent")
        with c_pe2:
            nouveau_mdp_ent = st.text_input("Mot de passe ENT :", type="password", key="profil_mdp_ent")

        c_bpe1, c_bpe2 = st.columns(2)
        with c_bpe1:
            if st.button("🔄 Valider ce nouvel ENT", type="primary", use_container_width=True):
                if nouvel_id_ent.strip() and nouveau_mdp_ent.strip():
                    ok_p, msg_p, notes_p, edt_p, comp_p = connecter_ent_direct_papillon(nouvel_ent, nouvel_id_ent, nouveau_mdp_ent)
                    if ok_p:
                        if notes_p is not None:
                            sauvegarder_donnees(notes_p)
                        if edt_p:
                            st.session_state["emploi_du_temps"] = edt_p
                        if comp_p:
                            st.session_state["competences_eleve"] = comp_p
                        st.session_state["pronote_connecte"] = True
                        profil["ent_nom"] = nouvel_ent
                        sauvegarder_profil(profil)
                        synchroniser_vers_accoex(profil, charger_donnees(), calculer_moyenne_generale(charger_donnees()))
                        st.success(f"✅ Connecté à : {nouvel_ent}")
                        st.rerun()
                    else:
                        st.error(msg_p)
                else:
                    st.warning("Saisis l'identifiant et le mot de passe ENT.")
        with c_bpe2:
            if st.button("🧹 Réinitialiser l'ENT", use_container_width=True):
                st.session_state["pronote_connecte"] = False
                profil["ent_nom"] = ""
                sauvegarder_profil(profil)
                st.info("ENT déconnecté. Tu peux en choisir un autre.")
                st.rerun()

    mat_prio_profil = bridge_data.get("matiere_prioritaire", "📐 Mathématiques")
    with st.expander("📩 Centre E-mails Coach & Mises à jour"):
        type_mail = st.selectbox(
            "Modèle d'e-mail :",
            ["📊 Bilan hebdomadaire du Coach", "🚀 Incitation douce à revenir", "✨ Annonce de mise à jour"],
        )
        if type_mail == "📊 Bilan hebdomadaire du Coach":
            suj_m, corps_m = generer_email_bilan_coach(profil, moy_affichee, mat_prio_profil, xp_total)
        elif type_mail == "🚀 Incitation douce à revenir":
            suj_m, corps_m = generer_email_incitation_retour(profil, mat_prio_profil)
        else:
            suj_m, corps_m = generer_email_mise_a_jour(
                profil,
                "Nouveaux exercices de consolidation & graphique boursier",
                "• Ajout de nouvelles séries d'entraînement aux connaissances\n• Nouveau graphique haute précision et suivi des compétences",
            )
        st.text_input("Sujet :", value=suj_m, disabled=True)
        st.text_area("Contenu de l'e-mail :", value=corps_m, height=170, disabled=True)
        if st.button("📤 Tester l'envoi vers mon e-mail", use_container_width=True):
            ok_m, info_m = envoyer_email_smtp(profil.get("email", ""), suj_m, corps_m)
            if ok_m:
                st.success(info_m)
            else:
                st.info(info_m)

    st.markdown("### 👤 Mon Profil, E-mail & RGPD")
    with st.container(border=True):
        nouv_email = st.text_input("Adresse e-mail (bilans hebdomadaires & récupération) :", value=profil.get("email", ""))
        nouv_notif = st.checkbox("📩 Recevoir le bilan chaque semaine et les nouveautés par e-mail", value=profil.get("notif_hebdo", True))
        nouv_cl = st.selectbox("Classe :", NIVEAUX, index=NIVEAUX.index(profil["classe"]) if profil["classe"] in NIVEAUX else 2)
        nouv_av = st.selectbox("Avatar :", AVATARS_DISPO, index=AVATARS_DISPO.index(profil["avatar"]) if profil["avatar"] in AVATARS_DISPO else 0)
        nouv_amb = st.selectbox("Ambiance visuelle :", amb_dispo_acconote, index=amb_dispo_acconote.index(st.session_state["ambiance_acconote"]))
        nouv_obj = st.slider("Objectif de moyenne (/20) :", 10.0, 20.0, float(profil["objectif"]), 0.5)
        if st.button("💾 Enregistrer", type="primary", use_container_width=True):
            if not valider_email_strict(nouv_email):
                st.error("Adresse e-mail invalide.")
            else:
                profil["email"] = nouv_email.strip().lower()
                profil["notif_hebdo"] = nouv_notif
                profil["classe"] = nouv_cl
                profil["avatar"] = nouv_av
                profil["banniere"] = nouv_amb
                profil["objectif"] = nouv_obj
                sauvegarder_profil(profil)
                st.session_state["ambiance_acconote"] = nouv_amb
                st.session_state["accoex_niveau"] = nouv_cl
                synchroniser_vers_accoex(profil, donnees, moy_gen)
                st.success("✅ Profil enregistré !")
                st.rerun()

    if st.button("🚪 Se déconnecter (Changer d'élève / de compte)", use_container_width=True):
        for cle_reset in ["notes_utilisateur", "pronote_connecte", "emploi_du_temps", "competences_eleve", "acconote_plus"]:
            st.session_state.pop(cle_reset, None)
        sauvegarder_profil(None)
        st.rerun()

    with st.expander("📜 Consulter la Politique de Confidentialité (RGPD)"):
        st.markdown(TEXTE_POLITIQUE_CONFIDENTIALITE)

    donnees_export = json.dumps({"profil": profil, "notes": donnees, "competences": st.session_state.get("competences_eleve", [])}, ensure_ascii=False, indent=2)
    st.download_button("📥 Télécharger mes données (Portabilité RGPD)", data=donnees_export, file_name=f"acconote_{profil['prenom']}.json", mime="application/json", use_container_width=True)

    if st.button("🗑️ Supprimer mon compte et toutes mes données (Droit à l'effacement RGPD)", use_container_width=True):
        for cle_reset in list(st.session_state.keys()):
            del st.session_state[cle_reset]
        sauvegarder_profil(None)
        st.rerun()
