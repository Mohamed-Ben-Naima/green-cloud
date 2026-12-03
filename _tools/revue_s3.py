"""Séance 3 : registre de la revue (source unique du rendu S3) -> Donnees/revue_s3.json

Deux sources de remarques : la relecture de vérification menée avant la séance (R01 à R17, principales sources reprises)
et l'équipe relectrice (R18 et suivantes, à remplir en séance). Les impacts sont lus dans resultats_s2.json.
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "Donnees"
R = json.loads((DATA / "resultats_s2.json").read_text(encoding="utf-8"))
T, V = R["totaux"], R["variantes"]
tests = {t["test"]: t for t in R["sensibilite"]["tests"]}
corr = {c["id"]: c for c in R["corrections"]}


def fr(x, d=0):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def rat(nom):
    t = tests[nom]
    return (f"Coût de B : {fr(t['ratio_eur'], 2)} fois celui de A et {fr(t['ratioO_eur'], 2)} fois celui de A optimisée. "
            f"CO2e : {fr(t['ratio_kg'], 2)} et {fr(t['ratioO_kg'], 2)}.")


def delta(cid, prec):
    a, b = corr[prec], corr[cid]
    out = []
    for k in "AB":
        e, g = (b[k + "_eur"] - a[k + "_eur"]) / 12, b[k + "_kg"] - a[k + "_kg"]
        if abs(e) >= 0.005 or abs(g) >= 0.005:
            bits = [f"{'+' if x > 0 else '−'}{fr(abs(x), 2)} {u}" for x, u in ((e, "€/mois"), (g, "kgCO2e/an")) if abs(x) >= 0.005]
            out.append(f"{k} : " + ", ".join(bits))
    return " ; ".join(out) + "."


GRILLE = [
    ("G-1", "Hypothèses explicites", "Chaque chiffre de charge, de dimensionnement et de méthode est-il sourcé, ou présenté comme une hypothèse ?", "Critère de réussite n°1"),
    ("G-2", "Périmètre égal", "A et B ont-elles la même charge, la même région, le même niveau de service et la même méthode ?", "Critère de réussite n°2"),
    ("G-3", "Recommandation justifiée", "La conclusion découle-t-elle des chiffres ? Les limites et les conditions sont-elles écrites ?", "Critère de réussite n°3"),
    ("G-4", "Calculateurs publics", "Les coûts viennent-ils des prix publics du fournisseur ? Peut-on les refaire ?", "Activité S2"),
    ("G-5", "Méthode carbone", "La méthode est-elle publique, avec ses coefficients, et appliquée de la même façon à A et à B ?", "Activité S2"),
    ("G-6", "Bonnes pratiques", "Les 5 pratiques GreenOps sont-elles concrètes, chiffrées et à la portée de la PME ?", "Activité S2"),
    ("G-7", "Schémas", "Les deux schémas sont-ils lisibles et cohérents avec le dimensionnement ?", "Livrable spécifique"),
    ("G-8", "Tableau comparatif", "Coût et CO2e sont-ils côte à côte, par unité fonctionnelle ?", "Livrable spécifique"),
]
ECHELLE = [("0", "absent"), ("1", "partiel"), ("2", "correct"), ("3", "solide et vérifiable")]
AUTO = {"G-1": (2, 3, "taux de change et équivalent voiture sourcés, hypothèses d'équipe signalées (R01, R10, R12)"),
        "G-2": (1, 3, "cluster Aurora réalisable, règle mémoire, CDN, journaux (R02 à R05)"),
        "G-3": (1, 3, "comparaison à une A bien dimensionnée (R06, R07)"),
        "G-4": (3, 3, "prix gelés avec leur SKU, fiche de saisie"),
        "G-5": (2, 3, "règle CCF relue dans le code, fourchette affichée (R03, R07)"),
        "G-6": (3, 3, "inchangé"), "G-7": (2, 2, "mention WebP du schéma B à reprendre (R13)"), "G-8": (3, 3, "inchangé")}

REMARQUES = [
    dict(id="R01", titre="Taux de change sans source", critere="G-1", gravite="Moyenne", decision="Retenue",
         remarque="Le taux de 0,86 €/$ n'était appuyé sur aucune source.",
         action="C1. Cours de référence de la BCE du 19/11/2026, jour de l'extraction des prix : 1 € = 1,0992 $, soit 0,91 €/$.", impact=delta("C1", "v1.0")),
    dict(id="R02", titre="Cluster Aurora impossible à configurer", critere="G-2", gravite="Forte", decision="Retenue",
         remarque="Le rendu S2 prévoyait un minimum de 1 ACU pour le writer et de 0,5 ACU pour le lecteur. La documentation AWS fixe une seule plage de capacité pour tout le cluster.",
         action="C2. Minimum de 1 ACU pour les deux instances.", impact=delta("C2", "C1")),
    dict(id="R03", titre="Règle mémoire de CCF mal appliquée", critere="G-5", gravite="Forte", decision="Retenue",
         remarque="CCF ne compte que la mémoire qui dépasse celle des serveurs de référence et ignore les instances burstable. Nous comptions toute la mémoire de A.",
         action="C3. Règle CCF pour A (1,875 Go par vCPU m6i). Pour B, toute la mémoire reste comptée, ce qui lui est défavorable.", impact=delta("C3", "C2")),
    dict(id="R04", titre="Serveurs du CDN oubliés", critere="G-5", gravite="Moyenne", decision="Retenue",
         remarque="Les points de présence CloudFront consomment et ont été fabriqués. Seul le réseau était compté.",
         action="C4. Ligne « périphérie » : 1 ms de CPU par requête et un cache copié sur 10 points de présence (hypothèses Z35 et Z36).", impact=delta("C4", "C3")),
    dict(id="R05", titre="Journaux de B longs à relire", critere="G-2", gravite="Moyenne", decision="Retenue",
         remarque="Les journaux archivés en Glacier Flexible demandent plusieurs heures de restauration, ceux de A sont lisibles tout de suite.",
         action="C5. Archive en S3 Glacier Instant Retrieval.", impact=delta("C5", "C4")),
    dict(id="R06", titre="A est-elle surdimensionnée ?", critere="G-3", gravite="Forte", decision="Retenue en test",
         remarque="Deux m6i.large, un worker permanent et une db.m6i.large pour 0,84 req/s en moyenne : l'écart peut venir des tailles choisies.",
         action="T1. Variante « A optimisée » : 2 t3.medium, db.t4g.medium Multi-AZ, tâches du worker passées en cron.",
         impact=f"A optimisée coûte {fr(V['A_opt']['eur_mois'])} €/mois, B {fr(V['B']['eur_mois'])} €/mois : B est {fr((V['B']['eur_an'] / V['A_opt']['eur_an'] - 1) * 100)} % plus chère."),
    dict(id="R07", titre="Fabrication des machines burstable", critere="G-5", gravite="Forte", decision="Retenue en test",
         remarque="Une t3.medium a 2 vCPU mais ne garantit que 20 % de chacun. Lui imputer 2 vCPU entiers gonfle son empreinte.",
         action="T2. Deux bornes : vCPU entiers, ou 20 % (base publiée par AWS, reprise dans le code de CCF).",
         impact=f"A optimisée : {fr(V['A_opt_burst']['kg'], 1)} à {fr(V['A_opt']['kg'], 1)} kgCO2e/an, B : {fr(V['B']['kg'], 1)}. Le classement carbone dépend de la borne."),
    dict(id="R08", titre="Test ×10 faussé par un plafond", critere="G-3", gravite="Moyenne", decision="Retenue",
         remarque="Le test de trafic ×10 limitait B à 8 tâches, moins que le besoin. B y paraissait trop bon marché.",
         action="C6. Plafonds levés pour les tests de trafic.", impact=rat("Trafic ×10")),
    dict(id="R09", titre="Remises d'engagement arbitraires", critere="G-4", gravite="Faible", decision="Retenue",
         remarque="Le test appliquait −30 % à toutes les bases. AWS annonce jusqu'à 20 % sur les instances et 35 % sur le serverless (Database Savings Plans).",
         action="C7. Test refait avec ces plafonds ; −20 % sur le calcul reste une hypothèse.", impact=rat("Engagement 1 an (calcul −20 %, RDS −20 %, Aurora −35 %)")),
    dict(id="R10", titre="Équivalent voiture non vérifié", critere="G-1", gravite="Faible", decision="Retenue",
         remarque="La valeur de 0,218 kg/km ne correspond pas à celle publiée par l'ADEME.",
         action="C8. 0,142 kgCO2e/km, voiture thermique, construction incluse (API Impact CO2 de l'ADEME, 02/12/2026).",
         impact=f"A : {fr(T['A']['km_voiture'])} km par an, B : {fr(T['B']['km_voiture'])} km."),
    dict(id="R11", titre="Outil carbone d'AWS mal décrit", critere="G-5", gravite="Faible", decision="Clarifiée",
         remarque="Le rendu S2 disait que l'outil d'AWS ne montre que des chiffres « market-based ».",
         action="Texte corrigé : l'outil donne aussi la vue « location-based » depuis juin 2025 et le scope 3 depuis octobre 2025.", impact="Aucun effet sur les chiffres."),
    dict(id="R12", titre="Justifications sans référence", critere="G-1", gravite="Moyenne", decision="Clarifiée",
         remarque="Trafic, taux de conversion, latence Tunis-Paris, charge de fond et pic ×3 étaient présentés comme des constats.",
         action="Ces valeurs sont désormais annoncées comme des hypothèses d'équipe. Les études trouvées sur la conversion vont d'environ 1 % à 3,7 % selon le pays et la méthode : 2 % reste plausible.",
         impact="Aucun effet sur les chiffres."),
    dict(id="R13", titre="Mention WebP sur le schéma B", critere="G-7", gravite="Faible", decision="Clarifiée",
         remarque="Le schéma B annonce des images WebP alors que le poids des pages est identique pour A et B.",
         action="Le cas de base ignore WebP pour les deux. Le gain est compté dans la pratique G1.", impact="Aucun effet sur les chiffres."),
    dict(id="R14", titre="Tarif CloudFront pour la Tunisie", critere="G-4", gravite="Moyenne", decision="Retenue en test",
         remarque="45 % des clients sont en Tunisie. Rien ne garantit une diffusion au tarif Europe.",
         action="T3. Test avec 45 % du trafic à 0,110 $/Go.", impact=rat("CloudFront : 45 % du trafic au tarif hors Europe")),
    dict(id="R15", titre="Offre gratuite exclue", critere="G-4", gravite="Moyenne", decision="Retenue en test",
         remarque="L'offre gratuite permanente (1 To CloudFront, 100 Go de sortie, Lambda) avantage surtout B.",
         action="T4. Test avec l'offre gratuite. Le cas de base l'exclut toujours.", impact=rat("Offre gratuite permanente d'AWS incluse")),
    dict(id="R16", titre="Temps CPU par requête estimé", critere="G-1", gravite="Moyenne", decision="Rejetée",
         remarque="Les 0,08 vCPU·s par requête ne sont pas mesurés.",
         action="Le cahier des charges interdit le déploiement. Pour les serveurs web, doubler ce temps revient à doubler le trafic.", impact=rat("Trafic ×2")),
    dict(id="R17", titre="Pourquoi pas Stockholm ?", critere="G-3", gravite="Faible", decision="Rejetée",
         remarque="L'électricité y est environ neuf fois moins carbonée.",
         action="La région éloigne les clients tunisiens et ne change rien à la fabrication. Le test reste affiché.",
         impact=f"B : {fr(R['sensibilite']['regions']['eu-north-1']['B']['kg'], 1)} kg à Stockholm, {fr(R['sensibilite']['regions']['eu-west-3']['B']['kg'], 1)} kg à Paris."),
]
CORRECTIONS = [
    dict(id="C1", origine="R01", desc="Taux de change BCE du 19/11/2026", avant=corr["v1.0"], apres=corr["C1"]),
    dict(id="C2", origine="R02", desc="Cluster Aurora à 1 ACU minimum par instance", avant=corr["C1"], apres=corr["C2"]),
    dict(id="C3", origine="R03", desc="Règle mémoire de CCF pour A", avant=corr["C2"], apres=corr["C3"]),
    dict(id="C4", origine="R04", desc="Empreinte des serveurs du CDN", avant=corr["C3"], apres=corr["C4"]),
    dict(id="C5", origine="R05", desc="Journaux de B en Glacier Instant Retrieval", avant=corr["C4"], apres=corr["C5"]),
]

if __name__ == "__main__":
    dec = ("Retenue", "Retenue en test", "Clarifiée", "Rejetée")
    out = dict(grille=GRILLE, auto=AUTO, echelle=ECHELLE, remarques=REMARQUES, corrections=CORRECTIONS,
               decompte={k: sum(r["decision"] == k for r in REMARQUES) for k in dec}, variantes=V, v10=corr["v1.0"], v11=corr["C5"])
    (DATA / "revue_s3.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out["decompte"])
    for r in REMARQUES:
        print(r["id"], r["decision"], "|", r["impact"])
