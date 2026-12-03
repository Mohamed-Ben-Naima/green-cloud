"""Visuels de la séance 3 (revue). Données : Donnees/revue_s3.json + resultats_s2.json (v1.1)."""
import json
from design import C, page, render, ROOT, fr, zitou
import visuels_s2 as v2

OUT = ROOT / "S3_Revue_Croisee" / "Visuels"
RV = json.loads((ROOT / "Donnees" / "revue_s3.json").read_text(encoding="utf-8"))
V = RV["variantes"]
DEC = {"Retenue": C["leaf"], "Retenue en test": C["B"], "Clarifiée": C["gold"], "Rejetée": C["A"]}


def couverture():
    w, h = 1240, 1300
    deco = "".join(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{c};opacity:{o}"></div>'
                   for x, y, s, c, o in [(820, -160, 560, C["B"], .10), (900, 760, 520, C["leaf"], .10), (-200, 980, 420, C["A"], .08)])
    pills = "".join(f'<span class="pill" style="background:{bg};color:{fg};margin-right:10px;font-size:19px;padding:8px 18px">{t}</span>'
                    for t, bg, fg in [("Séance 3", C["deep"], "#fff"), ("Revue croisée", C["mint"], C["deep"]), ("Corrections retenues", C["sand"], C["A_dark"])])
    d = RV["decompte"]
    stats = "".join(f'<div style="flex:1;border-top:4px solid {col};padding-top:12px"><div class="num" style="font-size:44px">{v}</div>'
                    f'<div style="font-size:16px;color:{C["ink2"]}">{l}</div></div>'
                    for v, l, col in [(len(RV["remarques"]), "remarques traitées", C["deep"]), (d["Retenue"], "corrections", C["leaf"]),
                                      (d["Retenue en test"], "tests ajoutés", C["B"]), ("v1.1", "version du modèle", C["A"])])
    team = "".join(f'<div style="font-size:21px;margin-top:6px">{t}</div>' for t in v2.TEAM)
    body = f"""{deco}<div style="position:absolute;left:90px;top:100px;width:1060px">
      <div class="kicker" style="font-size:19px">ESPRIM · Développement durable · Projet 1</div>
      <div class="h" style="font-size:190px;line-height:.9;margin-top:30px;color:{C['deep']}">Green<br>Cloud<span style="color:{C['leaf']}">.</span></div>
      <div style="font-size:36px;margin-top:34px;line-height:1.25">On a repris nos principales sources.<br><b>Voici ce qui a changé.</b></div>
      <div style="margin-top:36px">{pills}</div>
      <div style="display:flex;gap:26px;margin-top:70px;width:1060px">{stats}</div>
      <div style="margin-top:70px;display:flex;align-items:flex-end;gap:40px">
        <div style="flex:1"><div class="kicker" style="font-size:15px;color:{C['muted']}">Équipe</div>{team}</div>
        <div style="text-align:center;width:420px">{zitou(240, 'worried')}
          <div class="h" style="font-size:24px;color:{C['deep']};margin-top:4px">« Bon, d'accord, je m'étais trompé. »</div>
          <div style="font-size:16px;color:{C['ink2']};margin-top:4px">Un cluster impossible, un taux de change faux<br>et une conclusion trop belle.</div></div></div></div>
    <div style="position:absolute;left:0;bottom:0;width:{w}px;height:14px;display:flex"><div style="flex:1;background:{C['A']}"></div>
      <div style="flex:1;background:{C['gold']}"></div><div style="flex:1;background:{C['leaf']}"></div><div style="flex:1;background:{C['B']}"></div></div>"""
    return page(body, w, h), w, h


def tri():
    w, h = 1600, 560
    cols = []
    for dec, lib in [("Retenue", "le modèle ou un test change"), ("Retenue en test", "un nouveau test est ajouté"), ("Clarifiée", "le texte est précisé"), ("Rejetée", "la raison est écrite")]:
        it = [r for r in RV["remarques"] if r["decision"] == dec]
        chips = "".join(f'<div style="display:flex;gap:10px;margin-top:9px;background:#fff;border:1px solid {C["line"]};border-left:5px solid {DEC[dec]};border-radius:10px;padding:9px 12px">'
                        f'<span class="num" style="font-size:15px;color:{C["ink"]}">{r["id"]}</span><span style="font-size:14px;line-height:1.35">{r["titre"]}</span></div>' for r in it)
        cols.append(f'<div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px"><span class="num" style="font-size:46px">{len(it)}</span>'
                    f'<span class="h" style="font-size:21px">{dec}</span></div><div style="height:5px;border-radius:3px;background:{DEC[dec]};margin:2px 0 6px"></div>'
                    f'<div style="font-size:14px;color:{C["ink2"]}">{lib}</div>{chips}</div>')
    return page(f'<div style="padding:34px 44px"><div class="kicker">Les {len(RV["remarques"])} remarques et leur décision</div><div style="display:flex;gap:22px;margin-top:18px">{"".join(cols)}</div></div>', w, h), w, h


def variantes():
    """Coût (barres) et CO2e (barre pleine, ou fourchette quand l'imputation des burstable compte)."""
    w, h = 1600, 640
    rows = [("A (S1)", "A", None, C["A"]), ("A optimisée", "A_opt", "A_opt_burst", C["A_dark"]), ("A optimisée + pratiques", "A_opt_go", "A_opt_go_burst", C["A_dark"]),
            ("B", "B", None, C["B"]), ("B + 5 pratiques", "B_go", None, C["deep"])]
    out = [f'<text x="250" y="26" font-size="17" font-weight="700" fill="{C["ink"]}">Coût, € par mois</text>',
           f'<text x="880" y="26" font-size="17" font-weight="700" fill="{C["ink"]}">CO2e, kg par an</text>']
    mE, mK = 700, 54
    for i, (lab, k, lo, col) in enumerate(rows):
        y = 50 + i * 82
        e, g = V[k]["eur_mois"], V[k]["kg"]
        out.append(f'<text x="232" y="{y + 32}" font-size="17" font-weight="600" text-anchor="end" fill="{C["ink"]}">{lab}</text>')
        out.append(f'<rect x="250" y="{y}" width="{e / mE * 520:.1f}" height="48" rx="5" fill="{col}"/>')
        out.append(v2.halo(f"{fr(e)} €", 250 + e / mE * 520 + 12, y + 31, 18, 700))
        X = lambda v: 880 + v / mK * 520
        if lo is None:
            out.append(f'<rect x="880" y="{y}" width="{X(g) - 880:.1f}" height="48" rx="5" fill="{col}"/>')
            out.append(v2.halo(f"{fr(g, 1)} kg", X(g) + 12, y + 31, 18, 700))
        else:
            b = V[lo]["kg"]
            out.append(f'<rect x="880" y="{y}" width="{X(b) - 880:.1f}" height="48" rx="5" fill="{col}"/>')
            out.append(f'<rect x="{X(b) + 2:.1f}" y="{y}" width="{X(g) - X(b) - 2:.1f}" height="48" rx="5" fill="{col}" opacity=".28" stroke="{col}" stroke-dasharray="5 4"/>')
            out.append(v2.halo(f"{fr(b, 1)} à {fr(g, 1)} kg", X(g) + 12, y + 31, 18, 700))
    svg = f'<svg width="1520" height="470" viewBox="0 0 1520 470">{"".join(out)}</svg>'
    body = f"""<div style="padding:30px 40px"><div class="kicker">Et si A était bien dimensionnée ?</div><div style="height:14px"></div>{svg}
      <div style="display:flex;gap:18px;align-items:center;background:{C['mint']};border-radius:16px;padding:12px 22px">{zitou(66)}
      <div style="font-size:16px;line-height:1.45">Zone pâle : l'empreinte d'une machine burstable dépend de la part de serveur qu'on lui impute, 20 % ou 100 % de ses vCPU.
      B telle quelle coûte {fr((V['B']['eur_an'] / V['A_opt']['eur_an'] - 1) * 100)} % de plus qu'A optimisée. Avec les pratiques, B passe légèrement devant.</div></div></div>"""
    return page(body, w, h), w, h


JOBS = [("X01_couverture", couverture), ("X02_demarche", lambda: v2.demarche(active=2)), ("X03_tri_remarques", tri), ("X04_variantes", variantes)]
if __name__ == "__main__":
    render([(OUT / f"{n}.png", *fn()) for n, fn in JOBS])
