"""Schémas d'architecture AWS A (IaaS) et B (cloud-native) — HTML/SVG → PNG.

Même squelette pour les deux schémas (mêmes positions utilisateurs / région / VPC / AZ)
afin que la comparaison visuelle soit « à périmètre égal ».
"""
from design import C, page, render, ROOT, fr, D, HV

ICON = "../assets/aws/{}.png"
W, H = 1800, 1170
OUT = ROOT / "S1_Application_Architectures" / "Schemas"

# ------------------------------------------------------------------ moteur
GROUP_STYLE = {
    "cloud":  dict(border=f"2px solid #232F3E", bg="rgba(255,255,255,.55)", tag="#232F3E", tagc="#fff"),
    "region": dict(border="2px dashed #00A4A6", bg="transparent", tag="#00A4A6", tagc="#fff"),
    "vpc":    dict(border="2px solid #8C4FFF", bg="rgba(140,79,255,.025)", tag="#8C4FFF", tagc="#fff"),
    "az":     dict(border="2px dashed #5A8DD6", bg="transparent", tag="transparent", tagc="#3A6DB6"),
    "pub":    dict(border="1.5px solid #7AA116", bg="rgba(122,161,22,.07)", tag="transparent", tagc="#5C7A10"),
    "priv":   dict(border="1.5px solid #00A4A6", bg="rgba(0,164,166,.06)", tag="transparent", tagc="#007A7C"),
    "asgA":   dict(border=f"2px dashed {C['A']}", bg="rgba(217,101,59,.05)", tag=C["A"], tagc="#fff"),
    "asgB":   dict(border=f"2px dashed {C['B']}", bg="rgba(10,138,158,.06)", tag=C["B"], tagc="#fff"),
}


def group(x, y, w, h, kind, label):
    s = GROUP_STYLE[kind]
    pad = "2px 10px" if s["tag"] != "transparent" else "4px 8px"
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:{s["border"]};'
            f'background:{s["bg"]};border-radius:10px"><div style="position:absolute;left:-1px;top:-1px;'
            f'background:{s["tag"]};color:{s["tagc"]};font-size:12.5px;font-weight:700;padding:{pad};'
            f'border-radius:9px 0 9px 0;white-space:nowrap">{label}</div></div>')


class Diagram:
    def __init__(self):
        self.nodes, self.html, self.edges, self.labels, self.groups = {}, [], [], [], []

    def node(self, nid, x, y, icon, title, sub="", w=150, mark=None):
        lines = (sub.count("<br>") + 1) if sub else 0
        self.nodes[nid] = (x, y, lines)
        img = (f'<img src="{ICON.format(icon)}" style="width:54px;height:54px;display:block;margin:0 auto">'
               if icon else "")
        mk = ""
        if mark:
            mk = (f'<div style="position:absolute;left:{w/2+16}px;top:-8px;width:26px;height:26px;border-radius:50%;'
                  f'background:{C["B"]};color:#fff;font:700 14px Bahnschrift;display:flex;align-items:center;'
                  f'justify-content:center;box-shadow:0 0 0 3px #fff">{mark}</div>')
        self.html.append(
            f'<div style="position:absolute;left:{x-w/2}px;top:{y-27}px;width:{w}px;text-align:center;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 2px #fff,0 0 1px #fff">{mk}{img}'
            f'<div style="font-size:13px;font-weight:700;line-height:1.15;margin-top:5px">{title}</div>'
            f'<div style="font-size:11px;color:{C["ink2"]};line-height:1.2;margin-top:2px">{sub}</div></div>')

    def anchor(self, nid, side):
        x, y, n = self.nodes[nid]
        return {"t": (x, y - 33), "b": (x, y + 52 + 14 * n), "l": (x - 36, y), "r": (x + 36, y)}[side]

    def edge(self, a, b, kind="flow", via=None, label=None, lpos=None, color=None):
        """a/b = (node, side) ; via = points intermédiaires ; sinon coude automatique."""
        p0, p1 = self.anchor(*a), self.anchor(*b)
        if via is None:
            if a[1] in "tb" and b[1] in "tb":
                my = (p0[1] + p1[1]) / 2
                via = [(p0[0], my), (p1[0], my)]
            elif a[1] in "lr" and b[1] in "lr":
                mx = (p0[0] + p1[0]) / 2
                via = [(mx, p0[1]), (mx, p1[1])]
            elif a[1] in "lr":
                via = [(p1[0], p0[1])]
            else:
                via = [(p0[0], p1[1])]
        pts = [p0, *via, p1]
        self.edges.append((pts, kind, color))
        if label:
            if lpos is None:
                i = len(pts) // 2
                lpos = ((pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2)
            self.label(lpos[0], lpos[1], label, kind)

    def label(self, x, y, text, kind="flow"):
        col = {"flow": C["ink2"], "dns": "#6B7A75", "event": C["B_dark"], "data": "#5A4FB0", "hot": C["A_dark"]}.get(kind, C["ink2"])
        self.labels.append(f'<div style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%);'
                           f'background:#fff;color:{col};font-size:11px;font-weight:600;padding:1px 7px;'
                           f'border-radius:8px;border:1px solid {C["line"]};white-space:nowrap">{text}</div>')

    def badge(self, x, y, text, tone="A", w=None, anchor="left"):
        bg, fg, bd = (C["A_soft"], C["A_dark"], C["A"]) if tone == "A" else (C["B_soft"], C["B_dark"], C["B"])
        width = f"width:{w}px;" if w else "white-space:nowrap;"
        tr = "translateX(-50%)" if anchor == "center" else "none"
        self.html.append(f'<div style="position:absolute;left:{x}px;top:{y}px;transform:{tr};{width}background:{bg};color:{fg};'
                         f'border-left:4px solid {bd};font-size:11.5px;font-weight:600;line-height:1.3;'
                         f'padding:5px 9px;border-radius:6px;box-shadow:0 1px 2px rgba(0,0,0,.06)">{text}</div>')

    def svg(self):
        style = {"flow": (f"{C['ink']}", "", 2.2), "dns": ("#8A9893", "6 5", 1.8),
                 "event": (C["B"], "2 5", 2.4), "data": ("#6C5CC4", "8 5", 2.0)}
        out = [f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0" xmlns="http://www.w3.org/2000/svg"><defs>']
        for k, (col, _, _) in style.items():
            out.append(f'<marker id="m{k}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" '
                       f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
        out.append("</defs>")
        for pts, kind, color in self.edges:
            col, dash, sw = style[kind]
            d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
            out.append(f'<path d="{d}" fill="none" stroke="{color or col}" stroke-width="{sw}" stroke-dasharray="{dash}" '
                       f'stroke-linejoin="round" marker-end="url(#m{kind})"/>')
        out.append("</svg>")
        return "".join(out)


def skeleton(d, title, subtitle, tone):
    """Cadre commun : bandeau, AWS Cloud, région, VPC, AZ, sous-réseaux."""
    col, soft = (C["A"], C["A_soft"]) if tone == "A" else (C["B"], C["B_soft"])
    head = (f'<div style="position:absolute;left:0;top:0;width:{W}px;height:78px;background:{C["card"]};'
            f'border-bottom:1px solid {C["line"]};display:flex;align-items:center;padding:0 34px;gap:18px">'
            f'<div class="h" style="width:46px;height:46px;border-radius:12px;background:{col};color:#fff;'
            f'font-size:28px;display:flex;align-items:center;justify-content:center">{tone}</div>'
            f'<div><div class="h" style="font-size:26px">{title}</div>'
            f'<div style="font-size:14px;color:{C["ink2"]}">{subtitle}</div></div>'
            f'<div style="margin-left:auto;text-align:right;font-size:12.5px;color:{C["muted"]}">Projet 1 · Green Cloud · Dar Zitouna'
            f'<br>Charge identique A/B : {fr(HV["H01"])} sessions/mois · pic {fr(D["req_s_pic_black_friday"],1)} req/s · '
            f'cible {D["req_s_cible_arrondie"]} req/s</div></div>')
    g = [
        group(225, 112, 1550, 925, "cloud", "☁ AWS Cloud"),
        group(395, 150, 1365, 872, "region", "Région eu-west-3 · Paris"),
        group(560, 196, 835, 810, "vpc", "VPC 10.0.0.0/16"),
        group(585, 236, 385, 755, "az", "Zone de disponibilité A"),
        group(992, 236, 385, 755, "az", "Zone de disponibilité B"),
        group(598, 266, 360, 150, "pub", "Sous-réseau public"),
        group(1005, 266, 360, 150, "pub", "Sous-réseau public"),
        group(598, 438, 360, 274, "priv", "Sous-réseau privé · application"),
        group(1005, 438, 360, 274, "priv", "Sous-réseau privé · application"),
        group(598, 724, 360, 252, "priv", "Sous-réseau privé · données"),
        group(1005, 724, 360, 252, "priv", "Sous-réseau privé · données"),
    ]
    d.groups[:0] = [head] + g


def legend(items):
    cells = "".join(
        f'<div style="display:flex;align-items:center;gap:8px"><svg width="44" height="10"><line x1="0" y1="5" x2="44" y2="5" '
        f'stroke="{c}" stroke-width="2.4" stroke-dasharray="{dash}"/></svg><span>{t}</span></div>' for t, c, dash in items)
    return (f'<div style="position:absolute;left:34px;top:{H-62}px;width:{W-68}px;height:46px;display:flex;gap:30px;'
            f'align-items:center;font-size:12.5px;color:{C["ink2"]}">{cells}</div>')


LEG = [("Requêtes HTTPS", C["ink"], ""), ("Résolution DNS", "#8A9893", "6 5"),
       ("Événement asynchrone", C["B"], "2 5"), ("Données / réplication", "#6C5CC4", "8 5")]


def common_left(d):
    d.node("users", 110, 330, "users", "Clients", "web & mobile<br>55 % Europe · 45 % Tunisie")
    d.node("admins", 110, 640, "client", "Équipe Dar Zitouna", "back-office · 6 postes")
    d.node("r53", 310, 196, "route-53", "Route 53", "DNS")
    d.edge(("users", "t"), ("r53", "l"), kind="dns", via=[(110, 196)], label="DNS", lpos=(160, 196))


# ------------------------------------------------------------------ A
def archi_a():
    d = Diagram()
    common_left(d)
    d.node("igw", 560, 330, "internet-gateway", "Internet GW", "", w=110)
    d.node("alb", 981, 330, "elb-application-load-balancer", "Application LB", "répartit sur 2 AZ")
    d.node("nat", 1200, 330, "nat-gateway", "NAT Gateway", "→ API paiement / transporteur", w=130)
    d.groups.append(group(650, 466, 545, 228, "asgA", "ASG · min 2 · max 4"))
    d.node("ec2a", 820, 540, "ec2", "EC2 web + PHP", "x86 · Nginx + PHP-FPM<br>sert HTML <b>et</b> statiques")
    d.node("ec2b", 1080, 540, "ec2", "EC2 web + PHP", "x86 · réplique AZ B")
    d.node("work", 1290, 540, "ec2", "EC2 « worker »", "cron batch, images,<br>e-mails · 24/7", w=140)
    d.node("rdsA", 820, 815, "rds", "RDS MySQL", "instance principale<br>provisionnée 24/7")
    d.node("efs", 981, 815, "elastic-file-system-efs", "EFS", "médias partagés NFS", w=120)
    d.node("rdsB", 1180, 815, "rds", "RDS MySQL", "standby Multi-AZ<br>(passif)")
    d.node("ses", 1580, 300, "simple-email-service-ses", "Amazon SES", f"{fr(D['emails_mois'])} e-mails/mois")
    d.node("cw", 1580, 560, "cloudwatch", "CloudWatch", "métriques + journaux<br>conservés 90 j")
    d.node("bk", 1580, 820, "backup", "AWS Backup", "instantanés EBS + RDS<br>conservés 30 j")

    d.edge(("users", "r"), ("igw", "l"), label="HTTPS · pages + statiques", lpos=(395, 330))
    d.edge(("admins", "r"), ("igw", "l"), via=[(470, 640), (470, 330)])
    d.edge(("igw", "r"), ("alb", "l"), via=[], label="100 % du trafic", lpos=(770, 330))
    d.edge(("alb", "b"), ("ec2a", "t"), via=[(981, 427), (820, 427)])
    d.edge(("alb", "b"), ("ec2b", "t"), via=[(981, 427), (1080, 427)])
    d.edge(("ec2a", "b"), ("rdsA", "t"), label="SQL", lpos=(775, 704))
    d.edge(("ec2b", "b"), ("rdsA", "t"), via=[(1080, 704), (820, 704)])
    d.edge(("ec2a", "r"), ("efs", "t"), via=[(945, 540), (945, 760), (981, 760)], kind="data", label="NFS", lpos=(945, 600))
    d.edge(("rdsA", "b"), ("rdsB", "b"), via=[(820, 935), (1180, 935)], kind="data", label="réplication synchrone",
           lpos=(985, 935))
    d.edge(("work", "r"), ("ses", "l"), via=[(1460, 540), (1460, 300)], kind="flow", label="SMTP", lpos=(1460, 420))
    d.edge(("rdsB", "r"), ("bk", "l"), via=[(1460, 815), (1460, 820)], kind="data", label="snapshots", lpos=(1300, 815))

    # points chauds énergétiques
    d.badge(405, 700, "Pas de CDN : les<br><b>" + fr(D["req_static_mois"] / 1e6, 1) + " M</b> objets statiques/mois<br>remontent jusqu'aux VM", "A", w=145)
    d.badge(664, 652, "⚡ 2 VM allumées 24/7, dimensionnées pour 20 req/s", "A")
    d.badge(1213, 640, "⚡ allumé 24 h/24<br>pour 30 min de batch/j", "A", w=150)
    d.badge(612, 900, "⚡ capacité fixe 24/7", "A")
    d.badge(1225, 900, "⚡ standby passif 24/7", "A")
    d.badge(255, 1050, "<b>Points chauds énergétiques</b> : ⚡ capacité dimensionnée pour le pic et allumée 24/7 · ⚡ pas de CDN (statiques servis par les VM) · "
            "⚡ worker inactif 98 % du temps · ⚡ standby passif · processeurs x86", "A")
    d.html.append(legend(LEG))
    skeleton(d, "Architecture A · IaaS classique « lift & shift »",
             "Machines virtuelles EC2 x86 derrière un répartiteur, base MySQL provisionnée — le modèle hébergement traditionnel transposé au cloud", "A")
    return page("".join(d.groups) + d.svg() + "".join(d.html) + "".join(d.labels), W, H)


# ------------------------------------------------------------------ B
def archi_b():
    d = Diagram()
    common_left(d)
    d.node("cf", 310, 380, "cloudfront", "CloudFront", "CDN · cache en périphérie<br>Brotli · HTTP/3", mark="1")
    d.node("s3", 478, 590, "simple-storage-service-s3", "S3 statiques", "images WebP, CSS, JS", w=140, mark="6")
    d.node("lres", 478, 830, "lambda", "λ Redimension.", "arm64 · à l'upload", w=140, mark="5")
    d.node("igw", 560, 330, "internet-gateway", "Internet GW", "", w=110)
    d.node("alb", 981, 330, "elb-application-load-balancer", "Application LB", "pages dynamiques seules")
    d.node("nat", 1200, 330, "nat-gateway", "NAT Gateway", "→ API paiement / transporteur", w=130)
    d.groups.append(group(650, 466, 660, 228, "asgB", "Fargate · 2→8"))
    d.node("fa", 820, 540, "fargate", "Tâche Fargate", "ARM64 Graviton<br>PHP-FPM conteneurisé", mark="2")
    d.node("fb", 1180, 540, "fargate", "Tâche Fargate", "ARM64 · réplique AZ B", mark="3")
    d.node("aw", 820, 815, "aurora", "Aurora Serverless v2", "MySQL · écriture<br>capacité élastique (ACU)", w=160, mark="4")
    d.node("ar", 1180, 815, "aurora", "Aurora Serverless v2", "lecteur AZ B<br>bascule automatique", w=160)
    d.node("sqs", 1500, 300, "simple-queue-service-sqs", "SQS", "file e-mails", w=110)
    d.node("lmail", 1660, 300, "lambda", "λ E-mails", "arm64", w=110)
    d.node("ses", 1660, 520, "simple-email-service-ses", "Amazon SES", f"{fr(D['emails_mois'])} e-mails/mois", w=130)
    d.node("evb", 1500, 700, "eventbridge", "EventBridge", "planif. 02:00", w=110)
    d.node("lbat", 1660, 700, "lambda", "λ Batch nuit", "≈ 30 min/j · arm64", w=120, mark="5")
    d.node("cw", 1500, 880, "cloudwatch", "CloudWatch", "journaux 14 j", w=110)
    d.node("gl", 1660, 880, "s3-glacier", "S3 Glacier", "archives 14 → 90 j", w=120, mark="6")

    d.edge(("users", "r"), ("cf", "l"), via=[(200, 330), (200, 380)], label="HTTPS", lpos=(200, 355))
    d.edge(("admins", "r"), ("cf", "l"), via=[(200, 640), (200, 380)])
    d.edge(("cf", "r"), ("igw", "l"), via=[(440, 380), (440, 330)], label="défauts de cache", lpos=(440, 356))
    d.edge(("cf", "b"), ("s3", "l"), via=[(310, 520), (380, 520), (380, 590)], label="statiques", lpos=(345, 520))
    d.edge(("s3", "b"), ("lres", "t"), kind="event", label="upload → miniatures", lpos=(478, 735))
    d.edge(("igw", "r"), ("alb", "l"), via=[], label="HTML + API seulement", lpos=(770, 330))
    d.edge(("alb", "b"), ("fa", "t"), via=[(981, 427), (820, 427)])
    d.edge(("alb", "b"), ("fb", "t"), via=[(981, 427), (1180, 427)])
    d.edge(("fa", "b"), ("aw", "t"), label="SQL", lpos=(775, 704))
    d.edge(("fb", "b"), ("aw", "t"), via=[(1180, 704), (820, 704)])
    d.edge(("aw", "b"), ("ar", "b"), via=[(820, 935), (1180, 935)], kind="data", label="stockage partagé Aurora",
           lpos=(985, 935))
    d.edge(("fb", "r"), ("sqs", "l"), via=[(1420, 540), (1420, 300)], kind="event", label="commande validée", lpos=(1420, 420))
    d.edge(("sqs", "r"), ("lmail", "l"), kind="event")
    d.edge(("lmail", "b"), ("ses", "t"), kind="flow")
    d.edge(("evb", "r"), ("lbat", "l"), kind="event")
    d.edge(("cw", "r"), ("gl", "l"), kind="data")

    d.badge(255, 1050, "<b>Leviers de sobriété</b> : ① cache CDN · ② processeurs ARM Graviton · ③ mise à l'échelle 2→8 · "
            "④ base qui suit la charge · ⑤ calcul à l'événement (0 serveur inactif) · ⑥ stockage par niveaux", "B")
    d.html.append(legend(LEG))
    skeleton(d, "Architecture B · Cloud-native sobre",
             "CDN + conteneurs ARM élastiques + base serverless + fonctions à l'événement — on ne paie (et ne consomme) que ce qui sert", "B")
    return page("".join(d.groups) + d.svg() + "".join(d.html) + "".join(d.labels), W, H)


if __name__ == "__main__":
    render([(OUT / "SCH_A_IaaS_classique.png", archi_a(), W, H),
            (OUT / "SCH_B_Cloud_native_sobre.png", archi_b(), W, H)])
