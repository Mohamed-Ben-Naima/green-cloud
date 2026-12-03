// Rendu Séance 3 : corrections retenues + grille vierge pour l'équipe relectrice.
// Données : Donnees/revue_s3.json (revue_s3.py) et Donnees/resultats_s2.json (modèle v1.1).
const K = require("./docx_kit.js");
const { fs, path, ROOT, C, HEAD, fr, P, H1, H2, H3, bullet, num, numReset, img, caption, tcaption, table, zitou, gap, cards,
  header, footer, portrait, FULL, STYLES, NUMBERING, tocBlock, infoTable } = K;
const { Document, Packer, Paragraph, TextRun } = K.docx;

const S3 = path.join(ROOT, "S3_Revue_Croisee");
const RV = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "revue_s3.json"), "utf8"));
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "resultats_s2.json"), "utf8"));
const X = (n) => path.join(S3, "Visuels", n);
const V = RV.variantes, v10 = RV.v10, v11 = RV.v11, dc = RV.decompte;
const red = (b, a) => fr((1 - b / a) * 100);
const DEC = { "Retenue": "1B7F4F", "Retenue en test": C.Bdark, "Clarifiée": "8A6508", "Rejetée": C.Adark };
const n = RV.remarques.length;
const tests = R.sensibilite.tests;
const next = n + 1;

const cover = [
  img(X("X01_couverture.png"), FULL, { keepNext: false, before: 0 }), gap(120),
  infoTable([
    ["Module", "Développement durable, Green IT et GreenOps"],
    ["Projet", "Projet 1 · Green Cloud : comparer deux architectures"],
    ["Séance", "**Séance 3** : revue croisée et corrections"],
    ["Rendu attendu", "Corrections retenues"],
    ["Équipe", "Mohamed Ben Naima · Mohamed Ali Asseli · AbdelAziz Brahem · Iheb Chouaibi"],
    ["Modèle", "v1.0 (rendu S2) → **v1.1** (2 décembre 2026)"],
  ]),
];
const toc = tocBlock(zitou("Comment lire ce rendu", `R01 à R${n} : remarques issues de notre relecture. R${next} et suivantes : remarques de l'équipe relectrice, à remplir en séance (section 6). Les C sont des corrections, les T des tests ajoutés. Tous les impacts sont lus dans le modèle.`));

const s1 = [
  H1("1. L'essentiel en une page"),
  P(`Avant la revue, nous avons repris les principales sources du rendu S2. ${n} remarques en sont sorties. Plusieurs touchent au résultat.`),
  cards([
    { k: "Coût de B", v: `${fr(v10.B_eur / 12)} → ${fr(v11.B_eur / 12)} €/mois`, bar: C.B, d: ["Taux de change et cluster Aurora corrigés."] },
    { k: "Coût de A", v: `${fr(v10.A_eur / 12)} → ${fr(v11.A_eur / 12)} €/mois`, bar: C.A, d: ["Taux de change corrigé."] },
    { k: "CO2e de B", v: `${fr(v10.B_kg, 1)} → ${fr(v11.B_kg, 1)} kg/an`, bar: C.leaf, d: ["Cluster Aurora et serveurs du CDN."] },
    { k: "CO2e de A", v: `${fr(v10.A_kg, 1)} → ${fr(v11.A_kg, 1)} kg/an`, bar: C.deep, d: ["Règle mémoire de CCF appliquée."] },
  ]),
  gap(160),
  H3("Ce qui change dans la conclusion"), (numReset(), gap(0)),
  num(`B reste devant A : ${red(v11.B_eur, v11.A_eur)} % de coût en moins (${red(v10.B_eur, v10.A_eur)} % en v1.0) et ${red(v11.B_kg, v11.A_kg)} % de CO2e en moins (${red(v10.B_kg, v10.A_kg)} % en v1.0).`),
  num(`Face à une A bien dimensionnée (${fr(V.A_opt.eur_mois)} €/mois), B coûte ${fr((V.B.eur_an / V.A_opt.eur_an - 1) * 100)} % de plus. Le rendu S2 ne faisait pas cette comparaison.`),
  num(`L'empreinte de cette A optimisée va de ${fr(V.A_opt_burst.kg, 1)} à ${fr(V.A_opt.kg, 1)} kg selon la part de serveur imputée, pour ${fr(V.B.kg, 1)} kg avec B. Le classement carbone n'est donc pas tranché.`),
  num(`B avec les cinq pratiques a le coût et l'empreinte les plus bas (${fr(V.B_go.eur_mois)} € par mois, ${fr(V.B_go.kg, 1)} kg par an). L'avance sur A optimisée avec pratiques est de ${red(V.B_go.eur_an, V.A_opt_go.eur_an)} % sur le coût et d'au moins ${red(V.B_go.kg, V.A_opt_go_burst.kg)} % sur le CO2e.`),
  gap(100),
  zitou("Nouvel avis", `Bien dimensionner A d'abord : c'est le gain le plus sûr (−${red(V.A_opt.eur_an, V.A.eur_an)} %). Migrer ensuite vers B avec la pratique G3, après un test de charge.`, "B"),
  gap(120),
  img(X("X02_demarche.png"), FULL, { keepNext: false }), caption("La séance 3 dans la démarche du projet"),
];

const s2 = [
  H1("2. Organisation de la revue"),
  P("La revue se fait en deux temps : une relecture de vérification avant la séance, puis la relecture par une autre équipe. Le registre est commun aux deux."),
  (numReset(), gap(0)),
  num("Vérification : les coefficients, les règles de calcul et les affirmations qui pèsent sur le résultat sont comparés à leur source (documentation AWS, code de CCF, BCE, ADEME, RTE)."),
  num("Échange : chaque équipe remet ses rendus S1 et S2 à l'autre avec la grille vierge."),
  num("Lecture et notation de 0 à 3, avec une remarque par ligne (durée proposée : 30 minutes)."),
  num("Restitution orale (durée proposée : 20 minutes), puis décision sur chaque remarque."),
  tcaption("Les quatre décisions possibles"),
  table(["Décision", "Quand", "Ce que nous faisons"], [
    [{ t: "Retenue", bold: true, color: DEC["Retenue"] }, "Une erreur, ou une inégalité entre A et B", "Le modèle, un test ou une valeur est corrigé, avec l'effet chiffré"],
    [{ t: "Retenue en test", bold: true, color: DEC["Retenue en test"] }, "Un choix défendable qui peut peser", "Le cas de base reste, un test est ajouté"],
    [{ t: "Clarifiée", bold: true, color: DEC["Clarifiée"] }, "Une explication manque ou est inexacte", "Le texte est repris"],
    [{ t: "Rejetée", bold: true, color: DEC["Rejetée"] }, "Contraire au cahier des charges, ou déjà testée", "La raison est écrite"],
  ], [1800, 3900, 3938], { size: 16 }),
];

const s3 = [
  H1("3. La grille de revue"),
  P("La grille reprend les trois critères de réussite du cahier des charges et les livrables demandés. Les notes ci-dessous sont une proposition d'auto-évaluation, à valider par l'équipe."),
  tcaption("Grille et proposition d'auto-évaluation"),
  table(["Critère", "Question", "v1.0", "v1.1", "Ce qui a changé"], RV.grille.map(([id, nom, qn, orig]) => { const a = RV.auto[id];
    return [{ t: `${id}\n${nom}`, bold: true, color: C.Bdark }, `${qn}\n${orig}`, { t: String(a[0]), bold: true, align: "center" }, { t: String(a[1]), bold: true, align: "center" }, a[2]]; }),
    [1900, 3700, 600, 600, 2838], { size: 15 }),
  P("Échelle : " + RV.echelle.map(([k, l]) => `${k} = ${l}`).join(", ") + ".", { before: 80, run: { size: 16, color: C.ink2 } }),
];

const s4 = [
  H1("4. Registre des remarques"),
  img(X("X03_tri_remarques.png"), 600), caption("Les remarques et leur décision"),
  tcaption("Remarques, réponses et effet"),
  table(["ID", "Remarque", "Décision", "Réponse et effet"], RV.remarques.map((r) => [{ t: `${r.id}\n${r.critere}`, bold: true, color: C.Bdark }, `**${r.titre}**\n${r.remarque}`,
    { t: `${r.decision}\nGravité ${r.gravite.toLowerCase()}`, bold: true, color: DEC[r.decision] }, `${r.action}\n**Effet.** ${r.impact}`]), [700, 3500, 1300, 4138], { size: 15 }),
];

const s5 = [
  H1("5. Corrections retenues"),
  P("Cinq corrections modifient les résultats de base. Elles sont appliquées dans l'ordre du tableau, chaque ligne partant de la précédente."),
  tcaption("Corrections du modèle (€ par mois, kgCO2e par an)"),
  table(["ID", "Origine", "Correction", "A avant → après", "B avant → après"], RV.corrections.map((c) => [{ t: c.id, bold: true, color: C.Bdark }, c.origine, c.desc,
    `${fr(c.avant.A_eur / 12)} → ${fr(c.apres.A_eur / 12)} €\n${fr(c.avant.A_kg, 1)} → ${fr(c.apres.A_kg, 1)} kg`, `${fr(c.avant.B_eur / 12)} → ${fr(c.apres.B_eur / 12)} €\n${fr(c.avant.B_kg, 1)} → ${fr(c.apres.B_kg, 1)} kg`]),
    [600, 900, 3738, 2200, 2200], { size: 16 }),
  P("Trois autres corrections portent sur un test ou une conversion : C6 (plafonds du test de trafic), C7 (remises d'engagement) et C8 (équivalent voiture).", { before: 100 }),
  tcaption("Comparaison corrigée"),
  table(["Variante", "€ / mois", "kgCO2e / an"], [
    ["A (S1)", fr(V.A.eur_mois), fr(V.A.kg, 1)], ["A optimisée", fr(V.A_opt.eur_mois), `${fr(V.A_opt_burst.kg, 1)} à ${fr(V.A_opt.kg, 1)}`],
    ["A optimisée + G1, G2, G4", fr(V.A_opt_go.eur_mois), `${fr(V.A_opt_go_burst.kg, 1)} à ${fr(V.A_opt_go.kg, 1)}`],
    ["B", fr(V.B.eur_mois), fr(V.B.kg, 1)], [{ t: "B + G1 à G5", bold: true, fill: C.mint }, { t: fr(V.B_go.eur_mois), bold: true, fill: C.mint }, { t: fr(V.B_go.kg, 1), bold: true, fill: C.mint }],
  ], [4838, 2400, 2400], { size: 17 }),
  H2("5.1 A optimisée"),
  img(X("X04_variantes.png"), 430), caption("Coût et CO2e des cinq variantes"),
  bullet(`Le dimensionnement explique une bonne part de l'écart de coût : A optimisée coûte ${red(V.A_opt.eur_an, V.A.eur_an)} % de moins que A.`),
  bullet(`La migration vers B ne se justifie par le coût qu'avec la pratique G3, et de peu (${red(V.B_go.eur_an, V.A_opt_go.eur_an)} %).`),
  bullet("Côté carbone, tout dépend de la part de serveur imputée à une machine burstable. Avec 20 % des vCPU (base publiée par AWS), A optimisée émet un peu moins que B sans pratiques. Avec les vCPU entiers, B émet bien moins."),
  bullet("Une base db.t4g.medium est petite pour de la production. A optimisée est un point de comparaison, à confirmer par un test de charge."),
];

const blank = Array.from({ length: 8 }, (_, i) => [{ t: `R${next + i}`, color: C.muted }, "", "\n\n", "", ""]);
const s6 = [
  H1("6. Remarques de l'équipe relectrice"),
  P(`À remplir pendant la séance. Chaque remarque retenue donnera une correction C9 ou suivante, et une version v1.2 du modèle si un chiffre change.`),
  table(null, [[{ t: "Équipe relectrice :", bold: true, color: C.muted }, ""], [{ t: "Date de la revue :", bold: true, color: C.muted }, ""]], [2600, 7038], { zebra: false, size: 18 }),
  gap(),
  tcaption("Remarques reçues"),
  table(["ID", "Critère", "Remarque", "Décision", "Réponse"], blank, [700, 900, 3700, 1300, 3038], { size: 18, zebra: false }),
  gap(),
  zitou("Pendant la séance", `Regarder d'abord si la remarque recoupe R01 à R${n}. Sinon, changer le paramètre dans modele_s2.py et relancer : le calcul prend quelques secondes.`, "mint"),
];

const s7 = [
  H1("7. Ce que nous gardons pour la soutenance"),
  (numReset(), gap(0)),
  num("Montrer A optimisée à côté de A et de B."),
  num("Donner la fourchette carbone d'A optimisée et expliquer d'où elle vient."),
  num(`Présenter la recommandation en deux temps : dimensionner A, puis migrer vers B avec G3.`),
  num("Dire ce que la vérification a changé. Le cluster Aurora du rendu S2 ne pouvait pas être créé tel quel."),
  gap(),
  tcaption("Versions du modèle"),
  table(["Version", "Contenu"], [["v1.0 (S2)", "Première estimation. Reproductible avec les paramètres V10 du modèle : écart nul avec le rendu S2."],
    ["v1.1 (S3)", `Corrections C1 à C8, ${tests.length} tests comparés à A et à A optimisée.`], ["v1.2", "Réservée aux remarques de l'équipe relectrice."]], [1800, 7838], { size: 16 }),
  gap(),
  tcaption("Sources consultées pour la vérification (2 décembre 2026)"),
  table(["Sujet", "Source"], [
    ["Coefficients carbone, burstable, fabrication", "github.com/cloud-carbon-footprint (AwsFootprintEstimationConstants.ts, AWSInstanceTypes.ts, CostAndUsageReports.ts, Methodology.md) et ccf-coefficients"],
    ["Plage de capacité Aurora Serverless v2", "docs.aws.amazon.com, Aurora User Guide, « Performance and scaling for Aurora Serverless v2 »"],
    ["Base de CPU des t3.medium et t4g.medium (20 %)", "docs.aws.amazon.com, EC2 User Guide, « burstable-credits-baseline-concepts »"],
    ["Prix", "AWS Price List API, offers/v1.0 (19/11/2026 ; CloudFront hors Europe le 02/12/2026)"],
    ["Taux de change", "BCE, eurofxref-hist-90d.xml, 19/11/2026 : 1,0992"],
    ["Électricité française 2025", "RTE, Bilan électrique 2025 : 19,6 gCO2e/kWh (émissions directes)"],
    ["Voiture thermique", "ADEME, API Impact CO2 : 0,142 kgCO2e/km avec construction"],
    ["Outil carbone AWS", "aws.amazon.com/about-aws/whats-new, juin 2025 (location-based) et octobre 2025 (scope 3)"],
    ["Remises d'engagement bases de données", "aws.amazon.com/savingsplans/database-pricing : jusqu'à 35 % (serverless) et 20 % (instances)"],
  ], [3300, 6338], { size: 15 }),
];

const meta = (title) => ({ creator: "Équipe Green Cloud", title, features: { updateFields: true }, styles: STYLES, numbering: NUMBERING });
const doc = new Document({ ...meta("Green Cloud, séance 3"), sections: [
  { properties: portrait, children: cover },
  { properties: portrait, headers: { default: header("Séance 3 · Revue croisée") }, footers: { default: footer() }, children: [...toc, ...s1, ...s2, ...s3, ...s4, ...s5, ...s6, ...s7] },
] });

const g = [
  new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: "Green Cloud · Grille de revue croisée", font: HEAD, bold: true, size: 36, color: C.deep })] }),
  P("À remplir par l'équipe relectrice après lecture des rendus S1 et S2. Entourer une note par critère (0 absent, 1 partiel, 2 correct, 3 solide et vérifiable), puis écrire ses remarques, chiffrées si possible.", { run: { size: 17, color: C.ink2 } }),
  table(null, [[{ t: "Équipe relue", bold: true, color: C.muted }, "Ben Naima · Asseli · Brahem · Chouaibi (Green Cloud)"], [{ t: "Équipe relectrice", bold: true, color: C.muted }, ""], [{ t: "Date", bold: true, color: C.muted }, ""]], [2400, 7238], { zebra: false, size: 18 }),
  gap(80),
  table(["Critère", "Question", "Note", "Commentaire"], RV.grille.map(([id, nom, qn]) => [{ t: `${id}\n${nom}`, bold: true, color: C.Bdark }, qn, { t: "0  1  2  3", align: "center" }, ""]), [1900, 3700, 1100, 2938], { size: 16, zebra: false }),
  gap(80),
  new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: "Remarques détaillées", font: HEAD, bold: true, size: 24, color: C.B })] }),
  table(["N°", "Critère", "Remarque (une par ligne)", "Gravité"], Array.from({ length: 5 }, (_, i) => [{ t: String(i + 1), color: C.muted }, "", "\n", ""]), [600, 1000, 6738, 1300], { size: 20, zebra: false }),
  P("Ce qui pourrait inverser la conclusion : ……………………………………………………………………………", { before: 140, run: { size: 18 } }),
];
const grille = new Document({ ...meta("Green Cloud, grille de revue"), sections: [{ properties: portrait, footers: { default: footer() }, children: g }] });

Promise.all([
  Packer.toBuffer(doc).then((b) => fs.writeFileSync(path.join(S3, "S3_Rendu_GreenCloud.docx"), b)),
  Packer.toBuffer(grille).then((b) => fs.writeFileSync(path.join(S3, "S3_Grille_de_revue_vierge.docx"), b)),
]).then(() => console.log("S3 écrit"));
