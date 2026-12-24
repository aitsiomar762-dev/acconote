import json
import html
from datetime import datetime, timedelta
import streamlit as st
import streamlit.components.v1 as components

def _construire_historique_precision(donnees: dict, periode: str):
    """Construit la série chronologique précise des contrôles et l'évolution réelle de la moyenne pondérée."""
    events = []
    date_base = datetime.now() - timedelta(days=48)
    idx_seq = 0

    for mat_nom, inf in donnees.items():
        for n_item in inf.get("notes", []):
            note_v = float(n_item["note"]) if isinstance(n_item, dict) else float(n_item)
            coef_v = float(n_item.get("coef", 1.0)) if isinstance(n_item, dict) else 1.0
            date_str = n_item.get("date") if isinstance(n_item, dict) else None
            if not date_str:
                date_dt = date_base + timedelta(days=idx_seq * 6)
                date_str = date_dt.strftime("%d/%m")
            events.append({
                "matiere": mat_nom,
                "note": round(note_v, 2),
                "coef": coef_v,
                "date": date_str,
            })
            idx_seq += 1

    mode_demo = False
    if len(events) < 2:
        mode_demo = True
        events = [
            {"matiere": "🌍 Histoire-Géo", "note": 13.00, "coef": 1.0, "date": "04/11"},
            {"matiere": "📚 Français", "note": 14.50, "coef": 2.0, "date": "11/11"},
            {"matiere": "📐 Mathématiques", "note": 14.00, "coef": 2.0, "date": "18/11"},
            {"matiere": "🇬🇧 Anglais", "note": 16.00, "coef": 1.0, "date": "25/11"},
            {"matiere": "⚗️ Physique-Chimie", "note": 15.50, "coef": 3.0, "date": "02/12"},
            {"matiere": "📚 Français", "note": 16.00, "coef": 2.0, "date": "09/12"},
            {"matiere": "📐 Mathématiques", "note": 16.50, "coef": 3.0, "date": "15/12"},
            {"matiere": "⚗️ Physique-Chimie", "note": 17.00, "coef": 2.0, "date": "23/12"},
        ]

    # Filtrage selon la période boursière choisie
    limites = {"1S": 3, "1M": 5, "TRIM": 8, "1A": 16, "MAX": 50}
    nb_max = limites.get(periode, 8)
    events = events[-nb_max:]

    # Calcul de la moyenne cumulée pondérée à chaque point (comme un cours de bourse)
    serie = []
    somme_pts = 0.0
    somme_coefs = 0.0
    moy_prec = None

    for ev in events:
        somme_pts += ev["note"] * ev["coef"]
        somme_coefs += ev["coef"]
        moy_courante = round(somme_pts / somme_coefs, 2)
        impact = round(moy_courante - moy_prec, 2) if moy_prec is not None else 0.0
        moy_prec = moy_courante
        serie.append({
            "matiere": ev["matiere"],
            "date": ev["date"],
            "note": ev["note"],
            "coef": ev["coef"],
            "moyenne": moy_courante,
            "impact": impact,
        })

    return serie, mode_demo

def afficher_graphique_bourse(donnees: dict, objectif: float, is_plus: bool = True):
    """Affiche le composant graphique haute précision façon bourse (TradingView / Apple Bourse)."""
    if "periode_bourse" not in st.session_state:
        st.session_state["periode_bourse"] = "TRIM"

    periode_actuelle = st.session_state["periode_bourse"]
    if not is_plus and periode_actuelle not in ("TRIM",):
        periode_actuelle = "TRIM"
        st.session_state["periode_bourse"] = "TRIM"

    serie, mode_demo = _construire_historique_precision(donnees, periode_actuelle)
    objectif = max(0.0, min(20.0, float(objectif)))

    moy_depart = serie[0]["moyenne"]
    moy_fin = serie[-1]["moyenne"]
    diff_pts = round(moy_fin - moy_depart, 2)
    diff_pct = round((diff_pts / moy_depart) * 100, 1) if moy_depart > 0 else 0.0
    ecart_obj = round(objectif - moy_fin, 2)

    est_hausse = diff_pts >= 0
    couleur_badge = "#10B981" if est_hausse else "#EF4444"
    fleche_badge = "▲" if est_hausse else "▼"
    signe_pts = "+" if est_hausse else ""

    def fmt2(v):
        return f"{v:.2f}".replace(".", ",")

    def fmt1(v):
        return f"{v:.1f}".replace(".", ",")

    # Sélecteur compact type Bourse : 1S | 1M | TRIM | 1A | MAX
    periodes_liste = ["1S", "1M", "TRIM", "1A", "MAX"]
    cols_p = st.columns(5)
    for idx_p, p_code in enumerate(periodes_liste):
        with cols_p[idx_p]:
            actif_p = (periode_actuelle == p_code)
            if st.button(
                p_code,
                key=f"bourse_p_{p_code}",
                type="primary" if actif_p else "secondary",
                use_container_width=True,
                disabled=(not is_plus and p_code != "TRIM"),
            ):
                st.session_state["periode_bourse"] = p_code
                st.rerun()

    serie_json = json.dumps(serie, ensure_ascii=False)
    objectif_js = float(objectif)

    widget_bourse_html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  body {{ background: transparent; padding: 4px; color: #1E1B4B; }}
  .bourse-card {{
    background: #FFFFFF;
    border-radius: 24px;
    padding: 18px 16px 14px 16px;
    border: 1.5px solid #E2E8F0;
    box-shadow: 0 12px 30px rgba(30, 27, 75, 0.08);
  }}
  .top-label {{ font-size: 11px; font-weight: 800; color: #475569; letter-spacing: 0.6px; text-transform: uppercase; }}
  .price-row {{ display: flex; align-items: center; gap: 10px; margin: 6px 0 12px 0; flex-wrap: wrap; }}
  .main-val {{ font-size: 32px; font-weight: 900; color: #3B1D8C; font-variant-numeric: tabular-nums; }}
  .main-sub {{ font-size: 18px; font-weight: 700; color: #64748B; }}
  .delta-pill {{
    background: {couleur_badge};
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 800;
    padding: 5px 11px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
  }}
  .chart-wrap {{ position: relative; width: 100%; }}
  svg {{ display: block; width: 100%; height: auto; overflow: visible; touch-action: pan-y; }}
  .tooltip-box {{
    background: #1E2433;
    color: #FFFFFF;
    border-radius: 14px;
    padding: 10px 13px;
    font-size: 12px;
    line-height: 1.45;
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.35);
    margin-bottom: 8px;
    border: 1px solid rgba(148, 163, 184, 0.3);
  }}
  .tt-head {{ font-weight: 800; color: #F8FAFC; font-size: 12.5px; margin-bottom: 2px; }}
  .tt-line {{ color: #CBD5E1; font-variant-numeric: tabular-nums; }}
  .tt-accent {{ color: #38BDF8; font-weight: 800; }}
  .vol-title {{ font-size: 10.5px; font-weight: 800; color: #64748B; letter-spacing: 0.5px; margin: 10px 0 4px 0; text-transform: uppercase; }}
  .bottom-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 11px 13px;
    margin-top: 10px;
  }}
  .bg-lbl {{ font-size: 11px; color: #64748B; font-weight: 700; }}
  .bg-val {{ font-size: 16px; font-weight: 900; color: #1E1B4B; margin-top: 2px; font-variant-numeric: tabular-nums; }}
  .bg-sub {{ font-size: 11px; font-weight: 700; margin-top: 2px; }}
</style>
</head>
<body>
<div class="bourse-card">
  <div class="top-label">MOYENNE GÉNÉRALE • COURBE DE PROGRESSION</div>
  <div class="price-row">
    <div><span class="main-val">{fmt2(moy_fin)}</span> <span class="main-sub">/ 20</span></div>
    <span class="delta-pill">{signe_pts}{fmt2(diff_pts)} pts ({signe_pts}{fmt1(diff_pct)} %) {fleche_badge}</span>
  </div>

  <!-- Infobulle interactive façon bourse (mise à jour au survol/clic) -->
  <div class="tooltip-box" id="tt-card">
    <div class="tt-head" id="tt-title">Chargement...</div>
    <div class="tt-line" id="tt-note"></div>
    <div class="tt-line" id="tt-moy"></div>
  </div>

  <div class="chart-wrap">
    <svg id="bourse-svg" viewBox="0 0 460 230"></svg>
  </div>

  <div class="vol-title">COEFFICIENTS DES CONTRÔLES (POIDS)</div>
  <svg id="vol-svg" viewBox="0 0 460 68"></svg>

  <div class="bottom-grid">
    <div>
      <div class="bg-lbl">Moyenne actuelle</div>
      <div class="bg-val">{fmt2(moy_fin)} / 20</div>
      <div class="bg-sub" style="color:{couleur_badge};">{fleche_badge} {signe_pts}{fmt2(diff_pts)} pts ({signe_pts}{fmt1(diff_pct)} %)</div>
    </div>
    <div>
      <div class="bg-lbl">Objectif visé</div>
      <div class="bg-val">{fmt2(objectif)} / 20</div>
      <div class="bg-sub" style="color:#6D28D9;">{("🎉 Objectif atteint !" if ecart_obj <= 0 else f"{fmt2(ecart_obj)} pts à atteindre")}</div>
    </div>
  </div>
</div>

<script>
const serie = {serie_json};
const objectif = {objectif_js};
const svg = document.getElementById("bourse-svg");
const volSvg = document.getElementById("vol-svg");

const W = 460, H = 230;
const padL = 14, padR = 54, padT = 18, padB = 26;
const plotW = W - padL - padR;
const plotH = H - padT - padB;

// Échelle verticale dynamique serrée façon bourse (entre min-1.5 et 20)
const allVals = serie.map(d => d.moyenne).concat([objectif]);
const minRaw = Math.min(...allVals);
const minY = Math.max(0, Math.floor((minRaw - 1.5) * 2) / 2);
const maxY = 20.0;

function yPos(val) {{
  return padT + ((maxY - val) / (maxY - minY)) * plotH;
}}
function xPos(idx) {{
  if (serie.length === 1) return padL + plotW / 2;
  return padL + (idx / (serie.length - 1)) * plotW;
}}
function fmtFR(num) {{
  return num.toFixed(2).replace(".", ",");
}}

let htmlSvg = `
  <defs>
    <linearGradient id="strokeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#4C1D95"/>
      <stop offset="55%" stop-color="#7C3AED"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6D28D9" stop-opacity="0.30"/>
      <stop offset="65%" stop-color="#8B5CF6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#F59E0B" stop-opacity="0.22"/>
    </linearGradient>
  </defs>
`;

// Grille millimétrée horizontale + graduation droite
const steps = 5;
for (let s = 0; s <= steps; s++) {{
  const v = minY + (s / steps) * (maxY - minY);
  const y = yPos(v);
  htmlSvg += `<line x1="${{padL}}" y1="${{y.toFixed(1)}}" x2="${{W - padR}}" y2="${{y.toFixed(1)}}" stroke="#E2E8F0" stroke-width="1"/>`;
  htmlSvg += `<text x="${{W - padR + 6}}" y="${{(y + 4).toFixed(1)}}" font-size="11" font-weight="700" fill="#64748B">${{fmtFR(v)}}</text>`;
}}

// Ligne d'objectif en pointillés violets
const yObj = yPos(objectif);
htmlSvg += `
  <line x1="${{padL}}" y1="${{yObj.toFixed(1)}}" x2="${{W - padR}}" y2="${{yObj.toFixed(1)}}" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="5 4"/>
  <rect x="${{W - padR - 92}}" y="${{(yObj - 11).toFixed(1)}}" width="90" height="20" rx="10" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.2"/>
  <text x="${{W - padR - 47}}" y="${{(yObj + 3).toFixed(1)}}" text-anchor="middle" font-size="10" font-weight="800" fill="#5B21B6">Obj. ${{fmtFR(objectif)}}</text>
`;

// Tracé de la courbe et de l'aire
let pathLine = "";
serie.forEach((d, i) => {{
  const x = xPos(i), y = yPos(d.moyenne);
  pathLine += (i === 0 ? `M ${{x.toFixed(1)}} ${{y.toFixed(1)}}` : ` L ${{x.toFixed(1)}} ${{y.toFixed(1)}}`);
}});
const baseLine = H - padB;
const pathArea = `${{pathLine}} L ${{xPos(serie.length - 1).toFixed(1)}} ${{baseLine}} L ${{xPos(0).toFixed(1)}} ${{baseLine}} Z`;

htmlSvg += `<path d="${{pathArea}}" fill="url(#areaGrad)"/>`;
htmlSvg += `<path d="${{pathLine}}" fill="none" stroke="url(#strokeGrad)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>`;

// Dates sur l'axe bas
serie.forEach((d, i) => {{
  const x = xPos(i);
  if (i === 0 || i === serie.length - 1 || i % Math.ceil(serie.length / 4) === 0) {{
    htmlSvg += `<text x="${{x.toFixed(1)}}" y="${{H - 6}}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569">${{d.date}}</text>`;
  }}
}});

// Éléments dynamiques du réticule (crosshair)
htmlSvg += `
  <line id="ch-vline" x1="0" y1="${{padT}}" x2="0" y2="${{baseLine}}" stroke="#6D28D9" stroke-width="1.5" stroke-dasharray="3 3"/>
  <circle id="ch-halo" cx="0" cy="0" r="9" fill="#7C3AED" opacity="0.25"/>
  <circle id="ch-dot" cx="0" cy="0" r="5" fill="#FFFFFF" stroke="#6D28D9" stroke-width="3"/>
`;

// Zones tactiles / survol pour chaque contrôle
serie.forEach((d, i) => {{
  const x = xPos(i);
  const colW = plotW / Math.max(serie.length, 1);
  htmlSvg += `<rect x="${{(x - colW/2).toFixed(1)}}" y="${{padT}}" width="${{colW.toFixed(1)}}" height="${{plotH}}" fill="transparent" style="cursor:pointer;" onmouseenter="selectPoint(${{i}})" onclick="selectPoint(${{i}})"/>`;
}});

svg.innerHTML = htmlSvg;

// Histogramme des coefficients (volumes)
let volHtml = "";
const barW = Math.min(28, (plotW / Math.max(serie.length, 1)) * 0.62);
serie.forEach((d, i) => {{
  const x = xPos(i) - barW / 2;
  const hBar = Math.min(44, Math.max(10, (d.coef / 4) * 44));
  const yBar = 48 - hBar;
  const colBar = i > serie.length / 2 ? "#F59E0B" : "#6D28D9";
  volHtml += `<rect x="${{x.toFixed(1)}}" y="${{yBar.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{hBar.toFixed(1)}}" rx="4" fill="${{colBar}}" opacity="0.78"/>`;
  volHtml += `<text x="${{xPos(i).toFixed(1)}}" y="62" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">Coef ${{d.coef}}</text>`;
}});
volSvg.innerHTML = volHtml;

function selectPoint(idx) {{
  const item = serie[idx];
  const x = xPos(idx);
  const y = yPos(item.moyenne);
  document.getElementById("ch-vline").setAttribute("x1", x);
  document.getElementById("ch-vline").setAttribute("x2", x);
  document.getElementById("ch-halo").setAttribute("cx", x);
  document.getElementById("ch-halo").setAttribute("cy", y);
  document.getElementById("ch-dot").setAttribute("cx", x);
  document.getElementById("ch-dot").setAttribute("cy", y);

  const impSign = item.impact >= 0 ? "+" : "";
  document.getElementById("tt-title").textContent = `${{item.matiere}} • ${{item.date}}`;
  document.getElementById("tt-note").innerHTML = `Note : <span class="tt-accent">${{fmtFR(item.note)}}/20</span> (Coef ${{item.coef}})`;
  document.getElementById("tt-moy").innerHTML = `Moyenne : <b>${{fmtFR(item.moyenne)}}/20</b> (${{impSign}}${{fmtFR(item.impact)}} pt)`;
}}

// Sélectionne par défaut le dernier contrôle
selectPoint(serie.length - 1);
</script>
</body>
</html>
"""
    components.html(widget_bourse_html, height=495, scrolling=False)
    if mode_demo:
        st.caption("📊 Mode aperçu boursier — relie ton ENT ou ajoute tes notes dans l'onglet Notes pour afficher tes vraies cotations.")
