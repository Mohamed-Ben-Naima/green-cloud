// Séance 4 : fiche de synthèse d'une page. Données : resultats_s2.json (v1.1) + revue_s3.json.
const K = require("./docx_kit.js");
const { fs, path, ROOT, C, HEAD, fr, P, num, numReset, img, table, zitou, gap, footer } = K;
const { Document, Packer, Paragraph, TextRun } = K.docx;
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "resultats_s2.json"), "utf8"));
const RV = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "revue_s3.json"), "utf8"));
const V = R.variantes, T = R.totaux;
const red = (b, a) => fr((1 - b / a) * 100);
const gc = (v) => fr(v.kg / T.A.kg * T.A.g_cmd, 2);
const DECK = "https://claude.ai/artifact/2nffrTD3QQBNdCecFTUTjS";
const row = (lab, v, lo, o = {}) => [{ t: lab, bold: true, ...o }, { t: fr(v.eur_mois), ...o }, { t: lo ? `${fr(lo.kg, 1)} à ${fr(v.kg, 1)}` : fr(v.kg, 1), ...o }, { t: lo ? `${gc(lo)} à ${gc(v)}` : gc(v), ...o }];

const body = [
  new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: "GREEN CLOUD · SÉANCE 4 · FICHE DE SYNTHÈSE", bold: true, size: 17, color: C.B, font: HEAD })] }),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: "D'abord bien dimensionner, ensuite migrer", bold: true, size: 36, color: C.deep, font: HEAD })] }),
  P(`Quelle architecture AWS sert la boutique Dar Zitouna (120 000 sessions par mois, pic à 9,5 fois la moyenne) au moindre coût et au moindre CO2e ? Simulation horaire sur 12 mois, prix publics AWS à Paris, méthode Cloud Carbon Footprint avec la fabrication des serveurs. Modèle v${R.version}.`, { run: { size: 17 } }),
  table(["Variante", "€ / mois", "kgCO2e / an", "g / commande"], [
    row("A, telle que dessinée en S1", V.A), row("A optimisée", V.A_opt, V.A_opt_burst), row("A optimisée + pratiques G1, G2, G4", V.A_opt_go, V.A_opt_go_burst), row("B", V.B),
    row("B + pratiques G1 à G5", V.B_go, null, { fill: C.mint })], [4338, 1500, 2000, 1800], { size: 17 }),
  P("Fourchettes : selon qu'on impute à une machine burstable 20 % ou 100 % de ses vCPU.", { before: 60, run: { size: 15, color: C.ink2 } }),
  img(path.join(ROOT, "S3_Revue_Croisee", "Visuels", "X04_variantes.png"), 600, { keepNext: false }),
  (numReset(), gap(0)),
  num(`Le minimum allumé décide de presque tout : A garde ${fr(R.ressources.A_vcpu)} vCPU en marche, B ${fr(R.ressources.B_vcpu, 1)} en moyenne. Le jour du Black Friday, A utilise ${fr(R.bf_util_A * 100)} % de sa capacité.`),
  num(`La fabrication des serveurs fait ${fr(T.A.kg_emb / T.A.kg * 100)} % des émissions de A, avec une électricité à ${fr(R.ef["eu-west-3"] * 1000)} g/kWh.`),
  num(`Réduire les machines de A fait baisser la facture de ${red(V.A_opt.eur_an, V.A.eur_an)} %. À côté, B sans pratiques coûte ${fr((V.B.eur_an / V.A_opt.eur_an - 1) * 100)} % de plus.`),
  gap(40),
  zitou("Recommandation", `1. Dimensionner A au plus juste. 2. Migrer vers B avec ses cinq pratiques, après un test de charge à 20 req/s : ${fr(V.B_go.eur_mois)} € par mois et ${fr(V.B_go.kg, 1)} kg par an. L'avance sur A optimisée avec pratiques est de ${red(V.B_go.eur_an, V.A_opt_go.eur_an)} % sur le coût et d'au moins ${red(V.B_go.kg, V.A_opt_go_burst.kg)} % sur le CO2e.`, "B"),
  gap(60),
  P(`${RV.remarques.length} remarques traitées en S3, ${R.sensibilite.tests.length} tests de sensibilité. Limites : aucune mesure sur un site réel, coefficients moyens, migration et dépendance à AWS non chiffrées.`, { run: { size: 16, color: C.ink2 } }),
  P(`Présentation : ${DECK} · Calculs : GreenCloud_Modele.xlsx · Ben Naima, Asseli, Brahem, Chouaibi`, { run: { size: 15, color: C.muted } }),
];
const doc = new Document({ creator: "Équipe Green Cloud", title: "Green Cloud, fiche de synthèse S4", styles: K.STYLES, numbering: K.NUMBERING,
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 800, bottom: 800, left: 1134, right: 1134, header: 400, footer: 400 } } }, footers: { default: footer() }, children: body }] });
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(path.join(ROOT, "S4_Presentation", "S4_Fiche_synthese.docx"), b); console.log("S4 écrit"); });
