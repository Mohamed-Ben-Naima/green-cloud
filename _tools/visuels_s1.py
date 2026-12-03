"""Visuels de la séance 1 (infographies + graphiques) — HTML/SVG → PNG."""
from design import C, page, render, ROOT, fr, D, HV, DATA, zitou

OUT = ROOT / "S1_Application_Architectures" / "Visuels"
TEAM = ["Mohamed Ben Naima", "Mohamed Ali Asseli", "AbdelAziz Brahem", "Iheb Chouaibi"]


def card(inner, extra=""):
    return (f'<div style="background:{C["card"]};border:1px solid {C["line"]};border-radius:18px;'
            f'box-shadow:0 2px 0 rgba(22,48,43,.04);{extra}">{inner}</div>')


# ------------------------------------------------------------ couverture
def couverture():
    w, h = 1240, 1300
    deco = "".join(
        f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;'
        f'background:{c};opacity:{o}"></div>'
        for x, y, s, c, o in [(820, -160, 560, C["B"], .10), (900, 760, 520, C["leaf"], .10), (-200, 980, 420, C["A"], .08)])
    pills = "".join(f'<span class="pill" style="background:{bg};color:{fg};margin-right:10px;font-size:19px;padding:8px 18px">{t}</span>'
                    for t, bg, fg in [("Séance 1", C["deep"], "#fff"), ("Application & charge", C["mint"], C["deep"]),
                                      ("2 architectures AWS", C["sand"], C["A_dark"])])
    team = "".join(f'<div style="font-size:21px;margin-top:6px">{n}</div>' for n in TEAM)
    stats = "".join(f'<div style="flex:1;border-top:4px solid {col};padding-top:12px"><div class="num" style="font-size:40px">{v}</div>'
                    f'<div style="font-size:16px;color:{C["ink2"]}">{l}</div></div>'
                    for v, l, col in [(fr(HV["H01"]), "sessions / mois", C["B"]), (fr(D["commandes_mois"]), "commandes / mois", C["leaf"]),
                                      (f'{fr(D["req_s_pic_black_friday"],1)} req/s', "pic Black Friday", C["A"]), ("2", "architectures comparées", C["deep"])])
    body = f"""{deco}
    <div style="position:absolute;left:90px;top:100px;width:1060px">
      <div class="kicker" style="font-size:19px">ESPRIM · Développement durable · Projet 1</div>
      <div class="h" style="font-size:190px;line-height:.9;margin-top:30px;color:{C['deep']}">Green<br>Cloud<span style="color:{C['leaf']}">.</span></div>
      <div style="font-size:36px;margin-top:34px;color:{C['ink']};line-height:1.25">Comparer deux architectures cloud —<br><b>coût</b> et <b>empreinte carbone</b> — pour une PME e-commerce</div>
      <div style="margin-top:36px">{pills}</div>
      <div style="display:flex;gap:26px;margin-top:70px;width:1060px">{stats}</div>
      <div style="margin-top:70px;display:flex;align-items:flex-end;gap:40px">
        <div style="flex:1"><div class="kicker" style="font-size:15px;color:{C['muted']}">Équipe</div>{team}</div>
        <div style="text-align:center;width:420px">{zitou(260)}
          <div class="h" style="font-size:24px;color:{C['deep']};margin-top:4px">« Salut, moi c'est Zitou ! »</div>
          <div style="font-size:16px;color:{C['ink2']};margin-top:4px">Je vous guide d'une séance à l'autre<br>et je traque chaque watt gaspillé.</div></div>
      </div>
    </div>
    <div style="position:absolute;left:0;bottom:0;width:{w}px;height:14px;display:flex">
      <div style="flex:1;background:{C['A']}"></div><div style="flex:1;background:{C['gold']}"></div>
      <div style="flex:1;background:{C['leaf']}"></div><div style="flex:1;background:{C['B']}"></div></div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ démarche
def demarche():
    w, h = 1600, 430
    steps = [("S1", "Définir", "Application type, charge,<br>deux schémas d'architecture", "Deux schémas + hypothèses validés", True),
             ("S2", "Chiffrer", "Dimensionnement, coût (AWS),<br>émissions CO2e, 5 pratiques GreenOps", "Tableau comparatif complet", False),
             ("S3", "Challenger", "Revue croisée par une autre équipe,<br>corrections argumentées", "Corrections retenues", False),
             ("S4", "Convaincre", "Recommandation finale<br>et soutenance", "Présentation", False)]
    cells = []
    for i, (s, verb, desc, rendu, active) in enumerate(steps):
        bg = C["deep"] if active else C["card"]
        fg = "#fff" if active else C["ink"]
        sub = "#CFE7E1" if active else C["ink2"]
        here = (f'<div style="position:absolute;top:-16px;right:18px" class="pill" '
                f'><span class="pill" style="background:{C["gold"]};color:{C["ink"]}">◆ vous êtes ici</span></div>' if active else "")
        cells.append(f"""<div style="position:relative;flex:1;background:{bg};color:{fg};border:1px solid {C['line']};border-radius:18px;padding:26px 24px">
          {here}<div class="h" style="font-size:44px;color:{C['leaf'] if active else C['B']}">{s}</div>
          <div class="h" style="font-size:26px;margin-top:4px">{verb}</div>
          <div style="font-size:15px;color:{sub};margin-top:10px;line-height:1.35;min-height:44px">{desc}</div>
          <div style="margin-top:18px;padding-top:12px;border-top:1px solid {'rgba(255,255,255,.2)' if active else C['line']};font-size:13px;color:{sub}">
          RENDU<br><b style="font-size:15px;color:{fg}">{rendu}</b></div></div>""")
        if i < 3:
            cells.append(f'<div style="align-self:center;font-size:30px;color:{C["muted"]}">→</div>')
    body = (f'<div style="padding:46px 50px"><div class="kicker">Notre démarche en 4 séances</div>'
            f'<div style="display:flex;gap:16px;margin-top:22px">{"".join(cells)}</div></div>')
    return page(body, w, h), w, h


# ------------------------------------------------------------ carte d'identité
def identite():
    w, h = 1600, 640
    kpis = [(fr(HV["H01"]), "sessions / mois", C["B"]), (fr(D["pages_mois"]), "pages vues / mois", C["B"]),
            (fr(D["commandes_mois"]), "commandes / mois", C["leaf"]), (fr(D["ca_mois_eur"]) + " €", "chiffre d'affaires / mois", C["leaf"]),
            (fr(HV["H10"]), "comptes clients", C["A"]), (fr(HV["D01"]), "produits au catalogue", C["A"]),
            (fr(D["medias_go"], 0) + " Go", "médias produits", C["olive"]), (fr(HV["D05"]) + " Go", "base de données", C["olive"])]
    tiles = "".join(card(f'<div style="padding:18px 20px"><div style="width:30px;height:5px;border-radius:3px;background:{col}"></div>'
                         f'<div class="num" style="font-size:38px;margin-top:10px">{v}</div>'
                         f'<div style="font-size:14.5px;color:{C["ink2"]};margin-top:2px">{l}</div></div>') for v, l, col in kpis)
    cats = "".join(f'<span class="pill" style="background:{C["sand"]};color:{C["A_dark"]};margin:0 6px 6px 0;font-size:13.5px">{t}</span>'
                   for t in ["🫒 Huile d'olive", "🌶 Épices & harissa", "🏺 Céramique de Nabeul", "🧼 Savons artisanaux", "🌴 Dattes"])
    body = f"""<div style="padding:44px 50px;display:flex;gap:34px;height:100%">
      <div style="width:540px">{card(f'''<div style="padding:34px 34px 30px">
        <div style="display:flex;align-items:center;gap:16px">
          <div class="h" style="width:70px;height:70px;border-radius:20px;background:{C['deep']};color:{C['gold']};font-size:34px;display:flex;align-items:center;justify-content:center">DZ</div>
          <div><div class="kicker">Application type · PME fictive</div><div class="h" style="font-size:40px">Dar Zitouna</div></div></div>
        <div style="font-size:17px;line-height:1.5;margin-top:20px;color:{C['ink']}">Épicerie fine et artisanat tunisien en ligne. <b>12 salariés</b>,
        boutique web <b>PHP / MySQL</b> (type PrestaShop) avec back-office, paiement par prestataire externe et expédition vers la Tunisie et l'Europe.</div>
        <div style="margin-top:18px">{cats}</div>
        <div style="display:flex;gap:10px;margin-top:16px">
          <div style="flex:1;background:{C['mint']};border-radius:12px;padding:12px 14px"><div style="font-size:12px;color:{C['ink2']}">CLIENTS</div><div class="h" style="font-size:20px">55 % Europe</div><div style="font-size:13px;color:{C['ink2']}">45 % Tunisie</div></div>
          <div style="flex:1;background:{C['mint']};border-radius:12px;padding:12px 14px"><div style="font-size:12px;color:{C['ink2']}">HÉBERGEMENT</div><div class="h" style="font-size:20px">AWS Paris</div><div style="font-size:13px;color:{C['ink2']}">eu-west-3</div></div>
          <div style="flex:1;background:{C['mint']};border-radius:12px;padding:12px 14px"><div style="font-size:12px;color:{C['ink2']}">DISPONIBILITÉ</div><div class="h" style="font-size:20px">99,9 %</div><div style="font-size:13px;color:{C['ink2']}">2 zones</div></div>
        </div></div>''', 'height:100%')}</div>
      <div style="flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(4,1fr);gap:14px">{tiles}</div>
    </div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ carte fonctionnelle
def fonctionnel():
    w, h = 1600, 545
    mods = [
        ("Vitrine & catalogue", "Accueil, catégories, fiches produit, recherche", "🛍", C["B"], "front"),
        ("Panier & commande", "Panier, adresses, livraison, validation", "🛒", C["B"], "front"),
        ("Compte client", "Inscription, historique, favoris, avis", "👤", C["B"], "front"),
        ("Back-office", "Commandes, stocks, catalogue, promotions", "🧰", C["A"], "back"),
        ("Médias produits", "Upload, miniatures, formats web", "🖼", C["A"], "back"),
        ("Batch nocturne", "Flux Google/Meta, rapports, sitemap, index", "🌙", C["A"], "back"),
        ("E-mails transactionnels", "Confirmation, paiement, expédition, avis", "✉", C["olive"], "async"),
        ("Journaux & supervision", "Métriques, alertes, traces 90 j", "📈", C["olive"], "async"),
        ("Sauvegardes", "Quotidiennes, restauration à l'instant T, 30 j", "🛟", C["olive"], "async"),
    ]

    def m(t, d, ic, col):
        return card(f'<div style="display:flex;gap:14px;padding:16px 18px;align-items:flex-start">'
                    f'<div style="width:46px;height:46px;flex:none;border-radius:13px;background:#fff;border:2px solid {col};display:flex;'
                    f'align-items:center;justify-content:center;font-size:23px">{ic}</div>'
                    f'<div><div class="h" style="font-size:18px">{t}</div><div style="font-size:13.5px;color:{C["ink2"]};margin-top:3px;line-height:1.3">{d}</div></div></div>')

    cols = []
    for key, title, sub, col in [("front", "Parcours client", "trafic public — 97 % des requêtes", C["B"]),
                                 ("back", "Gestion interne", "équipe Dar Zitouna + traitements planifiés", C["A"]),
                                 ("async", "Services transverses", "en arrière-plan, sans utilisateur", C["olive"])]:
        items = "".join(m(t, d, ic, c) for t, d, ic, c, k in mods if k == key)
        cols.append(f'<div style="flex:1;display:flex;flex-direction:column;gap:12px">'
                    f'<div style="border-bottom:3px solid {col};padding-bottom:8px;margin-bottom:4px"><div class="h" style="font-size:22px">{title}</div>'
                    f'<div style="font-size:13.5px;color:{C["ink2"]}">{sub}</div></div>{items}</div>')
    ext = "".join(f'<span class="pill" style="background:#fff;border:1px dashed {C["muted"]};color:{C["ink2"]};margin-right:8px;font-size:13px">{t}</span>'
                  for t in ["Prestataire de paiement (PSP)", "Transporteurs (API suivi colis)", "Google / Meta (flux produits)"])
    share = 100 * D["req_dyn_front_mois"] / D["req_dyn_mois"]
    body = f"""<div style="padding:40px 50px">
      <div class="kicker">Périmètre fonctionnel — identique pour A et B</div>
      <div class="h" style="font-size:32px;margin-top:6px">9 briques fonctionnelles, 3 familles</div>
      <div style="display:flex;gap:22px;margin-top:24px">{''.join(cols)}</div>
      <div style="margin-top:22px;font-size:14px;color:{C['ink2']}"><b style="color:{C['ink']}">Services externes (hors périmètre, identiques A/B) :</b> {ext}</div>
    </div>"""
    assert round(share) == 97, share
    return page(body, w, h), w, h


# ------------------------------------------------------------ entonnoir de charge
def entonnoir():
    w, h = 1600, 560
    rows = [(fr(HV["H01"]), "sessions", "visiteurs / mois", 1.0, C["B"]),
            (fr(D["pages_mois"]), "pages vues", f"× {HV['H02']} pages par session", .86, C["B"]),
            (fr(D["req_dyn_mois"]), "requêtes dynamiques", f"× {HV['H03']} par page + {fr(HV['H04'])} back-office", .72, C["deep"]),
            (fr(D["req_static_mois"]), "objets statiques au serveur", f"× {HV['H05']} objets, {int(HV['H06']*100)} % en cache navigateur", .58, C["olive"]),
            (fr(D["commandes_mois"]), "commandes", f"conversion {fr(HV['H08']*100,1)} % · panier {HV['H09']} €", .44, C["leaf"])]
    bars = []
    for v, unit, how, f, col in rows:
        bars.append(f"""<div style="display:flex;align-items:center;gap:26px;height:86px">
          <div style="width:900px;display:flex;justify-content:center"><div style="width:{900*f}px;height:70px;border-radius:14px;background:{col};
            color:#fff;display:flex;align-items:center;justify-content:center;gap:12px">
            <span class="num" style="font-size:34px">{v}</span><span style="font-size:17px;opacity:.92">{unit}</span></div></div>
          <div style="font-size:16px;color:{C['ink2']}">{how}</div></div>""")
    body = f"""<div style="padding:36px 50px"><div class="kicker">De la visite à la requête — un mois moyen</div>
      <div style="margin-top:18px">{''.join(bars)}</div>
      <div style="position:absolute;right:50px;top:30px;width:330px">{card(f'''<div style="padding:16px 18px;display:flex;gap:12px;align-items:center">
        <div style="flex:none">{zitou(70, "wink")}</div><div style="font-size:14px;line-height:1.35"><b>Le saviez-vous ?</b> Sans cache navigateur,
        le serveur recevrait <b>{fr(D['pages_mois']*HV['H05']/1e6,1)} M</b> objets statiques par mois au lieu de {fr(D['req_static_mois']/1e6,1)} M.</div></div>''')}</div></div>"""
    return page(body, w, h), w, h


# ------------------------------------------------------------ graphiques SVG
def axis_chart(w, h, pad, ymax, yticks, fmt):
    L, T, R, B = pad
    pw, ph = w - L - R, h - T - B
    y = lambda v: T + ph * (1 - v / ymax)
    g = []
    for t in yticks:
        g.append(f'<line x1="{L}" x2="{w-R}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{C["line"]}" stroke-width="1"/>'
                 f'<text x="{L-12}" y="{y(t)+5:.1f}" text-anchor="end" font-size="14" fill="{C["muted"]}">{fmt(t)}</text>')
    return g, y, pw, ph


def profil_horaire():
    w, h = 1600, 620
    prof = DATA["profil_horaire"]
    rps = [c * D["req_s_moy"] for c in prof]
    L, T, R, B = 90, 120, 50, 70
    g, y, pw, ph = axis_chart(w, h, (L, T, R, B), 2.0, [0, .5, 1.0, 1.5, 2.0], lambda t: fr(t, 1))
    x = lambda i: L + pw * (i + .5) / 24
    bars = []
    for i, v in enumerate(rps):
        bw = pw / 24 - 6
        col = C["B"] if i in (20, 21, 22) else ("#9FD3DC" if 9 <= i <= 19 else "#CBE7EC")
        bars.append(f'<path d="M{x(i)-bw/2:.1f},{y(0):.1f} V{y(v)+4:.1f} q0,-4 4,-4 h{bw-8:.1f} q4,0 4,4 V{y(0):.1f} z" fill="{col}"/>')
        bars.append(f'<text x="{x(i):.1f}" y="{h-B+24}" text-anchor="middle" font-size="13" fill="{C["muted"]}">{i:02d}h</text>')
    avg = D["req_s_moy"]
    pk = max(rps)
    lo = min(rps)
    ann = (f'<line x1="{L}" x2="{w-R}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{C["ink"]}" stroke-width="2" stroke-dasharray="6 5"/>'
           f'<text x="{L+10}" y="{y(avg)-10:.1f}" font-size="15" font-weight="700" fill="{C["ink"]}">moyenne {fr(avg,2)} req/s</text>'
           f'<text x="{x(21):.1f}" y="{y(pk)-14:.1f}" text-anchor="middle" font-size="16" font-weight="700" fill="{C["B_dark"]}">pointe 21 h : {fr(pk,2)} req/s (× {fr(HV["P01"],2)})</text>'
           f'<text x="{x(4):.1f}" y="{y(lo)-14:.1f}" text-anchor="middle" font-size="14" fill="{C["ink2"]}">creux 4 h : {fr(lo,2)}</text>')
    svg = (f'<svg width="{w}" height="{h}" style="position:absolute;left:0;top:0" font-family="Segoe UI">{"".join(g)}{"".join(bars)}{ann}</svg>')
    head = (f'<div style="position:absolute;left:50px;top:30px"><div class="kicker">Profil horaire d\'un jour moyen</div>'
            f'<div class="h" style="font-size:28px;margin-top:4px">Requêtes dynamiques par seconde, heure par heure</div></div>')
    return page(head + svg, w, h), w, h


def saisonnalite():
    w, h = 1600, 640
    months = list(DATA["saison"].keys())
    coef = list(DATA["saison"].values())
    sess = [c * HV["H01"] / 1000 for c in coef]
    L, T, R, B = 90, 150, 140, 70
    g, y, pw, ph = axis_chart(w, h, (L, T, R, B), 200, [0, 50, 100, 150, 200], lambda t: f"{int(t)} k")
    x = lambda i: L + pw * (i + .5) / 12
    ev = DATA["evenements"]
    parts = [f'<line x1="{L}" x2="{w-R}" y1="{y(120):.1f}" y2="{y(120):.1f}" stroke="{C["ink"]}" stroke-width="2" stroke-dasharray="6 5"/>']
    for i, (m, s) in enumerate(zip(months, sess)):
        bw = pw / 12 - 22
        hot = m in ("Nov.", "Déc.")
        col = C["A"] if hot else (C["gold"] if m in ev else "#CFD8D4")
        parts.append(f'<path d="M{x(i)-bw/2:.1f},{y(0):.1f} V{y(s)+4:.1f} q0,-4 4,-4 h{bw-8:.1f} q4,0 4,4 V{y(0):.1f} z" fill="{col}"/>')
        parts.append(f'<text x="{x(i):.1f}" y="{y(s)-10:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="{C["ink"]}" paint-order="stroke" stroke="{C["bg"]}" stroke-width="6">{fr(s)} k</text>')
        parts.append(f'<text x="{x(i):.1f}" y="{h-B+26}" text-anchor="middle" font-size="15" fill="{C["ink2"]}">{m}</text>')
        if m in ev:
            parts.append(f'<text x="{x(i):.1f}" y="{y(s)-34:.1f}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{C["A_dark"] if hot else "#8A6A12"}">{ev[m]}</text>')
    parts.append(f'<text x="{w-R+10}" y="{y(120)+5:.1f}" font-size="14" font-weight="700" fill="{C["ink"]}">moyenne</text>'
                 f'<text x="{w-R+10}" y="{y(120)+23:.1f}" font-size="14" fill="{C["ink2"]}">120 k</text>')
    svg = f'<svg width="{w}" height="{h}" style="position:absolute;left:0;top:0" font-family="Segoe UI">{"".join(g)}{"".join(parts)}</svg>'
    head = (f'<div style="position:absolute;left:50px;top:30px"><div class="kicker">Saisonnalité 2027 · {fr(D["sessions_an"])} sessions / an</div>'
            f'<div class="h" style="font-size:28px;margin-top:4px">Sessions par mois : deux pics, Ramadan et fin d\'année</div></div>')
    return page(head + svg, w, h), w, h


def paradoxe():
    w, h = 1600, 545
    vals = [("Moyenne annuelle", D["req_s_moy"], "#9FD3DC"),
            ("Pointe d'un jour normal (21 h)", D["req_s_pointe_jour_moyen"], C["B"]),
            ("Pic Black Friday (21 h)", D["req_s_pic_black_friday"], C["A"]),
            ("Capacité cible (pic × 2, arrondie)", D["req_s_cible_arrondie"], C["deep"])]
    rows = []
    for lab, v, col in vals:
        rows.append(f"""<div style="display:flex;align-items:center;gap:18px;height:64px">
          <div style="width:310px;text-align:right;font-size:16px;color:{C['ink2']}">{lab}</div>
          <div style="width:760px;height:40px;position:relative">
            <div style="position:absolute;left:0;top:0;height:40px;width:{max(760*v/24,10):.0f}px;background:{col};border-radius:0 8px 8px 0"></div>
            <div class="num" style="position:absolute;left:{max(760*v/24,10)+12:.0f}px;top:4px;font-size:26px">{fr(v, 2 if v < 2 else (1 if v < 10 else 0))} <span style="font-size:15px;color:{C['ink2']}">req/s</span></div></div></div>""")
    util = 100 * D["req_s_moy"] / D["req_s_cible_arrondie"]
    body = f"""<div style="padding:34px 50px"><div class="kicker">Le paradoxe du pic</div>
      <div class="h" style="font-size:30px;margin-top:4px">On dimensionne pour quelques soirées par an… et on paie (en € et en CO2e) toute l'année</div>
      <div style="display:flex;gap:30px;margin-top:30px">
        <div>{''.join(rows)}</div>
        <div style="flex:1">{card(f'''<div style="padding:22px 24px;text-align:center">
          {zitou(96, "worried")}
          <div class="num" style="font-size:64px;color:{C['A']};line-height:1">{fr(util,0)} %</div>
          <div style="font-size:15px;color:{C['ink2']};margin-top:6px">charge moyenne d'une capacité <b>fixe</b> dimensionnée pour {D['req_s_cible_arrondie']} req/s</div>
          <div style="height:1px;background:{C['line']};margin:14px 0"></div>
          <div class="num" style="font-size:34px;color:{C['deep']}">× {fr(D['ratio_pic_moyenne'],1)}</div>
          <div style="font-size:14px;color:{C['ink2']}">écart entre le pic et la moyenne</div></div>''')}</div>
      </div>
      <div style="margin-top:16px;font-size:15px;color:{C['ink2']}">➜ C'est <b style="color:{C['ink']}">l'enjeu central</b> de la comparaison : A garde cette capacité allumée en permanence, B la fait suivre la demande.</div></div>"""
    return page(body, w, h), w, h


def perimetre():
    w, h = 1600, 640
    inc = [("Calcul", "VM, conteneurs, fonctions"), ("Bases de données", "instances, stockage, réplicas"),
           ("Stockage", "disques, fichiers, objets, archives"), ("Réseau cloud", "répartiteur, NAT, CDN, sortie Internet"),
           ("Services managés", "DNS, files, e-mails, planificateur"), ("Exploitation", "sauvegardes 30 j, journaux 90 j, supervision")]
    exc = [("Terminaux des clients", "smartphones, PC"), ("Réseaux opérateurs", "Internet, box, 4G/5G"),
           ("Prestataires externes", "paiement, transporteurs"), ("Postes du back-office", "6 PC de l'équipe"),
           ("Développement & tests", "environnements hors production"), ("Logistique physique", "colis, entrepôt")]
    li = lambda xs, col: "".join(f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:12px"><div style="width:22px;height:22px;flex:none;border-radius:6px;background:{col};color:#fff;font-size:14px;display:flex;align-items:center;justify-content:center;margin-top:1px">{"✓" if col != C["muted"] else "–"}</div><div><b style="font-size:16px">{t}</b><div style="font-size:13.5px;color:{C["ink2"]}">{d}</div></div></div>' for t, d in xs)
    body = f"""<div style="padding:36px 50px"><div class="kicker">Périmètre de l'étude</div>
      <div class="h" style="font-size:30px;margin-top:4px">Ce qu'on compte, ce qu'on laisse de côté… et pourquoi c'est équitable</div>
      <div style="display:flex;gap:24px;margin-top:24px">
        <div style="flex:1.15;background:{C['mint']};border:2px solid {C['leaf']};border-radius:20px;padding:24px 26px">
          <div class="h" style="font-size:21px;color:{C['deep']};margin-bottom:14px">✓ Inclus — infrastructure AWS de production</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;column-gap:20px">{li(inc, C['leaf'])}</div>
          <div style="margin-top:6px;padding-top:12px;border-top:1px solid #BFE3D4;font-size:14.5px"><b>Émissions comptées :</b> électricité consommée (×PUE du centre de données × intensité carbone du réseau électrique) + fabrication des serveurs amortie (scope 3).</div></div>
        <div style="flex:1;background:#fff;border:2px dashed {C['muted']};border-radius:20px;padding:24px 26px">
          <div class="h" style="font-size:21px;color:{C['ink2']};margin-bottom:14px">– Exclu — identique pour A et B</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;column-gap:20px">{li(exc, C['muted'])}</div>
          <div style="margin-top:6px;padding-top:12px;border-top:1px solid {C['line']};font-size:14.5px">Ces postes pèsent autant dans A que dans B : ils <b>n'influencent pas</b> le classement. Ils seront cités en ordre de grandeur en S2.</div></div>
      </div>
      <div style="display:flex;gap:16px;margin-top:20px">
        {''.join(card(f'<div style="padding:14px 18px"><div style="font-size:12.5px;color:{C["muted"]};letter-spacing:.1em">{k}</div><div class="h" style="font-size:19px;margin-top:2px">{v}</div></div>', 'flex:1') for k, v in [("UNITÉ FONCTIONNELLE", "1 000 sessions servies"), ("UNITÉ SECONDAIRE", "1 commande"), ("HORIZON", "12 mois · année 2027"), ("RÉGION", "eu-west-3 Paris (A = B)")])}
      </div></div>"""
    return page(body, w, h), w, h


def parcours():
    """Parcours d'une page produit dans A et dans B."""
    w, h = 1600, 520

    def step(t, s, col, soft, icon=None):
        img = f'<img src="../assets/aws/{icon}.png" style="width:40px;height:40px">' if icon else ""
        return (f'<div style="width:190px;background:{soft};border:1.5px solid {col};border-radius:14px;padding:12px;text-align:center">'
                f'{img}<div class="h" style="font-size:16px;margin-top:4px">{t}</div><div style="font-size:12.5px;color:{C["ink2"]};line-height:1.3;margin-top:2px">{s}</div></div>')
    arrow = f'<div style="font-size:26px;color:{C["muted"]};align-self:center">→</div>'
    a = [step("Navigateur", "1 page produit = 1 HTML + 30 objets", C["muted"], "#fff", "user"),
         step("Répartiteur", "reçoit HTML <b>et</b> objets non cachés", C["A"], C["A_soft"], "elb-application-load-balancer"),
         step("VM EC2 x86", "calcule le HTML + lit et envoie chaque image", C["A"], C["A_soft"], "ec2"),
         step("EFS + RDS", "lecture fichiers images + requêtes SQL", C["A"], C["A_soft"], "rds")]
    b = [step("Navigateur", "1 page produit = 1 HTML + 30 objets", C["muted"], "#fff", "user"),
         step("CloudFront", "objets servis depuis le cache le plus proche", C["B"], C["B_soft"], "cloudfront"),
         step("Fargate ARM", "ne calcule que le HTML et les appels API", C["B"], C["B_soft"], "fargate"),
         step("Aurora Serverless", "requêtes SQL ; capacité ajustée", C["B"], C["B_soft"], "aurora")]

    def lane(tag, col, steps, note):
        return (f'<div style="display:flex;align-items:center;gap:14px;margin-top:22px"><div class="h" style="width:46px;height:46px;flex:none;border-radius:12px;background:{col};color:#fff;font-size:26px;display:flex;align-items:center;justify-content:center">{tag}</div>'
                f'{arrow.join(steps)}<div style="flex:1;font-size:14px;color:{C["ink2"]};padding-left:8px;line-height:1.35">{note}</div></div>')
    body = f"""<div style="padding:36px 50px"><div class="kicker">Même requête, deux trajets</div>
      <div class="h" style="font-size:30px;margin-top:4px">Le parcours d'une page produit</div>
      {lane('A', C['A'], a, '<b>Tout remonte au calcul.</b> Les VM servent aussi les images : du CPU et de la bande passante dépensés pour des fichiers qui ne changent jamais.')}
      {lane('B', C['B'], b, "<b>Le calcul ne voit que l'utile.</b> Le CDN absorbe la majorité des objets ; la part réellement mise en cache sera chiffrée en S2.")}
      <div style="margin-top:26px;font-size:14px;color:{C['ink2']}">Hypothèse commune : même page, même poids ({fr(HV['H07'],1)} Mo transférés en moyenne), même taux de cache navigateur ({int(HV['H06']*100)} %). Seul le <b style="color:{C['ink']}">chemin</b> change.</div></div>"""
    return page(body, w, h), w, h


def zitou_png():
    w, h = 300, 260
    body = f'<div style="display:flex;justify-content:center;padding-top:10px">{zitou(240)}</div>'
    return page(body, w, h, "#v{background:transparent!important}"), w, h


if __name__ == "__main__":
    jobs = []
    for name, fn in [("V01_couverture", couverture), ("V02_demarche", demarche), ("V03_carte_identite", identite),
                     ("V04_carte_fonctionnelle", fonctionnel), ("V05_entonnoir_charge", entonnoir),
                     ("V06_profil_horaire", profil_horaire), ("V07_saisonnalite", saisonnalite),
                     ("V08_paradoxe_du_pic", paradoxe), ("V09_perimetre", perimetre), ("V10_parcours_page_produit", parcours),
                     ("zitou", zitou_png)]:
        html, w, h = fn()
        jobs.append((OUT / f"{name}.png", html, w, h))
    render(jobs)
