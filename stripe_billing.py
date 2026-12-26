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
        st.session_state["afficher_ecran_bienvenue_plus"] = False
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
        f'<div style="background:linear-gradient(90deg,#FEF3C7,#FDE68A);border:1.5px solid #F59E0B;'
        f'border-radius:16px;padding:10px 14px;margin:8px 0;display:flex;align-items:center;justify-content:space-between;color:#78350F;">'
        f'<div style="font-size:12.5px;"><b>🔒 {raison}</b><br><span style="font-size:11.5px;">Passez à Acconote+ 👑</span></div>'
        f'<span style="font-weight:900;font-size:16px;">›</span></div>',
        unsafe_allow_html=True,
    )

def afficher_bandeau_conversion_doux(message: str = "", cle_unique: str = ""):
    txt = message or "Plus de notes, de compétences et d'exercices ?"
    afficher_encart_upsell_compact(txt)

def afficher_boutique_acconote_plus(profil: dict, mode_ecran_connexion: bool = False):
    est_plus = est_abonne_acconote_plus(profil)
    st.session_state.setdefault("offre_plus_choisie", "annuel")
    st.session_state.setdefault("mode_previsu_plus", False)

    # Bannière héro sombre étoilée fidèle à la maquette
    st.markdown(
        """
        <div style="background:radial-gradient(circle at 80% 30%,#3B82F6 0%,#1E1B4B 48%,#0F172A 100%);
                    border-radius:24px;padding:20px 18px;color:#FFFFFF;margin-bottom:12px;
                    box-shadow:0 12px 28px rgba(15,23,42,0.35);border:1px solid rgba(255,255,255,0.18);">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                    <div style="font-size:28px;font-weight:900;letter-spacing:-0.5px;">
                        Acconote<span style="color:#FBBF24;">+</span> 👑
                    </div>
                    <div style="font-size:13.5px;color:#E0E7FF;margin-top:4px;line-height:1.35;">
                        Débloquez tout votre<br><b>potentiel scolaire !</b>
                    </div>
                </div>
                <div style="font-size:48px;filter:drop-shadow(0 0 14px rgba(251,191,36,0.65));">🎓</div>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-top:14px;">
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">♾️</div><b>Vies illimitées</b><br><span style="opacity:0.8;">sur AccoEx</span>
                </div>
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">🚫</div><b>Sans</b><br><span style="opacity:0.8;">publicités</span>
                </div>
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">📈</div><b>Stats</b><br><span style="opacity:0.8;">avancées</span>
                </div>
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">🎯</div><b>Simulateur</b><br><span style="opacity:0.8;">& objectifs</span>
                </div>
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">📘</div><b>Fiches</b><br><span style="opacity:0.8;">complètes</span>
                </div>
                <div style="background:rgba(255,255,255,0.12);border-radius:13px;padding:8px 6px;text-align:center;font-size:10.5px;">
                    <div style="font-size:16px;">💡</div><b>Explications</b><br><span style="opacity:0.8;">illimitées</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Tableau comparatif Free vs Acconote+
    st.markdown(
        """
        <div style="font-weight:800;font-size:15px;color:#1E1B4B;margin:6px 0 8px 2px;">⚖️ Comparatif des offres</div>
        <div style="border-radius:18px;overflow:hidden;border:1.5px solid #DDD6FE;background:#FFFFFF;margin-bottom:12px;">
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;background:#F5F3FF;font-weight:800;font-size:12px;padding:9px 12px;color:#1E1B4B;border-bottom:1px solid #EDE9FE;">
                <div>Fonctionnalités</div>
                <div style="text-align:center;">Free</div>
                <div style="text-align:center;background:linear-gradient(90deg,#6D28D9,#4F46E5);color:#FFFFFF;border-radius:10px;padding:2px 6px;">👑 Acconote+</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Vies illimitées AccoEx</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;border-bottom:1px solid #F1F5F9;background:#FAF5FF;">
                <div>Sans publicités</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Stats avancées</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;border-bottom:1px solid #F1F5F9;background:#FAF5FF;">
                <div>Simulateur moyenne / objectif</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;border-bottom:1px solid #F1F5F9;">
                <div>Fiches de révision complètes</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
            <div style="display:grid;grid-template-columns:1.8fr 0.7fr 1.1fr;font-size:12px;padding:8px 12px;background:#FAF5FF;">
                <div>Explications & parcours 6/6</div><div style="text-align:center;color:#EF4444;font-weight:900;">✖</div><div style="text-align:center;color:#10B981;font-weight:900;">✔</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if est_plus:
        st.success("👑 **Ton abonnement Acconote+ est ACTIF !** Toutes les fonctionnalités sont débloquées et les publicités sont coupées.")
        if st.button("Repasser en mode Gratuit (test)", use_container_width=True):
            profil["acconote_plus"] = False
            st.session_state["acconote_plus"] = False
            synchroniser_compte_cloud(profil.get("email", ""), profil)
            st.rerun()
        return

    # Sélection de formule (Mensuel vs Annuel Meilleure offre)
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.markdown(
            '<div style="background:#FFFFFF;border:1.5px solid #CBD5E1;border-radius:16px;padding:12px;text-align:center;">'
            '<div style="font-size:18px;font-weight:900;color:#1E1B4B;">3,99 € <span style="font-size:12px;font-weight:600;">/ mois</span></div>'
            '<div style="font-size:11px;color:#64748B;">Soit 47,88 € / an</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("Choisir Mensuel", key="btn_sel_mensuel", use_container_width=True):
            st.session_state["offre_plus_choisie"] = "mensuel"
            st.rerun()
    with col_p2:
        st.markdown(
            '<div style="background:linear-gradient(180deg,#FEF3C7,#FDE68A);border:2px solid #F59E0B;border-radius:16px;padding:12px;text-align:center;">'
            '<div style="background:#6D28D9;color:#FFFFFF;font-size:10px;font-weight:800;border-radius:999px;padding:2px 8px;display:inline-block;margin-bottom:4px;">Meilleure offre ✨</div>'
            '<div style="font-size:18px;font-weight:900;color:#1E1B4B;">34,99 € <span style="font-size:12px;font-weight:600;">/ an</span></div>'
            '<div style="font-size:11px;color:#059669;font-weight:800;">Économisez 38%</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("Choisir Annuel ✨", key="btn_sel_annuel", use_container_width=True):
            st.session_state["offre_plus_choisie"] = "annuel"
            st.rerun()

    formule_sel = st.session_state.get("offre_plus_choisie", "annuel")
    lib_tarif = PRIX_ANNUEL_EUR if formule_sel == "annuel" else PRIX_MENSUEL_EUR

    if st.button(f"👑 Essai gratuit 7 jours ({lib_tarif})  ›", type="primary", use_container_width=True):
        ok, res = _creer_session_checkout_stripe(formule_sel, profil.get("email", ""), "https://streamlit.app")
        if ok:
            st.link_button("💳 Finaliser en sécurité sur Stripe ➔", res, type="primary", use_container_width=True)
        else:
            st.info(res)
            profil["acconote_plus"] = True
            st.session_state["acconote_plus"] = True
            st.session_state["afficher_ecran_bienvenue_plus"] = False
            synchroniser_compte_cloud(profil.get("email", ""), profil)
            st.rerun()

    st.markdown(
        '<div style="text-align:center;font-size:11px;color:#64748B;margin:6px 0 12px 0;">'
        '🔒 Sans engagement • Annulation à tout moment (accord parental requis pour les mineurs)'
        '</div>',
        unsafe_allow_html=True,
    )

    # Carte Prévisualisation interactive (pilier principal)
    st.markdown(
        '<div style="background:linear-gradient(135deg,#EEF2FF,#E0E7FF);border:1.5px solid #A5B4FC;'
        'border-radius:18px;padding:14px 16px;margin-top:6px;">'
        '<div style="font-weight:800;font-size:14.5px;color:#1E1B4B;">▶ Découvrez Acconote+</div>'
        '<div style="font-size:12px;color:#475569;margin-top:2px;">Une expérience encore plus complète pour réussir à tous les niveaux !</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    if st.button("▶ Voir la prévisualisation interactive", key="btn_toggle_previsu_plus", use_container_width=True):
        st.session_state["mode_previsu_plus"] = not st.session_state["mode_previsu_plus"]
        st.rerun()

    if st.session_state.get("mode_previsu_plus"):
        st.info("👀 **Aperçu Acconote+ :** Parcours 6/6 + Trophée 🏆 • Vies ∞ • Simulateur de bulletin • Semaine complète EDT • 0 pub.")

    if mode_ecran_connexion:
        st.markdown("---")
        if st.button("🆓 Continuer avec l'avant-goût gratuit ➔", use_container_width=True):
            st.session_state["afficher_ecran_bienvenue_plus"] = False
            st.rerun()
