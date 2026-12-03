// Kit commun des rendus Word (helpers extraits du rendu S1) — même charte pour S2, S3, S4.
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
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true }));
    else out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true, color: C.B }));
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
let NUM_INST = 0;
const numReset = () => ++NUM_INST;  // appeler avant chaque nouvelle liste numérotée
const num = (t) => new Paragraph({ numbering: { reference: "num", level: 0, instance: NUM_INST }, children: runs(t), spacing: { after: 60, line: 276 } });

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
  children: [new TextRun({ text: `Figure ${++figN}. `, bold: true, size: 17, color: C.B, font: BODY }), new TextRun({ text: t, italics: true, size: 17, color: C.ink2, font: BODY })] });
let tabN = 0;
const tcaption = (t) => new Paragraph({ keepNext: true, spacing: { before: 120, after: 80 },
  children: [new TextRun({ text: `Tableau ${++tabN}. `, bold: true, size: 17, color: C.B }), new TextRun({ text: t, italics: true, size: 17, color: C.ink2 })] });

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
  children: [new TextRun({ text: "Ben Naima · Asseli · Brahem · Chouaibi   ·   page ", color: C.muted, size: 15 }),
    new TextRun({ children: [PageNumber.CURRENT], color: C.muted, size: 15 }), new TextRun({ text: " / ", color: C.muted, size: 15 }),
    new TextRun({ children: [PageNumber.TOTAL_PAGES], color: C.muted, size: 15 })] })] });

const portrait = { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134, header: 567, footer: 567 } } };
const landscape = { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1000, bottom: 900, left: 1134, right: 1134, header: 500, footer: 500 } } };
const V = (n) => path.join(S1, "Visuels", n);
const SCH = (n) => path.join(S1, "Schemas", n);
const FULL = 642, FULL_L = 971;


const STYLES = {
  default: { document: { run: { font: BODY, size: 19, color: C.ink } } },
  paragraphStyles: [
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: HEAD, size: 36, bold: true, color: C.deep }, paragraph: { spacing: { before: 120, after: 200 }, keepNext: true, outlineLevel: 0 } },
    { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: HEAD, size: 26, bold: true, color: C.B }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
    { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: HEAD, size: 22, bold: true, color: C.ink }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
  ],
};
const NUMBERING = { config: [
  { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "●", alignment: AlignmentType.LEFT,
    style: { run: { color: C.leaf, size: 14 }, paragraph: { indent: { left: 400, hanging: 260 } } } },
    { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 260 } } } }] },
  { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
    style: { run: { bold: true, color: C.B }, paragraph: { indent: { left: 400, hanging: 300 } } } }] },
] };
const tocBlock = (note) => [
  new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [new TextRun({ text: "Sommaire", font: HEAD, bold: true, size: 40, color: C.deep })] }),
  new TableOfContents("Sommaire", { hyperlink: true, headingStyleRange: "1-2" }), gap(300), ...(note ? [note] : [])];
const infoTable = (rows) => table(null, rows.map(([k, v]) => [{ t: k, bold: true, color: C.muted }, v]), [2200, 7438], { zebra: false, size: 19 });

module.exports = { fs, path, docx: require("docx"), ROOT, C, BODY, HEAD, fr, runs, P, H1, H1n, H2, H3, bullet, num, numReset, img, caption, tcaption,
  table, zitou, gap, cards, header, headerL, footer, portrait, landscape, FULL, FULL_L, STYLES, NUMBERING, tocBlock, infoTable, HV, D, J };
