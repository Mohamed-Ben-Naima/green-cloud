// Rendu Séance 2 — Word (.docx), français. Toutes les valeurs viennent de Donnees/resultats_s2.json (modele_s2.py).
const K = require("./docx_kit.js");
const { fs, path, ROOT, C, HEAD, fr, P, H1, H1n, H2, H3, bullet, num, numReset, img, caption, tcaption, table, zitou, gap, cards,
  header, footer, portrait, FULL, STYLES, NUMBERING, tocBlock, infoTable, D, HV } = K;
const { Document, Packer, Paragraph, TextRun } = K.docx;

const S2 = path.join(ROOT, "S2_Dimensionnement_Estimation");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "resultats_s2.json"), "utf8"));
const PX = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "prix_aws.json"), "utf8"));
const T = R.totaux, A = T.A, B = T.B;
const ZV = Object.fromEntries(R.registre_Z.map((z) => [z.id, z.valeur]));
const W = (n) => path.join(S2, "Visuels_v1.1", n);
const pct = (x, d = 0) => `${x < 0 ? "−" : "+"}${fr(Math.abs(x) * 100, d)} %`;
const red = (b, a) => fr((1 - b / a) * 100); // réduction en %
const q = (x) => fr(x, x >= 100 ? 0 : x >= 10 ? 1 : 2);
const usd = (p) => (p == null ? "—" : p < 0.0001 ? `${fr(p * 1e6, 2)} $/M` : p < 0.01 ? `${fr(p, 5)} $` : `${fr(p, 4)} $`);
const sens = R.sensibilite, tests = sens.tests;
const nWin = tests.filter((t) => t.ratio_eur < 1 && t.ratio_kg < 1).length;
const G = R.greenops, Gf = G[G.length - 1], G0 = G[0];
const reg = sens.regions;
const RS = R.ressources, V = R.variantes;
const X4 = path.join(ROOT, "S3_Revue_Croisee", "Visuels", "X04_variantes.png");

// ---------------------------------------------------------------- couverture + sommaire
const cover = [
  img(W("W01_couverture.png"), FULL, { keepNext: false, before: 0 }), gap(120),
  infoTable([
    ["Module", "Développement durable, Green IT / GreenOps"],
    ["Projet", "Projet 1 · Green Cloud : comparer deux architectures"],
    ["Séance", "**Séance 2** : dimensionnement, estimation du coût et des émissions, bonnes pratiques"],
    ["Rendu attendu", "Tableau comparatif complet"],
    ["Équipe", "Mohamed Ben Naima · Mohamed Ali Asseli · AbdelAziz Brahem · Iheb Chouaibi"],
    ["Version", "v1.1, 2 décembre 2026 (v1.0 : 19 novembre 2026)"],
  ]),
];
const toc = tocBlock(zitou("Comment lire ce rendu ?",
  "Les hypothèses de S1 (H, D, T, S, P) ne changent pas. S2 ajoute trois registres : Z pour le dimensionnement, K pour les coefficients carbone, G pour les pratiques GreenOps. Chaque ligne de coût porte un numéro (A01, B07…) repris dans les onglets Coûts et Émissions CO2e du classeur GreenCloud_Modele.xlsx. Cette version 1.1 intègre les corrections détaillées dans le rendu S3."));

// ---------------------------------------------------------------- 1. essentiel
const s1 = [
  H1("1. L'essentiel en une page"),
  P(`Même charge pour les deux architectures (${fr(HV.H01)} sessions/mois, pic de ${fr(D.req_s_pic_black_friday, 1)} req/s, capacité visée ${fr(D.req_s_cible_arrondie)} req/s), région Paris, tarif public à la demande.`),
  cards([
    { k: "Coût mensuel", v: `${fr(A.eur_mois)} € → ${fr(B.eur_mois)} €`, bar: C.B, d: [`B coûte ${red(B.eur_an, A.eur_an)} % de moins que A, soit ${fr(A.eur_an - B.eur_an)} € par an.`] },
    { k: "Émissions annuelles", v: `${fr(A.kg, 1)} → ${fr(B.kg, 1)} kgCO2e`, bar: C.leaf, d: [`B émet ${red(B.kg, A.kg)} % de moins. En voiture thermique : ${fr(A.km_voiture)} km contre ${fr(B.km_voiture)} km.`] },
    { k: "Par commande", v: `${fr(A.eur_cmd * 100, 1)} → ${fr(B.eur_cmd * 100, 1)} centimes`, bar: C.A, d: [`${fr(A.g_cmd, 2)} → ${fr(B.g_cmd, 2)} gCO2e par commande. L'hébergement représente ${fr(A.part_ca * 100, 2)} % puis ${fr(B.part_ca * 100, 2)} % du chiffre d'affaires.`] },
    { k: "Face à une A bien dimensionnée", v: `${fr(V.A_opt.eur_mois)} € pour A optimisée`, bar: C.deep, d: [`B coûte alors ${fr((V.B.eur_an / V.A_opt.eur_an - 1) * 100)} % de plus. Avec les 5 pratiques, B descend à ${fr(V.B_go.eur_mois)} €.`] },
  ]),
  gap(160),
  H3("Ce que le chiffrage nous apprend"), (numReset(), gap(0)),
  num(`Le minimum allumé décide de presque tout. A garde ${fr(RS.A_vcpu, 0)} vCPU et ${fr(RS.A_mem, 0)} Go en marche, B ${fr(RS.B_vcpu, 1)} vCPU et ${fr(RS.B_mem, 0)} Go en moyenne. Le jour du Black Friday, A utilise ${fr(R.bf_util_A * 100)} % de sa capacité.`),
  num(`En France, la fabrication des serveurs pèse plus que leur électricité : ${fr(A.kg_emb / A.kg * 100)} % des émissions de A, ${fr(B.kg_emb / B.kg * 100)} % de celles de B.`),
  num(`Une bonne part de l'écart entre A et B vient des tailles choisies. En réduisant simplement les machines de A, la facture passe de ${fr(V.A.eur_mois)} à ${fr(V.A_opt.eur_mois)} € par mois.`),
  gap(100),
  zitou("Notre avis à ce stade", `Commencer par bien dimensionner A (−${red(V.A_opt.eur_an, V.A.eur_an)} % de coût, sans migration). Passer ensuite à B avec ses cinq pratiques, qui donnent le meilleur résultat : ${fr(V.B_go.eur_mois)} € par mois et ${fr(V.B_go.kg, 1)} kgCO2e par an. Sans la pratique G3, B coûte plus cher qu'une A bien réglée.`, "B"),
  gap(120),
  img(W("W02_demarche.png"), FULL, { keepNext: false }), caption("La séance 2 dans la démarche du projet"),
];

// ---------------------------------------------------------------- 2. méthode
const keyPrices = ["ec2_m6i_large", "ec2_t3_medium", "rds_m6i_large_maz", "fargate_arm_vcpu", "fargate_arm_gb", "aurora_acu", "lambda_arm_gbs",
  "alb_h", "alb_lcu", "nat_h", "dt_out", "cf_out_eu", "cf_https", "efs_std", "s3_std", "cw_ingest", "ipv4"];
const priceVal = (k) => PX.regions["eu-west-3"].prix[k] ?? PX.global[k];
const s2 = [
  H1("2. Méthode et sources"),
  P("Le même modèle calcule A et B (script modele_s2.py). Seules les ressources allumées diffèrent."),
  img(W("W03_methode.png"), FULL), caption("Chaîne de calcul du coût et des émissions"),
  H2("2.1 Prix"),
  P(`Les prix viennent de l'**AWS Price List API** (fichiers publics offers/v1.0), qui alimente aussi l'AWS Pricing Calculator. Ils ont été **extraits le ${R.prix_date} et gelés** dans Donnees/prix_aws.json (avec la référence SKU de chaque prix) pour quatre régions. Règles : tarif **à la demande**, en USD converti en euros au taux de ${fr(ZV.Z90, 2)} €/USD, **sans offre gratuite** (ni les 100 Go de sortie gratuits, ni le 1 To gratuit de CloudFront) pour ne favoriser aucune des deux architectures.`),
  tcaption("Principaux prix unitaires utilisés (Paris, eu-west-3, à la demande)"),
  table(["Clé", "Élément facturé", "Unité", "Prix (USD)"], keyPrices.map((k) => [{ t: k, color: C.B }, R && PX.meta[k].libelle, PX.meta[k].unite, { t: usd(priceVal(k)), bold: true, align: "right" }]),
    [2300, 4200, 1500, 1638], { size: 16 }),
  P("La fiche de saisie en annexe A permet de reproduire chaque ligne dans l'AWS Pricing Calculator.", { before: 80, run: { italics: true, color: C.ink2, size: 17 } }),
  H2("2.2 Émissions"),
  P("Faute de fiche méthode fournie, nous appliquons la méthode publique **Cloud Carbon Footprint (CCF)**, conçue pour estimer l'empreinte d'AWS à partir de l'usage. Les coefficients ont été relus dans les fichiers sources de CCF (registre K)."),
  tcaption("Formules appliquées à chaque ligne de consommation"),
  table(["Terme", "Formule", "Remarque"], [
    [{ t: "Calcul", bold: true }, "vCPU·h × (Wmin + u × (Wmax − Wmin))", "u = utilisation CPU issue de la simulation horaire ; W selon le processeur"],
    [{ t: "Mémoire", bold: true }, "Go·h × 0,000392 kWh", "A : règle CCF (surplus de 1,875 Go par vCPU m6i, rien pour les burstable). B : toute la mémoire, ce qui lui est défavorable"],
    [{ t: "Stockage", bold: true }, "To·h × 1,2 Wh (SSD) ou 0,65 Wh (HDD) × réplication", "réplication : EBS 2, Multi-AZ 2, EFS 3, S3 6, Aurora 6"],
    [{ t: "Réseau", bold: true }, "Go transférés × 0,001 kWh", "mêmes octets pour A et B"],
    [{ t: "Exploitation", bold: true }, "Σ kWh × PUE 1,135 × facteur régional", `Paris : ${fr(R.ef["eu-west-3"] * 1000)} gCO2e/kWh`],
    [{ t: "Fabrication", bold: true }, "empreinte de l'hôte × vCPU alloués / vCPU de l'hôte × h / 35 040 h", "4 ans. Instances burstable : deux bornes, vCPU entiers ou 20 %"],
  ], [1500, 4300, 3838], { size: 16 }),
  gap(),
  tcaption("Registre K : coefficients carbone gelés"),
  table(["ID", "Coefficient", "Valeur", "Unité"], R.registre_K.map((k) => [{ t: k.id, bold: true, color: C.B }, k.libelle,
    { t: typeof k.valeur === "number" ? fr(k.valeur, k.valeur < 0.001 ? 6 : k.valeur < 2 ? 3 : 2) : k.valeur, bold: true }, k.unite]), [700, 5600, 1900, 1438], { size: 16 }),
  P("Sources : documentation et code de Cloud Carbon Footprint, table publique ccf-coefficients. Taux de change : BCE, 19/11/2026. Voiture : API Impact CO2 (ADEME), consultée le 02/12/2026. CCF rapporte la fabrication à la plus grande taille de la même famille (8 vCPU pour t3). Nous utilisons les vCPU du serveur physique, plus proches de la réalité.", { before: 80, run: { italics: true, color: C.ink2, size: 17 } }),
  H2("2.3 Règles d'équité"),
  bullet("**Même charge** : profil horaire, saisonnalité et Black Friday de S1 ; même volume de données transférées (720 Go/mois)."),
  bullet("**Même niveau de service** : 2 zones, sauvegardes 30 jours, journaux consultables 90 jours (CloudWatch pour A, archive Glacier pour B)."),
  bullet("**Pas de bonus** : offre gratuite exclue des deux côtés, même temps CPU par requête sur ARM et sur x86."),
  bullet("**Diffusion** : tarif CloudFront Europe. Le tarif hors Europe pour les clients tunisiens fait l'objet d'un test (section 7)."),
  bullet("**Composants identiques comptés des deux côtés** (DNS, e-mails, NAT, IPv4, sauvegarde des médias) : ils ne changent pas l'écart mais donnent un total réaliste."),
];

// ---------------------------------------------------------------- 3. dimensionnement
const zrow = (z) => [{ t: z.id, bold: true, color: C.B }, z.libelle, { t: typeof z.valeur === "number" ? (z.unite === "ratio" ? fr(z.valeur * 100, z.valeur < 0.1 ? 1 : 0) + " %" : fr(z.valeur, Number.isInteger(z.valeur) ? 0 : z.valeur < 0.02 ? 3 : 2) + (z.unite ? " " + z.unite : "")) : z.valeur, bold: true }, z.justification];
const qrow = (arch) => R.lignes[arch].map((l, i) => [{ t: `${arch}${String(i + 1).padStart(2, "0")}`, bold: true, color: arch === "A" ? C.Adark : C.Bdark },
  l.composant, `${l.service} · ${l.item}`, { t: `${q(l.qte_an / 12)} ${l.unite}`, align: "right" }, { t: l.note || "", color: C.ink2 }]);
const s3 = [
  H1("3. Dimensionnement"),
  P(`Le dimensionnement part de la **capacité cible de ${fr(D.req_s_cible_arrondie)} req/s** fixée en S1. Avec ${fr(ZV.Z01, 2)} vCPU·s par requête et une utilisation visée de ${fr(ZV.Z04 * 100)} %, il faut **${fr(D.req_s_cible_arrondie * ZV.Z01 / ZV.Z04, 1)} vCPU** au pic : 2 VM m6i.large pour A (4 vCPU = 30 req/s) et jusqu'à 8 tâches de 0,5 vCPU pour B (4 vCPU = 30 req/s). Les deux ont la même capacité maximale. La différence se joue sur ce qui reste allumé le reste du temps.`),
  tcaption("Registre Z : hypothèses de dimensionnement"),
  table(["ID", "Hypothèse", "Valeur", "Justification"], R.registre_Z.map(zrow), [650, 2900, 1900, 4188], { size: 15 }),
  H2("3.1 Ce qui reste allumé"),
  img(W("W04_ressources_allumees.png"), FULL), caption("Ressources allumées en moyenne sur l'année (vCPU et mémoire)"),
  H2("3.2 La journée la plus chargée de l'année"),
  P("La simulation calcule, **heure par heure sur 12 mois**, le nombre de VM (A), de tâches Fargate et d'ACU Aurora (B) nécessaires pour tenir la charge avec 60 % d'utilisation au plus. Le jour du Black Friday est le pire cas :"),
  img(W("W05_journee_black_friday.png"), FULL), caption("Black Friday heure par heure : charge, capacité allumée de A et de B"),
  zitou("Le mot de Zitou", "Dans la simulation, A n'a jamais besoin d'une troisième VM. B passe à 3 tâches pendant une heure dans l'année et tourne le reste du temps à son minimum. La pratique G3 s'attaque à ce minimum.", "mint"),
  H2("3.3 Quantités consommées par architecture"),
  tcaption("Architecture A : quantités moyennes par mois"),
  table(["N°", "Composant", "Service · élément", "Quantité / mois", "Note"], qrow("A"), [600, 2500, 2500, 1900, 2138], { size: 15 }),
  gap(),
  tcaption("Architecture B : quantités moyennes par mois"),
  table(["N°", "Composant", "Service · élément", "Quantité / mois", "Note"], qrow("B"), [600, 2500, 2500, 1900, 2138], { size: 15 }),
];

// ---------------------------------------------------------------- 4. coûts
const crow = (arch) => R.lignes[arch].map((l, i) => [{ t: `${arch}${String(i + 1).padStart(2, "0")}`, bold: true, color: arch === "A" ? C.Adark : C.Bdark },
  l.composant + (l.identique ? " ⁼" : ""), l.item, { t: usd(l.prix_usd), align: "right" }, { t: fr(l.eur_an / 12, 2), bold: true, align: "right" }]);
const tot = (arch, t) => [{ t: "", fill: arch === "A" ? C.Asoft : C.Bsoft }, { t: "Total", bold: true, fill: arch === "A" ? C.Asoft : C.Bsoft }, { t: "", fill: arch === "A" ? C.Asoft : C.Bsoft },
  { t: "", fill: arch === "A" ? C.Asoft : C.Bsoft }, { t: `${fr(t.eur_mois, 2)} €`, bold: true, align: "right", fill: arch === "A" ? C.Asoft : C.Bsoft }];
const top = (arch, n) => [...R.lignes[arch]].sort((a, b) => b.eur_an - a.eur_an).slice(0, n);
const identA = R.lignes.A.filter((l) => l.identique).reduce((s, l) => s + l.eur_an, 0) / 12;
const s4 = [
  H1("4. Coûts"),
  P(`Coût mensuel moyen : **${fr(A.eur_mois)} € pour A** et **${fr(B.eur_mois)} € pour B** (${pct(T.ratio_eur - 1)}). Sur un an, l'écart atteint **${fr(A.eur_an - B.eur_an)} €**.`),
  img(W("W06_cout_par_famille.png"), FULL), caption("Coût mensuel par famille de composants"),
  H2("4.1 Où part l'argent ?"),
  bullet(`**A** : la base RDS Multi-AZ (${fr(top("A", 1)[0].eur_an / 12)} €/mois, dont la moitié pour un standby qui ne sert qu'en cas de panne) et les 2 VM web (${fr(R.lignes.A[0].eur_an / 12)} €/mois) font ${fr((top("A", 2).reduce((s, l) => s + l.eur_an, 0)) / A.eur_an * 100)} % de la facture.`),
  bullet(`**B** : Aurora Serverless v2 (${fr(R.lignes.B.find((l) => l.item === "ACU").eur_an / 12)} €/mois pour 2 ACU en moyenne) devient le premier poste. Le calcul web sur Fargate coûte ${fr((R.lignes.B[0].eur_an + R.lignes.B[1].eur_an) / 12)} €/mois.`),
  bullet(`**Commun** : ${fr(identA)} €/mois de composants identiques (NAT, IPv4, ALB, DNS, e-mails, ingestion des journaux, sauvegarde des médias). La passerelle NAT seule coûte ${fr(R.lignes.A.find((l) => l.composant === "Passerelle NAT").eur_an / 12)} €/mois.`),
  bullet(`**CloudFront** : 0,085 $/Go au tarif Europe, contre 0,09 $/Go en sortie directe.`),
  H2("4.2 Détail ligne par ligne"),
  P("⁼ = composant identique dans A et B. Les quantités sont celles de la section 3.3 ; le classeur refait chaque multiplication par formule.", { run: { size: 16, color: C.ink2, italics: true } }),
  tcaption("Coûts de l'architecture A (€ par mois)"),
  table(["N°", "Composant", "Élément", "Prix unitaire", "€ / mois"], [...crow("A"), tot("A", A)], [650, 3300, 2600, 1588, 1500], { size: 15 }),
  gap(),
  tcaption("Coûts de l'architecture B (€ par mois)"),
  table(["N°", "Composant", "Élément", "Prix unitaire", "€ / mois"], [...crow("B"), tot("B", B)], [650, 3300, 2600, 1588, 1500], { size: 15 }),
];

// ---------------------------------------------------------------- 5. émissions
const fam = R.familles;
const s5 = [
  H1("5. Émissions de CO2e"),
  P(`Émissions annuelles : **${fr(A.kg, 1)} kgCO2e pour A** et **${fr(B.kg, 1)} kgCO2e pour B** (${pct(T.ratio_kg - 1)}). L'écart est plus grand que pour le coût, car NAT, IPv4 et ALB pèsent dans les deux factures alors que nous ne leur attribuons pas d'énergie, faute de coefficient public.`),
  img(W("W07_co2_par_famille.png"), 480), caption("Émissions annuelles par famille de composants"),
  img(W("W08_co2_fabrication_vs_electricite.png"), 500), caption("Part de la fabrication et de l'électricité dans les émissions"),
  tcaption("Émissions annuelles par famille (kgCO2e)"),
  table(["Famille", "A · exploitation", "A · fabrication", "A · total", "B · total", "Écart"],
    [...fam.map((f) => { const a = A.par_famille[f], b = B.par_famille[f];
      return [f, { t: fr(a.kg_op, 2), align: "right" }, { t: fr(a.kg_emb, 2), align: "right" }, { t: fr(a.kg, 2), bold: true, align: "right" }, { t: fr(b.kg, 2), bold: true, align: "right" }, { t: fr(b.kg - a.kg, 2), align: "right", color: C.deep }]; }),
    [{ t: "Total", bold: true, fill: C.mint }, { t: fr(A.kg_op, 1), bold: true, align: "right", fill: C.mint }, { t: fr(A.kg_emb, 1), bold: true, align: "right", fill: C.mint },
      { t: fr(A.kg, 1), bold: true, align: "right", fill: C.mint }, { t: fr(B.kg, 1), bold: true, align: "right", fill: C.mint }, { t: fr(B.kg - A.kg, 1), bold: true, align: "right", fill: C.mint }]],
    [2600, 1450, 1450, 1350, 1350, 1438], { size: 16 }),
  H2("5.1 Comment lire ces chiffres"),
  bullet(`**Des valeurs faibles en absolu** : l'électricité française est peu carbonée (${fr(R.ef["eu-west-3"] * 1000)} g/kWh). La même A émettrait ${fr(reg["eu-central-1"].A.kg)} kg à Francfort (section 7).`),
  bullet("**Vue « location-based »** : nous prenons l'intensité du réseau électrique. L'outil d'AWS affiche les vues market-based et location-based (depuis juin 2025) et le scope 3 (depuis octobre 2025), mais il faut un compte actif. CCF retient 74 g/kWh pour Paris. RTE donne 19,6 g/kWh d'émissions directes pour la production française en 2025 : le test figure en section 7."),
  bullet("**Hors périmètre (identique pour A et B, voir S1)** : terminaux des clients et réseau Internet."),
  zitou("Le mot de Zitou", `Sur les ${fr(A.kg, 1)} kg de A, ${fr(A.kg_emb, 1)} kg viennent de la fabrication. Éteindre une VM inutile libère une part de serveur, et c'est là que se trouve l'essentiel du gain.`, "A"),
];

// ---------------------------------------------------------------- 6. tableau comparatif
const row = (lab, a, b, dec, unit = "", o = {}) => [{ t: lab, bold: !o.sub, color: o.sub ? C.ink2 : C.ink }, { t: `${fr(a, dec)}${unit}`, align: "right", fill: C.Asoft },
  { t: `${fr(b, dec)}${unit}`, align: "right", fill: C.Bsoft }, { t: `${fr(b - a, dec)}${unit}`, align: "right" }, { t: pct(b / a - 1), bold: true, align: "right", color: C.deep }];
const s6 = [
  H1("6. Tableau comparatif complet"),
  P("Toutes les grandeurs portent sur le même périmètre et sont rapportées aux unités fonctionnelles de S1 : 1 000 sessions servies et 1 commande."),
  tcaption("Tableau comparatif A / B, Paris, à la demande, 12 mois (année de référence 2027)"),
  table(["Indicateur", "A · IaaS", "B · cloud-native", "Écart B − A", "B vs A"], [
    row("Coût mensuel moyen", A.eur_mois, B.eur_mois, 0, " €"),
    row("Coût annuel", A.eur_an, B.eur_an, 0, " €"),
    row("Coût annuel en dollars (facture AWS)", A.usd_an, B.usd_an, 0, " $", { sub: true }),
    row("Émissions annuelles", A.kg, B.kg, 1, " kg"),
    row("dont électricité (exploitation)", A.kg_op, B.kg_op, 1, " kg", { sub: true }),
    row("dont fabrication des serveurs", A.kg_emb, B.kg_emb, 1, " kg", { sub: true }),
    row("Énergie consommée (centre de données)", A.kwh_dc, B.kwh_dc, 0, " kWh"),
    row("Coût pour 1 000 sessions", A.eur_1000s, B.eur_1000s, 2, " €"),
    row("CO2e pour 1 000 sessions", A.g_1000s, B.g_1000s, 1, " g"),
    row("Coût par commande", A.eur_cmd, B.eur_cmd, 3, " €"),
    row("CO2e par commande", A.g_cmd, B.g_cmd, 2, " g"),
    row("Part du chiffre d'affaires", A.part_ca * 100, B.part_ca * 100, 2, " %"),
    row("Équivalent voiture thermique / an", A.km_voiture, B.km_voiture, 0, " km"),
    row("vCPU allumés en moyenne", RS.A_vcpu, RS.B_vcpu, 1, ""),
  ], [3300, 1600, 1700, 1600, 1438], { size: 17 }),
  gap(80),
  img(W("W09_tableau_de_bord.png"), FULL, { keepNext: false }), caption("Tableau de bord comparatif"),
  H2("6.1 A optimisée, B et les pratiques"),
  P(`A, telle que dessinée en S1, est généreuse pour 0,84 req/s en moyenne. A optimisée garde la même architecture avec 2 t3.medium, une db.t4g.medium Multi-AZ et les tâches du worker en cron. Son empreinte dépend de la part de serveur imputée à une machine burstable, d'où la fourchette.`),
  img(X4, FULL), caption("Coût et CO2e des cinq variantes"),
  tcaption("Coût et émissions par famille de composants (par an)"),
  table(["Famille", "A · €", "B · €", "A · kgCO2e", "B · kgCO2e"], [...fam.map((f) => [f,
    { t: fr(A.par_famille[f].eur_an), align: "right", fill: C.Asoft }, { t: fr(B.par_famille[f].eur_an), align: "right", fill: C.Bsoft },
    { t: fr(A.par_famille[f].kg, 2), align: "right", fill: C.Asoft }, { t: fr(B.par_famille[f].kg, 2), align: "right", fill: C.Bsoft }]),
    [{ t: "Total", bold: true }, { t: fr(A.eur_an), bold: true, align: "right" }, { t: fr(B.eur_an), bold: true, align: "right" }, { t: fr(A.kg, 1), bold: true, align: "right" }, { t: fr(B.kg, 1), bold: true, align: "right" }]],
    [3038, 1650, 1650, 1650, 1650], { size: 17 }),
];

// ---------------------------------------------------------------- 7. sensibilité
const s7 = [
  H1("7. Analyse de sensibilité"),
  P(`Chaque test relance le modèle en changeant un seul paramètre. Nous comparons B à deux références : A, puis A optimisée. Face à A, B reste devant dans les ${tests.length} tests. Face à A optimisée, B est plus chère dans ${tests.filter((t) => t.ratioO_eur > 1).length} tests sur ${tests.length}.`),
  H2("7.1 Changer de région"),
  img(W("W10_regions.png"), FULL), caption("Émissions annuelles de A et B selon la région AWS"),
  P(`L'intensité de l'électricité varie de 1 à ${fr(R.ef["eu-central-1"] / R.ef["eu-north-1"])} entre Stockholm et Francfort, mais la part de fabrication reste la même. Stockholm réduirait les émissions de B de ${red(reg["eu-north-1"].B.kg, reg["eu-west-3"].B.kg)} % en éloignant le site des clients tunisiens. Nous gardons Paris.`),
  H2("7.2 Changer de trafic"),
  img(W("W12_trafic.png"), FULL), caption("Coût et CO2e pour 1 000 sessions selon le trafic (plafonds levés)"),
  P("A optimisée reste la moins chère à tous les volumes testés, et B garde l'empreinte la plus basse tant que les vCPU burstable sont comptés en entier."),
  H2("7.3 Tous les tests"),
  img(W("W11_sensibilite.png"), FULL), caption("Coût et CO2e de B rapportés à A et à A optimisée"),
  tcaption("Résultats des tests (par an)"),
  table(["Test", "A €", "A opt. €", "B €", "A kg", "A opt. kg", "B kg"], [
    [{ t: "Cas de base", bold: true }, fr(V.A.eur_an), fr(V.A_opt.eur_an), fr(V.B.eur_an), fr(V.A.kg, 1), fr(V.A_opt.kg, 1), fr(V.B.kg, 1)],
    ...tests.map((t) => [t.test, fr(t.A_eur), fr(t.O_eur), fr(t.B_eur), fr(t.A_kg, 1), fr(t.O_kg, 1), fr(t.B_kg, 1)])],
    [4238, 900, 900, 900, 900, 900, 900], { size: 16 }),
  gap(),
  zitou("À retenir", `Le résultat le plus fragile est l'empreinte d'A optimisée : ${fr(V.A_opt_burst.kg, 1)} ou ${fr(V.A_opt.kg, 1)} kg selon l'imputation, pour ${fr(V.B.kg, 1)} kg avec B. Nous affichons donc une fourchette.`, "mint"),
];

// ---------------------------------------------------------------- 8. GreenOps
const gs = G.slice(1);
const s8 = [
  H1("8. Cinq pratiques GreenOps chiffrées"),
  P("Les pratiques sont appliquées à B l'une après l'autre, chaque gain étant mesuré après les précédents. La colonne « Si appliquée à A » donne l'effet isolé sur A."),
  img(W("W13_greenops_cascade.png"), FULL), caption("Effet cumulé des pratiques GreenOps sur B"),
  tcaption("Les 5 pratiques GreenOps : gains annuels"),
  table(["ID", "Pratique et mise en œuvre", "Gain B €/an", "Gain B kgCO2e/an", "Si appliquée à A", "Effort"],
    gs.map((g) => [{ t: g.id, bold: true, color: C.B }, `**${g.nom}** : ${g.desc}`, { t: Math.abs(g.d_eur) < 0.5 ? "—" : fr(-g.d_eur), bold: true, align: "right" }, { t: Math.abs(g.d_kg) < 0.005 ? "—" : fr(-g.d_kg, 2), bold: true, align: "right" },
      { t: Math.abs(g.A_d_eur) >= 0.5 ? `${fr(-g.A_d_eur)} € · ${fr(-g.A_d_kg, 2)} kg` : "—", align: "right", color: C.ink2 }, g.effort]),
    [600, 4300, 1050, 1250, 1500, 938], { size: 15 }),
  gap(),
  tcaption("Hypothèses et risques de chaque pratique"),
  table(["ID", "Hypothèse chiffrée", "Risque et garde-fou"], gs.map((g) => [{ t: g.id, bold: true, color: C.B }, g.hyp, g.risque]), [600, 4700, 4338], { size: 15 }),
  gap(),
  zitou("Le mot de Zitou", `G3 rapporte à lui seul ${fr(-gs.find((g) => g.id === "G3").d_kg, 1)} kg sur ${fr(G0.kg - Gf.kg, 1)} kg gagnés. B tourne à son minimum presque toute l'année : baisser ce minimum rapporte plus qu'alléger la charge. G1 et G2 allègent aussi les téléphones et le réseau des clients, hors de notre périmètre.`, "B"),
];

// ---------------------------------------------------------------- 9. recommandation
const s9 = [
  gap(200), H1n("9. Recommandation et limites"),
  H2("9.1 Recommandation"), (numReset(), gap(0)),
  num(`**Tout de suite** : réduire les machines de A. La facture passe de ${fr(V.A.eur_mois)} à ${fr(V.A_opt.eur_mois)} € par mois, sans migration.`),
  num(`**Ensuite** : migrer vers B avec les cinq pratiques, G3 comprise. Résultat : ${fr(V.B_go.eur_mois)} € par mois et ${fr(V.B_go.kg, 1)} kgCO2e par an, contre ${fr(V.A_opt_go.eur_mois)} € et ${fr(V.A_opt_go_burst.kg, 1)} à ${fr(V.A_opt_go.kg, 1)} kg pour A optimisée avec les mêmes pratiques.`),
  num(`**À ne pas faire** : migrer vers B sans G3. B coûterait ${fr((V.B.eur_an / V.A_opt.eur_an - 1) * 100)} % de plus qu'A optimisée.`),
  num("**Avant la mise en production** : un test de charge à 20 req/s (p95 sous 500 ms) avec les petites tâches de G3."),
  num(`**Plus tard** : un engagement d'un an, une fois le minimum stabilisé (−${fr(R.savings_plans_B * 100)} % sur B avec les remises supposées).`),
  H2("9.2 Limites"),
  bullet(`L'écart final de coût entre B et A optimisée avec pratiques est de ${red(V.B_go.eur_an, V.A_opt_go.eur_an)} %. Il est trop faible pour justifier seul une migration.`),
  bullet("Le temps CPU par requête (0,08 vCPU·s) n'est pas mesuré. Le trafic, la conversion, la charge de fond et le pic ×3 sont des hypothèses d'équipe."),
  bullet("Les coefficients CCF sont des moyennes. Les services Fargate et Aurora Serverless sont convertis en vCPU. NAT et ALB n'ont pas d'énergie attribuée."),
  bullet("Une base db.t4g.medium est petite pour de la production. A optimisée est un point de comparaison."),
  bullet("Le coût humain de la migration et la dépendance à AWS ne sont pas chiffrés. Ils jouent plutôt contre B."),
  H2("9.3 Questions pour la revue croisée"), (numReset(), gap(0)),
  num("Deux tâches de 0,5 vCPU et 2 ACU suffisent-elles à une boutique PrestaShop ?"),
  num("Quelle part d'un serveur faut-il imputer à une machine burstable ?"),
  num("Une PME de 12 personnes peut-elle appliquer ces cinq pratiques ?"),
];

// ---------------------------------------------------------------- annexes
const fiche = (arch) => {
  const m = {};
  R.lignes[arch].forEach((l) => { (m[l.service] = m[l.service] || []).push(`${l.item} : ${q(l.qte_an / 12)} ${l.unite}/mois`); });
  return Object.entries(m).map(([s, it]) => [{ t: s, bold: true }, it.join(" ; ")]);
};
const annexe = [
  H1("Annexe A. Fiche de saisie AWS Pricing Calculator"),
  P("Pour reproduire l'estimation sur **calculator.aws** : région Europe (Paris), tarif à la demande, une ligne par service avec les quantités mensuelles ci-dessous. Nous n'avons pas refait la saisie dans le calculateur. Le total devrait être proche du nôtre, à l'offre gratuite et aux arrondis près."),
  tcaption(`Saisie pour l'architecture A (total attendu ≈ ${fr(A.usd_an / 12)} $/mois)`),
  table(["Service", "Paramètres mensuels"], fiche("A"), [2200, 7438], { size: 15 }),
  gap(),
  tcaption(`Saisie pour l'architecture B (total attendu ≈ ${fr(B.usd_an / 12)} $/mois)`),
  table(["Service", "Paramètres mensuels"], fiche("B"), [2200, 7438], { size: 15 }),
  H1("Annexe B. Glossaire et fichiers"),
  tcaption("Glossaire des termes introduits en S2"),
  table(["Terme", "Définition"], [
    ["ACU", "Aurora Capacity Unit : environ 2 Go de mémoire et la puissance de calcul associée ; Aurora Serverless v2 facture à l'ACU·heure."],
    ["LCU", "Load Balancer Capacity Unit : unité de facturation de l'ALB (connexions, octets traités, règles)."],
    ["vCPU·h", "Un processeur virtuel allumé pendant une heure, qu'il travaille ou non."],
    ["PUE", "Power Usage Effectiveness : énergie totale du centre de données / énergie des serveurs (1,135 pour AWS selon CCF)."],
    ["Scope 3 / fabrication", "Émissions dues à la fabrication du matériel, réparties sur sa durée de vie (4 ans)."],
    ["Location-based / market-based", "Mix électrique réel du réseau / mix après achats d'électricité verte. Nous utilisons le premier."],
    ["Plancher", "Capacité minimale toujours allumée (2 tâches et 2 ACU pour B, tout le parc pour A)."],
    ["Savings Plans", "Engagement de dépense horaire sur 1 ou 3 ans contre une remise sur le calcul."],
  ], [2400, 7238], { size: 16 }),
  gap(),
  tcaption("Fichiers livrés pour la séance 2"),
  table(["Fichier", "Contenu"], [
    ["S2_Rendu_GreenCloud_v1.1.docx / .pdf", "Ce rapport (v1.0 : S2_Rendu_GreenCloud)"],
    ["Visuels_v1.1/W01 … W13", "Infographies et graphiques du rapport"],
    ["Donnees/GreenCloud_Modele.xlsx", "Onglets S2 : Dimensionnement A/B, Prix AWS, Coefficients CO2e, Coûts, Émissions, Comparatif (formules), GreenOps, Sensibilité"],
    ["Donnees/prix_aws.json", "Prix AWS gelés (4 régions, SKU et descriptions officielles)"],
    ["Donnees/resultats_s2.json", "Résultats complets du modèle (source unique du rapport et des visuels)"],
    ["_tools/modele_s2.py", "Simulation, coût, CO2e, GreenOps, sensibilité"],
  ], [3600, 6038], { size: 16 }),
];

// ---------------------------------------------------------------- document
const doc = new Document({
  creator: "Équipe Green Cloud", title: "Green Cloud — Séance 2", description: "Dimensionnement, coût, CO2e, GreenOps",
  features: { updateFields: true }, styles: STYLES, numbering: NUMBERING,
  sections: [
    { properties: portrait, children: cover },
    { properties: portrait, headers: { default: header("Séance 2 · Dimensionnement, coût, CO2e") }, footers: { default: footer() },
      children: [...toc, ...s1, ...s2, ...s3, ...s4, ...s5, ...s6, ...s7, ...s8, ...s9, ...annexe] },
  ],
});
const out = path.join(S2, "S2_Rendu_GreenCloud_v1.1.docx");
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("écrit", out); });
