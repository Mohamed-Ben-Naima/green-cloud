"""Visuels de la séance 2 (dimensionnement, coût, CO2e, sensibilité, GreenOps) — HTML/SVG → PNG.
Tous les chiffres viennent de Donnees/resultats_s2.json (modele_s2.py)."""
import json, math
from design import C, page, render, ROOT, fr, D, HV, DATA, zitou

OUT = ROOT / "S2_Dimensionnement_Estimation" / "Visuels_v1.1"
import os
RES = os.environ.get("GC_RESULTS", "resultats_s2.json")   # v1.1 ; les visuels du rendu S2 v1.0 sont dans Visuels\\
R = json.loads((ROOT / "Donnees" / RES).read_text(encoding="utf-8"))
T = R["totaux"]; A, B = T["A"], T["B"]
TEAM = ["Mohamed Ben Naima", "Mohamed Ali Asseli", "AbdelAziz Brahem", "Iheb Chouaibi"]
FAM = R["familles"]
FAM_COL = {"Calcul": "#16302B", "Base de données": "#6E7F2E", "Réseau et diffusion": "#E9B949",
           "Stockage et sauvegardes": "#9BB7AE", "Observabilité": "#C9785D", "Messagerie et DNS": "#B9C3BF"}
ZV = {z["id"]: z["valeur"] for z in R["registre_Z"]}
V = R["variantes"]
KM = next(k["valeur"] for k in R["registre_K"] if k["id"] == "K30")


def pct(x):
    return f"{'−' if x < 0 else '+'}{fr(abs(x) * 100)} %"


def card(inner, extra=""):
    return (f'<div style="background:{C["card"]};border:1px solid {C["line"]};border-radius:18px;'
            f'box-shadow:0 2px 0 rgba(22,48,43,.04);{extra}">{inner}</div>')


def halo(txt, x, y, size=13, weight=600, anchor="start", fill=None):
    fill = fill or C["ink"]
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" '
            f'style="paint-order:stroke;stroke:{C["bg"]};stroke-width:4px;stroke-linejoin:round">{txt}</text>')


def legend(items, size=14):
    return "".join(f'<span style="display:inline-flex;align-items:center;margin-right:18px;font-size:{size}px;color:{C["ink2"]}">'
                   f'<span style="width:14px;height:14px;border-radius:4px;background:{c};margin-right:7px;{b}"></span>{t}</span>'
                   for t, c, b in [(i + ("",))[:3] for i in items])


# ------------------------------------------------------------ couverture
def couverture():
    w, h = 1240, 1300
    deco = "".join(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{c};opacity:{o}"></div>'
                   for x, y, s, c, o in [(820, -160, 560, C["B"], .10), (900, 760, 520, C["leaf"], .10), (-200, 980, 420, C["A"], .08)])
    pills = "".join(f'<span class="pill" style="background:{bg};color:{fg};margin-right:10px;font-size:19px;padding:8px 18px">{t}</span>'
                    for t, bg, fg in [("Séance 2", C["deep"], "#fff"), ("Dimensionnement · coût · CO2e", C["mint"], C["deep"]),
                                      ("5 pratiques GreenOps", C["sand"], C["A_dark"])])
    team = "".join(f'<div style="font-size:21px;margin-top:6px">{n}</div>' for n in TEAM)
    stats = "".join(f'<div style="flex:1;border-top:4px solid {col};padding-top:12px"><div class="num" style="font-size:44px">{v}</div>'
                    f'<div style="font-size:16px;color:{C["ink2"]}">{l}</div></div>'
                    for v, l, col in [(pct(T["ratio_eur"] - 1), "de coût pour B face à A", C["B"]), (pct(T["ratio_kg"] - 1), "de CO2e pour B face à A", C["leaf"]),
                                      (pct(V["B"]["eur_an"] / V["A_opt"]["eur_an"] - 1), "de coût pour B face à une A bien dimensionnée", C["A"]),
                                      ("5", "pratiques GreenOps chiffrées", C["deep"])])
    body = f"""{deco}
    <div style="position:absolute;left:90px;top:100px;width:1060px">
      <div class="kicker" style="font-size:19px">ESPRIM · Développement durable · Projet 1</div>
      <div class="h" style="font-size:190px;line-height:.9;margin-top:30px;color:{C['deep']}">Green<br>Cloud<span style="color:{C['leaf']}">.</span></div>
      <div style="font-size:36px;margin-top:34px;color:{C['ink']};line-height:1.25">Chiffrer les deux architectures,<br>en <b>euros</b> et en <b>grammes de CO2e</b>, à charge égale</div>
      <div style="margin-top:36px">{pills}</div>
      <div style="display:flex;gap:26px;margin-top:70px;width:1060px">{stats}</div>
      <div style="margin-top:70px;display:flex;align-items:flex-end;gap:40px">
        <div style="flex:1"><div class="kicker" style="font-size:15px;color:{C['muted']}">Équipe</div>{team}</div>
        <div style="text-align:center;width:420px">{zitou(240, 'wink')}
          <div class="h" style="font-size:24px;color:{C['deep']};margin-top:4px">« Place à la calculette ! »</div>
          <div style="font-size:16px;color:{C['ink2']};margin-top:4px">Prix publics AWS, méthode carbone publique,<br>et les hypothèses à côté des résultats.</div></div>
      </div>
    </div>
    <div style="position:absolute;left:0;bottom:0;width:{w}px;height:14px;display:flex">
      <div style="flex:1;background:{C['A']}"></div><div style="flex:1;background:{C['gold']}"></div>
      <div style="flex:1;background:{C['leaf']}"></div><div style="flex:1;background:{C['B']}"></div></div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ démarche (S2 active)
def demarche(active=1):
    w, h = 1600, 430
    steps = [("S1", "Définir", "Application type, charge,<br>deux schémas d'architecture", "Deux schémas + hypothèses validés"),
             ("S2", "Chiffrer", "Dimensionnement, coût (AWS),<br>émissions CO2e, 5 pratiques GreenOps", "Tableau comparatif complet"),
             ("S3", "Challenger", "Revue croisée par une autre équipe,<br>corrections argumentées", "Corrections retenues"),
             ("S4", "Convaincre", "Recommandation finale<br>et soutenance", "Présentation")]
    cells = []
    for i, (s, verb, desc, rendu) in enumerate(steps):
        act, done = i == active, i < active
        bg = C["deep"] if act else C["card"]
        fg = "#fff" if act else C["ink"]
        sub = "#CFE7E1" if act else C["ink2"]
        tag = (f'<div style="position:absolute;top:-16px;right:18px"><span class="pill" style="background:{C["gold"]};color:{C["ink"]}">◆ vous êtes ici</span></div>' if act else
               f'<div style="position:absolute;top:-16px;right:18px"><span class="pill" style="background:{C["mint"]};color:{C["deep"]}">✓ rendu</span></div>' if done else "")
        cells.append(f"""<div style="position:relative;flex:1;background:{bg};color:{fg};border:1px solid {C['line']};border-radius:18px;padding:26px 24px;{'opacity:.75' if done else ''}">
          {tag}<div class="h" style="font-size:44px;color:{C['leaf'] if act else C['B']}">{s}</div>
          <div class="h" style="font-size:26px;margin-top:4px">{verb}</div>
          <div style="font-size:15px;color:{sub};margin-top:10px;line-height:1.35;min-height:44px">{desc}</div>
          <div style="margin-top:18px;padding-top:12px;border-top:1px solid {'rgba(255,255,255,.2)' if act else C['line']};font-size:13px;color:{sub}">
          RENDU<br><b style="font-size:15px;color:{fg}">{rendu}</b></div></div>""")
        if i < 3:
            cells.append(f'<div style="align-self:center;font-size:30px;color:{C["muted"]}">→</div>')
    body = (f'<div style="padding:46px 50px"><div class="kicker">Notre démarche en 4 séances</div>'
            f'<div style="display:flex;gap:16px;margin-top:22px">{"".join(cells)}</div></div>')
    return page(body, w, h), w, h


# ------------------------------------------------------------ méthode
def methode():
    w, h = 1600, 560
    def box(t, s, col, wdt=210, dark=False):
        bg = col if dark else C["card"]
        fg = "#fff" if dark else C["ink"]
        return (f'<div style="width:{wdt}px;background:{bg};color:{fg};border:2px solid {col};border-radius:16px;padding:14px 16px">'
                f'<div class="h" style="font-size:19px">{t}</div><div style="font-size:13px;margin-top:4px;color:{"#E6F4EF" if dark else C["ink2"]};line-height:1.35">{s}</div></div>')
    arrow = f'<div style="font-size:28px;color:{C["muted"]};align-self:center">→</div>'
    row1 = [box("Charge S1", "2,22 M req. dynamiques/mois<br>profil horaire × saison<br>Black Friday isolé", C["deep"], 220, True),
            box("Simulation horaire", "8 760 h · combien de VM,<br>de tâches, d'ACU<br>à chaque heure ?", C["deep"], 220),
            box("Quantités", "instance·h, vCPU·h, Go·h,<br>ACU·h, Go transférés,<br>requêtes, Go·mois", C["deep"], 220)]
    row_cost = [box("× prix publics AWS", "Price List API (même source<br>que le Pricing Calculator)<br>Paris · à la demande · USD", C["B"], 250),
                box("= Coût", f"USD → € (taux {fr(ZV['Z90'], 2)})<br>par mois · par 1 000 sessions<br>par commande", C["B"], 230, True)]
    row_co2 = [box("× coefficients CCF", "W/vCPU selon processeur et<br>utilisation · mémoire · stockage<br>× réplication · réseau", C["leaf"], 250),
               box("× PUE × mix", f"PUE 1,135 · Paris<br>{fr(R['ef']['eu-west-3'] * 1000)} gCO2e/kWh<br>(exploitation)", C["leaf"], 200),
               box("+ fabrication", "part du serveur hôte<br>× heures / 4 ans<br>(scope 3)", C["olive"], 200),
               box("= CO2e", "kg/an · g par 1 000 sessions<br>g par commande", C["leaf"], 210, True)]
    def row(items):
        out = []
        for i, it in enumerate(items):
            out.append(it)
            if i < len(items) - 1: out.append(arrow)
        return "".join(out)
    body = f"""<div style="padding:40px 50px">
      <div class="kicker">La chaîne de calcul : un seul modèle pour A et B</div>
      <div style="display:flex;gap:14px;margin-top:20px">{row(row1)}
        <div style="margin-left:30px;flex:1;background:{C['sand']};border-radius:16px;padding:16px 20px;font-size:14px;line-height:1.45;color:{C['ink']}">
        <b>Règles d'équité appliquées</b><br>• même charge, même région, mêmes octets transférés<br>• mêmes rétentions (journaux 90 j, sauvegardes 30 j)<br>
        • prix à la demande, <b>sans offre gratuite</b> (ni pour A ni pour B)<br>• aucun gain de performance accordé à ARM</div></div>
      <div style="display:flex;gap:14px;margin-top:34px;align-items:stretch">
        <div class="h" style="width:96px;align-self:center;color:{C['B']};font-size:22px">€</div>{row(row_cost)}</div>
      <div style="display:flex;gap:14px;margin-top:22px;align-items:stretch">
        <div class="h" style="width:96px;align-self:center;color:{C['leaf']};font-size:22px">CO2e</div>{row(row_co2)}</div>
      <div style="margin-top:22px;font-size:13px;color:{C['muted']}">Prix extraits le {R['prix_date']} · coefficients Cloud Carbon Footprint gelés le même jour · tout est recalculable dans GreenCloud_Modele.xlsx</div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ ressources allumées
def ressources():
    w, h = 1600, 560
    la, lb = R["lignes"]["A"], R["lignes"]["B"]
    hpy = 730 * 12
    # vCPU et mémoire allumés en moyenne
    a_items = [("VM web m6i.large ×2", 4, 16, C["A"]), ("Worker t3.medium", 2, 4, C["A"]), ("RDS primaire + standby", 4, 16, C["A_dark"])]
    fv = next(l for l in lb if l["item"] == "vCPU")["qte_an"] / hpy
    fg = next(l for l in lb if l["item"] == "mémoire")["qte_an"] / hpy
    acu = next(l for l in lb if l["item"] == "ACU")["qte_an"] / hpy
    lam = next(l for l in lb if l["item"] == "Go·s")["qte_an"] / 1.792 / 3600 / hpy
    b_items = [("Tâches Fargate ARM", fv, fg, C["B"]), ("Aurora Serverless v2", acu / 4, acu * 2, C["B_dark"]), ("Lambda (à la demande)", lam, lam * 1.792, C["leaf"])]
    def chips(items, unit, idx):
        out = []
        for lab, vc, mem, col in items:
            val = vc if idx == 0 else mem
            n = val / unit
            full = int(n); frac = n - full
            sq = "".join(f'<span style="display:inline-block;width:26px;height:26px;border-radius:7px;background:{col};margin:0 4px 4px 0"></span>' for _ in range(full))
            if frac > 0.02:
                sq += (f'<span style="display:inline-block;width:26px;height:26px;border-radius:7px;margin:0 4px 4px 0;'
                       f'background:linear-gradient(90deg,{col} {frac * 100:.0f}%,{C["line"]} {frac * 100:.0f}%)"></span>')
            out.append(f'<div style="display:flex;align-items:flex-start;margin-top:6px"><div style="width:200px;font-size:14px;color:{C["ink2"]};padding-top:4px">{lab}</div>'
                       f'<div style="flex:1;line-height:0">{sq}</div><div class="num" style="width:90px;text-align:right;font-size:16px;padding-top:4px">{fr(val, 2 if val < 1 else (1 if val < 10 else 0))}</div></div>')
        return "".join(out)
    tot = lambda items, i: sum(x[1 + i] for x in items)
    def panel(arch, items, col, soft, lib):
        return card(f"""<div style="padding:24px 28px">
          <div style="display:flex;align-items:baseline;gap:12px"><span class="pill" style="background:{col};color:#fff;font-size:15px">{arch}</span>
          <span class="h" style="font-size:22px">{lib}</span></div>
          <div style="margin-top:16px;font-size:13px;letter-spacing:.12em;color:{C['muted']}">vCPU ALLUMÉS EN MOYENNE · 1 carré = 0,5 vCPU</div>
          {chips(items, 0.5, 0)}
          <div style="text-align:right;margin-top:4px"><span class="num" style="font-size:30px;color:{col}">{fr(tot(items, 0), 1)}</span> <span style="color:{C['ink2']}">vCPU</span></div>
          <div style="margin-top:12px;font-size:13px;letter-spacing:.12em;color:{C['muted']}">MÉMOIRE ALLOUÉE EN MOYENNE · 1 carré = 2 Go</div>
          {chips(items, 2, 1)}
          <div style="text-align:right;margin-top:4px"><span class="num" style="font-size:30px;color:{col}">{fr(tot(items, 1), 1)}</span> <span style="color:{C['ink2']}">Go</span></div>
          </div>""", "flex:1")
    ratio_v = tot(b_items, 0) / tot(a_items, 0)
    body = f"""<div style="padding:36px 50px">
      <div class="kicker">Dimensionnement : ce qui reste allumé pour servir la même charge</div>
      <div style="display:flex;gap:26px;margin-top:18px">{panel('A', a_items, C['A'], C['A_soft'], 'IaaS « lift & shift »')}
      {panel('B', b_items, C['B'], C['B_soft'], 'cloud-native sobre')}
      <div style="width:250px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
        {zitou(150, 'happy')}<div class="h" style="font-size:44px;color:{C['deep']}">÷{fr(1 / ratio_v, 0)}</div>
        <div style="font-size:15px;color:{C['ink2']};line-height:1.4">vCPU allumés.<br>Les deux tiennent<br><b>{fr(D['req_s_cible_arrondie'])} req/s</b> en pointe :<br>A en permanence, B en<br>ajoutant des tâches.</div></div></div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ journée Black Friday
def black_friday():
    w, h = 1600, 640
    nov = list(DATA["saison"].values())[10]
    load = [D["req_s_moy"] * nov * c * HV["P02"] for c in DATA["profil_horaire"]]
    capA = [n * 2 * ZV["Z04"] / ZV["Z01"] for n in R["simulation"]["A_bf"]]
    capB = [n * 0.5 * ZV["Z04"] / ZV["Z01"] for n in R["simulation"]["B_bf"]]
    x0, y0, pw, ph = 90, 70, 1080, 420
    ymax = 32
    X = lambda i: x0 + i * pw / 24
    Y = lambda v: y0 + ph - v / ymax * ph
    grid = "".join(f'<line x1="{x0}" x2="{x0 + pw}" y1="{Y(v)}" y2="{Y(v)}" stroke="{C["line"]}" stroke-width="1"/>'
                   f'<text x="{x0 - 12}" y="{Y(v) + 4}" font-size="13" text-anchor="end" fill="{C["muted"]}">{v}</text>' for v in range(0, ymax + 1, 8))
    xt = "".join(f'<text x="{X(i) + pw / 48}" y="{y0 + ph + 22}" font-size="13" text-anchor="middle" fill="{C["muted"]}">{i:02d} h</text>' for i in range(0, 24, 3))
    stepA = "M" + " L".join(f"{X(i)},{Y(c)} {X(i + 1)},{Y(c)}" for i, c in enumerate(capA))
    stepB = "M" + " L".join(f"{X(i)},{Y(c)} {X(i + 1)},{Y(c)}" for i, c in enumerate(capB))
    areaA = stepA + f" L{X(24)},{Y(0)} L{X(0)},{Y(0)} Z"
    areaL = "M" + " L".join(f"{X(i) + pw / 48},{Y(v)}" for i, v in enumerate(load)) + f" L{X(23) + pw / 48},{Y(0)} L{X(0) + pw / 48},{Y(0)} Z"
    lineL = "M" + " L".join(f"{X(i) + pw / 48},{Y(v)}" for i, v in enumerate(load))
    pk = max(range(24), key=lambda i: load[i])
    used = sum(load) / sum(capA)
    svg = f"""<svg width="1220" height="540" viewBox="0 0 1220 540">{grid}{xt}
      <text x="{x0}" y="{y0 - 22}" font-size="14" fill="{C['ink2']}">requêtes dynamiques / s</text>
      <path d="{areaA}" fill="{C['A']}" opacity=".10"/>
      <path d="{stepA}" fill="none" stroke="{C['A']}" stroke-width="3"/>
      <path d="{stepB}" fill="none" stroke="{C['B']}" stroke-width="3"/>
      <path d="{areaL}" fill="{C['ink']}" opacity=".10"/><path d="{lineL}" fill="none" stroke="{C['ink']}" stroke-width="2.5"/>
      <circle cx="{X(pk) + pw / 48}" cy="{Y(load[pk])}" r="6" fill="{C['ink']}" stroke="#fff" stroke-width="2"/>
      {halo(f"pic {fr(load[pk], 1)} req/s à {pk} h", X(pk) - 14, Y(capB[pk]) - 4, 14, 700, "end")}
      {halo(f"A : {fr(capA[0])} req/s de capacité, 24 h/24", X(1), Y(capA[0]) - 12, 15, 700, "start", C['A_dark'])}
      {halo(f"B : {fr(capB[0], 1)} req/s, une 3ᵉ tâche à {pk} h", X(1), Y(capB[0]) - 12, 15, 700, "start", C['B_dark'])}
      {halo("charge réelle", X(4), Y(load[4]) - 10, 13, 600, "start")}
    </svg>"""
    body = f"""<div style="padding:34px 44px">
      <div class="kicker">Une journée de Black Friday heure par heure, la plus chargée de l'année</div>
      <div style="margin-top:6px">{legend([("charge (req. dynamiques/s)", C['ink']), ("capacité allumée A (2 VM)", C['A']), ("capacité allumée B (tâches Fargate)", C['B'])])}</div>
      <div style="display:flex;gap:10px;margin-top:4px">{svg}
        <div style="flex:1;padding-top:60px">
          {card(f'''<div style="padding:20px 22px"><div class="num" style="font-size:46px;color:{C['A']}">{fr(used * 100)} %</div>
          <div style="font-size:15px;color:{C['ink2']};line-height:1.4">de la capacité de A sert ce jour-là, le plus chargé de l'année. La zone orangée est une réserve allumée en permanence.</div></div>''')}
          <div style="height:14px"></div>
          {card(f'''<div style="padding:20px 22px"><div class="num" style="font-size:46px;color:{C['B']}">2 → 3</div>
          <div style="font-size:15px;color:{C['ink2']};line-height:1.4">tâches pour B : le plancher de 2 tâches (1 par zone) suffit presque toute l'année. B peut monter à 8 tâches, <b>facturées seulement quand elles tournent</b>.</div></div>''')}
        </div></div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ barres empilées par famille
def stacked(metric, title, unit, dec, w=1600, h=470, note=""):
    vals = {k: {f: T[k]["par_famille"][f][metric] / (12 if metric == "eur_an" else 1) for f in FAM} for k in "AB"}
    tot = {k: sum(vals[k].values()) for k in "AB"}
    x0, pw = 230, 1080
    mx = max(tot.values()) * 1.08
    rows = []
    for i, k in enumerate("AB"):
        y = 70 + i * 150
        x = x0
        segs = []
        for f in FAM:
            v = vals[k][f]
            wd = v / mx * pw
            if wd <= 0: continue
            segs.append(f'<rect x="{x}" y="{y}" width="{max(wd - 2, 0.5)}" height="74" rx="4" fill="{FAM_COL[f]}"/>')
            if wd > 44:
                fg = "#fff" if f in ("Calcul", "Base de données", "Observabilité") else C["ink"]
                segs.append(f'<text x="{x + wd / 2}" y="{y + 44}" font-size="14" font-weight="700" text-anchor="middle" fill="{fg}">{fr(v, dec)}</text>')
            x += wd
        col = C["A"] if k == "A" else C["B"]
        lib = "A · IaaS" if k == "A" else "B · cloud-native"
        rows.append(f'<rect x="20" y="{y + 18}" width="8" height="38" rx="3" fill="{col}"/>'
                    f'<text x="40" y="{y + 44}" font-size="20" font-weight="700" fill="{C["ink"]}" font-family="Bahnschrift">{lib}</text>'
                    + "".join(segs) +
                    f'<text x="{x + 14}" y="{y + 46}" font-size="26" font-weight="700" fill="{col}" font-family="Bahnschrift">{fr(tot[k], dec)} {unit}</text>')
    gap = 1 - tot["B"] / tot["A"]
    svg = f'<svg width="{w - 80}" height="360" viewBox="0 0 {w - 80} 360">{"".join(rows)}' \
          f'<text x="{x0}" y="345" font-size="15" fill="{C["ink2"]}">B {"coûte" if metric == "eur_an" else "émet"} <tspan font-weight="700" fill="{C["deep"]}">{fr(gap * 100)} % de moins</tspan> que A pour la même charge. {note}</text></svg>'
    body = f"""<div style="padding:34px 40px">
      <div class="kicker">{title}</div>
      <div style="margin-top:10px">{legend([(f, FAM_COL[f]) for f in FAM], 14)}</div>
      {svg}</div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ CO2e : exploitation vs fabrication
def co2_split():
    w, h = 1600, 520
    def donut(k, col):
        op, emb = T[k]["kg_op"], T[k]["kg_emb"]
        tot = op + emb
        r, cx, cy, sw = 92, 120, 120, 34
        circ = 2 * math.pi * r
        s_emb = emb / tot * circ
        return f"""<svg width="240" height="240" viewBox="0 0 240 240">
          <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C['line']}" stroke-width="{sw}"/>
          <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C['olive']}" stroke-width="{sw}" stroke-dasharray="{s_emb - 3} {circ}" transform="rotate(-90 {cx} {cy})"/>
          <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{C['gold']}" stroke-width="{sw}" stroke-dasharray="{circ - s_emb - 3} {circ}" stroke-dashoffset="{-s_emb}" transform="rotate(-90 {cx} {cy})"/>
          <text x="{cx}" y="{cy - 4}" text-anchor="middle" font-family="Bahnschrift" font-weight="700" font-size="34" fill="{col}">{fr(tot, 1)}</text>
          <text x="{cx}" y="{cy + 22}" text-anchor="middle" font-size="14" fill="{C['ink2']}">kgCO2e / an</text></svg>"""
    def block(k, col, lib):
        op, emb = T[k]["kg_op"], T[k]["kg_emb"]
        return card(f"""<div style="padding:22px 24px;display:flex;gap:18px;align-items:center">{donut(k, col)}
          <div><span class="pill" style="background:{col};color:#fff;font-size:15px">{k}</span> <span class="h" style="font-size:20px">{lib}</span>
          <div style="margin-top:14px;font-size:15px;color:{C['ink2']}"><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:{C['olive']}"></span>
          Fabrication des serveurs <b class="num" style="color:{C['ink']};font-size:20px">{fr(emb, 1)} kg</b> ({fr(emb / (op + emb) * 100)} %)</div>
          <div style="margin-top:8px;font-size:15px;color:{C['ink2']}"><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:{C['gold']}"></span>
          Électricité (exploitation) <b class="num" style="color:{C['ink']};font-size:20px">{fr(op, 1)} kg</b> ({fr(op / (op + emb) * 100)} %)</div>
          <div style="margin-top:8px;font-size:15px;color:{C['ink2']}">Énergie consommée : <b>{fr(T[k]['kwh_dc'])} kWh/an</b></div></div></div>""", "flex:1")
    body = f"""<div style="padding:34px 44px">
      <div class="kicker">D'où viennent les émissions ? Paris, mix électrique à {fr(R['ef']['eu-west-3'] * 1000)} gCO2e/kWh</div>
      <div style="display:flex;gap:24px;margin-top:20px">{block('A', C['A'], 'IaaS')}{block('B', C['B'], 'cloud-native')}</div>
      <div style="display:flex;gap:20px;margin-top:22px;align-items:center;background:{C['mint']};border-radius:18px;padding:16px 24px">
        {zitou(90, 'happy')}<div style="font-size:17px;line-height:1.45;color:{C['ink']}">Avec l'électricité française, la <b>fabrication des serveurs</b> fait {fr(T['A']['kg_emb'] / T['A']['kg'] * 100)} % des émissions de A
        et {fr(T['B']['kg_emb'] / T['B']['kg'] * 100)} % de celles de B. Réserver moins de matériel compte donc davantage que baisser la consommation.</div></div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ tableau de bord comparatif
def tableau_bord():
    w, h = 1600, 465
    tiles = [
        ("Coût mensuel", A["eur_mois"], B["eur_mois"], "€", 0),
        ("Émissions annuelles", A["kg"], B["kg"], "kgCO2e", 1),
        ("Coût pour 1 000 sessions", A["eur_1000s"], B["eur_1000s"], "€", 2),
        ("CO2e pour 1 000 sessions", A["g_1000s"], B["g_1000s"], "g", 1),
        ("Coût par commande", A["eur_cmd"] * 100, B["eur_cmd"] * 100, "centimes", 1),
        ("CO2e par commande", A["g_cmd"], B["g_cmd"], "g", 2),
        ("Part du chiffre d'affaires", A["part_ca"] * 100, B["part_ca"] * 100, "%", 2),
        ("Équivalent voiture / an", A["km_voiture"], B["km_voiture"], "km", 0),
    ]
    cells = []
    for lab, a, b, u, dec in tiles:
        mx = max(a, b)
        cells.append(card(f"""<div style="padding:18px 22px">
          <div style="font-size:14px;letter-spacing:.08em;text-transform:uppercase;color:{C['muted']};font-weight:700">{lab}</div>
          <div style="display:flex;align-items:center;margin-top:12px;gap:10px"><span class="pill" style="background:{C['A']};color:#fff;width:26px;text-align:center;padding:3px 0">A</span>
            <div style="flex:1;height:14px;background:{C['line']};border-radius:7px"><div style="width:{a / mx * 100:.1f}%;height:14px;border-radius:7px;background:{C['A']}"></div></div>
            <span class="num" style="width:120px;text-align:right;font-size:22px">{fr(a, dec)} <span style="font-size:13px;color:{C['ink2']}">{u}</span></span></div>
          <div style="display:flex;align-items:center;margin-top:8px;gap:10px"><span class="pill" style="background:{C['B']};color:#fff;width:26px;text-align:center;padding:3px 0">B</span>
            <div style="flex:1;height:14px;background:{C['line']};border-radius:7px"><div style="width:{b / mx * 100:.1f}%;height:14px;border-radius:7px;background:{C['B']}"></div></div>
            <span class="num" style="width:120px;text-align:right;font-size:22px">{fr(b, dec)} <span style="font-size:13px;color:{C['ink2']}">{u}</span></span></div>
          <div style="margin-top:10px;font-size:14px;color:{C['deep']};font-weight:700">B : {pct(b / a - 1)}</div></div>"""))
    body = f"""<div style="padding:34px 44px">
      <div class="kicker">Tableau de bord comparatif : même charge, même région (Paris), à la demande</div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:18px">{''.join(cells)}</div>
      <div style="margin-top:16px;font-size:13px;color:{C['muted']}">Unités fonctionnelles définies en S1 : 1 000 sessions servies et 1 commande. {fr(D['sessions_an'])} sessions et {fr(D['commandes_an'])} commandes par an. Voiture thermique : {fr(KM, 3)} kgCO2e/km, construction incluse (ADEME, Impact CO2).</div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ régions
def regions():
    w, h = 1600, 650
    S = R["sensibilite"]["regions"]
    regs = list(S)
    x0, y0, ph = 110, 60, 360
    mx = max(S[r][k]["kg"] for r in regs for k in "AB") * 1.12
    Y = lambda v: y0 + ph - v / mx * ph
    gw = 250
    parts = []
    for i, r in enumerate(regs):
        gx = x0 + i * gw + 30
        for j, k in enumerate("AB"):
            x = gx + j * 84
            emb, op = S[r][k]["kg_emb"], S[r][k]["kg_op"]
            col = C["A"] if k == "A" else C["B"]
            parts.append(f'<rect x="{x}" y="{Y(emb)}" width="72" height="{Y(0) - Y(emb)}" fill="{C["olive"]}" rx="0"/>')
            parts.append(f'<rect x="{x}" y="{Y(emb + op) }" width="72" height="{max(Y(emb) - Y(emb + op) - 2, 0.5)}" fill="{C["gold"]}" rx="4"/>')
            parts.append(f'<rect x="{x}" y="{Y(0) + 6}" width="72" height="6" rx="3" fill="{col}"/>')
            parts.append(halo(f"{fr(emb + op, 0)}", x + 36, Y(emb + op) - 8, 15, 700, "middle"))
            parts.append(f'<text x="{x + 36}" y="{Y(0) + 30}" font-size="14" font-weight="700" text-anchor="middle" fill="{col}">{k}</text>')
            parts.append(f'<text x="{x + 36}" y="{Y(0) + 48}" font-size="12" text-anchor="middle" fill="{C["muted"]}">{fr(S[r][k]["eur_an"] / 12)} €/m</text>')
        parts.append(f'<text x="{gx + 78}" y="{Y(0) + 76}" font-size="17" font-weight="700" text-anchor="middle" fill="{C["ink"]}" font-family="Bahnschrift">{R["region_lib"][r]}</text>')
        parts.append(f'<text x="{gx + 78}" y="{Y(0) + 96}" font-size="13" text-anchor="middle" fill="{C["ink2"]}">{fr(R["ef"][r] * 1000)} gCO2e/kWh</text>')
    grid = "".join(f'<line x1="{x0}" x2="{x0 + 4 * gw}" y1="{Y(v)}" y2="{Y(v)}" stroke="{C["line"]}"/><text x="{x0 - 10}" y="{Y(v) + 4}" font-size="12" text-anchor="end" fill="{C["muted"]}">{v}</text>'
                   for v in range(0, int(mx), 25))
    svg = f'<svg width="1140" height="560" viewBox="0 0 1140 560">{grid}<text x="{x0}" y="{y0 - 20}" font-size="13" fill="{C["ink2"]}">kgCO2e / an</text>{"".join(parts)}</svg>'
    par, sto, fra = S["eu-west-3"], S["eu-north-1"], S["eu-central-1"]
    body = f"""<div style="padding:34px 44px">
      <div class="kicker">Et si on changeait de région ? Même architecture, autre électricité</div>
      <div style="margin-top:8px">{legend([("fabrication des serveurs", C['olive']), ("électricité (exploitation)", C['gold'])])}</div>
      <div style="display:flex;gap:20px">{svg}
      <div style="flex:1;padding-top:40px">
        {card(f'''<div style="padding:18px 20px;font-size:15px;line-height:1.45;color:{C['ink2']}"><b style="color:{C['ink']}">Francfort</b> : B émet ×{fr(fra['B']['kg'] / par['B']['kg'], 1)} par rapport à Paris (charbon et gaz dans le mix allemand).</div>''')}
        <div style="height:12px"></div>
        {card(f'''<div style="padding:18px 20px;font-size:15px;line-height:1.45;color:{C['ink2']}"><b style="color:{C['ink']}">Stockholm</b> : −{fr((1 - sto['B']['kg'] / par['B']['kg']) * 100)} % pour B. La part de fabrication, elle, ne bouge pas.</div>''')}
        <div style="height:12px"></div>
        {card(f'''<div style="padding:18px 20px;font-size:15px;line-height:1.45;color:{C['ink2']}">Dans les quatre régions, B émet moins que A. Même à Stockholm, A ({fr(sto['A']['kg'])} kg) émet plus que B à Paris ({fr(par['B']['kg'])} kg).</div>''')}
      </div></div></div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ sensibilité (dot plot des ratios B/A)
def sensibilite():
    base = R["sensibilite"]["base"]
    tests = [dict(test="Cas de base", **base)] + R["sensibilite"]["tests"]
    rh, y0, w = 46, 92, 1600
    h = 150 + len(tests) * rh + 40
    parts = []
    for i, t in enumerate(tests):
        y = y0 + i * rh
        parts.append(f'<rect x="0" y="{y - 23}" width="1520" height="{rh}" fill="{C["mint"] if i == 0 else ("#fff" if i % 2 else C["bg"])}"/>')
        parts.append(f'<text x="14" y="{y + 6}" font-size="15" font-weight="{700 if i == 0 else 500}" fill="{C["ink"]}">{t["test"]}</text>')
    yb = y0 + len(tests) * rh - 23
    for ox, ka, ko, titre in ((520, "ratio_eur", "ratioO_eur", "Coût de B rapporté à…"), (1040, "ratio_kg", "ratioO_kg", "CO2e de B rapporté à…")):
        X = lambda v: ox + v / 1.4 * 440
        parts.append(f'<text x="{ox}" y="34" font-size="16" font-weight="700" fill="{C["ink"]}">{titre}</text>')
        parts.append(f'<line x1="{X(1)}" x2="{X(1)}" y1="52" y2="{yb}" stroke="{C["ink2"]}" stroke-width="2" stroke-dasharray="6 5"/>')
        parts.append(f'<text x="{X(1)}" y="{yb + 20}" font-size="12.5" text-anchor="middle" fill="{C["ink2"]}">1 = égalité</text>')
        for v in (0, .5):
            parts.append(f'<text x="{X(v)}" y="{yb + 20}" font-size="12.5" text-anchor="middle" fill="{C["muted"]}">{fr(v, 1)}</text>')
        for i, t in enumerate(tests):
            y = y0 + i * rh
            parts.append(f'<line x1="{X(t[ka])}" x2="{X(t[ko])}" y1="{y}" y2="{y}" stroke="{C["muted"]}" stroke-width="2"/>')
            parts.append(f'<circle cx="{X(t[ka])}" cy="{y}" r="8" fill="{C["A"]}" stroke="#fff" stroke-width="2"/>')
            parts.append(f'<rect x="{X(t[ko]) - 8}" y="{y - 8}" width="16" height="16" rx="3" fill="{C["A_dark"]}" stroke="#fff" stroke-width="2"/>')
            g, d = (ka, ko) if t[ka] <= t[ko] else (ko, ka)
            parts.append(halo(fr(t[g], 2), X(t[g]) - 13, y + 5, 13, 600, "end"))
            parts.append(halo(fr(t[d], 2), X(t[d]) + 13, y + 5, 13, 600, "start"))
    svg = f'<svg width="1520" height="{yb + 34}" viewBox="0 0 1520 {yb + 34}">{"".join(parts)}</svg>'
    body = f"""<div style="padding:30px 40px"><div class="kicker">Analyse de sensibilité : sous 1, B fait mieux</div>
      <div style="margin-top:8px">{legend([("face à A (S1)", C['A'], "border-radius:50%"), ("face à A optimisée", C['A_dark'])])}</div>{svg}</div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ trafic
def trafic():
    w, h = 1600, 560
    S = R["sensibilite"]["trafic"]
    fs = [float(f) for f in S]
    x0, y0, pw, ph = 90, 60, 900, 360
    lx = lambda f: x0 + (math.log10(f) - math.log10(0.5)) / (math.log10(10) - math.log10(0.5)) * pw
    def chart(metric, unit, dec, ox, title):
        raw = max(S[str(f) if str(f) in S else str(int(f))][k][metric] for f in fs for k in ("A", "B", "A_opt")) * 1.04
        step = 10 ** math.floor(math.log10(raw / 4)); step = next(m * step for m in (1, 1.5, 2, 2.5, 3, 4, 5, 10) if m * step * 4 >= raw)
        mx = step * 4
        Y = lambda v: y0 + ph - v / mx * ph
        key = lambda f: str(f) if str(f) in S else str(int(f))
        parts = [f'<text x="{ox + x0}" y="{y0 - 22}" font-size="15" font-weight="700" fill="{C["ink"]}">{title}</text>']
        for v in [step * i for i in range(5)]:
            parts.append(f'<line x1="{ox + x0}" x2="{ox + x0 + pw / 2}" y1="{Y(v)}" y2="{Y(v)}" stroke="{C["line"]}"/>'
                         f'<text x="{ox + x0 - 8}" y="{Y(v) + 4}" font-size="12" text-anchor="end" fill="{C["muted"]}">{fr(v, 0 if step >= 1 else 1)}</text>')
        for f in fs:
            parts.append(f'<text x="{ox + x0 + (lx(f) - x0) / 2}" y="{y0 + ph + 22}" font-size="13" text-anchor="middle" fill="{C["muted"]}">×{fr(f, 1) if f < 1 else fr(f)}</text>')
        for k, col, lab, dy in (("A", C["A"], "A", -10), ("A_opt", C["A_dark"], "A opt.", 22), ("B", C["B"], "B", 6)):
            pts = [(ox + x0 + (lx(f) - x0) / 2, Y(S[key(f)][k][metric])) for f in fs]
            parts.append(f'<path d="M{" L".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="3"/>')
            parts += [f'<circle cx="{x}" cy="{y}" r="6" fill="{col}" stroke="#fff" stroke-width="2"/>' for x, y in pts]
            xl, yl = pts[-1]
            val10 = {q: S[key(fs[-1])][q][metric] for q in ("A", "A_opt", "B")}
            rang = sorted(val10, key=val10.get, reverse=True).index(k)
            parts.append(halo(f"{lab} {fr(val10[k], dec)}", xl + 12, yl - 12 + rang * 18, 13, 700, "start", col))
            if k != "A_opt" or metric != "eur_1000s" or True:
                parts.append(halo(f"{fr(S[key(fs[0])][k][metric], dec)}", pts[0][0] + 12, pts[0][1] - 8, 13, 700, "start", col))
        return "".join(parts)
    svg = (f'<svg width="1240" height="470" viewBox="0 0 1240 470">{chart("eur_1000s", "€", 2, 0, "€ pour 1 000 sessions")}'
           f'{chart("g_1000s", "g", 1, 610, "gCO2e pour 1 000 sessions")}</svg>')
    t10 = S["10"]
    body = f"""<div style="padding:34px 44px">
      <div class="kicker">Si le trafic change : coût et CO2e par unité fonctionnelle (trafic ×0,5 à ×10)</div>
      <div style="margin-top:8px">{legend([("A (S1)", C['A']), ("A optimisée", C['A_dark']), ("B", C['B'])])}</div>
      <div style="display:flex">{svg}
      <div style="flex:1;padding-top:50px">{card(f'''<div style="padding:18px 20px;font-size:15px;line-height:1.5;color:{C['ink2']}">
        À trafic ×10, B ne coûte plus que {fr((1 - t10['B']['eur_an'] / t10['A']['eur_an']) * 100)} % de moins que A, contre {fr((1 - T['ratio_eur']) * 100)} % aujourd'hui.<br><br>
        <b>A optimisée reste la moins chère</b> à tous les volumes testés : B coûte {fr((S['0.5']['B']['eur_an'] / S['0.5']['A_opt']['eur_an'] - 1) * 100)} % de plus à ×0,5 et {fr((t10['B']['eur_an'] / t10['A_opt']['eur_an'] - 1) * 100)} % de plus à ×10.<br><br>
        Plafonds levés (VM et tâches) pour ce test.</div>''')}</div></div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ cascade GreenOps
def greenops():
    w, h = 1600, 580
    st = R["greenops"]
    def wf(metric, unit, dec, scale, title, ox, col):
        vals = [s[metric] * scale for s in st]
        x0, y0, ph, bw, gap = ox + 40, 70, 330, 74, 22
        mx = vals[0] * 1.1
        Y = lambda v: y0 + ph - v / mx * ph
        parts = [f'<text x="{x0}" y="{y0 - 30}" font-size="16" font-weight="700" fill="{C["ink"]}">{title}</text>']
        for i, s in enumerate(st):
            x = x0 + i * (bw + gap)
            if i == 0:
                parts.append(f'<rect x="{x}" y="{Y(vals[0])}" width="{bw}" height="{Y(0) - Y(vals[0])}" rx="4" fill="{col}"/>')
                parts.append(halo(fr(vals[0], dec), x + bw / 2, Y(vals[0]) - 8, 14, 700, "middle"))
            else:
                top, bot = vals[i - 1], vals[i]
                hgt = max(Y(bot) - Y(top), 1.5)
                parts.append(f'<rect x="{x}" y="{Y(top)}" width="{bw}" height="{hgt}" rx="3" fill="{C["leaf"] if top > bot else C["line"]}"/>')
                parts.append(f'<line x1="{x - gap}" x2="{x}" y1="{Y(top)}" y2="{Y(top)}" stroke="{C["muted"]}" stroke-dasharray="3 3"/>')
                d = bot - top
                parts.append(halo(("−" if d < 0 else "+") + fr(abs(d), dec) if abs(d) >= 0.5 * 10 ** (-dec) else "≈ 0", x + bw / 2, Y(top) - 8, 13, 700, "middle"))
            parts.append(f'<text x="{x + bw / 2}" y="{Y(0) + 20}" font-size="13" font-weight="700" text-anchor="middle" fill="{C["ink"]}">{s["id"]}</text>')
            parts.append(f'<text x="{x + bw / 2}" y="{Y(0) + 37}" font-size="11.5" text-anchor="middle" fill="{C["ink2"]}">{s["nom"].split()[0]}</text>')
        x = x0 + len(st) * (bw + gap)
        parts.append(f'<rect x="{x}" y="{Y(vals[-1])}" width="{bw}" height="{Y(0) - Y(vals[-1])}" rx="4" fill="{C["deep"]}"/>')
        parts.append(halo(fr(vals[-1], dec), x + bw / 2, Y(vals[-1]) - 8, 14, 700, "middle"))
        parts.append(f'<text x="{x + bw / 2}" y="{Y(0) + 20}" font-size="13" font-weight="700" text-anchor="middle" fill="{C["ink"]}">B+</text>')
        parts.append(f'<text x="{x + bw / 2}" y="{Y(0) + 37}" font-size="11.5" text-anchor="middle" fill="{C["ink2"]}">final</text>')
        parts.append(f'<line x1="{x0 - 6}" x2="{x + bw + 6}" y1="{Y(0)}" y2="{Y(0)}" stroke="{C["ink2"]}"/>')
        parts.append(f'<text x="{x0}" y="{Y(0) + 64}" font-size="15" fill="{C["deep"]}" font-weight="700">{pct(vals[-1] / vals[0] - 1)} {unit}</text>')
        return "".join(parts)
    svg = (f'<svg width="1520" height="470" viewBox="0 0 1520 470">{wf("eur_an", "sur le coût", 0, 1 / 12, "B : coût mensuel (€)", 0, C["B"])}'
           f'{wf("kg", "sur les émissions", 1, 1, "B : émissions annuelles (kgCO2e)", 770, C["B"])}</svg>')
    body = f"""<div style="padding:30px 40px">
      <div class="kicker">5 pratiques GreenOps appliquées à B, l'une après l'autre</div>
      <div style="margin-top:6px;font-size:14px;color:{C['ink2']}">G1 images légères · G2 cache plus long · G3 plancher ajusté · G4 journaux sobres · G5 gouvernance carbone (pas de gain direct, elle rend les autres durables)</div>
      {svg}</div>"""
    return page(body, w, h), w, h


JOBS = [("W01_couverture", couverture), ("W02_demarche", demarche), ("W03_methode", methode), ("W04_ressources_allumees", ressources),
        ("W05_journee_black_friday", black_friday),
        ("W06_cout_par_famille", lambda: stacked("eur_an", "Coût mensuel par famille de composants (€ / mois, Paris, à la demande)", "€", 0,
                                                 note="Le réseau (NAT, ALB, IPv4, sortie) pèse autant pour A que pour B.")),
        ("W07_co2_par_famille", lambda: stacked("kg", "Émissions annuelles par famille de composants (kgCO2e / an, Paris)", "kg", 1,
                                                note="Calcul et base de données font l'essentiel de l'écart.")),
        ("W08_co2_fabrication_vs_electricite", co2_split), ("W09_tableau_de_bord", tableau_bord), ("W10_regions", regions),
        ("W11_sensibilite", sensibilite), ("W12_trafic", trafic), ("W13_greenops_cascade", greenops)]

if __name__ == "__main__":
    import sys
    only = [a for a in sys.argv[1:] if not a.startswith("--out=")]
    for a in sys.argv[1:]:
        if a.startswith("--out="): OUT = ROOT / a[6:]
    jobs = []
    for name, fn in JOBS:
        if only and not any(o in name for o in only): continue
        html, w, h = fn()
        jobs.append((OUT / f"{name}.png", html, w, h))
    render(jobs)
