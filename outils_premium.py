import html
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
from calculs import calculer_moyenne_generale, calculer_moyenne_matiere
from stripe_billing import est_utilisateur_premium, afficher_bandeau_conversion_doux


def _calculer_note_requise(donnees: dict, mat_cible: str, coef_prochain: float, objectif_gen: float):
    """Calcule la note exacte à obtenir au prochain contrôle pour atteindre l'objectif général."""
    total_pts = 0.0
    total_coefs = 0.0
    for m_nom, inf in donnees.items():
        moy_m = calculer_moyenne_matiere(inf["notes"])
        coef_m = float(inf.get("coef", 1.0))
        if moy_m is not None:
            total_pts += moy_m * coef_m
            total_coefs += coef_m

    if total_coefs == 0:
        return objectif_gen

    poids_nouveau = coef_prochain
    note_necessaire = ((objectif_gen * (total_coefs + poids_nouveau)) - total_pts) / poids_nouveau
    return round(note_necessaire, 2)


def _generer_graphique_projection_simulee(donnees: dict, moy_actuelle: float, moy_simulee: float, mat_sim: str, note_sim: float, coef_sim: float):
    """Affiche un graphique boursier indépendant comparant la moyenne réelle et la projection simulée (sans modifier les notes)."""
    historique = []
    for m_nom, inf in donnees.items():
        for idx_n, item in enumerate(inf.get("notes", [])):
            val = float(item["note"]) if isinstance(item, dict) else float(item)
            historique.append(val)

    if len(historique) >= 2:
        points_reels = historique[-6:]
        points_reels[-1] = round(moy_actuelle, 2)
    else:
        base_m = round(moy_actuelle, 2)
        points_reels = [round(max(0.0, base_m - 0.4), 2), round(max(0.0, base_m - 0.15), 2), base_m]

    tous_points = points_reels + [round(moy_simulee, 2)]
    v_min = max(0.0, min(tous_points) - 1.2)
    v_max = min(20.0, max(tous_points) + 1.2)
    if v_max - v_min < 2.0:
        v_max = min(20.0, v_min + 2.5)

    w, h = 420, 175
    pad_l, pad_r, pad_t, pad_b = 34, 24, 24, 28
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    n_total = len(tous_points)
    coords = []
    for i, val in enumerate(tous_points):
        x = pad_l + (i / max(1, n_total - 1)) * plot_w
        ratio = (val - v_min) / (v_max - v_min)
        y = pad_t + plot_h - (ratio * plot_h)
        coords.append((round(x, 1), round(y, 1), val))

    reel_coords = coords[:-1]
    sim_coord = coords[-1]
    last_reel = reel_coords[-1]

    polyline_reelle = " ".join(f"{x},{y}" for x, y, _ in reel_coords)
    diff = round(moy_simulee - moy_actuelle, 2)
    couleur_sim = "#10B981" if diff >= 0 else "#F59E0B"
    signe = "+" if diff >= 0 else ""

    cercles_reels = "".join(
        f'<circle cx="{x}" cy="{y}" r="4" fill="#818CF8" stroke="#FFFFFF" stroke-width="1.5"/>'
        for x, y, _ in reel_coords
    )

    svg_html = f"""
    <div style="background:linear-gradient(145deg,#0F172A,#1E1B4B);border:1.5px solid #6366F1;border-radius:18px;padding:12px 14px;color:#FFFFFF;font-family:sans-serif;margin-top:8px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span style="background:rgba(251,191,36,0.18);border:1px solid #FBBF24;color:#FDE047;font-size:10.5px;font-weight:800;padding:3px 9px;border-radius:999px;">
          🔮 APERÇU SIMULÉ • NON ENREGISTRÉ
        </span>
        <span style="font-size:12px;font-weight:800;color:{couleur_sim};">
          {signe}{str(diff).replace('.', ',')} pt ({str(round(moy_simulee, 2)).replace('.', ',')}/20)
        </span>
      </div>
      <div style="font-size:11.5px;color:#CBD5E1;margin-bottom:4px;">
        Simulation : <b>{str(note_sim).replace('.', ',')}/20</b> (coef {coef_sim}) en <b>{html.escape(mat_sim)}</b>
      </div>
      <svg viewBox="0 0 {w} {h}" width="100%" style="display:block;">
        <line x1="{pad_l}" y1="{pad_t}" x2="{w - pad_r}" y2="{pad_t}" stroke="rgba(255,255,255,0.12)" stroke-dasharray="3,3"/>
        <line x1="{pad_l}" y1="{pad_t + plot_h/2}" x2="{w - pad_r}" y2="{pad_t + plot_h/2}" stroke="rgba(255,255,255,0.12)" stroke-dasharray="3,3"/>
        <line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{w - pad_r}" y2="{pad_t + plot_h}" stroke="rgba(255,255,255,0.2)"/>
        <text x="6" y="{pad_t + 4}" fill="#94A3B8" font-size="10">{str(round(v_max, 1)).replace('.', ',')}</text>
        <text x="6" y="{pad_t + plot_h + 3}" fill="#94A3B8" font-size="10">{str(round(v_min, 1)).replace('.', ',')}</text>
        <polyline fill="none" stroke="#818CF8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="{polyline_reelle}"/>
        <line x1="{last_reel[0]}" y1="{last_reel[1]}" x2="{sim_coord[0]}" y2="{sim_coord[1]}" stroke="{couleur_sim}" stroke-width="3" stroke-dasharray="6,5" stroke-linecap="round"/>
        {cercles_reels}
        <circle cx="{sim_coord[0]}" cy="{sim_coord[1]}" r="6" fill="{couleur_sim}" stroke="#FFFFFF" stroke-width="2"/>
        <text x="{last_reel[0]}" y="{last_reel[1] - 10}" text-anchor="middle" fill="#E0E7FF" font-size="10.5" font-weight="bold">Réel: {str(round(moy_actuelle, 2)).replace('.', ',')}</text>
        <text x="{sim_coord[0] - 8}" y="{sim_coord[1] - 11}" text-anchor="end" fill="{couleur_sim}" font-size="11" font-weight="bold">Simulé: {str(round(moy_simulee, 2)).replace('.', ',')}</text>
      </svg>
    </div>
    """
    components.html(svg_html, height=245)


def afficher_simulateur_et_stats_avances(profil: dict, donnees: dict):
    """Affiche les outils exclusifs Acconote+ avec simulation rapide isolée des vraies notes."""
    is_plus = est_utilisateur_premium(profil)
    objectif = float(profil.get("objectif", 17.5))

    st.markdown("### 👑 Espace Outils Acconote+")

    # 1. SIMULATION RAPIDE INDÉPENDANTE (NE MODIFIE JAMAIS LES VRAIES NOTES)
    with st.container(border=True):
        st.markdown("#### 🔮 Simulation rapide (sans toucher à tes vraies notes)")
        st.caption("Teste une note fictive pour voir à quoi ressemblera ta moyenne et ta courbe, sans modifier ton bulletin.")

        matieres_liste = list(donnees.keys())
        c_sim1, c_sim2, c_sim3 = st.columns([1.6, 1, 1])
        with c_sim1:
            mat_sim = st.selectbox("Matière testée :", matieres_liste, key="sim_rapide_matiere")
        with c_sim2:
            note_sim = st.number_input("Note testée (/20) :", 0.0, 20.0, 17.0, 0.5, key="sim_rapide_note")
        with c_sim3:
            coef_sim = st.selectbox("Coef :", [0.5, 1.0, 2.0, 3.0, 4.0], index=2, key="sim_rapide_coef")

        if is_plus:
            # Copie profonde isolée : aucune écriture dans st.session_state["notes_utilisateur"]
            donnees_sim = {
                m: {"coef": inf["coef"], "notes": [dict(n) if isinstance(n, dict) else {"note": n, "coef": 1.0} for n in inf["notes"]]}
                for m, inf in donnees.items()
            }
            donnees_sim[mat_sim]["notes"].append({"note": float(note_sim), "coef": float(coef_sim)})

            moy_reelle = calculer_moyenne_generale(donnees)
            moy_base_ref = moy_reelle if moy_reelle is not None else 14.0
            moy_nouvelle = calculer_moyenne_generale(donnees_sim)
            if moy_nouvelle is None:
                moy_nouvelle = float(note_sim)

            note_requise = _calculer_note_requise(donnees, mat_sim, coef_sim, objectif)

            _generer_graphique_projection_simulee(
                donnees=donnees,
                moy_actuelle=moy_base_ref,
                moy_simulee=moy_nouvelle,
                mat_sim=mat_sim,
                note_sim=note_sim,
                coef_sim=coef_sim,
            )

            if note_requise <= 20.0:
                conseil_obj = f"🎯 Pour atteindre **{str(objectif).replace('.', ',')}/20** de moyenne générale, il te faut au moins **{str(max(0.0, note_requise)).replace('.', ',')}/20** à ce contrôle."
            else:
                conseil_obj = f"⚡ Même avec 20/20 sur ce contrôle, il faudra 2 bons devoirs pour atteindre **{str(objectif).replace('.', ',')}/20**."
            st.info(conseil_obj)
        else:
            st.info("🔒 **Exclusivité Acconote+ :** Teste une note fictive avec aperçu graphique projeté et calcule la note exacte qu'il te faut au prochain DS.")
            afficher_bandeau_conversion_doux(
                "Débloque la simulation rapide graphique et le calculateur d'objectif avec tes 7 jours gratuits.",
                cle_unique="simulateur_planning",
            )

    # 2. COACH PLANNING DE RÉVISION PERSONNALISÉ (7 JOURS)
    with st.container(border=True):
        st.markdown("#### 🤖 Coach Planning de Révision (Semaine type)")
        if is_plus:
            matieres_notes = []
            for m_nom, inf in donnees.items():
                m_v = calculer_moyenne_matiere(inf["notes"])
                matieres_notes.append((m_nom, m_v if m_v is not None else 14.0, float(inf.get("coef", 1))))
            matieres_notes.sort(key=lambda x: x[1])

            prio_1 = matieres_notes[0][0]
            prio_2 = matieres_notes[1][0] if len(matieres_notes) > 1 else prio_1
            prio_3 = matieres_notes[-1][0]

            plan_jours = [
                ("Lundi & Mardi", f"30 min sur **{prio_1}** (2 étapes sur AccoEx + fiche méthode)"),
                ("Mercredi", f"40 min d'exercices progressifs sur **{prio_2}**"),
                ("Jeudi & Vendredi", f"Révision ciblée des erreurs passées en **{prio_1}**"),
                ("Week-end", f"20 min de consolidation sur ton point fort (**{prio_3}**) pour sécuriser tes points"),
            ]
            for jour, action in plan_jours:
                st.markdown(f"• **{jour} :** {action}")
        else:
            st.info("🔒 **Exclusivité Acconote+ :** Génère automatiquement ton programme de révision de la semaine selon tes notes.")
            afficher_bandeau_conversion_doux(
                "Obtiens ton planning de révision sur mesure grâce aux 7 jours gratuits Acconote+.",
                cle_unique="coach_planning",
            )

    # 3. STATISTIQUES AVANCÉES & BULLETIN BILAN PARENTS
    with st.container(border=True):
        st.markdown("#### 📊 Statistiques détaillées & Bulletin Parents")
        if is_plus:
            stats_matieres = []
            for m_nom, inf in donnees.items():
                moy_m = calculer_moyenne_matiere(inf["notes"])
                coef_m = float(inf.get("coef", 1))
                nb_notes = len(inf.get("notes", []))
                if moy_m is not None:
                    stats_matieres.append((m_nom, moy_m, coef_m, nb_notes))

            if not stats_matieres:
                st.info("Ajoute au moins une note dans l'onglet **Notes** pour générer ton bilan complet.")
            else:
                meilleure = max(stats_matieres, key=lambda x: x[1])
                fragile = min(stats_matieres, key=lambda x: x[1])
                levier = max(stats_matieres, key=lambda x: (20.0 - x[1]) * x[2])

                c_st1, c_st2 = st.columns(2)
                with c_st1:
                    st.metric("🏆 Point fort", meilleure[0], f"{str(meilleure[1]).replace('.', ',')}/20")
                with c_st2:
                    st.metric("🎯 Priorité de progrès", fragile[0], f"{str(fragile[1]).replace('.', ',')}/20")

                st.success(f"💡 **Meilleur levier de points :** Progresser en **{levier[0]}** *(coef {levier[2]})* est ce qui fera monter ta moyenne générale le plus vite.")

                moy_g = calculer_moyenne_generale(donnees)
                date_jour = datetime.now().strftime("%d/%m/%Y")
                lignes_bilan = "\n".join(
                    f"- {m_nom} (coef {c_m}) : {str(m_m).replace('.', ',')}/20 ({n_b} évaluation(s))"
                    for m_nom, m_m, c_m, n_b in sorted(stats_matieres, key=lambda x: x[1], reverse=True)
                )
                rapport_txt = (
                    f"BULLETIN BILAN ACCONOTE+ — {date_jour}\n"
                    f"Élève : {profil.get('prenom', 'Élève')} ({profil.get('classe', '')})\n"
                    f"Établissement visé : {profil.get('lycee_vise', '')}\n"
                    f"Moyenne générale actuelle : {str(moy_g).replace('.', ',')}/20 (Objectif : {str(objectif).replace('.', ',')}/20)\n\n"
                    f"DÉTAIL PAR MATIÈRE :\n{lignes_bilan}\n\n"
                    f"RECOMMANDATION DU COACH :\n"
                    f"Point fort confirmé en {meilleure[0]}. Effort prioritaire recommandé sur {levier[0]} pour maximiser la moyenne."
                )
                st.download_button(
                    "📄 Télécharger le Bulletin Bilan (Parents)",
                    data=rapport_txt,
                    file_name=f"bilan_acconote_{profil.get('prenom', 'eleve')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
        else:
            st.info("🔒 **Exclusivité Acconote+ :** Analyse tes leviers de points et télécharge un Bulletin Bilan clair pour tes parents.")
            afficher_bandeau_conversion_doux(
                "Débloque les statistiques avancées et le Bulletin Bilan Parents avec tes 7 jours gratuits.",
                cle_unique="stats_planning",
            )

