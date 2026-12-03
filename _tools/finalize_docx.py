"""Ouvre un .docx dans Word : met à jour sommaire + champs, enregistre, exporte en PDF, rend des aperçus PNG."""
import sys, os, zipfile, shutil
from pathlib import Path
import win32com.client as w
import pypdfium2 as pdfium

docx = Path(sys.argv[1]).resolve()
prev = Path(sys.argv[2]) if len(sys.argv) > 2 else None
word = w.DispatchEx("Word.Application"); word.Visible = False; word.DisplayAlerts = 0
try:
    d = word.Documents.Open(str(docx))
    for t in d.TablesOfContents: t.Update()
    d.Fields.Update()
    for t in d.TablesOfContents: t.Update()
    d.Save()
    pdf = docx.with_suffix(".pdf")
    d.ExportAsFixedFormat(str(pdf), 17)  # wdExportFormatPDF
    print("pages:", d.ComputeStatistics(2))
    d.Close(False)
finally:
    word.Quit()
if prev:
    prev.mkdir(parents=True, exist_ok=True)
    for f in prev.glob("p*.png"): f.unlink()
    doc = pdfium.PdfDocument(str(pdf))
    for i in range(len(doc)):
        doc[i].render(scale=1.0).to_pil().save(prev / f"p{i+1:02d}.png")
    print("aperçus:", len(doc))
