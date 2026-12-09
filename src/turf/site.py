"""Page de suivi (GitHub Pages) : paper trading par stratégie et par relevé, argent tardif, derniers signaux.

Générée par `turf site` à partir de la branche `donnees`, publiée par le workflow « Page de suivi ».
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .couples import DESCRIPTIONS as DESCRIPTIONS_COUPLES
from .store import Store
from .strategies import PAR_NOM

# Stratégies suivies en priorité, dans l'ordre (fixe) de leurs couleurs.
# « Attendu » : ROI hors échantillon sur pools finaux (docs/RESULTATS.md), avant l'effet de l'argent tardif.
RETENUES = {
    "couple_CP_1.30": "+10 à +15 %",
    "sp_P_1.05": "+11 à +20 %",
    "couple_CG_1.30": "+5 à +15 %, en baisse",
    "sp_G_1.10": "+21 %, très dispersé",
    "matrice_CG_1.30": "≈ 0 %, s'éteint",
}
RELEVES = ("T-4", "T-2", "T-1")
REPO = "https://github.com/Matttgic/turf"


def _description(nom: str) -> str:
    if nom in PAR_NOM:
        return PAR_NOM[nom].description
    return DESCRIPTIONS_COUPLES.get(nom, "")


def _nombre(x, nd: int = 4):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if math.isfinite(x) else None


def _texte(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else str(x)


def _tardif(store: Store, cotes: pd.DataFrame) -> list[dict]:
    """Part du pool final déjà jouée à chaque relevé (médiane sur les courses réglées)."""
    if cotes.empty or "releve" not in cotes.columns:
        return []
    jours = sorted(set(cotes["course_id"].str[:10]))
    fin = [store.read("courses", pd.Timestamp(j).date()) for j in jours]
    fin = [f for f in fin if f is not None and not f.empty]
    if not fin:
        return []
    fin = pd.concat(fin, ignore_index=True).set_index("course_id")
    c = cotes.drop_duplicates(["course_id", "releve"])[["course_id", "releve", "pool_g", "pool_p"]].copy()
    for col in ("pool_g", "pool_p"):
        final = pd.to_numeric(c["course_id"].map(fin[col]) if col in fin else np.nan, errors="coerce")
        c[f"part_{col[-1]}"] = pd.to_numeric(c[col], errors="coerce") / final.where(final > 0)
    c = c[c["part_g"].between(0, 1.5)]
    out = []
    for r, g in c.groupby("releve"):
        out.append({
            "releve": r, "courses": int(len(g)),
            "part_g": _nombre(g["part_g"].median()), "part_g_q1": _nombre(g["part_g"].quantile(0.25)),
            "part_g_q3": _nombre(g["part_g"].quantile(0.75)), "part_p": _nombre(g["part_p"].median()),
        })
    ordre = {"T-30": 0, "T-10": 1, "T-4": 2, "T-2": 3, "T-1": 4}
    return sorted(out, key=lambda x: ordre.get(x["releve"], 9))


def donnees_page(store: Store) -> dict:
    out = {
        "genere": int(time.time() * 1000), "depot": REPO,
        "retenues": [{"nom": n, "attendu": a, "description": _description(n)} for n, a in RETENUES.items()],
        "releves": list(RELEVES), "strategies": [], "courbes": {}, "tardif": [], "signaux": [],
        "jours": 0, "dernier_releve": None, "mise": None,
    }
    cotes = store.read_range("cotes")
    if not cotes.empty and "ts" in cotes.columns:
        out["dernier_releve"] = int(pd.to_numeric(cotes["ts"], errors="coerce").max())
    out["tardif"] = _tardif(store, cotes)
    p = store.read_range("paper")
    if p.empty:
        return out
    p = p.copy()
    p["releve"] = p["releve"].fillna("T-4") if "releve" in p.columns else "T-4"
    p["regle"] = p["regle"].fillna(False).astype(bool) if "regle" in p.columns else False
    p["gain"] = pd.to_numeric(p["gain"], errors="coerce") if "gain" in p.columns else np.nan
    p["regle"] &= p["gain"].notna()
    mise = pd.to_numeric(p["mise_ref"], errors="coerce").fillna(5.0) if "mise_ref" in p.columns else 5.0
    p["mise_eur"] = mise
    p["gain_eur"] = p["gain"] * p["mise_eur"]
    out["jours"] = int(p["date"].nunique())
    out["mise"] = _nombre(np.median(p["mise_eur"]), 2)

    for (nom, rel), g in p.groupby(["strategie", "releve"]):
        r = g[g["regle"]]
        n = len(r)
        out["strategies"].append({
            "nom": nom, "releve": rel, "retenue": nom in RETENUES, "description": _description(nom),
            "signaux": int(len(g)), "regles": int(n), "en_attente": int(len(g) - n),
            "mises": _nombre(r["mise_eur"].sum(), 2), "gain_eur": _nombre(r["gain_eur"].sum(), 2),
            "roi": _nombre(r["gain"].mean()) if n else None,
            "ic95": _nombre(1.96 * r["gain"].std(ddof=1) / math.sqrt(n)) if n > 1 else None,
            "gagnants": int((r["gain"] > 0).sum()),
        })

    for nom in RETENUES:
        for rel in RELEVES:
            g = p[(p["strategie"] == nom) & (p["releve"] == rel) & p["regle"]]
            if not g.empty:
                cumul = g.groupby("date")["gain_eur"].sum().sort_index().cumsum()
                out["courbes"][f"{nom}@{rel}"] = [[d, round(float(v), 2)] for d, v in cumul.items()]

    s = p[p["strategie"].isin(list(RETENUES))]
    s = s.sort_values("ts", ascending=False).head(200) if "ts" in s.columns else s.tail(200)
    for row in s.to_dict("records"):
        out["signaux"].append({
            "ts": _nombre(row.get("ts"), 0), "date": _texte(row.get("date")), "course": _texte(row.get("course_id")),
            "strategie": row["strategie"], "releve": row["releve"], "pari": _texte(row.get("pari")),
            "num": _nombre(row.get("num"), 0), "nom": _texte(row.get("nom")),
            "cote_vue": _nombre(row.get("cote_vue"), 2), "ev": _nombre(row.get("ev"), 3),
            "cote_finale": _nombre(row.get("cote_finale"), 2), "regle": bool(row["regle"]),
            "gain_eur": _nombre(row.get("gain_eur"), 2) if row["regle"] else None,
        })
    return out


def generer(store: Store, sortie: str | Path) -> Path:
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    data = json.dumps(donnees_page(store), ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    html = PAGE.replace("__DONNEES__", data.replace("</", "<\\/"))
    f = sortie / "index.html"
    f.write_text(html, encoding="utf-8")
    (sortie / ".nojekyll").write_text("", encoding="utf-8")
    return f


PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Turf — suivi du paper trading</title>
<style>
.tf { color-scheme: light;
  --plane:#f9f9f9; --surface:#ffffff; --ink:#191919; --ink2:#666666; --grid:#e7e7e7; --axis:#c2c2c2;
  --border:rgba(11,11,11,0.10); --up:#006c10; --down:#c22f30; --wash:rgba(11,11,11,0.04);
  --s1:#257de0; --s2:#f47230; --s3:#00b894; --s4:#f2a600; --s5:#ee7fac; }
@media (prefers-color-scheme: dark) { .tf { color-scheme: dark;
  --plane:#0b0b0b; --surface:#191919; --ink:#efefef; --ink2:#9c9c9c; --grid:#303030; --axis:#474747;
  --border:rgba(255,255,255,0.10); --up:#53c556; --down:#eb6263; --wash:rgba(255,255,255,0.05);
  --s1:#338ced; --s2:#e76624; --s3:#00a888; --s4:#d28e05; --s5:#e24d8b; } }
html, body { margin:0; }
.tf { background:var(--plane); color:var(--ink); min-height:100vh;
  font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif; }
.tf-wrap { max-width:1080px; margin:0 auto; padding:24px 16px 48px; }
.tf h1 { font-size:22px; margin:0 0 4px; }
.tf h2 { font-size:17px; margin:0 0 4px; }
.tf .sub { color:var(--ink2); margin:0 0 12px; font-size:14px; }
.tf .card { background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:16px; margin:16px 0; }
.tf .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin:16px 0; }
.tf .kpi { background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:12px 14px; }
.tf .kpi .v { font-size:26px; font-weight:600; }
.tf .kpi .l { color:var(--ink2); font-size:13px; }
.tf .scroll { overflow-x:auto; }
.tf table { border-collapse:collapse; width:100%; font-size:14px; }
.tf th, .tf td { padding:6px 8px; text-align:left; border-bottom:1px solid var(--grid); white-space:nowrap; }
.tf th { color:var(--ink2); font-weight:500; font-size:13px; }
.tf td.n, .tf th.n { text-align:right; font-variant-numeric:tabular-nums; }
.tf tr.first td { border-top:1px solid var(--axis); }
.tf .up { color:var(--up); } .tf .down { color:var(--down); }
.tf .muted { color:var(--ink2); }
.tf .sw { display:inline-block; width:14px; height:3px; border-radius:2px; vertical-align:middle; margin-right:6px; }
.tf .seg { display:inline-flex; border:1px solid var(--border); border-radius:8px; overflow:hidden; margin:8px 0; }
.tf .seg button { font:inherit; font-size:13px; background:transparent; color:var(--ink); border:0; padding:6px 12px; cursor:pointer; }
.tf .seg button[aria-pressed="true"] { background:var(--ink); color:var(--surface); }
.tf .chart { position:relative; width:100%; }
.tf .chart svg { display:block; width:100%; }
.tf .tip { position:absolute; pointer-events:none; background:var(--surface); border:1px solid var(--border);
  border-radius:8px; padding:8px 10px; font-size:13px; box-shadow:0 2px 8px rgba(0,0,0,.12); display:none; min-width:160px; }
.tf .tip .row { display:flex; justify-content:space-between; gap:12px; }
.tf .legend { display:flex; flex-wrap:wrap; gap:4px 16px; font-size:13px; color:var(--ink2); margin-top:6px; }
.tf .empty { color:var(--ink2); padding:24px 0; text-align:center; }
.tf details summary { cursor:pointer; font-weight:600; }
.tf .note { color:var(--ink2); font-size:13px; margin:8px 0 0; }
.tf a { color:var(--s1); }
.tf .plusbtn { font:inherit; font-size:13px; margin-top:8px; background:transparent; color:var(--ink); border:1px solid var(--border); border-radius:8px; padding:6px 12px; cursor:pointer; }
</style>
</head>
<body>
<div class="tf"><div class="tf-wrap">
  <h1>Turf — suivi du paper trading</h1>
  <p class="sub" id="maj"></p>
  <div class="kpis" id="kpis"></div>

  <section class="card" id="strategies">
    <h2>Stratégies retenues</h2>
    <p class="sub">Paris fictifs décidés 4, 2 ou 1 minute avant le départ, réglés aux rapports définitifs. « Attendu » : résultat hors échantillon sur les pools finaux.</p>
    <div class="scroll"><table id="t-strat"></table></div>
    <p class="note">Il faut environ 1 000 paris par stratégie pour juger : avant, l'intervalle à 95 % reste très large.</p>
  </section>

  <section class="card" id="cumul">
    <h2>Gain cumulé</h2>
    <p class="sub">En euros, mise fixe par pari, au moment de décision choisi.</p>
    <div class="seg" id="seg" role="group" aria-label="Moment de décision"></div>
    <div class="chart" id="chart"><div class="tip" id="tip"></div></div>
    <div class="legend" id="legend"></div>
  </section>

  <section class="card" id="tardif">
    <h2>Argent tardif</h2>
    <p class="sub">Part du pool final déjà jouée à chaque relevé (médiane des courses). Plus elle est basse, plus la cote peut bouger après la décision.</p>
    <div class="scroll"><table id="t-tardif"></table></div>
  </section>

  <section class="card" id="signaux">
    <h2>Derniers signaux</h2>
    <p class="sub">Stratégies retenues, du plus récent au plus ancien.</p>
    <div class="scroll"><table id="t-sig"></table></div>
  </section>

  <section class="card" id="autres">
    <details><summary>Autres stratégies suivies</summary>
      <div class="scroll" style="margin-top:8px"><table id="t-autres"></table></div>
    </details>
  </section>

  <p class="note" id="pied"></p>
</div></div>
<script id="donnees" type="application/json">__DONNEES__</script>
<script>
(function () {
  "use strict";
  const D = JSON.parse(document.getElementById("donnees").textContent);
  const COUL = ["--s1", "--s2", "--s3", "--s4", "--s5"];
  const couleur = {};
  D.retenues.forEach((r, i) => { couleur[r.nom] = "var(" + COUL[i % COUL.length] + ")"; });
  const nf = (d) => new Intl.NumberFormat("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
  const eur = (x) => x == null ? "—" : (x > 0 ? "+" : "") + nf(2).format(x) + " €";
  const pct = (x, signe) => x == null ? "—" : (signe && x > 0 ? "+" : "") + nf(1).format(100 * x) + " %";
  const quand = (ms) => new Date(ms).toLocaleString("fr-FR", { timeZone: "Europe/Paris", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  function el(tag, attrs, txt) {
    const e = document.createElement(tag);
    if (attrs) for (const k in attrs) { if (k === "class") e.className = attrs[k]; else e.setAttribute(k, attrs[k]); }
    if (txt != null) e.textContent = txt;
    return e;
  }
  function signe(e, x) { if (x != null && x !== 0) e.classList.add(x > 0 ? "up" : "down"); return e; }
  function tete(table, cols) {
    const tr = el("tr");
    cols.forEach(c => tr.appendChild(el("th", c[1] ? { class: "n" } : null, c[0])));
    const th = el("thead"); th.appendChild(tr); table.appendChild(th);
  }

  // En-tête
  let maj = "Mis à jour le " + quand(D.genere);
  if (D.dernier_releve) {
    const min = Math.round((D.genere - D.dernier_releve) / 60000);
    maj += " · dernier relevé de cotes " + (min < 90 ? "il y a " + min + " min" : "le " + quand(D.dernier_releve));
  } else maj += " · aucun relevé de cotes publié pour l'instant";
  document.getElementById("maj").textContent = maj;

  const ret = D.strategies.filter(s => s.retenue);
  const kp = [
    [String(D.jours), "jours suivis"],
    [String(ret.reduce((a, s) => a + s.regles, 0)), "paris réglés (stratégies retenues, tous relevés)"],
    [String(ret.reduce((a, s) => a + s.en_attente, 0)), "en attente de règlement"],
  ];
  const t2 = ret.filter(s => s.releve === "T-2" && s.regles);
  if (t2.length) {
    const m = t2.reduce((a, s) => a + s.mises, 0), g = t2.reduce((a, s) => a + s.gain_eur, 0);
    kp.push([pct(m ? g / m : null, true), "ROI global à T-2 (stratégies retenues)"]);
  }
  const kpis = document.getElementById("kpis");
  kp.forEach(([v, l]) => { const k = el("div", { class: "kpi" }); k.appendChild(el("div", { class: "v" }, v)); k.appendChild(el("div", { class: "l" }, l)); kpis.appendChild(k); });

  // Tableau des stratégies retenues
  const ts = document.getElementById("t-strat");
  tete(ts, [["Stratégie"], ["Décision"], ["Paris réglés", 1], ["En attente", 1], ["Mises", 1], ["Gain", 1], ["ROI", 1], ["IC 95 %", 1], ["Attendu"]]);
  const tb = el("tbody");
  D.retenues.forEach(r => {
    D.releves.forEach((rel, i) => {
      const s = D.strategies.find(x => x.nom === r.nom && x.releve === rel) || {};
      const tr = el("tr", i === 0 ? { class: "first" } : null);
      const c0 = el("td");
      if (i === 0) { const sw = el("span", { class: "sw" }); sw.style.background = couleur[r.nom]; c0.appendChild(sw); c0.appendChild(document.createTextNode(r.nom)); c0.title = r.description; }
      tr.appendChild(c0);
      tr.appendChild(el("td", null, rel));
      tr.appendChild(el("td", { class: "n" }, s.regles != null ? String(s.regles) : "0"));
      tr.appendChild(el("td", { class: "n muted" }, s.en_attente ? String(s.en_attente) : ""));
      tr.appendChild(el("td", { class: "n" }, s.mises ? nf(0).format(s.mises) + " €" : "—"));
      tr.appendChild(signe(el("td", { class: "n" }, eur(s.gain_eur)), s.gain_eur));
      tr.appendChild(signe(el("td", { class: "n" }, pct(s.roi, true)), s.roi));
      tr.appendChild(el("td", { class: "n muted" }, s.ic95 != null ? "± " + pct(s.ic95) : "—"));
      tr.appendChild(el("td", { class: "muted" }, i === 0 ? r.attendu : ""));
      tb.appendChild(tr);
    });
  });
  ts.appendChild(tb);

  // Courbe du gain cumulé
  let releveChoisi = D.releves.includes("T-2") ? "T-2" : D.releves[0];
  const seg = document.getElementById("seg");
  D.releves.forEach(rel => {
    const b = el("button", { type: "button", "aria-pressed": String(rel === releveChoisi) }, rel);
    b.addEventListener("click", () => { releveChoisi = rel; seg.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); dessiner(); });
    seg.appendChild(b);
  });
  const boite = document.getElementById("chart"), tip = document.getElementById("tip");
  const NS = "http://www.w3.org/2000/svg";
  function sv(tag, attrs) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; }
  function dessiner() {
    boite.querySelectorAll("svg, .empty").forEach(x => x.remove());
    const leg = document.getElementById("legend"); leg.textContent = "";
    const series = D.retenues.map(r => ({ nom: r.nom, pts: D.courbes[r.nom + "@" + releveChoisi] || [] })).filter(s => s.pts.length);
    if (!series.length) { boite.insertBefore(el("div", { class: "empty" }, "Pas encore de pari réglé à " + releveChoisi + "."), tip); return; }
    const dates = [...new Set(series.flatMap(s => s.pts.map(p => p[0])))].sort();
    const val = series.map(s => { const m = new Map(s.pts); let last = null; return dates.map(d => { if (m.has(d)) last = m.get(d); return last; }); });
    const tous = val.flat().filter(v => v != null);
    let lo = Math.min(0, ...tous), hi = Math.max(0, ...tous);
    if (hi - lo < 10) { hi += 5; lo -= 5; }
    const W = boite.clientWidth || 600, H = Math.max(220, Math.min(340, W * 0.5));
    const m = { l: 56, r: series.length <= 4 ? 120 : 16, t: 12, b: 28 };
    if (W < 480) m.r = 16;
    const x = i => m.l + (dates.length === 1 ? (W - m.l - m.r) / 2 : i * (W - m.l - m.r) / (dates.length - 1));
    const svg = sv("svg", { viewBox: "0 0 " + W + " " + H, height: H, role: "img", "aria-label": "Gain cumulé par stratégie à " + releveChoisi });
    const pas = Math.pow(10, Math.floor(Math.log10((hi - lo) / 4))), ticks = [];
    const step = [1, 2, 5, 10].map(k => k * pas).find(s => (hi - lo) / s <= 5);
    lo = Math.floor(lo / step) * step; hi = Math.ceil(hi / step) * step;
    const y = v => m.t + (hi - v) / (hi - lo) * (H - m.t - m.b);
    for (let k = 0; lo + k * step <= hi + 1e-9; k++) ticks.push(Math.round((lo + k * step) / step) * step || 0);
    ticks.forEach(v => {
      svg.appendChild(sv("line", { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), stroke: v === 0 ? "var(--axis)" : "var(--grid)", "stroke-width": 1 }));
      const t = sv("text", { x: m.l - 8, y: y(v) + 4, "text-anchor": "end", "font-size": 12, fill: "var(--ink2)" });
      t.textContent = nf(0).format(v) + " €"; svg.appendChild(t);
    });
    const nb = Math.min(dates.length, Math.max(2, Math.floor((W - m.l - m.r) / 90)));
    for (let k = 0; k < nb; k++) {
      const i = dates.length === 1 ? 0 : Math.round(k * (dates.length - 1) / Math.max(1, nb - 1));
      const t = sv("text", { x: x(i), y: H - 8, "text-anchor": "middle", "font-size": 12, fill: "var(--ink2)" });
      t.textContent = new Date(dates[i] + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "short" }); svg.appendChild(t);
    }
    series.forEach((s, j) => {
      const pts = val[j].map((v, i) => v == null ? null : [x(i), y(v)]).filter(Boolean);
      if (pts.length > 1) svg.appendChild(sv("path", { d: "M" + pts.map(p => p.join(",")).join("L"), fill: "none", stroke: couleur[s.nom], "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
      const lp = pts[pts.length - 1];
      svg.appendChild(sv("circle", { cx: lp[0], cy: lp[1], r: 4, fill: couleur[s.nom], stroke: "var(--surface)", "stroke-width": 2 }));
      if (m.r > 16) { const t = sv("text", { x: lp[0] + 8, y: lp[1] + 4, "font-size": 12, fill: "var(--ink)" }); t.textContent = s.nom; svg.appendChild(t); }
      const lg = el("span"); const sw = el("span", { class: "sw" }); sw.style.background = couleur[s.nom];
      lg.appendChild(sw); lg.appendChild(document.createTextNode(s.nom)); leg.appendChild(lg);
    });
    const croix = sv("line", { y1: m.t, y2: H - m.b, stroke: "var(--axis)", "stroke-width": 1, visibility: "hidden" });
    svg.appendChild(croix);
    const zone = sv("rect", { x: m.l, y: m.t, width: Math.max(1, W - m.l - m.r), height: H - m.t - m.b, fill: "transparent" });
    svg.appendChild(zone);
    function montrer(ev) {
      const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
      let i = dates.length === 1 ? 0 : Math.round((px - m.l) / ((W - m.l - m.r) / (dates.length - 1)));
      i = Math.max(0, Math.min(dates.length - 1, i));
      croix.setAttribute("x1", x(i)); croix.setAttribute("x2", x(i)); croix.setAttribute("visibility", "visible");
      tip.textContent = "";
      tip.appendChild(el("div", { class: "muted" }, new Date(dates[i] + "T12:00:00").toLocaleDateString("fr-FR", { weekday: "short", day: "numeric", month: "short" })));
      series.forEach((s, j) => {
        const row = el("div", { class: "row" }); const n = el("span"); const sw = el("span", { class: "sw" }); sw.style.background = couleur[s.nom];
        n.appendChild(sw); n.appendChild(document.createTextNode(s.nom)); row.appendChild(n); row.appendChild(signe(el("span", null, eur(val[j][i])), val[j][i])); tip.appendChild(row);
      });
      tip.style.display = "block";
      const bx = boite.getBoundingClientRect(), tw = tip.offsetWidth;
      let left = ev.clientX - bx.left + 12; if (left + tw > bx.width) left = Math.max(0, ev.clientX - bx.left - tw - 12);
      tip.style.left = left + "px"; tip.style.top = "8px";
    }
    zone.addEventListener("pointermove", montrer);
    zone.addEventListener("pointerleave", () => { tip.style.display = "none"; croix.setAttribute("visibility", "hidden"); });
    boite.insertBefore(svg, tip);
  }
  dessiner();
  let lw = boite.clientWidth;
  new ResizeObserver(() => { if (boite.clientWidth !== lw) { lw = boite.clientWidth; dessiner(); } }).observe(boite);

  // Argent tardif
  const tt = document.getElementById("t-tardif");
  if (!D.tardif.length) tt.appendChild(el("caption", { class: "muted" }, "Disponible après le premier règlement (le lendemain matin)."));
  else {
    tete(tt, [["Relevé"], ["Courses", 1], ["Part du pool gagnant", 1], ["Quartiles", 1], ["Part du pool placé", 1]]);
    const b = el("tbody");
    D.tardif.forEach(t => {
      const tr = el("tr");
      [[t.releve], [String(t.courses), 1], [pct(t.part_g), 1], [pct(t.part_g_q1) + " – " + pct(t.part_g_q3), 1], [pct(t.part_p), 1]]
        .forEach(([v, n]) => tr.appendChild(el("td", n ? { class: "n" } : null, v)));
      b.appendChild(tr);
    });
    tt.appendChild(b);
  }

  // Derniers signaux
  const tsig = document.getElementById("t-sig");
  if (!D.signaux.length) tsig.appendChild(el("caption", { class: "muted" }, "Aucun signal pour l'instant."));
  else {
    tete(tsig, [["Heure"], ["Course"], ["Stratégie"], ["Décision"], ["Sélection"], ["Cote vue", 1], ["EV", 1], ["Cote finale", 1], ["Résultat", 1]]);
    const b = el("tbody");
    D.signaux.forEach((s, k) => {
      const tr = el("tr");
      if (k >= 30) { tr.hidden = true; tr.className = "plus"; }
      tr.appendChild(el("td", null, s.ts ? quand(s.ts) : (s.date || "")));
      tr.appendChild(el("td", null, s.course ? s.course.replace(/^\d{4}-\d{2}-\d{2}_/, "") : ""));
      const c = el("td"); const sw = el("span", { class: "sw" }); sw.style.background = couleur[s.strategie] || "var(--axis)";
      c.appendChild(sw); c.appendChild(document.createTextNode(s.strategie)); tr.appendChild(c);
      tr.appendChild(el("td", null, s.releve));
      tr.appendChild(el("td", null, (s.num != null && s.num >= 0 ? s.num + " " : "") + (s.nom || "")));
      tr.appendChild(el("td", { class: "n" }, s.cote_vue != null ? nf(2).format(s.cote_vue) : "—"));
      tr.appendChild(el("td", { class: "n" }, s.ev != null ? nf(2).format(s.ev) : "—"));
      tr.appendChild(el("td", { class: "n" }, s.cote_finale != null ? nf(2).format(s.cote_finale) : "—"));
      tr.appendChild(s.regle ? signe(el("td", { class: "n" }, eur(s.gain_eur)), s.gain_eur) : el("td", { class: "n muted" }, "en attente"));
      b.appendChild(tr);
    });
    tsig.appendChild(b);
    if (D.signaux.length > 30) {
      const bt = el("button", { type: "button", class: "plusbtn" }, "Afficher les " + D.signaux.length + " signaux");
      bt.addEventListener("click", () => { b.querySelectorAll("tr.plus").forEach(t => { t.hidden = false; }); bt.remove(); });
      tsig.parentNode.after(bt);
    }
  }

  // Autres stratégies
  const ta = document.getElementById("t-autres");
  const autres = D.strategies.filter(s => !s.retenue).sort((a, b) => a.nom.localeCompare(b.nom) || a.releve.localeCompare(b.releve));
  if (!autres.length) ta.appendChild(el("caption", { class: "muted" }, "Aucune."));
  else {
    tete(ta, [["Stratégie"], ["Décision"], ["Paris réglés", 1], ["Gain", 1], ["ROI", 1], ["IC 95 %", 1]]);
    const b = el("tbody");
    autres.forEach(s => {
      const tr = el("tr"); const c = el("td", null, s.nom); c.title = s.description || ""; tr.appendChild(c);
      tr.appendChild(el("td", null, s.releve));
      tr.appendChild(el("td", { class: "n" }, String(s.regles)));
      tr.appendChild(signe(el("td", { class: "n" }, eur(s.gain_eur)), s.gain_eur));
      tr.appendChild(signe(el("td", { class: "n" }, pct(s.roi, true)), s.roi));
      tr.appendChild(el("td", { class: "n muted" }, s.ic95 != null ? "± " + pct(s.ic95) : "—"));
      b.appendChild(tr);
    });
    ta.appendChild(b);
  }

  const pied = document.getElementById("pied");
  pied.appendChild(document.createTextNode("Mise de référence : " + (D.mise != null ? nf(0).format(D.mise) + " €" : "—") + " par pari. Méthode et résultats du backtest : "));
  const a = el("a", { href: D.depot + "/blob/main/docs/RESULTATS.md" }, "RESULTATS.md"); pied.appendChild(a);
  pied.appendChild(document.createTextNode(". Aucun pari réel n'est placé."));
})();
</script>
</body>
</html>
"""
