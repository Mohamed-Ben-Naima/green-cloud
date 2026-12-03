"""Système visuel commun (couleurs, CSS, mascotte, moteur de rendu HTML → PNG)."""
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
BUILD = TOOLS / "build"
DATA = json.loads((ROOT / "Donnees" / "hypotheses.json").read_text(encoding="utf-8"))
HV = {h["id"]: h["valeur"] for h in DATA["hypotheses"]}
D = DATA["derive"]

C = dict(
    ink="#16302B", ink2="#4A5D57", muted="#7C8B86", line="#DCE3DF", bg="#FBFAF6", card="#FFFFFF",
    sand="#F6EFE4", mint="#E6F4EF", deep="#0E4D45", leaf="#2BB673", olive="#6E7F2E",
    A="#D9653B", A_soft="#FBE9E1", A_dark="#9E3F1C",   # Architecture A (terre cuite)
    B="#0A8A9E", B_soft="#DFF2F5", B_dark="#065E6C",   # Architecture B (sarcelle)
    gold="#E9B949",
)


def fr(x, dec=0):
    """Nombre au format français : espace fine insécable pour les milliers, virgule décimale."""
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    return s


CSS = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: transparent; font-family: 'Segoe UI Variable Text','Segoe UI',sans-serif; color: {C['ink']}; }}
#v {{ position: relative; background: {C['bg']}; overflow: hidden; }}
.h {{ font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 700; letter-spacing: -.01em; }}
.num {{ font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 600; font-variant-numeric: tabular-nums; }}
.kicker {{ font-size: 13px; letter-spacing: .16em; text-transform: uppercase; color: {C['B']}; font-weight: 700; }}
.muted {{ color: {C['muted']}; }}
.pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
"""


def zitou(size=120, mood="happy"):
    """Mascotte « Zitou » : un petit nuage avec un rameau d'olivier (SVG)."""
    blobs = [(38, 62, 24), (62, 50, 30), (88, 60, 24), (52, 72, 22), (76, 74, 22)]
    outline = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{C["deep"]}" stroke-width="5"/>' for x, y, r in blobs)
    fill = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x, y, r in blobs)
    eyes = ('<ellipse cx="52" cy="64" rx="4" ry="5.5" fill="{0}"/><ellipse cx="74" cy="64" rx="4" ry="5.5" fill="{0}"/>'
            '<circle cx="53.5" cy="62" r="1.4" fill="#fff"/><circle cx="75.5" cy="62" r="1.4" fill="#fff"/>').format(C["deep"])
    if mood == "wink":
        eyes = (f'<path d="M48 64 q4 -4 8 0" stroke="{C["deep"]}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="74" cy="64" rx="4" ry="5.5" fill="{C["deep"]}"/><circle cx="75.5" cy="62" r="1.4" fill="#fff"/>')
    mouth = f'<path d="M57 74 q6 6 12 0" stroke="{C["deep"]}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    if mood == "worried":
        mouth = f'<path d="M57 77 q6 -5 12 0" stroke="{C["deep"]}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    cheeks = '<ellipse cx="44" cy="73" rx="5" ry="3" fill="#F4A99A" opacity=".8"/><ellipse cx="82" cy="73" rx="5" ry="3" fill="#F4A99A" opacity=".8"/>'
    branch = (f'<path d="M64 22 q2 -10 10 -16" stroke="{C["olive"]}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
              f'<ellipse cx="80" cy="10" rx="9" ry="4" transform="rotate(-25 80 10)" fill="{C["leaf"]}"/>'
              f'<ellipse cx="62" cy="10" rx="8" ry="3.6" transform="rotate(35 62 10)" fill="{C["olive"]}"/>'
              f'<ellipse cx="72" cy="20" rx="4" ry="5" fill="#3E4A1E"/>')
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 126 110" xmlns="http://www.w3.org/2000/svg">'
            f'<ellipse cx="63" cy="102" rx="38" ry="5" fill="#000" opacity=".07"/>{branch}{outline}{fill}{eyes}{cheeks}{mouth}</svg>')


def page(body, w, h, extra_css=""):
    return (f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}{extra_css}</style></head>'
            f'<body><div id="v" style="width:{w}px;height:{h}px">{body}</div></body></html>')


def render(jobs, scale=2):
    """jobs = [(chemin_png, html, w, h)]"""
    from playwright.sync_api import sync_playwright
    BUILD.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        ctx = b.new_context(device_scale_factor=scale, viewport={"width": 2000, "height": 1400})
        pg = ctx.new_page()
        for out, html, w, h in jobs:
            src = BUILD / (Path(out).stem + ".html")
            src.write_text(html, encoding="utf-8")
            pg.set_viewport_size({"width": w + 40, "height": h + 40})
            pg.goto(src.as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("document.fonts.ready")
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            pg.locator("#v").screenshot(path=str(out))
            print("ok", Path(out).name)
        b.close()
