"""Source unique des hypothèses du Projet 1 « Green Cloud ».

Toutes les valeurs citées dans les rendus (Word, visuels, tableur) viennent d'ici.
Exécuter :  python hypotheses.py   → Donnees/hypotheses.json + Donnees/GreenCloud_Modele.xlsx
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "Donnees"

HOURS_PER_MONTH = 730  # convention AWS Pricing Calculator

# ---------------------------------------------------------------- registre
# (id, catégorie, libellé, valeur, unité, justification)
H = [
    ("H01", "Activité", "Sessions par mois (mois moyen)", 120_000, "sessions/mois",
     "PME e-commerce de niche : 4 000 visites/jour en moyenne (ordre de grandeur Similarweb pour une boutique spécialisée)."),
    ("H02", "Activité", "Pages vues par session", 6, "pages/session",
     "Parcours type : accueil → catégorie → 2 fiches produit → panier → compte/checkout."),
    ("H03", "Activité", "Requêtes dynamiques par page vue", 3, "req/page",
     "1 rendu HTML + 2 appels AJAX (panier, recherche, stock)."),
    ("H04", "Activité", "Requêtes back-office par mois", 60_000, "req/mois",
     "6 employés, jours ouvrés 8 h–18 h (commandes, catalogue, stocks)."),
    ("H05", "Activité", "Objets statiques par page vue", 30, "objets/page",
     "Images produit, CSS, JS, polices."),
    ("H06", "Activité", "Part des objets servis par le cache navigateur", 0.60, "ratio",
     "Visiteurs récurrents et en-têtes Cache-Control standards."),
    ("H07", "Activité", "Poids moyen transféré par page vue", 1.0, "Mo/page",
     "Après cache navigateur ; identique pour A et B (l'optimisation d'images est traitée comme bonne pratique GreenOps en S2)."),
    ("H08", "Activité", "Taux de conversion", 0.02, "ratio",
     "Moyenne e-commerce européenne (1,5 à 3 %)."),
    ("H09", "Activité", "Panier moyen", 48, "€",
     "Huile d'olive, épices, céramique : 2 à 3 articles par commande."),
    ("H10", "Activité", "Comptes clients", 35_000, "comptes", "Base clients cumulée sur 4 ans."),
    ("H11", "Activité", "Inscriptions par mois", 1_500, "comptes/mois", "Acquisition organique et réseaux sociaux."),
    ("H12", "Activité", "E-mails transactionnels par commande", 4, "e-mails",
     "Confirmation, paiement, expédition, avis."),
    ("D01", "Données", "Produits au catalogue", 2_500, "produits", "Catalogue d'une épicerie fine + artisanat."),
    ("D02", "Données", "Images par produit", 5, "images", "Photos produit."),
    ("D03", "Données", "Poids moyen d'une image originale", 1.5, "Mo", "Photo JPEG haute définition."),
    ("D04", "Données", "Surcoût des déclinaisons (miniatures, formats)", 0.25, "ratio", "4 tailles dérivées."),
    ("D05", "Données", "Taille de la base de données", 12, "Go", "Catalogue, clients, 4 ans de commandes."),
    ("D06", "Données", "Croissance de la base", 0.4, "Go/mois", "Nouvelles commandes et journaux applicatifs."),
    ("D07", "Données", "Journaux (logs) produits", 15, "Go/mois", "Accès web, application, base."),
    ("D08", "Données", "Rétention des journaux", 90, "jours", "Exigence de traçabilité (incidents, fraude)."),
    ("D09", "Données", "Rétention des sauvegardes", 30, "jours", "Sauvegarde quotidienne + restauration à un instant donné."),
    ("D10", "Données", "Nouvelles images par mois", 750, "images/mois", "150 nouveaux produits × 5 images."),
    ("T01", "Traitements", "Batch nocturne (exports, rapports, sitemap, réindexation)", 30, "min/jour",
     "Lancé à 02:00 ; flux Google Shopping/Meta, rapports de ventes."),
    ("S01", "Service", "Disponibilité cible", 0.999, "ratio", "≈ 43 min d'indisponibilité/mois tolérées."),
    ("S02", "Service", "Zones de disponibilité", 2, "AZ", "Haute disponibilité : une panne d'AZ ne coupe pas le site."),
    ("S03", "Service", "Temps de réponse cible (p95, pages dynamiques)", 500, "ms", "Seuil d'abandon e-commerce."),
    ("S04", "Service", "RPO / RTO", "5 min / 1 h", "", "Restauration à un instant donné de la base, redéploiement automatisé."),
    ("S05", "Service", "Région AWS", "eu-west-3 (Paris)", "",
     "Clients à 55 % en Europe, latence Tunis–Paris ≈ 30 ms, RGPD ; identique pour A et B."),
    ("S06", "Service", "Horizon d'étude", 12, "mois", "Année de référence 2027."),
    ("S07", "Service", "Modèle de prix (cas de base)", "À la demande", "",
     "Sans Savings Plans ni instances réservées (étudiés en sensibilité en S2)."),
    ("P01", "Pic", "Coefficient de l'heure de pointe (21 h)", None, "×", "Calculé depuis le profil horaire normalisé."),
    ("P02", "Pic", "Multiplicateur jour de Black Friday vs jour moyen de novembre", 3, "×",
     "Retour d'expérience e-commerce : ×2 à ×4."),
    ("P03", "Pic", "Marge de sécurité de dimensionnement", 2, "×", "Absorbe une campagne virale ou une erreur d'estimation."),
]

# profil horaire brut (sera normalisé à une moyenne de 1)
HOURLY_RAW = [0.90, 0.55, 0.35, 0.20, 0.15, 0.20, 0.35, 0.60, 0.85, 1.00, 1.10, 1.15,
              1.25, 1.20, 1.05, 1.00, 1.00, 1.10, 1.30, 1.60, 2.00, 2.20, 1.90, 1.30]

MONTHS = ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."]
SEASON = [0.95, 1.05, 1.15, 0.85, 0.95, 0.80, 0.70, 0.70, 0.85, 1.00, 1.45, 1.55]
EVENTS = {"Janv.": "Soldes", "Févr.": "Début du Ramadan", "Mars": "Ramadan / Aïd el-Fitr", "Mai": "Aïd el-Kébir",
          "Nov.": "Huile nouvelle + Black Friday", "Déc.": "Fêtes de fin d'année"}


def build():
    v = {h[0]: h[3] for h in H}
    hourly = [x * 24 / sum(HOURLY_RAW) for x in HOURLY_RAW]
    assert abs(sum(SEASON) - 12) < 1e-9, sum(SEASON)
    p01 = max(hourly)
    v["P01"] = round(p01, 2)

    d = {}
    d["pages_mois"] = v["H01"] * v["H02"]
    d["req_dyn_front_mois"] = d["pages_mois"] * v["H03"]
    d["req_dyn_mois"] = d["req_dyn_front_mois"] + v["H04"]
    d["req_static_mois"] = round(d["pages_mois"] * v["H05"] * (1 - v["H06"]))
    d["transfert_go_mois"] = d["pages_mois"] * v["H07"] / 1000
    d["commandes_mois"] = round(v["H01"] * v["H08"])
    d["ca_mois_eur"] = d["commandes_mois"] * v["H09"]
    d["emails_mois"] = d["commandes_mois"] * v["H12"] + v["H11"]
    d["medias_go"] = v["D01"] * v["D02"] * v["D03"] * (1 + v["D04"]) / 1000
    d["logs_stock_go"] = v["D07"] * v["D08"] / 30
    d["sessions_an"] = v["H01"] * 12
    d["commandes_an"] = d["commandes_mois"] * 12
    d["req_s_moy"] = d["req_dyn_mois"] / (HOURS_PER_MONTH * 3600)
    d["req_s_pointe_jour_moyen"] = d["req_s_moy"] * p01
    d["req_s_pic_black_friday"] = d["req_s_moy"] * SEASON[10] * v["P02"] * p01
    d["req_s_cible"] = d["req_s_pic_black_friday"] * v["P03"]
    d["req_s_cible_arrondie"] = 20
    d["ratio_pic_moyenne"] = d["req_s_pic_black_friday"] / d["req_s_moy"]
    d["sessions_pic_heure"] = v["H01"] / HOURS_PER_MONTH * SEASON[10] * v["P02"] * p01
    d["static_req_s_pic"] = d["req_static_mois"] / (HOURS_PER_MONTH * 3600) * SEASON[10] * v["P02"] * p01
    assert d["req_s_cible_arrondie"] >= d["req_s_cible"]
    return v, d, hourly


def write_xlsx(v, d, hourly):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import BarChart, LineChart, Reference

    teal, ink, sand = "0A8A9E", "16302B", "F6EFE4"
    hdr = Font(bold=True, color="FFFFFF", name="Segoe UI")
    fill_h = PatternFill("solid", fgColor=teal)
    fill_in = PatternFill("solid", fgColor="FFF4D6")   # cellules d'entrée
    fill_calc = PatternFill("solid", fgColor="E6F4EF")  # cellules calculées
    thin = Side(style="thin", color="D5DDD9")
    box = Border(top=thin, bottom=thin, left=thin, right=thin)
    base = Font(name="Segoe UI", size=10)

    wb = Workbook()
    ws = wb.active
    ws.title = "Hypothèses"
    ws["A1"] = "Projet 1 · Green Cloud · Registre des hypothèses (identiques pour A et B)"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color=ink)
    ws["A2"] = "Jaune = valeur d'entrée modifiable · Vert = valeur calculée (formule). Mois = 730 h (convention AWS)."
    ws["A2"].font = Font(name="Segoe UI", size=9, italic=True, color="5B6B66")
    cols = ["ID", "Catégorie", "Hypothèse", "Valeur", "Unité", "Justification"]
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=4, column=j, value=c)
        cell.font, cell.fill, cell.border = hdr, fill_h, box
    row_of = {}
    r = 5
    for (hid, cat, lab, val, unit, just) in H:
        val = v[hid]
        for j, x in enumerate([hid, cat, lab, val, unit, just], 1):
            cell = ws.cell(row=r, column=j, value=x)
            cell.font, cell.border = base, box
            cell.alignment = Alignment(vertical="top", wrap_text=(j == 6))
        ws.cell(row=r, column=4).fill = fill_in
        row_of[hid] = r
        r += 1
    ref = lambda k: f"$D${row_of[k]}"

    # profils
    wp = wb.create_sheet("Profils")
    wp["A1"] = "Profil horaire (normalisé, moyenne = 1)"
    wp["A1"].font = Font(name="Segoe UI", size=12, bold=True, color=ink)
    wp.append([])
    wp.append(["Heure", "Coefficient"])
    for h, c in enumerate(hourly):
        wp.append([f"{h:02d} h", round(c, 4)])
    wp["D1"] = "Saisonnalité mensuelle (somme = 12)"
    wp["D1"].font = Font(name="Segoe UI", size=12, bold=True, color=ink)
    wp["D3"], wp["E3"], wp["F3"] = "Mois", "Coefficient", "Événement"
    for i, (m, c) in enumerate(zip(MONTHS, SEASON)):
        wp.cell(row=4 + i, column=4, value=m)
        wp.cell(row=4 + i, column=5, value=c)
        wp.cell(row=4 + i, column=6, value=EVENTS.get(m, ""))
    wp["D17"], wp["E17"] = "Somme", "=SUM(E4:E15)"
    for cell in (wp["A3"], wp["B3"], wp["D3"], wp["E3"], wp["F3"]):
        cell.font, cell.fill = hdr, fill_h
    wp.column_dimensions["F"].width = 30
    ch = LineChart(); ch.title = "Profil horaire"; ch.height, ch.width = 7, 14
    ch.add_data(Reference(wp, min_col=2, min_row=3, max_row=27), titles_from_data=True)
    ch.set_categories(Reference(wp, min_col=1, min_row=4, max_row=27))
    wp.add_chart(ch, "H3")
    bc = BarChart(); bc.title = "Saisonnalité"; bc.height, bc.width = 7, 14
    bc.add_data(Reference(wp, min_col=5, min_row=3, max_row=15), titles_from_data=True)
    bc.set_categories(Reference(wp, min_col=4, min_row=4, max_row=15))
    wp.add_chart(bc, "H18")

    # charge dérivée — formules vivantes
    wd = wb.create_sheet("Charge dérivée")
    wd["A1"] = "Charge dérivée (formules, se recalcule si une hypothèse change)"
    wd["A1"].font = Font(name="Segoe UI", size=12, bold=True, color=ink)
    for j, c in enumerate(["Indicateur", "Valeur", "Unité", "Formule"], 1):
        cell = wd.cell(row=3, column=j, value=c); cell.font, cell.fill = hdr, fill_h
    H_ = lambda k: f"Hypothèses!{ref(k)}"
    P01 = "MAX(Profils!$B$4:$B$27)"
    NOV = "Profils!$E$14"
    rows = [
        ("Pages vues / mois", f"={H_('H01')}*{H_('H02')}", "pages", "pages_mois"),
        ("Requêtes dynamiques vitrine / mois", f"=B4*{H_('H03')}", "req", "req_dyn_front_mois"),
        ("Requêtes dynamiques totales / mois", f"=B5+{H_('H04')}", "req", "req_dyn_mois"),
        ("Requêtes statiques au serveur / mois", f"=B4*{H_('H05')}*(1-{H_('H06')})", "req", "req_static_mois"),
        ("Données transférées / mois", f"=B4*{H_('H07')}/1000", "Go", "transfert_go_mois"),
        ("Commandes / mois", f"=ROUND({H_('H01')}*{H_('H08')},0)", "commandes", "commandes_mois"),
        ("Chiffre d'affaires / mois", f"=B9*{H_('H09')}", "€", "ca_mois_eur"),
        ("E-mails transactionnels / mois", f"=B9*{H_('H12')}+{H_('H11')}", "e-mails", "emails_mois"),
        ("Volume médias produits", f"={H_('D01')}*{H_('D02')}*{H_('D03')}*(1+{H_('D04')})/1000", "Go", "medias_go"),
        ("Stock de journaux conservés", f"={H_('D07')}*{H_('D08')}/30", "Go", "logs_stock_go"),
        ("Débit moyen (dynamique)", f"=B6/(730*3600)", "req/s", "req_s_moy"),
        ("Débit heure de pointe, jour moyen", f"=B14*{P01}", "req/s", "req_s_pointe_jour_moyen"),
        ("Débit pic Black Friday 21 h", f"=B14*{NOV}*{H_('P02')}*{P01}", "req/s", "req_s_pic_black_friday"),
        ("Débit cible de dimensionnement", f"=B16*{H_('P03')}", "req/s", "req_s_cible"),
        ("Rapport pic / moyenne", "=B16/B14", "×", "ratio_pic_moyenne"),
    ]
    for i, (lab, f, unit, key) in enumerate(rows):
        rr = 4 + i
        wd.cell(row=rr, column=1, value=lab).font = base
        c = wd.cell(row=rr, column=2, value=f); c.fill = fill_calc; c.font = base
        c.number_format = "#,##0.00" if d[key] < 100 else "#,##0"
        wd.cell(row=rr, column=3, value=unit).font = base
        wd.cell(row=rr, column=4, value=f).font = Font(name="Consolas", size=8, color="5B6B66")
    for wsx, widths in ((ws, [7, 12, 52, 16, 14, 90]), (wd, [40, 16, 10, 80]), (wp, [10, 12, 3, 10, 12, 30])):
        for j, wdt in enumerate(widths):
            wsx.column_dimensions[chr(65 + j)].width = wdt
    ws.freeze_panes = "A5"
    # emplacements réservés pour S2
    for name in ("Dimensionnement A", "Dimensionnement B", "Coûts", "Émissions CO2e", "Comparatif"):
        s = wb.create_sheet(name)
        s["A1"] = f"{name} — à compléter en séance 2"
        s["A1"].font = Font(name="Segoe UI", size=12, bold=True, color="9AA5A1")
    out = DATA / "GreenCloud_Modele.xlsx"
    wb.save(out)
    return out


if __name__ == "__main__":
    v, d, hourly = build()
    DATA.mkdir(exist_ok=True)
    payload = {"hypotheses": [dict(id=h[0], categorie=h[1], libelle=h[2], valeur=v[h[0]], unite=h[4],
                                   justification=h[5]) for h in H],
               "derive": d, "profil_horaire": hourly, "saison": dict(zip(MONTHS, SEASON)), "evenements": EVENTS}
    (DATA / "hypotheses.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(write_xlsx(v, d, hourly))
    for k, x in d.items():
        print(f"{k:28s} {x:,.3f}")
    print("P01", v["P01"])
