import os
import streamlit as st
from auth_acconote import synchroniser_compte_cloud

PRIX_MENSUEL_EUR = "3,99 € / mois"
PRIX_ANNUEL_EUR = "34,99 € / an"

def est_abonne_acconote_plus(profil: dict | None) -> bool:
    if not isinstance(profil, dict):
        return False
    return bool(profil.get("acconote_plus", False))

def est_utilisateur_premium(profil: dict | None) -> bool:
    return est_abonne_acconote_plus(profil)

def verifier_retour_paiement_stripe(profil: dict | None = None):
    params = st.query_params
    statut = params.get("stripe_status", "")
    session_id = params.get("session_id", "")
    cible_profil = profil if isinstance(profil, dict) else st.session_state.get("profil")

    if statut == "success" and isinstance(cible_profil, dict):
        cible_profil["acconote_plus"] = True
        if session_id:
            cible_profil["stripe_session_id"] = str(session_id)
        st.session_state["acconote_plus"] = True
        email = cible_profil.get("email", "")
        if email:
            synchroniser_compte_cloud(email, cible_profil)
        st.query_params.clear()
        st.toast("👑 Paiement Stripe confirmé ! Acconote+ est actif.", icon="🎉")
    elif statut == "cancel":
        st.query_params.clear()
        st.warning("Paiement annulé. Ton compte reste en version gratuite.")

def _creer_session_checkout_stripe(formule: str, email_client: str, url_retour: str) -> tuple[bool, str]:
    cle_stripe = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if not cle_stripe:
        try:
            cle_stripe = str(st.secrets.get("STRIPE_SECRET_KEY", "")).strip()
        except Exception:
            cle_stripe = ""
    if not cle_stripe:
        return False, "Mode aperçu : ajoute STRIPE_SECRET_KEY dans les Secrets Streamlit pour activer le paiement réel."

    try:
        import stripe
        stripe.api_key = cle_stripe
        montant = 399 if formule == "mensuel" else 3499
        intervalle = "month" if formule == "mensuel" else "year"
        nom_offre = "Acconote+ Mensuel 👑" if formule == "mensuel" else "Acconote+ Annuel 👑"

        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="subscription",
            customer_email=email_client or None,
            subscription_data={"trial_period_days": 7},
            line_items=[{
                "price_data": {
                    "currency": "eur",
                    "product_data": {"name": nom_offre},
                    "unit_amount": montant,
                    "recurring": {"interval": intervalle},
                },
                "quantity": 1,
            }],
            success_url=f"{url_retour}?stripe_status=success&session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{url_retour}?stripe_status=cancel",
        )
        return True, session.url
    except Exception as exc:
        return False, f"Erreur Stripe : {exc}"

def afficher_encart_upsell_compact(raison: str):
    st.markdown(
        f'<div style="background:rgba(255,255,255,0.92);border:1.5px solid #DDD6FE;border-radius:18px;'
        f'padding:11px 14px;margin:8px 0;display:flex;align-items:center;justify-content:space-between;">'
        f'<div><div style="font-weight:800;font-size:13.5px;color:#1E1B4B;">Acconote+ 👑</div>'
        f'<div style="font-size:11.5px;color:#64748B;">{raison}</div></div>'
        f'<span style="background:#EEF2FF;color:#4F46E5;font-weight:800;font-size:11.5px;padding:5px 11px;border-radius:10px;">Découvrir</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

def afficher_bandeau_conversion_doux(message: str = "", cle_unique: str = ""):
    afficher_encart_upsell_compact(message or "Plus de fonctionnalités, plus de réussite.")

def afficher_boutique_acconote_plus(profil: dict, mode_ecran_connexion: bool = False):
    est_plus = est_abonne_acconote_plus(profil)
    st.session_state.setdefault("mode_previsu_plus", False)

    # En-tête sombre étoilé fidèle à la maquette de droite
    st.markdown(
        """
        <div style="background:radial-gradient(circle at 82% 45%,#3B2D71 0%,#18122B 55%,#0F0C29 100%);
                    border-radius:24px;padding:22px 18px;color:#FFFFFF;margin-bottom:12px;
                    display:flex;align-items:center;justify-content:space-between;
                    box-shadow:0 12px 28px rgba(15,12,41,0.35);">
            <div>
                <div style="font-size:23px;font-weight:900;">👑 Acconote+</div>
                <div style="font-size:13px;color:#CBD5E1;margin-top:5px;line-height:1.4;">
                    Débloquez tout le potentiel<br>de votre réussite.
                </div>
            </div>
            <div style="font-size:48px;filter:drop-shadow(0 0 14px rgba(251,191,36,0.65));">🎓</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Tableau comparatif Free vs Acconote+ fidèle à la maquette
    st.markdown(
        """
        <div style="border-radius:18px;overflow:hidden;border:1px solid #E2E8F0;background:#FFFFFF;margin-bottom:12px;box-shadow:0 4px 14px rgba(15,23,42,0.05);">
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-weight:800;font-size:12px;padding:10px 12px;color:#1E1B4B;border-bottom:1px solid #F1F5F9;align-items:center;">
                <div>Fonctionnalités</div>
                <div style="text-align:center;">Free</div>
                <div style="text-align:center;background:linear-gradient(135deg,#6366F1,#4F46E5);color:#FFFFFF;border-radius:10px;padding:5px 4px;">Acconote+</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Suivi des notes avancé</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;background:#FAF5FF;">
                <div>Graphiques & tendances</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Prévisions & objectifs</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;background:#FAF5FF;">
                <div>Accès à AccoEx</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔ (6/6 + ∞)</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Thèmes exclusifs</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;border-bottom:1px solid #F1F5F9;background:#FAF5FF;">
                <div>Sans publicité</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:9px 12px;">
                <div>Support prioritaire</div><div style="text-align:center;color:#94A3B8;font-weight:800;">✕</div><div style="text-align:center;color:#4F46E5;font-weight:900;">✔</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if est_plus:
        st.success("👑 **Ton abonnement Acconote+ est ACTIF !** Toutes les fonctionnalités sont débloquées et les publicités sont supprimées.")
        if st.button("Repasser en mode Gratuit (test)", use_container_width=True):
            profil["acconote_plus"] = False
            st.session_state["acconote_plus"] = False
            synchroniser_compte_cloud(profil.get("email", ""), profil)
            st.rerun()
        return

    # 2 cartes tarifs côte à côte fidèles à la maquette
    c1, c2 = st.columns(2, gap="small")
    with c1:
        st.markdown(
            '<div style="background:#FFFFFF;border:1.5px solid #E2E8F0;border-radius:18px;padding:14px 10px;text-align:center;margin-bottom:6px;">'
            '<div style="font-size:12px;color:#64748B;font-weight:700;">Mensuel</div>'
            '<div style="font-size:20px;font-weight:900;color:#1E1B4B;margin:4px 0;">3,99 € <span style="font-size:11px;font-weight:600;color:#64748B;">/mois</span></div>'
            '<div style="font-size:10.5px;color:#94A3B8;">7 jours gratuits</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("Choisir ce plan", key="btn_plan_mensuel", use_container_width=True):
            ok, res = _creer_session_checkout_stripe("mensuel", profil.get("email", ""), "https://streamlit.app")
            if ok:
                st.link_button("💳 Finaliser sur Stripe ➔", res, type="primary", use_container_width=True)
            else:
                st.info(res)
                profil["acconote_plus"] = True
                st.session_state["acconote_plus"] = True
                synchroniser_compte_cloud(profil.get("email", ""), profil)
                st.rerun()

    with c2:
        st.markdown(
            '<div style="background:linear-gradient(180deg,#F5F3FF,#FFFFFF);border:2px solid #6366F1;border-radius:18px;padding:14px 10px;text-align:center;margin-bottom:6px;">'
            '<div style="font-size:12px;color:#4F46E5;font-weight:800;">Annuel</div>'
            '<div style="font-size:20px;font-weight:900;color:#1E1B4B;margin:4px 0;">34,99 € <span style="font-size:11px;font-weight:600;color:#64748B;">/an</span></div>'
            '<div style="background:#4F46E5;color:#FFFFFF;font-size:10px;font-weight:800;border-radius:999px;padding:2px 9px;display:inline-block;">Meilleure offre</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("Choisir ce plan ✨", key="btn_plan_annuel", type="primary", use_container_width=True):
            ok, res = _creer_session_checkout_stripe("annuel", profil.get("email", ""), "https://streamlit.app")
            if ok:
                st.link_button("💳 Finaliser sur Stripe ➔", res, type="primary", use_container_width=True)
            else:
                st.info(res)
                profil["acconote_plus"] = True
                st.session_state["acconote_plus"] = True
                synchroniser_compte_cloud(profil.get("email", ""), profil)
                st.rerun()

    st.caption("🔒 Essai gratuit 7 jours sans engagement (accord parental requis pour les mineurs).")

    # Section Prévisualisation Acconote+ fidèle aux 3 vignettes sombres de la maquette
    st.markdown('<div style="font-weight:800;font-size:14.5px;color:#1E1B4B;margin:10px 0 6px 2px;">Prévisualisation Acconote+</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:8px;">
            <div style="background:linear-gradient(145deg,#1E1B4B,#311068);border-radius:16px;padding:12px 6px;color:#FFFFFF;text-align:center;">
                <div style="font-size:24px;margin-bottom:4px;">🪐</div>
                <div style="font-size:10.5px;font-weight:700;">Thèmes exclusifs</div>
            </div>
            <div style="background:linear-gradient(145deg,#0F172A,#1E3A8A);border-radius:16px;padding:12px 6px;color:#FFFFFF;text-align:center;">
                <div style="font-size:24px;margin-bottom:4px;">📊</div>
                <div style="font-size:10.5px;font-weight:700;">Statistiques avancées</div>
            </div>
            <div style="background:linear-gradient(145deg,#1E1B4B,#4C1D95);border-radius:16px;padding:12px 6px;color:#FFFFFF;text-align:center;">
                <div style="font-size:24px;margin-bottom:4px;">🎯</div>
                <div style="font-size:10.5px;font-weight:700;">Objectifs intelligents</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("▶ Tester la prévisualisation interactive", key="btn_previsu_plus_tab", use_container_width=True):
        st.session_state["mode_previsu_plus"] = not st.session_state["mode_previsu_plus"]
        st.rerun()
    if st.session_state.get("mode_previsu_plus"):
        st.info("👀 **Aperçu débloqué :** Parcours AccoEx 6/6 + Trophée 🏆 • Vies ∞ • Simulateur de bulletin • Semaine complète EDT • 0 pub.")

