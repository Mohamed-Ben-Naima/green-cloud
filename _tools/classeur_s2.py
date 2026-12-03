"""Remplit les onglets S2 de Donnees/GreenCloud_Modele.xlsx avec des formules vivantes.

À lancer après hypotheses.py (qui recrée le classeur) et modele_s2.py (qui produit resultats_s2.json).
Quantités = valeurs issues de la simulation horaire (cellules bleues) ; coûts et CO2e = formules.
"""
import json
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

DATA = Path(__file__).resolve().parents[1] / "Donnees"
R = json.loads((DATA / "resultats_s2.json").read_text(encoding="utf-8"))
P = json.loads((DATA / "prix_aws.json").read_text(encoding="utf-8"))
XL = DATA / "GreenCloud_Modele.xlsx"

teal, terra, ink = "0A8A9E", "D9653B", "16302B"
hdr = Font(bold=True, color="FFFFFF", name="Segoe UI", size=10)
fill_h = PatternFill("solid", fgColor=teal)
fill_A = PatternFill("solid", fgColor="FBE9E1")
fill_B = PatternFill("solid", fgColor="DFF2F5")
fill_in = PatternFill("solid", fgColor="FFF4D6")
fill_sim = PatternFill("solid", fgColor="E3ECFA")
fill_calc = PatternFill("solid", fgColor="E6F4EF")
thin = Side(style="thin", color="D5DDD9")
box = Border(top=thin, bottom=thin, left=thin, right=thin)
base = Font(name="Segoe UI", size=10)
bold = Font(name="Segoe UI", size=10, bold=True)


def title(ws, text, sub):
    ws["A1"] = text; ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color=ink)
    ws["A2"] = sub; ws["A2"].font = Font(name="Segoe UI", size=9, italic=True, color="5B6B66")


def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font, cell.fill, cell.border = hdr, fill_h, box
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[L(j)].width = w


def put(ws, r, c, v, fill=None, fmt=None, font=base):
    cell = ws.cell(row=r, column=c, value=v); cell.font, cell.border = font, box
    if fill: cell.fill = fill
    if fmt: cell.number_format = fmt
    return cell


wb = load_workbook(XL)
for name in ("Dimensionnement A", "Dimensionnement B", "Coûts", "Émissions CO2e", "Comparatif"):
    if name in wb.sheetnames:
        del wb[name]

# ------------------------------------------------------------------ Prix AWS
wp = wb.create_sheet("Prix AWS")
title(wp, "Prix AWS publics gelés (à la demande, USD, hors offre gratuite)",
      f"{P['source']} · extraits le {P['extrait_le']} · colonne D = région du cas de base (Paris)")
regs = list(P["regions"])
header(wp, 4, ["Clé", "Libellé", "Unité"] + [P["regions"][r]["libelle"] + f"\n{r}" for r in regs] + ["SKU (Paris)", "Description officielle"],
       [18, 40, 12, 13, 13, 13, 13, 20, 90])
price_row = {}
keys = list(P["regions"]["eu-west-3"]["prix"]) + list(P["global"])
for i, k in enumerate(keys):
    r = 5 + i; price_row[k] = r
    m = P["meta"].get(k, {})
    put(wp, r, 1, k, font=Font(name="Consolas", size=9)); put(wp, r, 2, m.get("libelle", k)); put(wp, r, 3, m.get("unite", ""))
    for j, reg in enumerate(regs):
        v = P["regions"][reg]["prix"].get(k, P["global"].get(k))
        put(wp, r, 4 + j, v, fill=fill_in if j == 0 else None, fmt="0.00000000")
    put(wp, r, 8, m.get("sku", ""), font=Font(name="Consolas", size=8)); put(wp, r, 9, m.get("description", ""))
wp.freeze_panes = "D5"
PR = lambda k: f"'Prix AWS'!$D${price_row[k]}"

# ------------------------------------------------------------------ Coefficients
wk = wb.create_sheet("Coefficients CO2e")
title(wk, "Coefficients carbone (méthode Cloud Carbon Footprint, gelés en S2)", "Jaune = valeur modifiable utilisée par les formules de l'onglet Émissions CO2e")
header(wk, 4, ["ID", "Catégorie", "Coefficient", "Valeur", "Unité", "Source"], [7, 14, 62, 14, 14, 90])
k_row = {}
for i, k in enumerate(R["registre_K"]):
    r = 5 + i; k_row[k["id"]] = r
    for j, x in enumerate([k["id"], k["categorie"], k["libelle"], k["valeur"], k["unite"], k["source"]], 1):
        put(wk, r, j, x, fill=fill_in if j == 4 else None)
r = 5 + len(R["registre_K"]) + 1
put(wk, r, 3, "Taux de change (€/USD) — hypothèse Z90", font=bold)
zv = {z["id"]: z["valeur"] for z in R["registre_Z"]}
put(wk, r, 4, zv["Z90"], fill=fill_in); fx_cell = f"'Coefficients CO2e'!$D${r}"
PUE = f"'Coefficients CO2e'!$D${k_row['K08']}"
EF = f"'Coefficients CO2e'!$D${k_row['K10']}"

# ------------------------------------------------------------------ Dimensionnement A / B
qty_cell = {}
for arch, fill in (("A", fill_A), ("B", fill_B)):
    ws = wb.create_sheet(f"Dimensionnement {arch}")
    lib = "IaaS « lift & shift »" if arch == "A" else "cloud-native sobre"
    title(ws, f"Dimensionnement {arch} — {lib}",
          "Bleu = quantité annuelle issue de la simulation horaire (modele_s2.py) · les coûts et CO2e sont recalculés par formules")
    header(ws, 4, ["ID", "Catégorie", "Hypothèse de dimensionnement", "Valeur", "Unité", "Justification"], [7, 12, 52, 26, 12, 90])
    zs = [z for z in R["registre_Z"] if z["categorie"] in ("Charge", "Commun", f"Archi {arch}")]
    for i, z in enumerate(zs):
        for j, x in enumerate([z["id"], z["categorie"], z["libelle"], z["valeur"], z["unite"], z["justification"]], 1):
            put(ws, 5 + i, j, x, fill=fill_in if j == 4 else None)
    r0 = 5 + len(zs) + 2
    put(ws, r0 - 1, 1, "Quantités consommées sur 12 mois", font=Font(name="Segoe UI", size=12, bold=True, color=ink))
    header(ws, r0, ["N°", "Famille", "Composant", "Service · élément", "Quantité / an", "Unité", "Quantité / mois", "Note"])
    for i, l in enumerate(R["lignes"][arch]):
        r = r0 + 1 + i
        put(ws, r, 1, f"{arch}{i + 1:02d}", fill=fill); put(ws, r, 2, l["famille"]); put(ws, r, 3, l["composant"])
        put(ws, r, 4, f"{l['service']} · {l['item']}")
        put(ws, r, 5, round(l["qte_an"], 4), fill=fill_sim, fmt="#,##0.0")
        put(ws, r, 6, l["unite"]); put(ws, r, 7, f"=E{r}/12", fill=fill_calc, fmt="#,##0.0"); put(ws, r, 8, l["note"])
        qty_cell[(arch, i)] = f"'Dimensionnement {arch}'!$E${r}"
    ws.column_dimensions["G"].width = 14; ws.column_dimensions["H"].width = 40

# ------------------------------------------------------------------ Coûts
wc = wb.create_sheet("Coûts")
title(wc, "Coûts annuels — quantité × prix public (formules)", "Prix : onglet Prix AWS (Paris) · conversion € : onglet Coefficients CO2e")
header(wc, 4, ["N°", "Archi", "Famille", "Composant", "Élément", "Quantité / an", "Prix unitaire USD", "USD / an", "€ / an", "€ / mois", "Identique A/B"],
       [7, 7, 24, 34, 30, 16, 16, 13, 13, 12, 12])
cost_row = {}
r = 5
for arch, fill in (("A", fill_A), ("B", fill_B)):
    for i, l in enumerate(R["lignes"][arch]):
        put(wc, r, 1, f"{arch}{i + 1:02d}", fill=fill); put(wc, r, 2, arch, fill=fill); put(wc, r, 3, l["famille"])
        put(wc, r, 4, l["composant"]); put(wc, r, 5, f"{l['service']} · {l['item']}")
        put(wc, r, 6, f"={qty_cell[(arch, i)]}", fmt="#,##0.0")
        put(wc, r, 7, f"={PR(l['prix_cle'])}" if l["prix_cle"] else 0, fmt="0.0000000")
        put(wc, r, 8, f"=F{r}*G{r}", fill=fill_calc, fmt="#,##0.00")
        put(wc, r, 9, f"=H{r}*{fx_cell}", fill=fill_calc, fmt="#,##0.00")
        put(wc, r, 10, f"=I{r}/12", fill=fill_calc, fmt="#,##0.00")
        put(wc, r, 11, "oui" if l["identique"] else "")
        cost_row[(arch, i)] = r; r += 1
last_cost = r - 1
wc.freeze_panes = "F5"

# ------------------------------------------------------------------ Émissions
we = wb.create_sheet("Émissions CO2e")
title(we, "Émissions annuelles — énergie (simulation) × PUE × facteur régional + fabrication",
      "kWh IT et kg fabrication : simulation horaire · kWh centre de données, kg exploitation et total : formules")
header(we, 4, ["N°", "Archi", "Famille", "Composant", "Élément", "kWh CPU", "kWh mémoire", "kWh stockage", "kWh réseau",
               "kWh IT", "kWh centre de données", "kgCO2e exploitation", "kgCO2e fabrication", "kgCO2e total"],
       [7, 7, 24, 34, 30, 11, 11, 11, 11, 11, 13, 13, 13, 12])
r = 5
for arch, fill in (("A", fill_A), ("B", fill_B)):
    for i, l in enumerate(R["lignes"][arch]):
        put(we, r, 1, f"{arch}{i + 1:02d}", fill=fill); put(we, r, 2, arch, fill=fill); put(we, r, 3, l["famille"])
        put(we, r, 4, l["composant"]); put(we, r, 5, f"{l['service']} · {l['item']}")
        for j, k in enumerate(("kwh_cpu", "kwh_mem", "kwh_sto", "kwh_net")):
            put(we, r, 6 + j, round(l[k], 6), fill=fill_sim, fmt="0.000")
        put(we, r, 10, f"=SUM(F{r}:I{r})", fill=fill_calc, fmt="0.000")
        put(we, r, 11, f"=J{r}*{PUE}", fill=fill_calc, fmt="0.000")
        put(we, r, 12, f"=K{r}*{EF}", fill=fill_calc, fmt="0.000")
        put(we, r, 13, round(l["kg_emb"], 6), fill=fill_sim, fmt="0.000")
        put(we, r, 14, f"=L{r}+M{r}", fill=fill_calc, fmt="0.000")
        r += 1
last_em = r - 1
we.freeze_panes = "F5"

# ------------------------------------------------------------------ Comparatif
wq = wb.create_sheet("Comparatif")
title(wq, "Comparatif A / B — même charge, même région, même périmètre", "Toutes les cellules sont des formules (SOMME.SI.ENS sur les onglets Coûts et Émissions CO2e)")
header(wq, 4, ["Indicateur", "A — IaaS", "B — cloud-native", "Écart B − A", "B / A"], [44, 16, 16, 16, 10])
S = "Hypothèses!$D$"
hv_rows = {h["id"]: 5 + i for i, h in enumerate(json.loads((DATA / "hypotheses.json").read_text(encoding="utf-8"))["hypotheses"])}
sess = f"({S}{hv_rows['H01']}*12)"
cmd = f"(ROUND({S}{hv_rows['H01']}*{S}{hv_rows['H08']},0)*12)"
rows = [
    ("Coût annuel (€)", "SUMIFS('Coûts'!$I$5:$I${lc},'Coûts'!$B$5:$B${lc},\"{a}\")", "#,##0"),
    ("Coût mensuel moyen (€)", "B5/12|C5/12", "#,##0"),
    ("Émissions annuelles (kgCO2e)", "SUMIFS('Émissions CO2e'!$N$5:$N${le},'Émissions CO2e'!$B$5:$B${le},\"{a}\")", "#,##0.0"),
    ("  dont exploitation (électricité)", "SUMIFS('Émissions CO2e'!$L$5:$L${le},'Émissions CO2e'!$B$5:$B${le},\"{a}\")", "#,##0.0"),
    ("  dont fabrication des serveurs", "SUMIFS('Émissions CO2e'!$M$5:$M${le},'Émissions CO2e'!$B$5:$B${le},\"{a}\")", "#,##0.0"),
    ("Énergie centre de données (kWh/an)", "SUMIFS('Émissions CO2e'!$K$5:$K${le},'Émissions CO2e'!$B$5:$B${le},\"{a}\")", "#,##0"),
    ("€ pour 1 000 sessions", f"B5/{sess}*1000|C5/{sess}*1000", "0.00"),
    ("gCO2e pour 1 000 sessions", f"B7/{sess}*1e6|C7/{sess}*1e6", "0.0"),
    ("€ par commande", f"B5/{cmd}|C5/{cmd}", "0.000"),
    ("gCO2e par commande", f"B7/{cmd}*1000|C7/{cmd}*1000", "0.00"),
    ("Part du chiffre d'affaires consacrée à l'hébergement", f"B5/({cmd}*{S}{hv_rows['H09']})|C5/({cmd}*{S}{hv_rows['H09']})", "0.00%"),
    ("Équivalent km en voiture thermique (an)", f"B7/'Coefficients CO2e'!$D${k_row['K30']}|C7/'Coefficients CO2e'!$D${k_row['K30']}", "#,##0"),
]
for i, (lab, f, fmt) in enumerate(rows):
    rr = 5 + i
    put(wq, rr, 1, lab, font=bold if not lab.startswith("  ") else base)
    if "|" in f:
        fa, fb = f.split("|")
    else:
        fa, fb = f.format(lc=last_cost, le=last_em, a="A"), f.format(lc=last_cost, le=last_em, a="B")
    put(wq, rr, 2, "=" + fa, fill=fill_A, fmt=fmt); put(wq, rr, 3, "=" + fb, fill=fill_B, fmt=fmt)
    put(wq, rr, 4, f"=C{rr}-B{rr}", fill=fill_calc, fmt=fmt); put(wq, rr, 5, f"=C{rr}/B{rr}", fill=fill_calc, fmt="0.00")
# par famille
r0 = 5 + len(rows) + 2
put(wq, r0 - 1, 1, "Par famille de composants", font=Font(name="Segoe UI", size=12, bold=True, color=ink))
header(wq, r0, ["Famille", "A — € / an", "B — € / an", "A — kgCO2e / an", "B — kgCO2e / an"])
for i, fam in enumerate(R["familles"]):
    rr = r0 + 1 + i
    put(wq, rr, 1, fam)
    for j, (sheet, col, a) in enumerate([("Coûts", "I", "A"), ("Coûts", "I", "B"), ("Émissions CO2e", "N", "A"), ("Émissions CO2e", "N", "B")]):
        lst = last_cost if sheet == "Coûts" else last_em
        put(wq, rr, 2 + j, f"=SUMIFS('{sheet}'!${col}$5:${col}${lst},'{sheet}'!$B$5:$B${lst},\"{a}\",'{sheet}'!$C$5:$C${lst},A{rr})",
            fill=fill_A if a == "A" else fill_B, fmt="#,##0.0")
ch = BarChart(); ch.type = "bar"; ch.grouping = "clustered"; ch.title = "Coût annuel par famille (€)"; ch.height, ch.width = 8, 16
ch.add_data(Reference(wq, min_col=2, max_col=3, min_row=r0, max_row=r0 + len(R["familles"])), titles_from_data=True)
ch.set_categories(Reference(wq, min_col=1, min_row=r0 + 1, max_row=r0 + len(R["familles"])))
wq.add_chart(ch, "G4")
ch2 = BarChart(); ch2.type = "bar"; ch2.title = "Émissions annuelles par famille (kgCO2e)"; ch2.height, ch2.width = 8, 16
ch2.add_data(Reference(wq, min_col=4, max_col=5, min_row=r0, max_row=r0 + len(R["familles"])), titles_from_data=True)
ch2.set_categories(Reference(wq, min_col=1, min_row=r0 + 1, max_row=r0 + len(R["familles"])))
wq.add_chart(ch2, "G22")

# ------------------------------------------------------------------ GreenOps + sensibilité (valeurs du modèle)
wg = wb.create_sheet("GreenOps")
title(wg, "5 pratiques GreenOps appliquées à B (cumulées dans l'ordre), modèle v" + R.get("version", "1.0"), "Valeurs recalculées par modele_s2.py (chaque pratique = nouveau passage de la simulation)")
header(wg, 4, ["ID", "Pratique", "Mise en œuvre", "Hypothèse chiffrée", "B : € / an après", "Δ € / an", "B : kgCO2e / an après", "Δ kgCO2e / an",
               "Δ € / an si appliquée à A", "Δ kgCO2e / an si appliquée à A", "Effort", "Risque"],
       [6, 20, 60, 60, 14, 12, 14, 12, 14, 14, 9, 50])
for i, s in enumerate(R["greenops"]):
    rr = 5 + i
    vals = [s["id"], s["nom"], s.get("desc", "Point de départ"), s.get("hyp", ""), s["eur_an"] * zv["Z90"] / zv["Z90"],
            s.get("d_eur", None), s["kg"], s.get("d_kg", None), s.get("A_d_eur"), s.get("A_d_kg"), s.get("effort", ""), s.get("risque", "")]
    for j, v in enumerate(vals, 1):
        put(wg, rr, j, round(v, 3) if isinstance(v, float) else v, fill=fill_B if j in (5, 7) else None,
            fmt="#,##0.0" if j in (5, 6, 9) else ("0.00" if j in (7, 8, 10) else None))
        wg.cell(row=rr, column=j).alignment = Alignment(wrap_text=True, vertical="top")

wsn = wb.create_sheet("Sensibilité")
title(wsn, "Analyse de sensibilité", "Chaque ligne = un nouveau passage du modèle avec un seul paramètre modifié. A optimisée = 2 t3.medium, db.t4g.medium Multi-AZ, sans worker.")
header(wsn, 4, ["Test", "A € / an", "A opt. € / an", "B € / an", "A kgCO2e", "A opt. kgCO2e", "B kgCO2e", "B/A €", "B/A CO2e", "B/A opt. €", "B/A opt. CO2e"],
       [60, 12, 13, 12, 12, 14, 12, 9, 10, 11, 13])
sens, V = R["sensibilite"], R["variantes"]
rows = [("Cas de base (Paris, à la demande)", V["A"]["eur_an"], V["A_opt"]["eur_an"], V["B"]["eur_an"], V["A"]["kg"], V["A_opt"]["kg"], V["B"]["kg"])]
rows += [(t["test"], t["A_eur"], t["O_eur"], t["B_eur"], t["A_kg"], t["O_kg"], t["B_kg"]) for t in sens["tests"]]
for i, row in enumerate(rows):
    rr = 5 + i
    for j, v in enumerate(row, 1):
        put(wsn, rr, j, v if j == 1 else round(v, 3), fmt=None if j == 1 else ("#,##0" if j < 5 else "0.0"))
    for j, f in ((8, f"=D{rr}/B{rr}"), (9, f"=G{rr}/E{rr}"), (10, f"=D{rr}/C{rr}"), (11, f"=G{rr}/F{rr}")):
        put(wsn, rr, j, f, fill=fill_calc, fmt="0.00")

wsv = wb.create_sheet("Variantes")
title(wsv, "Variantes comparées", "Valeurs du modèle v" + R["version"] + " · « burstable 20 % » = machines t3/t4g imputées à leur base de CPU")
header(wsv, 4, ["Variante", "€ / mois", "kgCO2e / an", "dont électricité", "dont fabrication"], [58, 12, 14, 16, 16])
noms = [("A", "A (S1)"), ("A_opt", "A optimisée, vCPU entiers"), ("A_opt_burst", "A optimisée, burstable 20 %"), ("A_opt_go", "A optimisée + G1, G2, G4, vCPU entiers"),
        ("A_opt_go_burst", "A optimisée + G1, G2, G4, burstable 20 %"), ("B", "B"), ("B_go", "B + G1 à G5")]
for i, (k, n) in enumerate(noms):
    for j, v in enumerate((n, V[k]["eur_mois"], V[k]["kg"], V[k]["kg_op"], V[k]["kg_emb"]), 1):
        put(wsv, 5 + i, j, v if j == 1 else round(v, 2), fmt=None if j == 1 else "#,##0.0")

order = ["Hypothèses", "Profils", "Charge dérivée", "Dimensionnement A", "Dimensionnement B", "Prix AWS", "Coefficients CO2e",
         "Coûts", "Émissions CO2e", "Comparatif", "Variantes", "GreenOps", "Sensibilité"]
wb._sheets = [wb[n] for n in order]
wb.save(XL)
print("ok", XL)
