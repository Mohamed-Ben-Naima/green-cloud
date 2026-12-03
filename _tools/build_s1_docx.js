// Rendu Séance 1 — Word (.docx), français. Toutes les valeurs viennent de Donnees/hypotheses.json.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, HeadingLevel, PageOrientation, Header, Footer, PageNumber, TableOfContents,
  LevelFormat, PageBreak, VerticalAlign, TabStopType,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const S1 = path.join(ROOT, "S1_Application_Architectures");
const J = JSON.parse(fs.readFileSync(path.join(ROOT, "Donnees", "hypotheses.json"), "utf8"));
const HV = Object.fromEntries(J.hypotheses.map((h) => [h.id, h.valeur]));
const HL = Object.fromEntries(J.hypotheses.map((h) => [h.id, h]));
const D = J.derive;

const fr = (x, d = 0) => Number(x).toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
const C = { ink: "16302B", ink2: "4A5D57", muted: "7C8B86", line: "DCE3DF", deep: "0E4D45", leaf: "2BB673", mint: "E6F4EF",
  sand: "F6EFE4", A: "D9653B", Asoft: "FBE9E1", Adark: "9E3F1C", B: "0A8A9E", Bsoft: "DFF2F5", Bdark: "065E6C", gold: "E9B949", olive: "6E7F2E" };
const BODY = "Segoe UI", HEAD = "Bahnschrift";

// ---------------------------------------------------------------- helpers
function runs(text, base = {}) {
  // **gras**  et  __couleur sarcelle__
  const out = [];
  const re = /(\*\*[^*]+\*\*|__[^_]+__)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else out.push(new TextRun({ text: t.slice(2, -2), bold: true, color: C.B, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (text, o = {}) => new Paragraph({ children: runs(text, o.run || {}), spacing: { after: o.after ?? 120, before: o.before ?? 0, line: 288 }, alignment: o.align, keepNext: o.keepNext });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)], pageBreakBefore: true });
const H1n = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const bullet = (t, lvl = 0) => new Paragraph({ numbering: { reference: "bul", level: lvl }, children: runs(t), spacing: { after: 60, line: 276 } });
const num = (t) => new Paragraph({ numbering: { reference: "num", level: 0 }, children: runs(t), spacing: { after: 60, line: 276 } });

function img(file, widthPx, o = {}) {
  const buf = fs.readFileSync(file);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  return new Paragraph({
    alignment: AlignmentType.CENTER, keepNext: o.keepNext ?? true, spacing: { before: o.before ?? 60, after: o.after ?? 60 },
    children: [new ImageRun({ type: "png", data: buf, transformation: { width: widthPx, height: Math.round((widthPx * h) / w) },
      altText: { title: path.basename(file), description: o.alt || path.basename(file), name: path.basename(file) } })],
  });
}
let figN = 0;
const caption = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 220 },
  children: [new TextRun({ text: `Figure ${++figN} — `, bold: true, size: 17, color: C.B, font: BODY }), new TextRun({ text: t, italics: true, size: 17, color: C.ink2, font: BODY })] });
let tabN = 0;
const tcaption = (t) => new Paragraph({ keepNext: true, spacing: { before: 120, after: 80 },
  children: [new TextRun({ text: `Tableau ${++tabN} — `, bold: true, size: 17, color: C.B }), new TextRun({ text: t, italics: true, size: 17, color: C.ink2 })] });

const NB = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const thin = (c = C.line) => ({ style: BorderStyle.SINGLE, size: 4, color: c });

function table(headers, rows, widths, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const head = headers ? [new TableRow({ tableHeader: true, children: headers.map((h, i) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: o.headFill || C.deep, color: "auto" },
    margins: { top: 70, bottom: 70, left: 100, right: 100 }, verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({ children: [new TextRun({ text: h, bold: true, color: "FFFFFF", size: 17, font: BODY })] })] })) })] : [];
  const body = rows.map((r, ri) => new TableRow({ cantSplit: true, children: r.map((cell, i) => {
    const spec = typeof cell === "object" && cell !== null && !Array.isArray(cell) ? cell : { t: cell };
    const fill = spec.fill || (o.zebra !== false && ri % 2 === 1 ? "F7FAF8" : "FFFFFF");
    const lines = String(spec.t ?? "").split("\n");
    return new TableCell({ width: { size: widths[i], type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill, color: "auto" },
      margins: { top: 60, bottom: 60, left: 100, right: 100 }, verticalAlign: VerticalAlign.CENTER,
      children: lines.map((ln) => new Paragraph({ alignment: spec.align, spacing: { after: 0, line: 264 },
        children: runs(ln, { size: o.size || 17, color: spec.color, bold: spec.bold }) })) });
  }) }));
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: [...head, ...body],
    borders: { top: thin(), bottom: thin(), left: NB, right: NB, insideHorizontal: thin(), insideVertical: NB } });
}

// encadré « Le mot de Zitou »
const ZIMG = fs.readFileSync(path.join(S1, "Visuels", "zitou.png"));
function zitou(title, text, tone = "mint", W = 9638) {
  const fill = tone === "A" ? C.Asoft : tone === "B" ? C.Bsoft : C.mint;
  const bar = tone === "A" ? C.A : tone === "B" ? C.B : C.leaf;
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [1300, W - 1300],
    borders: { top: NB, bottom: NB, left: { style: BorderStyle.SINGLE, size: 24, color: bar }, right: NB, insideHorizontal: NB, insideVertical: NB },
    rows: [new TableRow({ cantSplit: true, children: [
      new TableCell({ width: { size: 1300, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill, color: "auto" }, verticalAlign: VerticalAlign.CENTER,
        margins: { top: 80, bottom: 80, left: 120, right: 60 },
        children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: ZIMG, transformation: { width: 62, height: 54 },
          altText: { title: "Zitou", description: "Mascotte Zitou", name: "zitou" } })] })] }),
      new TableCell({ width: { size: W - 1300, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill, color: "auto" }, verticalAlign: VerticalAlign.CENTER,
        margins: { top: 100, bottom: 100, left: 120, right: 160 },
        children: [new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: title, bold: true, font: HEAD, size: 21, color: C.deep })] }),
          new Paragraph({ spacing: { after: 0, line: 276 }, children: runs(text, { size: 18 }) })] }),
    ] })] });
}
const gap = (n = 120) => new Paragraph({ spacing: { after: n }, children: [] });

// cartes « chiffres clés » (2 × N)
function cards(items, W = 9638, cols = 2) {
  const cw = Math.floor(W / cols);
  const rows = [];
  for (let i = 0; i < items.length; i += cols) {
    rows.push(new TableRow({ cantSplit: true, children: items.slice(i, i + cols).map((it) => new TableCell({
      width: { size: cw, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: it.fill || "FFFFFF", color: "auto" },
      margins: { top: 140, bottom: 140, left: 180, right: 180 },
      borders: { top: { style: BorderStyle.SINGLE, size: 24, color: it.bar }, bottom: thin(), left: thin(), right: thin() },
      children: [
        new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: it.k, bold: true, size: 15, color: it.bar, font: BODY, allCaps: true })] }),
        new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: it.v, bold: true, size: 26, font: HEAD, color: C.ink })] }),
        ...it.d.map((t) => new Paragraph({ spacing: { after: 30, line: 264 }, children: runs(t, { size: 17, color: C.ink2 }) })),
      ] })) }));
  }
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: Array(cols).fill(cw), rows,
    borders: { top: NB, bottom: NB, left: NB, right: NB, insideHorizontal: { style: BorderStyle.SINGLE, size: 48, color: "FFFFFF" }, insideVertical: { style: BorderStyle.SINGLE, size: 48, color: "FFFFFF" } } });
}

// ---------------------------------------------------------------- en-têtes / pieds
const header = (t) => new Header({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: 9638 }],
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: C.line, space: 4 } },
  children: [new TextRun({ text: "Green Cloud", bold: true, color: C.deep, font: HEAD, size: 17 }), new TextRun({ text: "  ·  Projet 1 · Développement durable", color: C.muted, size: 16 }),
    new TextRun({ text: `\t${t}`, color: C.B, bold: true, size: 16 })] })] });
const headerL = (t) => new Header({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: 14570 }],
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: C.line, space: 4 } },
  children: [new TextRun({ text: "Green Cloud", bold: true, color: C.deep, font: HEAD, size: 17 }), new TextRun({ text: "  ·  Projet 1 · Développement durable", color: C.muted, size: 16 }),
    new TextRun({ text: `\t${t}`, color: C.B, bold: true, size: 16 })] })] });
const footer = () => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ text: "Ben Naima · Asseli · Brahem · Chouaibi   —   page ", color: C.muted, size: 15 }),
    new TextRun({ children: [PageNumber.CURRENT], color: C.muted, size: 15 }), new TextRun({ text: " / ", color: C.muted, size: 15 }),
    new TextRun({ children: [PageNumber.TOTAL_PAGES], color: C.muted, size: 15 })] })] });

const portrait = { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134, header: 567, footer: 567 } } };
const landscape = { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1000, bottom: 900, left: 1134, right: 1134, header: 500, footer: 500 } } };
const V = (n) => path.join(S1, "Visuels", n);
const SCH = (n) => path.join(S1, "Schemas", n);
const FULL = 642, FULL_L = 971;

// ---------------------------------------------------------------- contenu
const h = (id) => HL[id];
const hv = (id) => {
  const x = HV[id];
  if (typeof x !== "number") return x;
  if (id === "P01") return fr(x, 2);
  if (h(id).unite === "ratio") return x < 1 && x > 0.5 && id === "S01" ? fr(x * 100, 1) + " %" : fr(x * 100, x < 0.1 ? 1 : 0) + " %";
  return fr(x, Number.isInteger(x) ? 0 : (x < 10 ? 1 : 0));
};
const regRows = (ids) => ids.map((id) => [{ t: id, bold: true, color: C.B }, h(id).libelle, { t: hv(id) + (h(id).unite && h(id).unite !== "ratio" ? " " + h(id).unite : ""), bold: true }, h(id).justification]);
const REGW = [700, 3000, 1700, 4238];

const util = 100 * D.req_s_moy / D.req_s_cible_arrondie;

const cover = [
  img(V("V01_couverture.png"), FULL, { keepNext: false, before: 0 }),
  gap(120),
  table(null, [
    [{ t: "Module", bold: true, color: C.muted }, "Développement durable — Green IT / GreenOps"],
    [{ t: "Projet", bold: true, color: C.muted }, "Projet 1 · Green Cloud : comparer deux architectures"],
    [{ t: "Séance", bold: true, color: C.muted }, "**Séance 1** — définition de l'application et de la charge ; schémas des deux architectures"],
    [{ t: "Rendu attendu", bold: true, color: C.muted }, "Deux schémas et hypothèses de charge validés"],
    [{ t: "Équipe", bold: true, color: C.muted }, "Mohamed Ben Naima · Mohamed Ali Asseli · AbdelAziz Brahem · Iheb Chouaibi"],
    [{ t: "Date", bold: true, color: C.muted }, "19 novembre 2026"],
  ], [2200, 7438], { zebra: false, size: 19 }),
];

const toc = [
  new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: "Sommaire", font: HEAD, bold: true, size: 40, color: C.deep })] }),
  new TableOfContents("Sommaire", { hyperlink: true, headingStyleRange: "1-2" }),
  gap(300),
  zitou("Comment lire ce rendu ?", "Chaque hypothèse porte un **identifiant** (H = activité, D = données, T = traitements, S = service, P = pic). Le même identifiant est utilisé dans le tableur **GreenCloud_Modele.xlsx** : modifier une valeur là-bas recalcule toute la charge dérivée, et la séance 2 s'appuiera dessus pour le coût et le CO2e."),
];

const s1 = [
  H1("1. L'essentiel en une page"),
  P("Cette première séance fixe **le terrain de jeu** de la comparaison : une application, une charge et deux architectures dessinées avec le même niveau de détail. Rien n'est encore chiffré en euros ni en CO2e : c'est l'objet de la séance 2."),
  gap(60),
  cards([
    { k: "L'application", v: "Dar Zitouna", bar: C.deep, d: ["PME tunisienne d'épicerie fine et d'artisanat, **boutique PHP / MySQL** avec back-office.", `${fr(HV.D01)} produits · ${fr(HV.H10)} comptes clients.`] },
    { k: "La charge (identique A / B)", v: `${fr(HV.H01)} sessions/mois`, bar: C.leaf, d: [`${fr(D.req_dyn_mois)} requêtes dynamiques et ${fr(D.commandes_mois)} commandes par mois.`, `Pic Black Friday **${fr(D.req_s_pic_black_friday, 1)} req/s** → capacité cible **${D.req_s_cible_arrondie} req/s**.`] },
    { k: "Architecture A", v: "IaaS classique", bar: C.A, fill: "FFFBF9", d: ["VM EC2 x86 en Auto Scaling (min 2), RDS MySQL Multi-AZ, EFS, worker EC2.", "Capacité fixe, allumée 24/7, statiques servis par les VM."] },
    { k: "Architecture B", v: "Cloud-native sobre", bar: C.B, fill: "F7FCFD", d: ["CloudFront + S3, conteneurs Fargate ARM (2 → 8), Aurora Serverless v2, Lambda à l'événement.", "Capacité qui suit la demande."] },
  ]),
  gap(160),
  H3("Ce que nous demandons de valider aujourd'hui"),
  num("Le **profil de l'application** et son périmètre fonctionnel (9 briques, section 3)."),
  num(`Les **hypothèses de charge** : volumétrie, profil horaire, saisonnalité et pic (section 4, ${J.hypotheses.length} hypothèses identifiées).`),
  num("Les **règles d'équité** de la comparaison : même région, même disponibilité, mêmes rétentions (section 5)."),
  num("Les **deux schémas d'architecture** et leurs composants (sections 6 et 7)."),
  gap(100),
  zitou("Le chiffre qui résume tout", `En moyenne, l'application ne demande que **${fr(D.req_s_moy, 2)} req/s**, mais il faut tenir **${D.req_s_cible_arrondie} req/s** les soirs de pic. Une capacité fixe tourne donc à **${fr(util, 0)} %** de charge en moyenne. Toute la comparaison A/B se joue sur la façon de gérer cet écart de **×${fr(D.ratio_pic_moyenne, 1)}**.`, "A"),
];

const s2 = [
  H1("2. Contexte, objectif et démarche"),
  H2("2.1 Le cahier des charges"),
  P("Pour une même application, le choix d'architecture (machines virtuelles, conteneurs, serverless, région d'hébergement) change **le coût** et **l'empreinte carbone**. Le projet consiste à comparer deux architectures cloud pour une application donnée, puis à recommander la plus sobre, **sans déploiement réel** et avec des **hypothèses de charge identiques**."),
  img(V("V02_demarche.png"), FULL), caption("Les quatre séances du projet et leurs rendus"),
  H2("2.2 Comment nous répondons aux critères de réussite"),
  tcaption("Critères de réussite du cahier des charges et réponse apportée"),
  table(["Critère", "Ce que nous mettons en place", "Où le vérifier"], [
    ["**Hypothèses explicites**", `Registre de ${J.hypotheses.length} hypothèses numérotées, chacune avec une valeur, une unité et une justification. Tableur à formules.`, "Sections 4 et 5, GreenCloud_Modele.xlsx"],
    ["**Comparaison à périmètre égal**", "Même application, même charge, même région, même disponibilité (2 AZ), mêmes rétentions, même modèle de prix. Les postes hors périmètre sont identiques pour A et B.", "Section 5 (tableau des règles d'équité)"],
    ["**Recommandation justifiée**", "Unité fonctionnelle (1 000 sessions, 1 commande), décomposition coût / CO2e par composant, analyse de sensibilité (région, Savings Plans).", "Séances 2 à 4"],
  ], [2300, 5038, 2300]),
  H2("2.3 Pourquoi AWS ?"),
  P("AWS fournit un calculateur de prix public détaillé (AWS Pricing Calculator), une région à Paris proche des clients de Dar Zitouna, et toutes les briques nécessaires aux deux styles d'architecture (EC2, Fargate, Lambda, RDS, Aurora Serverless, CloudFront). Les deux architectures sont décrites chez **le même fournisseur** et dans **la même région**, ce qui isole l'effet du **style d'architecture**."),
];

const s3 = [
  H1("3. L'application type : Dar Zitouna"),
  P("**Dar Zitouna** (« la maison de l'olivier ») est une PME fictive mais réaliste : 12 salariés, une boutique en ligne qui vend de l'huile d'olive, des épices, de la céramique de Nabeul et des savons artisanaux, avec des clients en Tunisie et en Europe."),
  img(V("V03_carte_identite.png"), 560), caption("Carte d'identité de l'application type et chiffres clés d'un mois moyen"),
  H2("3.1 Pile technique"),
  bullet("**Application web monolithique PHP 8 / MySQL** (type PrestaShop) : vitrine, panier, compte client et back-office dans le même code."),
  bullet("**Paiement délégué** à un prestataire externe (PSP) : aucune donnée bancaire n'est stockée."),
  bullet("**Médias produits** : environ " + fr(D.medias_go, 0) + " Go d'images (originaux + déclinaisons)."),
  bullet("**Traitements planifiés** : batch nocturne de " + HV.T01 + " minutes (flux produits Google/Meta, rapports, sitemap, réindexation)."),
  H2("3.2 Périmètre fonctionnel"),
  P("Les deux architectures doivent rendre **exactement les mêmes services**. Nous les regroupons en 9 briques :"),
  img(V("V04_carte_fonctionnelle.png"), 600), caption("Les 9 briques fonctionnelles communes aux architectures A et B"),
  zitou("Pourquoi une application monolithique ?", "C'est la situation la plus courante dans une PME : une seule application, souvent une solution open source. Elle peut tourner telle quelle sur des VM (A) **ou** être conteneurisée sans réécriture (B). La comparaison reste donc honnête : on change l'hébergement, pas le logiciel."),
];

const s4 = [
  H1("4. Hypothèses de charge"),
  P("Toutes les hypothèses ci-dessous sont **communes aux deux architectures**. Un mois compte 730 heures, comme dans le calculateur AWS."),
  H2("4.1 Volumétrie : de la visite à la requête"),
  img(V("V05_entonnoir_charge.png"), FULL), caption("Chaîne de calcul de la charge pour un mois moyen"),
  tcaption("Hypothèses d'activité (H)"),
  table(["ID", "Hypothèse", "Valeur", "Justification"], regRows(["H01", "H02", "H03", "H04", "H05", "H06", "H07", "H08", "H09", "H10", "H11", "H12"]), REGW),
  gap(),
  tcaption("Charge dérivée (calculée, mois moyen)"),
  table(["Indicateur", "Calcul", "Résultat"], [
    ["Pages vues", "H01 × H02", { t: `${fr(D.pages_mois)} / mois`, bold: true }],
    ["Requêtes dynamiques", "Pages × H03 + H04", { t: `${fr(D.req_dyn_mois)} / mois`, bold: true }],
    ["Objets statiques reçus par l'hébergement", "Pages × H05 × (1 − H06)", { t: `${fr(D.req_static_mois)} / mois`, bold: true }],
    ["Données transférées vers les clients", "Pages × H07", { t: `${fr(D.transfert_go_mois)} Go / mois`, bold: true }],
    ["Commandes", "H01 × H08", { t: `${fr(D.commandes_mois)} / mois`, bold: true }],
    ["E-mails transactionnels", "Commandes × H12 + H11", { t: `${fr(D.emails_mois)} / mois`, bold: true }],
    ["Débit moyen (dynamique)", "Requêtes dynamiques ÷ (730 h × 3 600 s)", { t: `${fr(D.req_s_moy, 2)} req/s`, bold: true }],
  ], [3600, 3638, 2400]),
  H2("4.2 Profil dans le temps"),
  P(`La charge n'est jamais plate. Sur une journée, le trafic suit les habitudes d'achat en soirée : **pointe à 21 h** (× ${fr(HV.P01, 2)} la moyenne) et creux vers 4 h.`),
  img(V("V06_profil_horaire.png"), FULL), caption("Profil horaire d'un jour moyen (requêtes dynamiques par seconde)"),
  P(`Sur l'année, deux saisons fortes se détachent : **le Ramadan et l'Aïd** (février–mars 2027) et **la fin d'année**, où s'ajoutent l'arrivée de l'huile nouvelle, le Black Friday et les fêtes. Total : **${fr(D.sessions_an)} sessions** et **${fr(D.commandes_an)} commandes** sur 2027.`),
  img(V("V07_saisonnalite.png"), FULL), caption("Saisonnalité mensuelle des sessions (coefficients du tableur, somme = 12)"),
  H2("4.3 Le pic et la capacité cible"),
  P("La capacité à prévoir se calcule à partir du **pire moment réaliste** : le soir du Black Friday à 21 h."),
  tcaption("Calcul du pic de référence et de la capacité cible"),
  table(["Étape", "Calcul", "Résultat"], [
    ["Débit moyen", `${fr(D.req_dyn_mois)} ÷ (730 × 3 600)`, `${fr(D.req_s_moy, 2)} req/s`],
    ["× saisonnalité novembre", "× 1,45", ""],
    ["× jour de Black Friday (P02)", `× ${HV.P02}`, ""],
    ["× heure de pointe 21 h (P01)", `× ${fr(HV.P01, 2)}`, { t: `${fr(D.req_s_pic_black_friday, 1)} req/s`, bold: true, color: C.Adark }],
    ["× marge de sécurité (P03)", `× ${HV.P03}`, `${fr(D.req_s_cible, 1)} req/s`],
    [{ t: "Capacité cible retenue", bold: true }, "arrondi supérieur", { t: `${D.req_s_cible_arrondie} req/s`, bold: true, color: C.deep }],
  ], [3400, 3638, 2600]),
  gap(),
  img(V("V08_paradoxe_du_pic.png"), FULL), caption("Le paradoxe du pic : moyenne, pointes et capacité cible"),
  zitou("À retenir pour la séance 2", `Dimensionner pour ${D.req_s_cible_arrondie} req/s est **la même exigence** pour A et B. La différence est ailleurs : A **garde** cette capacité allumée en permanence, B la **déclenche** quand le trafic arrive. C'est là que se jouera l'écart de coût et d'émissions.`, "B"),
  H2("4.4 Données et traitements"),
  tcaption("Hypothèses de données (D) et de traitements (T)"),
  table(["ID", "Hypothèse", "Valeur", "Justification"], regRows(["D01", "D02", "D03", "D04", "D05", "D06", "D07", "D08", "D09", "D10", "T01"]), REGW),
  P(`Volumes dérivés : **${fr(D.medias_go, 1)} Go** de médias produits et **${fr(D.logs_stock_go)} Go** de journaux conservés en permanence (${HV.D07} Go/mois × ${HV.D08} jours).`, { before: 120 }),
  H2("4.5 Exigences de service et pic"),
  tcaption("Exigences de service (S) et paramètres de pic (P)"),
  table(["ID", "Hypothèse", "Valeur", "Justification"], regRows(["S01", "S02", "S03", "S04", "S05", "S06", "S07", "P01", "P02", "P03"]), REGW),
];

const s5 = [
  H1("5. Périmètre et règles d'équité"),
  P("Une comparaison n'a de valeur que si les deux candidats courent **la même course**. Nous fixons donc ce qui est compté, ce qui ne l'est pas, et les exigences que A et B doivent respecter de la même façon."),
  img(V("V09_perimetre.png"), FULL), caption("Périmètre de l'étude et unités de comparaison"),
  tcaption("Règles de comparaison à périmètre égal"),
  table(["Dimension", "Exigence commune", "A", "B"], [
    ["Fonctionnel", "Les 9 briques de la figure 4, même code applicatif", "✓", "✓"],
    ["Charge", `${fr(HV.H01)} sessions/mois, profil et saisonnalité identiques, pic ${fr(D.req_s_pic_black_friday, 1)} req/s`, "✓", "✓"],
    ["Capacité", `Tenir ${D.req_s_cible_arrondie} req/s dynamiques, p95 < ${HV.S03} ms`, "✓", "✓"],
    ["Région", "eu-west-3 (Paris), même mix électrique", "✓", "✓"],
    ["Disponibilité", "99,9 %, 2 zones de disponibilité, bascule automatique de la base", "✓", "✓"],
    ["Données", "Mêmes volumes ; sauvegardes 30 j ; journaux 90 j ; RPO 5 min / RTO 1 h", "✓", "✓"],
    ["Sécurité", "TLS, sous-réseaux privés, chiffrement au repos, sortie via NAT", "✓", "✓"],
    ["Prix", "Tarifs publics à la demande, mêmes services externes (SES, Route 53)", "✓", "✓"],
    ["Émissions", "Même méthode, mêmes coefficients, même intensité carbone, même PUE", "✓", "✓"],
  ].map((r) => [{ t: r[0], bold: true }, r[1], { t: r[2], align: AlignmentType.CENTER, color: C.A, bold: true }, { t: r[3], align: AlignmentType.CENTER, color: C.B, bold: true }]), [1800, 6238, 800, 800]),
  gap(),
  H2("5.1 Unité fonctionnelle"),
  P(`Comparer des totaux annuels ne suffit pas : on rapportera aussi coût et émissions à **1 000 sessions servies** (${fr(D.sessions_an / 1000)} unités par an) et à **1 commande** (${fr(D.commandes_an)} par an). Ces ratios rendent le résultat lisible pour un dirigeant (« combien me coûte, en € et en gCO2e, une commande ? ») et comparable à d'autres études.`),
  zitou("Pourquoi exclure les smartphones des clients ?", "Ils représentent souvent la plus grosse part de l'empreinte d'un service numérique, mais **ils sont strictement les mêmes** que le site tourne sur A ou sur B : même page, même poids. Les inclure gonflerait les deux totaux sans changer le classement. Nous les citerons en ordre de grandeur pour garder le sens des proportions."),
];

const compA = [
  ["Entrée", "Route 53 · Internet Gateway", "DNS et point d'entrée du VPC", "Service managé", "—"],
  ["Répartition", "Application Load Balancer", "Répartit HTTPS sur 2 AZ", "Toujours actif", "Reçoit aussi tout le trafic statique"],
  ["Calcul web", "EC2 x86 en Auto Scaling (min 2, max 4)", "Nginx + PHP-FPM : HTML **et** fichiers statiques", "VM allumées 24/7, taille fixée pour le pic", "**Capacité inutilisée** la majeure partie du temps"],
  ["Calcul batch", "EC2 « worker »", "Batch nocturne, images, envoi des e-mails", "Allumé 24 h/24", `Actif ${HV.T01} min/jour : **inactif 98 %** du temps`],
  ["Base de données", "RDS MySQL Multi-AZ", "Instance principale + standby synchrone", "Taille fixe, 24/7", "Le standby consomme sans servir"],
  ["Fichiers", "EFS (NFS)", "Médias partagés entre les VM", "Stockage réseau", "Lectures d'images par le calcul"],
  ["Sortie", "NAT Gateway", "Appels vers PSP et transporteurs", "Toujours actif", "Identique en B"],
  ["Exploitation", "CloudWatch · AWS Backup · SES", "Supervision, journaux 90 j, sauvegardes 30 j, e-mails", "Managés", "Journaux 90 j en stockage « chaud »"],
];
const compB = [
  ["Entrée", "Route 53 · **CloudFront** ①", "DNS + CDN : cache des statiques au plus près des clients", "Paiement à l'usage", "Évite de solliciter le calcul pour les statiques"],
  ["Statiques", "**S3** ⑥", "Images (WebP), CSS, JS", "Stockage objet", "Pas de serveur à faire tourner"],
  ["Répartition", "Application Load Balancer", "Répartit **seulement** HTML + API", "Toujours actif", "Trafic réduit aux pages dynamiques"],
  ["Calcul web", "**ECS Fargate ARM64 (Graviton)** ②③", "Même PHP-FPM, conteneurisé", "2 → 8 tâches selon la charge", "Processeurs plus efficaces, capacité qui suit la demande"],
  ["Base de données", "**Aurora Serverless v2** ④", "Écriture AZ A + lecteur AZ B", "Capacité en ACU, ajustée en continu", "Descend la nuit, monte au pic"],
  ["Traitements", "**Lambda arm64** + SQS + EventBridge ⑤", "Miniatures à l'upload, e-mails en file, batch à 02:00", "Exécuté à l'événement", "Aucun serveur inactif"],
  ["Sortie", "NAT Gateway", "Appels vers PSP et transporteurs", "Toujours actif", "Identique en A"],
  ["Exploitation", "CloudWatch · AWS Backup · SES · **S3 Glacier** ⑥", "Journaux 14 j puis archives jusqu'à 90 j, sauvegardes 30 j", "Managés", "Stockage froid pour les archives"],
];
const COMPW = [1700, 3000, 3600, 2700, 3570];

const s6 = [
  H1n("6. Architecture A — IaaS classique « lift & shift »"),
  img(SCH("SCH_A_IaaS_classique.png"), 880, { keepNext: false, before: 0, after: 0 }),
];
const s6b = [
  P("**Principe.** On reprend le modèle d'un hébergement traditionnel et on le transpose sur AWS : des **machines virtuelles** dimensionnées pour le pic, une **base provisionnée** et un serveur dédié aux tâches de fond. C'est le scénario le plus fréquent lors d'une première migration : rapide, peu de changements dans l'application."),
  tcaption("Composants de l'architecture A"),
  table(["Couche", "Service AWS", "Rôle", "Fonctionnement", "Point d'attention sobriété"], compA.map((r) => [{ t: r[0], bold: true }, r[1], r[2], r[3], { t: r[4], color: C.Adark }]), COMPW, { headFill: C.A }),
  gap(80),
  zitou("Les points chauds de A", "Trois sources de gaspillage à quantifier en S2 : (1) des **VM allumées en permanence** pour un pic qui dure quelques heures, (2) un **worker** qui attend 23 h 30 par jour, (3) des **fichiers statiques** servis par du calcul au lieu d'un cache.", "A", 14570),
];
const s7 = [
  H1n("7. Architecture B — Cloud-native sobre"),
  img(SCH("SCH_B_Cloud_native_sobre.png"), 880, { keepNext: false, before: 0, after: 0 }),
];
const s7b = [
  P("**Principe.** Même application, mais chaque brique ne consomme que ce qu'elle sert : le **CDN** absorbe les fichiers statiques, les **conteneurs ARM** s'ajoutent ou disparaissent selon le trafic, la **base serverless** ajuste sa capacité, et les tâches de fond deviennent des **fonctions** déclenchées par un événement. Les pastilles ① à ⑥ renvoient aux leviers de sobriété."),
  tcaption("Composants de l'architecture B"),
  table(["Couche", "Service AWS", "Rôle", "Fonctionnement", "Levier de sobriété"], compB.map((r) => [{ t: r[0], bold: true }, r[1], r[2], r[3], { t: r[4], color: C.Bdark }]), COMPW, { headFill: C.B }),
  gap(80),
  zitou("Attention aux idées reçues", "Le serverless n'est pas sobre « par magie » : un CDN, des tâches toujours présentes (min 2 pour la haute disponibilité) et un plancher de capacité Aurora consomment aussi. C'est justement ce que le chiffrage de la séance 2 doit montrer, **chiffres à l'appui**.", "B", 14570),
];

const s8 = [
  H1("8. A face à B : ce qui change vraiment"),
  P("Les deux architectures partagent le même squelette (même région, mêmes zones, mêmes sous-réseaux). Les différences tiennent en six choix de conception :"),
  tcaption("Matrice des choix de conception et effet attendu"),
  table(["Dimension", "Architecture A", "Architecture B", "Effet attendu (à chiffrer en S2)"], [
    ["Calcul", "VM EC2 x86, 24/7", "Conteneurs Fargate ARM64, 2 → 8 tâches", "Moins d'heures de calcul inutiles ; meilleure efficacité par requête"],
    ["Élasticité", "Capacité fixe dimensionnée pour le pic", "Capacité qui suit le profil horaire et saisonnier", "Écart d'autant plus fort que le rapport pic / moyenne est élevé (×" + fr(D.ratio_pic_moyenne, 1) + ")"],
    ["Contenu statique", "Servi par les VM via le répartiteur", "Servi par CloudFront depuis S3", `${fr(D.req_static_mois / 1e6, 1)} M objets/mois retirés du calcul (selon taux de cache)`],
    ["Base de données", "RDS provisionnée + standby passif", "Aurora Serverless v2 (ACU variables)", "Capacité basse la nuit ; attention au plancher minimal"],
    ["Tâches de fond", "Worker EC2 permanent", "Lambda déclenchées par événement", `${HV.T01} min de calcul/jour au lieu de 24 h`],
    ["Stockage froid", "Journaux 90 j en stockage chaud", "14 j chauds puis archive S3 Glacier", "Moins de stockage haute performance"],
  ].map((r) => [{ t: r[0], bold: true }, { t: r[1], fill: "FFF8F5" }, { t: r[2], fill: "F3FAFB" }, r[3]]), [1600, 2500, 2700, 2838]),
  gap(),
  img(V("V10_parcours_page_produit.png"), FULL), caption("Le trajet d'une même page produit dans A et dans B"),
  H2("8.1 Questions ouvertes pour la séance 2"),
  bullet("**Taux de succès du cache CDN** pour les objets statiques et pour les pages HTML anonymes (hypothèse à fixer et à justifier)."),
  bullet("**Taille des instances** de A (familles m6i / c6i) et des tâches Fargate de B pour tenir " + D.req_s_cible_arrondie + " req/s avec p95 < " + HV.S03 + " ms."),
  bullet("**Plancher Aurora Serverless v2** (ACU minimum) et nombre de tâches minimum la nuit, sans dégrader la disponibilité."),
  bullet("**Sensibilité** : autres régions (Francfort, Irlande, Stockholm), Savings Plans, extinction nocturne, optimisation des images."),
];

const s9 = [
  H1("9. Préparer la séance 2 : méthode de chiffrage"),
  P("La séance 2 transformera les schémas en chiffres. La méthode est fixée dès maintenant pour qu'elle s'applique **à l'identique** à A et à B."),
  H2("9.1 Coût"),
  bullet("Chaque composant est saisi dans **AWS Pricing Calculator** (région eu-west-3, tarifs à la demande), avec une estimation partagée par architecture (lien et capture conservés comme preuve)."),
  bullet("Les quantités (heures, Go, requêtes) viennent du tableur : profil horaire × saisonnalité → heures réellement allumées pour B, 730 h/mois pour les ressources fixes de A."),
  H2("9.2 Émissions (CO2e)"),
  P("Les tableaux de bord carbone d'AWS ne fonctionnent que sur un compte réel ; sans déploiement, nous appliquerons la méthode publique **Cloud Carbon Footprint**, à défaut de fiche méthode fournie :"),
  table(null, [
    [{ t: "Énergie (kWh)", bold: true, color: C.deep }, "Σ calcul (heures vCPU × puissance moyenne selon le taux d'utilisation) + mémoire (Go·h) + stockage (To·h) + réseau (Go transférés)"],
    [{ t: "× PUE", bold: true, color: C.deep }, "Efficacité énergétique du centre de données (refroidissement, distribution)"],
    [{ t: "× intensité carbone", bold: true, color: C.deep }, "gCO2e/kWh du réseau électrique de la région (même valeur pour A et B)"],
    [{ t: "+ fabrication", bold: true, color: C.deep }, "Part amortie de l'empreinte de fabrication des serveurs (scope 3)"],
  ], [2600, 7038], { zebra: false }),
  P("Les coefficients exacts (puissance par vCPU selon le processeur, PUE, intensité carbone de la France) seront sourcés et figés en début de séance 2.", { before: 120 }),
  H2("9.3 Livrables prévus"),
  bullet("Onglets **Dimensionnement A / B**, **Coûts**, **Émissions CO2e** et **Comparatif** du tableur (déjà créés, vides)."),
  bullet("Tableau comparatif coût / CO2e par composant, par mois et par unité fonctionnelle, plus **5 bonnes pratiques GreenOps** chiffrées."),
  gap(100),
  zitou("Rendez-vous en séance 2", "Le décor est planté : une boutique, une charge, deux architectures. Prochaine étape : **mettre des euros et des grammes de CO2e** sur chaque brique… et vérifier si notre intuition en faveur de B résiste aux chiffres !"),
];

const annexe = [
  H1("Annexe — Glossaire et fichiers livrés"),
  tcaption("Glossaire"),
  table(["Terme", "Définition"], [
    ["ACU", "Aurora Capacity Unit : unité de capacité d'Aurora Serverless v2 (≈ 2 Go de mémoire et le processeur associé), ajustée automatiquement."],
    ["AZ", "Zone de disponibilité : centre(s) de données indépendant(s) au sein d'une région AWS."],
    ["CDN", "Réseau de diffusion de contenu : copies des fichiers en cache au plus près des utilisateurs (CloudFront chez AWS)."],
    ["CO2e", "Équivalent CO2 : émissions de tous les gaz à effet de serre ramenées à l'effet du CO2."],
    ["Fargate", "Exécution de conteneurs sans gérer de serveurs ; facturation à la seconde selon vCPU et mémoire réservés."],
    ["GreenOps", "Pratiques d'exploitation cloud qui réduisent conjointement coût et impact environnemental (proche du FinOps)."],
    ["Graviton", "Processeurs ARM conçus par AWS, plus efficaces énergétiquement que les x86 équivalents à performance égale."],
    ["Lift & shift", "Migration d'une application vers le cloud sans la modifier, en reproduisant les serveurs à l'identique."],
    ["PUE", "Power Usage Effectiveness : énergie totale du centre de données ÷ énergie des serveurs (1,0 = idéal)."],
    ["RPO / RTO", "Perte de données maximale tolérée / durée maximale de remise en service après incident."],
    ["Serverless", "Modèle où le fournisseur gère entièrement la capacité ; on paie à l'usage (Lambda, Aurora Serverless)."],
  ], [1800, 7838]),
  gap(),
  tcaption("Fichiers livrés pour la séance 1"),
  table(["Fichier", "Contenu"], [
    ["S1_Rendu_GreenCloud.docx / .pdf", "Ce rapport"],
    ["Schemas/SCH_A_IaaS_classique.png", "Schéma d'architecture A (haute définition)"],
    ["Schemas/SCH_B_Cloud_native_sobre.png", "Schéma d'architecture B (haute définition)"],
    ["Visuels/V01 … V10", "Infographies et graphiques du rapport"],
    ["Donnees/GreenCloud_Modele.xlsx", "Registre des hypothèses, profils, charge dérivée (formules) ; onglets S2 prêts"],
    ["Donnees/hypotheses.json", "Source unique des valeurs (rapport, visuels et tableur)"],
  ], [3800, 5838]),
];

// ---------------------------------------------------------------- document
const doc = new Document({
  creator: "Équipe Green Cloud", title: "Green Cloud — Séance 1", description: "Application, charge et architectures",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: BODY, size: 19, color: C.ink } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: HEAD, size: 36, bold: true, color: C.deep }, paragraph: { spacing: { before: 120, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: HEAD, size: 26, bold: true, color: C.B }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: HEAD, size: 22, bold: true, color: C.ink }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "●", alignment: AlignmentType.LEFT,
      style: { run: { color: C.leaf, size: 14 }, paragraph: { indent: { left: 400, hanging: 260 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 260 } } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { run: { bold: true, color: C.B }, paragraph: { indent: { left: 400, hanging: 300 } } } }] },
  ] },
  sections: [
    { properties: portrait, children: cover },
    { properties: portrait, headers: { default: header("Séance 1 · Application & architectures") }, footers: { default: footer() },
      children: [...toc, ...s1, ...s2, ...s3, ...s4, ...s5] },
    { properties: landscape, headers: { default: headerL("Séance 1 · Schéma A") }, footers: { default: footer() }, children: s6 },
    { properties: landscape, headers: { default: headerL("Séance 1 · Architecture A") }, footers: { default: footer() }, children: s6b },
    { properties: landscape, headers: { default: headerL("Séance 1 · Schéma B") }, footers: { default: footer() }, children: s7 },
    { properties: landscape, headers: { default: headerL("Séance 1 · Architecture B") }, footers: { default: footer() }, children: s7b },
    { properties: portrait, headers: { default: header("Séance 1 · Application & architectures") }, footers: { default: footer() },
      children: [...s8, ...s9, ...annexe] },
  ],
});

const out = path.join(S1, "S1_Rendu_GreenCloud.docx");
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("écrit", out); });
