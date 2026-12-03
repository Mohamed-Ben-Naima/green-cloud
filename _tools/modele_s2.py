"""Séance 2 — dimensionnement, coût et CO2e de A et B (source unique des chiffres S2).

Entrées : Donnees/hypotheses.json (S1), Donnees/prix_aws.json (prix gelés), registres Z (dimensionnement),
K (coefficients carbone) et G (pratiques GreenOps) ci-dessous.
Sortie  : Donnees/resultats_s2.json  (puis classeur_s2.py remplit les onglets S2 du classeur).

Méthode
  * Simulation horaire sur 12 mois (24 h × 12 mois, 730 h/mois, jour de Black Friday isolé en novembre).
  * A : 2 à 4 VM m6i.large (cible CPU 60 %) ; B : tâches Fargate ARM (2 à 8) et Aurora Serverless v2.
  * Coût = quantité × prix public à la demande (USD), converti en € au taux Z90.
  * CO2e (méthode Cloud Carbon Footprint) :
      énergie = Σ vCPU·h × (Wmin + u·(Wmax−Wmin)) + Go·h × coef. mémoire + To·h × coef. stockage × réplication
                + Go transférés × coef. réseau ;   × PUE ;   × facteur d'émission de la région
      fabrication (scope 3) = empreinte du serveur hôte × (vCPU alloués / vCPU de l'hôte) × (heures / durée de vie)
"""
import json, math, copy
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DATA = TOOLS.parent / "Donnees"
S1 = json.loads((DATA / "hypotheses.json").read_text(encoding="utf-8"))
PRIX = json.loads((DATA / "prix_aws.json").read_text(encoding="utf-8"))
HV = {h["id"]: h["valeur"] for h in S1["hypotheses"]}
D1 = S1["derive"]
HOURLY = S1["profil_horaire"]
SEASON = list(S1["saison"].values())
MONTHS = list(S1["saison"].keys())
HPM = 730
DAYS = HPM / 24

# ------------------------------------------------------------ registre Z : dimensionnement (identique A/B sauf mention)
Z = [
    ("Z01", "Charge", "Temps CPU par requête dynamique (PHP 8 + OPcache)", 0.08, "vCPU·s/req",
     "1 rendu HTML (~150 ms) + 2 appels AJAX (~40 ms) ; même code pour A et B, aucune prime de performance donnée à ARM (prudent)."),
    ("Z02", "Charge", "Temps CPU par objet statique servi par un serveur", 0.002, "vCPU·s/req", "nginx, fichier en cache noyau (A uniquement : en B le CDN et S3 servent les statiques)."),
    ("Z03", "Charge", "Temps CPU base de données par requête dynamique", 0.01, "vCPU·s/req", "Requêtes indexées, catalogue en mémoire tampon."),
    ("Z04", "Charge", "Taux d'utilisation CPU visé pour la mise à l'échelle", 0.60, "ratio", "Marge de réaction avant saturation (p95 < 500 ms)."),
    ("Z05", "Charge", "Charge de fond d'un serveur allumé (OS, agents, health checks)", 0.03, "ratio", "Hypothèse prudente, non mesurée."),
    ("Z10", "Archi A", "Serveurs web : type, minimum, maximum", "m6i.large · 2 · 4", "", "x86, 2 vCPU/8 Gio : 2 VM couvrent 30 req/s à 60 % de CPU (≥ cible 20 req/s), 1 par AZ."),
    ("Z11", "Archi A", "Serveur worker (batch, e-mails, miniatures)", "t3.medium 24/7", "", "Recopie du serveur de tâches existant."),
    ("Z12", "Archi A", "Base RDS MySQL", "db.m6i.large Multi-AZ", "", "Plus petite classe non « burstable » recommandée en production ; standby synchrone passif."),
    ("Z13", "Archi A", "Stockage RDS provisionné (gp3)", 100, "Go", "Taille reprise de l'ancien serveur (base 12 Go + croissance + marge)."),
    ("Z14", "Archi A", "Disques EBS gp3 par VM", 30, "Go", "Système + application."),
    ("Z20", "Archi B", "Taille d'une tâche Fargate ARM", "0,5 vCPU · 1 Go", "", "PHP-FPM : 1 Go pour 0,5 vCPU."),
    ("Z21", "Archi B", "Tâches minimum / maximum", "2 · 8", "", "1 tâche par AZ en permanence ; 8 tâches = 4 vCPU = même capacité de pic que A (30 req/s)."),
    ("Z22", "Archi B", "Aurora Serverless v2 : writer min / lecteur", "1 ACU · 1 ACU", "", "1 ACU = 2 Gio de cache. AWS fixe une seule plage de capacité pour tout le cluster : le lecteur a donc le même minimum que le writer (corrigé en v1.1). Lecteur en tier de promotion 2."),
    ("Z23", "Archi B", "E/S Aurora par requête dynamique", 20, "E/S/req", "Lectures hors cache + écritures (commandes, sessions)."),
    ("Z24", "Archi B", "Taux de succès du cache CDN (statiques)", 0.95, "ratio", "Versionnement des fichiers, TTL 30 jours."),
    ("Z25", "Archi B", "Part des octets en HTML/API (le reste = statiques)", 0.10, "ratio", "Page de 1 Mo : ~100 Ko de HTML/JSON, 900 Ko d'images/CSS/JS."),
    ("Z26", "Archi B", "Lambda : miniatures (mémoire × durée par image)", "2 Go × 3 s", "", "4 tailles WebP par image importée."),
    ("Z27", "Archi B", "Lambda : e-mails (mémoire × durée par e-mail)", "0,25 Go × 0,3 s", "", "Appel API SES."),
    ("Z28", "Archi B", "Lambda : batch nocturne", "1 vCPU (1 769 Mo) × 30 min/j", "", "Même travail que le worker A (T01), découpé en 3 lots de 10 min."),
    ("Z30", "Commun", "Données traitées par la passerelle NAT", 10, "Go/mois", "Mises à jour, images de conteneur, API de paiement ; identique A/B."),
    ("Z31", "Commun", "Adresses IPv4 publiques", 3, "adresses", "2 pour l'ALB (2 AZ) + 1 pour la NAT ; identique A/B."),
    ("Z32", "Commun", "Requêtes DNS Route 53", 1.5, "M/mois", "Identique A/B."),
    ("Z33", "Commun", "Taux de modification quotidien de la base (sauvegardes)", 0.015, "ratio/jour", "30 jours de rétention (D09)."),
    ("Z34", "Commun", "Rétention CloudWatch avant archivage (B)", 14, "jours", "A garde 90 jours dans CloudWatch ; B archive dans S3 Glacier jusqu'à 90 jours (D08 respecté)."),
    ("Z35", "Archi B", "CDN : temps CPU en périphérie par requête (v1.1)", 0.001, "vCPU·s/req", "Terminaison TLS + lecture du cache sur le point de présence CloudFront (estimation prudente)."),
    ("Z36", "Archi B", "CDN : copies du cache en périphérie (v1.1)", 10, "points de présence", "Contenu statique (médias + CSS/JS) dupliqué sur ~10 points de présence européens."),
    ("Z37", "Archi B", "CloudFront : prix de sortie hors Europe (test)", 0.11, "$/Go", "Price List API, zones Afrique du Sud et Moyen-Orient. Le cas de base suppose une diffusion depuis l'Europe."),
    ("Z90", "Commun", "Taux de change", 0.91, "€/USD", "Cours de référence BCE du 19/11/2026 : 1 € = 1,0992 $, soit 0,9098 €/$ (corrigé en v1.1)."),
]
# ------------------------------------------------------------ registre K : coefficients carbone (CCF, gelés le jour de l'extraction)
K_SRC = "Cloud Carbon Footprint : docs/methodology + AwsFootprintEstimationConstants.ts + ccf-coefficients/coefficients-aws-embodied.csv"
K = [
    ("K01", "Énergie", "Puissance par vCPU, Intel Ice Lake (m6i) min / max", "0,77 / 3,76", "W", K_SRC),
    ("K02", "Énergie", "Puissance par vCPU, Intel Cascade Lake (t3) min / max", "0,69 / 4,06", "W", K_SRC),
    ("K03", "Énergie", "Puissance par vCPU, AWS Graviton min / max", "0,47 / 1,69", "W", K_SRC),
    ("K04", "Énergie", "Puissance par vCPU, moyenne AWS (Aurora Serverless) min / max", "0,74 / 3,5", "W", K_SRC),
    ("K05", "Énergie", "Coefficient mémoire", 0.000392, "kWh/Go·h", K_SRC + " (v1.1 : règle CCF pour A, soit 1,875 Go par vCPU m6i et rien pour les instances burstable ; toute la mémoire pour Fargate, Lambda et Aurora, choix défavorable à B)"),
    ("K06", "Énergie", "Stockage SSD / HDD", "1,2 / 0,65", "Wh/To·h", K_SRC),
    ("K07", "Énergie", "Réseau", 0.001, "kWh/Go", K_SRC),
    ("K08", "Énergie", "PUE AWS", 1.135, "", K_SRC),
    ("K09", "Réplication", "EBS 2 · Multi-AZ 2 · EFS 3 · S3 6 · Aurora 6 · sauvegardes 3 · ECR 3", "", "×", K_SRC),
    ("K10", "Électricité", "Facteur d'émission Paris (eu-west-3)", 0.074, "kgCO2e/kWh", K_SRC),
    ("K11", "Électricité", "Facteur d'émission Francfort (eu-central-1)", 0.368, "kgCO2e/kWh", K_SRC),
    ("K12", "Électricité", "Facteur d'émission Irlande (eu-west-1)", 0.305, "kgCO2e/kWh", K_SRC),
    ("K13", "Électricité", "Facteur d'émission Stockholm (eu-north-1)", 0.008, "kgCO2e/kWh", K_SRC),
    ("K20", "Fabrication", "Hôte m6i (128 vCPU)", 1788.46, "kgCO2e", K_SRC),
    ("K21", "Fabrication", "Hôte t3 / m5 (96 vCPU)", 1610.79, "kgCO2e", K_SRC),
    ("K22", "Fabrication", "Hôte Graviton m6g (64 vCPU), Fargate ARM et Lambda", 1333.12, "kgCO2e", K_SRC),
    ("K23", "Fabrication", "Hôte Graviton r6g (64 vCPU), Aurora Serverless", 1688.46, "kgCO2e", K_SRC),
    ("K24", "Fabrication", "Durée de vie d'un serveur", 35040, "h", K_SRC + " (4 ans)"),
    ("K25", "Fabrication", "Base de CPU des instances t3.medium et t4g.medium (borne basse)", 0.20, "ratio", "Documentation AWS (burstable baseline) et constante CCF BURSTABLE_INSTANCE_BASELINE_UTILIZATION"),
    ("K30", "Conversion", "Équivalent voiture thermique", 0.142, "kgCO2e/km", "API Impact CO2 (ADEME), voiture thermique, construction incluse, consultée le 02/12/2026"),
]

KM = next(k[3] for k in K if k[0] == "K30")
WATTS = {"icelake": (0.77, 3.76), "cascade": (0.69, 4.06), "graviton": (0.47, 1.69), "avg": (0.74, 3.5)}
HOST = {"m6i": (1788.46, 128), "t3": (1610.79, 96), "m6g": (1333.12, 64), "r6g": (1688.46, 64)}
REPL = {"ebs": 2, "maz": 2, "efs": 3, "s3": 6, "aurora": 6, "backup": 3, "ecr": 3, "logs": 3}
M6I_SURPLUS = (512 - 2 * 136) / 128   # Go par vCPU : m6i.32xlarge 512 Go, 2 puces Ice Lake à 136 Go (CCF)
SSD, HDD, MEM, NET, PUE, LIFE = 1.2, 0.65, 0.000392, 0.001, 1.135, 35040
EF = {"eu-west-3": 0.074, "eu-central-1": 0.368, "eu-west-1": 0.305, "eu-north-1": 0.008}
REGION_LIB = {"eu-west-3": "Paris", "eu-central-1": "Francfort", "eu-west-1": "Irlande", "eu-north-1": "Stockholm"}

FAMILLES = ["Calcul", "Base de données", "Réseau et diffusion", "Stockage et sauvegardes", "Observabilité", "Messagerie et DNS"]

BASE = dict(region="eu-west-3", trafic=1.0, poids=HV["H07"], cache_nav=HV["H06"], cdn_html=0.0,
            task_vcpu=0.5, task_gb=1.0, task_min=2, task_max=8, acu_min_jour=1.0, acu_min_nuit=1.0,
            logs_go=HV["D07"], cw_jours_B=14, util_ccf=None, vie_h=LIFE, mem_coef=True, usd_eur=0.86,
            remise_calcul=0.0, remise_bdd=0.0,
            logs_archive="gir", reader_follow=False, cdn_edge=True, free_tier=False, a_opt=False,
            mem_mode="ccf", aurora_commun=True, plafonds=True, emb_burst=1.0, ef=None, remise_bdd_B=None, cf_hors_ue=0.0)   # v1.1 (corrections S3)
V10 = dict(logs_archive="glacier", cdn_edge=False, mem_mode="full", aurora_commun=False, usd_eur=0.86)                                    # paramètres du rendu S2 (v1.0)
ZV = {z[0]: z[3] for z in Z}
BASE["usd_eur"] = ZV["Z90"]; BASE["cw_jours_B"] = ZV["Z34"]


def ceil_to(x, step):
    return math.ceil(x / step - 1e-9) * step


def hours_profile(p):
    """Liste (mois, heure, poids_en_heures, charge_dyn_req_s, charge_stat_req_s) sur l'année."""
    avg = D1["req_s_moy"] * p["trafic"]
    sh = HV["H06"]
    static_avg = D1["req_static_mois"] / (HPM * 3600) * p["trafic"] * (1 - p["cache_nav"]) / (1 - sh)
    out = []
    for m, s in enumerate(SEASON):
        for h, c in enumerate(HOURLY):
            if m == 10:  # novembre : 1 jour de Black Friday ×P02, les autres jours rabaissés (volume du mois conservé)
                k_norm = (DAYS - HV["P02"]) / (DAYS - 1)
                out.append((m, h, DAYS - 1, avg * s * c * k_norm, static_avg * s * c * k_norm))
                out.append((m, h, 1, avg * s * c * HV["P02"], static_avg * s * c * HV["P02"]))
            else:
                out.append((m, h, DAYS, avg * s * c, static_avg * s * c))
    return out


class Acc:
    """Accumule les lignes d'une architecture."""
    def __init__(self, arch, p):
        self.arch, self.p, self.lines = arch, p, []
        self.pr = PRIX["regions"][p["region"]]["prix"] | PRIX["global"]
        self.ef = EF[p["region"]] if p["ef"] is None else p["ef"]

    def add(self, fam, comp, service, item, qty, unit, price_key=None, usd=None, cpu_kwh=0.0, mem_kwh=0.0,
            sto_kwh=0.0, net_kwh=0.0, emb_kg=0.0, note="", identique=False, remise=0.0):
        """qty, kWh et kg sur 12 mois ; usd recalculé si price_key."""
        if usd is None:
            usd = qty * self.pr[price_key] if price_key else 0.0
        usd *= (1 - remise)
        kwh = cpu_kwh + mem_kwh + sto_kwh + net_kwh
        self.lines.append(dict(arch=self.arch, famille=fam, composant=comp, service=service, item=item, qte_an=qty,
                               unite=unit, prix_cle=price_key, prix_usd=self.pr.get(price_key) if price_key else None,
                               usd_an=usd, eur_an=usd * self.p["usd_eur"], kwh_cpu=cpu_kwh, kwh_mem=mem_kwh,
                               kwh_sto=sto_kwh, kwh_net=net_kwh, kwh_it=kwh, kwh_dc=kwh * PUE,
                               kg_op=kwh * PUE * self.ef, kg_emb=emb_kg, kg=kwh * PUE * self.ef + emb_kg,
                               note=note, identique=identique))


def cpu_energy(vcpu_h, util, arch_key, p, part=1.0):
    """part = part de veille imputée (1 = vCPU entier ; 0,20 = base de performance d'une instance burstable)."""
    if p["util_ccf"] is not None:
        util = p["util_ccf"]
    lo, hi = WATTS[arch_key]
    return vcpu_h * (part * lo + util * (hi - lo)) / 1000


def embodied(vcpu_h, host, p):
    tot, n = HOST[host]
    return tot * vcpu_h / (n * p["vie_h"])


def sto_kwh(go, months, kind, repl, ssd=True):
    return go / 1000 * (SSD if ssd else HDD) * HPM * months * REPL[repl] / 1000


def compute(p=None):
    p = {**BASE, **(p or {})}
    prof = hours_profile(p)
    cible, fond = ZV["Z04"], ZV["Z05"]
    cpu_req, cpu_stat, cpu_db = ZV["Z01"], ZV["Z02"], ZV["Z03"]
    mem = (lambda x: x) if p["mem_coef"] else (lambda x: 0.0)

    def memA(vcpu_h, gb_h, burst):
        """kWh mémoire de A : 'full' = toute la mémoire (v1.0) ; 'ccf' = surplus par rapport à la base SPECpower."""
        if not p["mem_coef"]:
            return 0.0
        if p["mem_mode"] == "full":
            return gb_h * MEM
        return 0.0 if burst else vcpu_h * M6I_SURPLUS * MEM

    page_go = p["poids"] / 1000
    pages_an = D1["pages_mois"] * 12 * p["trafic"]
    go_an = pages_an * page_go
    req_dyn_an = D1["req_dyn_mois"] * 12 * p["trafic"]
    req_dyn_front_an = D1["req_dyn_front_mois"] * 12 * p["trafic"]
    req_stat_an = sum(w * 3600 * st for (_, _, w, _, st) in prof)
    emails_an = D1["emails_mois"] * 12 * p["trafic"]
    db_go_moy = HV["D05"] + HV["D06"] * 6.5
    medias = D1["medias_go"]
    backup_db = db_go_moy * (1 + ZV["Z33"] * HV["D09"])
    res = {}

    # ====================================================================== A
    a = Acc("A", p)
    # variante « A optimisée » (test S3) : mêmes composants, tailles ajustées, worker supprimé (tâches en cron sur les VM web)
    web_key, web_mem, web_w, web_host, web_lib = (("ec2_t3_medium", 4, "cascade", "t3", "t3.medium x86") if p["a_opt"]
                                                  else ("ec2_m6i_large", 8, "icelake", "m6i", "m6i.large x86"))
    inst_h = vcpu_h = cpu_wh = 0.0
    hourly_A = []
    for (m, h, w, dyn, st) in prof:
        load = dyn * cpu_req + st * cpu_stat
        n = min(4 if p["plafonds"] else 10 ** 6, max(2, math.ceil(load / (2 * cible) - 1e-9)))
        u = fond + load / (2 * n)
        inst_h += n * w; vcpu_h += 2 * n * w
        lo, hi = WATTS[web_w]
        uu = p["util_ccf"] if p["util_ccf"] is not None else u
        cpu_wh += 2 * n * w * ((p["emb_burst"] if p["a_opt"] else 1) * lo + uu * (hi - lo))
        if m == 10 and w == 1: hourly_A.append(n)
    a.add("Calcul", "Serveurs web (ASG)", "EC2", web_lib, inst_h, "instance·h", web_key,
          cpu_kwh=cpu_wh / 1000, mem_kwh=memA(vcpu_h, inst_h * web_mem, p["a_opt"]), emb_kg=embodied(vcpu_h, web_host, p) * (p["emb_burst"] if p["a_opt"] else 1), remise=p["remise_calcul"],
          note=f"{inst_h / 12 / HPM:.2f} VM en moyenne")
    # travail du worker en vCPU·s : batch (1 vCPU) + miniatures (2 vCPU-équiv. × 3 s ramenés à 1 vCPU) + e-mails
    work_s = HV["T01"] * 60 * DAYS * 12 + HV["D10"] * 12 * 3 + emails_an * 0.3 * 0.25
    u_w = fond + work_s / (2 * HPM * 12 * 3600)
    if not p["a_opt"]:
        a.add("Calcul", "Serveur worker", "EC2", "t3.medium x86 24/7", HPM * 12, "instance·h", "ec2_t3_medium",
              cpu_kwh=cpu_energy(2 * HPM * 12, u_w, "cascade", p, p["emb_burst"]), mem_kwh=memA(0, HPM * 12 * 4, True),
              emb_kg=embodied(2 * HPM * 12, "t3", p) * p["emb_burst"], remise=p["remise_calcul"], note=f"utilisation moyenne {u_w:.0%}")
    nvol = 2 if p["a_opt"] else 3
    a.add("Stockage et sauvegardes", "Disques des VM", "EBS", "gp3", nvol * ZV["Z14"] * 12, "Go·mois", "ebs_gp3",
          sto_kwh=sto_kwh(nvol * ZV["Z14"], 12, "ssd", "ebs"))
    db_load = sum(w * dyn for (_, _, w, dyn, _) in prof) / (HPM * 12) * cpu_db
    u_db = fond + db_load / 2
    db_key, db_mem, db_w, db_host, db_lib = (("rds_t4g_medium_maz", 8, "graviton", "m6g", "db.t4g.medium Multi-AZ") if p["a_opt"]
                                             else ("rds_m6i_large_maz", 16, "icelake", "m6i", "db.m6i.large Multi-AZ"))
    a.add("Base de données", "RDS MySQL primaire + standby", "RDS", db_lib, HPM * 12, "instance·h",
          db_key, cpu_kwh=sum(cpu_energy(2 * HPM * 12, x, db_w, p, p["emb_burst"] if p["a_opt"] else 1) for x in (u_db, fond)),
          mem_kwh=memA(4 * HPM * 12, HPM * 12 * db_mem, p["a_opt"]), emb_kg=embodied(4 * HPM * 12, db_host, p) * (p["emb_burst"] if p["a_opt"] else 1), remise=p["remise_bdd"],
          note=f"primaire {u_db:.1%}, standby {fond:.0%} d'utilisation")
    a.add("Base de données", "Stockage RDS", "RDS", "gp3 Multi-AZ", ZV["Z13"] * 12, "Go·mois", "rds_gp3_maz",
          sto_kwh=sto_kwh(ZV["Z13"], 12, "ssd", "maz"))
    a.add("Base de données", "Sauvegardes RDS (30 j)", "RDS", "inclus jusqu'à 100 Go", max(0, backup_db - ZV["Z13"]) * 12, "Go·mois",
          "rds_backup", sto_kwh=sto_kwh(backup_db, 12, "hdd", "backup", ssd=False), note=f"{backup_db:.0f} Go ≤ 100 Go gratuits")
    a.add("Stockage et sauvegardes", "Médias partagés", "EFS", "Standard", medias * 12, "Go·mois", "efs_std",
          sto_kwh=sto_kwh(medias, 12, "ssd", "efs"))
    a.add("Stockage et sauvegardes", "Sauvegarde des médias", "AWS Backup", "EFS (chaud)", medias * 1.1 * 12, "Go·mois",
          "backup_efs", sto_kwh=sto_kwh(medias * 1.1, 12, "hdd", "backup", ssd=False), identique=True)
    a.add("Réseau et diffusion", "Répartiteur de charge", "ALB", "heures", HPM * 12, "h", "alb_h", identique=True)
    a.add("Réseau et diffusion", "Répartiteur de charge", "ALB", "LCU (100 % des octets)", go_an, "LCU·h", "alb_lcu")
    a.add("Réseau et diffusion", "Sortie Internet", "Data Transfer", "région → Internet", go_an, "Go", "dt_out",
          net_kwh=go_an * NET, identique=True, note="mêmes octets que B (via CloudFront)")
    common(a, p, emails_an)
    a.add("Observabilité", "Journaux 90 j", "CloudWatch", "ingestion", p["logs_go"] * 12, "Go", "cw_ingest", identique=True)
    a.add("Observabilité", "Journaux 90 j", "CloudWatch", "stockage", p["logs_go"] * 3 * 12, "Go·mois", "cw_store",
          sto_kwh=sto_kwh(p["logs_go"] * 3, 12, "hdd", "logs", ssd=False))
    res["A"] = a.lines

    # ====================================================================== B
    b = Acc("B", p)
    t_h = vcpu_h = cpu_wh = acu_w = acu_cpu_wh = 0.0
    hourly_B, hourly_acu = [], []
    for (m, h, w, dyn, st) in prof:
        load = dyn * cpu_req * (1 - p["cdn_html"])
        n = min(p["task_max"] if p["plafonds"] else 10 ** 6, max(p["task_min"], math.ceil(load / (p["task_vcpu"] * cible) - 1e-9)))
        u = fond + load / (n * p["task_vcpu"])
        t_h += n * w; vcpu_h += n * p["task_vcpu"] * w
        lo, hi = WATTS["graviton"]
        uu = p["util_ccf"] if p["util_ccf"] is not None else u
        cpu_wh += n * p["task_vcpu"] * w * (lo + uu * (hi - lo))
        dbl = dyn * cpu_db * (1 - p["cdn_html"])
        amin = p["acu_min_nuit"] if 0 <= h < 7 else p["acu_min_jour"]
        wr = max(amin, ceil_to(dbl / (0.25 * cible), 0.5))
        acu = wr + (wr if p["reader_follow"] else (amin if p["aurora_commun"] else 0.5))     # writer + lecteur (0,5 ACU, ou même capacité si tier 0-1)
        acu_w += acu * w
        lo2, hi2 = WATTS["avg"]
        ua = fond + dbl / (acu * 0.25)
        ua = p["util_ccf"] if p["util_ccf"] is not None else ua
        acu_cpu_wh += acu / 4 * w * (lo2 + ua * (hi2 - lo2))
        if m == 10 and w == 1: hourly_B.append(n); hourly_acu.append(acu)
    b.add("Calcul", "Tâches web Fargate ARM", "Fargate", "vCPU", vcpu_h, "vCPU·h", "fargate_arm_vcpu",
          cpu_kwh=cpu_wh / 1000, emb_kg=embodied(vcpu_h, "m6g", p), remise=p["remise_calcul"],
          note=f"{t_h / 12 / HPM:.2f} tâches en moyenne")
    b.add("Calcul", "Tâches web Fargate ARM", "Fargate", "mémoire", t_h * p["task_gb"], "Go·h", "fargate_arm_gb",
          mem_kwh=mem(t_h * p["task_gb"] * MEM), remise=p["remise_calcul"])
    gbs = (HV["D10"] * 12 * 2 * 3) + emails_an * 0.25 * 0.3 + HV["T01"] * 60 * DAYS * 12 * 1.769
    lam_vcpu_h = gbs / 1.792 / 3600
    b.add("Calcul", "Fonctions Lambda arm64", "Lambda", "Go·s", gbs, "Go·s", "lambda_arm_gbs",
          cpu_kwh=cpu_energy(lam_vcpu_h, 0.5, "graviton", p), mem_kwh=mem(gbs / 3600 * MEM),
          emb_kg=embodied(lam_vcpu_h, "m6g", p), note="miniatures + e-mails + batch nocturne")
    inv = HV["D10"] * 12 + emails_an + 3 * DAYS * 12
    b.add("Calcul", "Fonctions Lambda arm64", "Lambda", "invocations", inv, "requête", "lambda_arm_req")
    b.add("Stockage et sauvegardes", "Image de conteneur", "ECR", "stockage", 1 * 12, "Go·mois", "ecr", sto_kwh=sto_kwh(1, 12, "ssd", "ecr"))
    b.add("Base de données", "Aurora Serverless v2 (writer + lecteur)", "Aurora", "ACU", acu_w, "ACU·h", "aurora_acu",
          cpu_kwh=acu_cpu_wh / 1000, mem_kwh=mem(acu_w * 2 * MEM), emb_kg=embodied(acu_w / 4, "r6g", p), remise=p["remise_bdd"] if p["remise_bdd_B"] is None else p["remise_bdd_B"],
          note=f"{acu_w / 12 / HPM:.2f} ACU en moyenne")
    b.add("Base de données", "Stockage Aurora", "Aurora", "stockage consommé", db_go_moy * 12, "Go·mois", "aurora_storage",
          sto_kwh=sto_kwh(db_go_moy, 12, "ssd", "aurora"))
    b.add("Base de données", "E/S Aurora", "Aurora", "E/S", req_dyn_an * ZV["Z23"] * (1 - p["cdn_html"]), "E/S", "aurora_io")
    b.add("Base de données", "Sauvegardes Aurora (30 j)", "Aurora", "au-delà du volume", max(0, backup_db - db_go_moy) * 12,
          "Go·mois", "aurora_backup", sto_kwh=sto_kwh(backup_db, 12, "hdd", "backup", ssd=False))
    b.add("Stockage et sauvegardes", "Médias (originaux + miniatures)", "S3", "Standard", medias * 12, "Go·mois", "s3_std",
          sto_kwh=sto_kwh(medias, 12, "hdd", "s3", ssd=False))
    b.add("Stockage et sauvegardes", "Médias (originaux + miniatures)", "S3", "PUT", HV["D10"] * 12 * 5, "requête", "s3_put")
    b.add("Stockage et sauvegardes", "Médias (originaux + miniatures)", "S3", "GET (défauts de cache CDN)", req_stat_an * (1 - ZV["Z24"]), "requête", "s3_get")
    b.add("Stockage et sauvegardes", "Sauvegarde des médias", "AWS Backup", "S3 (chaud)", medias * 1.1 * 12, "Go·mois",
          "backup_s3", sto_kwh=sto_kwh(medias * 1.1, 12, "hdd", "backup", ssd=False), identique=True)
    b.add("Réseau et diffusion", "CDN", "CloudFront", "sortie Europe", go_an, "Go", "cf_out_eu", net_kwh=go_an * NET,
          note="mêmes octets que A")
    if p["cf_hors_ue"]:
        b.add("Réseau et diffusion", "CDN", "CloudFront", "supplément zone hors Europe", go_an * p["cf_hors_ue"], "Go", None,
              usd=go_an * p["cf_hors_ue"] * (ZV["Z37"] - b.pr["cf_out_eu"]))
    cf_req = req_stat_an + req_dyn_front_an + HV["H04"] * 12 * p["trafic"]
    b.add("Réseau et diffusion", "CDN", "CloudFront", "requêtes HTTPS", cf_req, "requête", "cf_https")
    if p["cdn_edge"]:
        e_vcpu_h = cf_req * ZV["Z35"] / 3600
        cache_go = medias + 1.0
        b.add("Réseau et diffusion", "CDN", "CloudFront", "serveurs de périphérie (inclus dans le prix)", e_vcpu_h, "vCPU·h", None, usd=0.0,
              cpu_kwh=cpu_energy(e_vcpu_h, 0.5, "avg", p), emb_kg=embodied(e_vcpu_h, "t3", p),
              sto_kwh=cache_go * ZV["Z36"] / 1000 * SSD * HPM * 12 / 1000, note="estimation v1.1 : calcul + cache en périphérie")
    b.add("Réseau et diffusion", "Répartiteur de charge", "ALB", "heures", HPM * 12, "h", "alb_h", identique=True)
    b.add("Réseau et diffusion", "Répartiteur de charge", "ALB", "LCU (HTML + API)", go_an * ZV["Z25"] * (1 - p["cdn_html"]), "LCU·h", "alb_lcu")
    common(b, p, emails_an)
    b.add("Messagerie et DNS", "File d'e-mails", "SQS", "requêtes", emails_an * 3 + HV["D10"] * 12 * 3, "requête", "sqs")
    b.add("Observabilité", "Journaux 14 j + archive", "CloudWatch", "ingestion", p["logs_go"] * 12, "Go", "cw_ingest", identique=True)
    b.add("Observabilité", "Journaux 14 j + archive", "CloudWatch", "stockage", p["logs_go"] * p["cw_jours_B"] / 30 * 12,
          "Go·mois", "cw_store", sto_kwh=sto_kwh(p["logs_go"] * p["cw_jours_B"] / 30, 12, "hdd", "logs", ssd=False))
    gir = p["logs_archive"] == "gir"
    b.add("Observabilité", "Journaux 14 j + archive", "S3 Glacier IR" if gir else "S3 Glacier", "archive consultable jusqu'à 90 j" if gir else "archive jusqu'à 90 j",
          p["logs_go"] * 3 * 12, "Go·mois", "s3_gir" if gir else "s3_glacier", sto_kwh=sto_kwh(p["logs_go"] * 3, 12, "hdd", "s3", ssd=False))
    res["B"] = b.lines
    if p["free_tier"]:
        free_tier(res["A"], b.pr, p, "A"); free_tier(b.lines, b.pr, p, "B")
    res["_sim"] = dict(A_bf=hourly_A, B_bf=hourly_B, B_acu_bf=hourly_acu)
    return res


def free_tier(lines, pr, p, arch):
    """Offre gratuite permanente d'AWS (par compte et par mois) — test de sensibilité S3."""
    def cut(match, qty_free_an):
        for l in lines:
            if match(l):
                q = min(l["qte_an"], qty_free_an)
                d = q * (l["prix_usd"] or 0) * (1 - 0)
                l["usd_an"] -= d; l["eur_an"] = l["usd_an"] * p["usd_eur"]
                return
    cut(lambda l: l["prix_cle"] == "dt_out", 100 * 12)
    cut(lambda l: l["prix_cle"] == "cf_out_eu", 1024 * 12)
    cut(lambda l: l["prix_cle"] == "cf_https", 10e6 * 12)
    cut(lambda l: l["prix_cle"] == "lambda_arm_gbs", 400_000 * 12)
    cut(lambda l: l["prix_cle"] == "lambda_arm_req", 1e6 * 12)
    cut(lambda l: l["prix_cle"] == "sqs", 1e6 * 12)
    cut(lambda l: l["prix_cle"] == "cw_ingest", 5 * 12)
    cut(lambda l: l["prix_cle"] == "cw_store", 5 * 12)


def common(acc, p, emails_an):
    acc.add("Réseau et diffusion", "Passerelle NAT", "NAT Gateway", "heures", HPM * 12, "h", "nat_h", identique=True)
    acc.add("Réseau et diffusion", "Passerelle NAT", "NAT Gateway", "données traitées", ZV["Z30"] * 12, "Go", "nat_gb", identique=True)
    acc.add("Réseau et diffusion", "Adresses IPv4 publiques", "VPC", "3 adresses", ZV["Z31"] * HPM * 12, "adresse·h", "ipv4", identique=True)
    acc.add("Messagerie et DNS", "E-mails transactionnels", "SES", "e-mails", emails_an, "e-mail", "ses", identique=True)
    acc.add("Messagerie et DNS", "DNS", "Route 53", "zone hébergée", 12, "zone·mois", "r53_zone", identique=True)
    acc.add("Messagerie et DNS", "DNS", "Route 53", "requêtes", ZV["Z32"] * 1e6 * 12 * p["trafic"], "requête", "r53_query", identique=True)


def totals(lines):
    t = {k: sum(l[k] for l in lines) for k in ("usd_an", "eur_an", "kwh_it", "kwh_dc", "kg_op", "kg_emb", "kg",
                                               "kwh_cpu", "kwh_mem", "kwh_sto", "kwh_net")}
    t["par_famille"] = {f: {k: sum(l[k] for l in lines if l["famille"] == f) for k in ("eur_an", "kg", "kg_op", "kg_emb")}
                        for f in FAMILLES}
    return t


def unit_metrics(t, trafic=1.0):
    sess = D1["sessions_an"] * trafic
    cmd = D1["commandes_an"] * trafic
    return dict(eur_mois=t["eur_an"] / 12, usd_mois=t["usd_an"] / 12, kg_mois=t["kg"] / 12,
                eur_1000s=t["eur_an"] / sess * 1000, g_1000s=t["kg"] / sess * 1e6,
                eur_cmd=t["eur_an"] / cmd, g_cmd=t["kg"] / cmd * 1000,
                part_ca=t["eur_an"] / (D1["ca_mois_eur"] * 12 * trafic), km_voiture=t["kg"] / KM)


def scenario(p=None):
    r = compute(p)
    out = {}
    for k in ("A", "B"):
        t = totals(r[k]); out[k] = {**t, **unit_metrics(t, (p or {}).get("trafic", 1.0))}
    out["ratio_eur"] = out["B"]["eur_an"] / out["A"]["eur_an"]
    out["ratio_kg"] = out["B"]["kg"] / out["A"]["kg"]
    return r, out


# ------------------------------------------------------------ pratiques GreenOps (appliquées à B, cumulatives)
G = [
    ("G1", "Images légères", "WebP/AVIF + chargement différé (lazy-loading) des images hors écran",
     dict(poids=0.65), "Poids moyen par page 1,0 → 0,65 Mo (−35 %, WebP ≈ −30 % vs JPEG, lazy-loading sur les listes).", "Faible", "Faible : garder le JPEG en repli pour les vieux navigateurs."),
    ("G2", "Cache plus long", "Cache-Control immuable sur les statiques versionnés + cache CDN 60 s des pages catalogue anonymes",
     dict(cache_nav=0.75, cdn_html=0.30), "Cache navigateur 60 → 75 % ; 30 % du HTML servi par le CDN sans toucher l'origine.", "Faible", "Moyen : ne jamais mettre en cache le panier ni le compte (règles par chemin)."),
    ("G3", "Plancher ajusté", "Right-sizing mesuré : tâches 0,25 vCPU/0,5 Go (min 2, max 16) et Aurora à 0,5 ACU la nuit (0 h–7 h)",
     dict(task_vcpu=0.25, task_gb=0.5, task_max=16, acu_min_nuit=0.5), "B tourne à son minimum presque toute l'année ; tâches deux fois plus petites, base à 0,5 ACU par instance la nuit.", "Moyen", "Moyen : à valider par un test de charge (p95 < 500 ms) avant production."),
    ("G4", "Journaux sobres", "Niveau WARN en production, échantillonnage 10 % des accès, rétention CloudWatch 7 j",
     dict(logs_go=6, cw_jours_B=7), "Ingestion 15 → 6 Go/mois ; archive Glacier inchangée (traçabilité 90 j).", "Faible", "Faible : garder les journaux d'erreur et de paiement à 100 %."),
    ("G5", "Gouvernance carbone", "Étiquettes (tags) par composant, budget + alerte, revue mensuelle CCF / AWS Customer Carbon Footprint Tool",
     dict(), "Pas de gain direct ; sert à suivre les 4 autres et à repérer les ressources oubliées.", "Faible", "Aucun."),
]


def greenops():
    steps = []
    p = {}
    r, base = scenario(p)
    steps.append(dict(id="B0", nom="B de base", eur_an=base["B"]["eur_an"], kg=base["B"]["kg"]))
    for gid, nom, desc, delta, hyp, effort, risque in G:
        p = {**p, **delta}
        _, s = scenario(p)
        prev = steps[-1]
        steps.append(dict(id=gid, nom=nom, desc=desc, hyp=hyp, effort=effort, risque=risque,
                          eur_an=s["B"]["eur_an"], kg=s["B"]["kg"],
                          d_eur=s["B"]["eur_an"] - prev["eur_an"], d_kg=s["B"]["kg"] - prev["kg"],
                          A_eur=None))
    # mêmes pratiques appliquées isolément à A (pour montrer qu'elles servent aussi en lift & shift)
    for st in steps[1:]:
        g = next(x for x in G if x[0] == st["id"])
        da = {k: v for k, v in g[3].items() if k in ("poids", "cache_nav", "logs_go")}
        _, s = scenario(da)
        st["A_d_eur"] = s["A"]["eur_an"] - base["A"]["eur_an"]
        st["A_d_kg"] = s["A"]["kg"] - base["A"]["kg"]
    return steps, p


def sensitivity():
    out = {}
    out["regions"] = {}
    for reg in EF:
        _, s = scenario(dict(region=reg))
        out["regions"][reg] = {k: dict(eur_an=s[k]["eur_an"], kg=s[k]["kg"], kg_op=s[k]["kg_op"], kg_emb=s[k]["kg_emb"]) for k in "AB"}
    out["trafic"] = {}
    for f in (0.5, 1, 2, 5, 10):
        _, s = scenario(dict(trafic=f, plafonds=False))
        _, so = scenario(dict(trafic=f, plafonds=False, a_opt=True))
        cles = ("eur_an", "kg", "eur_1000s", "g_1000s")
        out["trafic"][str(f)] = {k: {c: s[k][c] for c in cles} for k in "AB"}
        out["trafic"][str(f)]["A_opt"] = {c: so["A"][c] for c in cles}
    _, b = scenario()
    _, bo = scenario(dict(a_opt=True))
    tests = [
        ("Utilisation CPU forcée à 50 % (défaut CCF)", dict(util_ccf=0.5)),
        ("Durée de vie des serveurs : 6 ans", dict(vie_h=LIFE * 1.5)),
        ("Mémoire comptée en entier (règle v1.0)", dict(mem_mode="full")),
        ("Mémoire non comptée", dict(mem_coef=False)),
        ("Trafic ×2", dict(trafic=2, plafonds=False)),
        ("Trafic ÷2", dict(trafic=0.5, plafonds=False)),
        ("Trafic ×10", dict(trafic=10, plafonds=False)),
        ("Région Francfort", dict(region="eu-central-1")),
        ("Région Stockholm", dict(region="eu-north-1")),
        ("Mix français RTE 2025 (19,6 g/kWh, émissions directes)", dict(ef=0.0196)),
        ("Engagement 1 an (calcul −20 %, RDS −20 %, Aurora −35 %)", dict(remise_calcul=0.20, remise_bdd=0.20, remise_bdd_B=0.35)),
        ("Offre gratuite permanente d'AWS incluse", dict(free_tier=True)),
        ("CloudFront : 45 % du trafic au tarif hors Europe", dict(cf_hors_ue=0.45)),
        ("Machines burstable imputées à 20 % (base de CPU)", dict(emb_burst=0.20)),
    ]
    out["tests"] = []
    for lab, pp in tests:
        _, s = scenario(pp)
        _, so = scenario({**pp, "a_opt": True})
        out["tests"].append(dict(
            test=lab, A_eur=s["A"]["eur_an"], B_eur=s["B"]["eur_an"], A_kg=s["A"]["kg"], B_kg=s["B"]["kg"],
            O_eur=so["A"]["eur_an"], O_kg=so["A"]["kg"], ratio_eur=s["ratio_eur"], ratio_kg=s["ratio_kg"],
            ratioO_eur=s["B"]["eur_an"] / so["A"]["eur_an"], ratioO_kg=s["B"]["kg"] / so["A"]["kg"],
            gagnant_eur="B" if s["ratio_eur"] < 1 else "A", gagnant_kg="B" if s["ratio_kg"] < 1 else "A"))
    out["base"] = dict(ratio_eur=b["ratio_eur"], ratio_kg=b["ratio_kg"],
                       ratioO_eur=b["B"]["eur_an"] / bo["A"]["eur_an"], ratioO_kg=b["B"]["kg"] / bo["A"]["kg"])
    return out


def corrections():
    """Du rendu S2 (v1.0) au modèle corrigé (v1.1) : impact de chaque correction retenue, puis des tests ajoutés."""
    _, s0 = scenario(V10)
    out = [dict(id="v1.0", A_eur=s0["A"]["eur_an"], B_eur=s0["B"]["eur_an"], A_kg=s0["A"]["kg"], B_kg=s0["B"]["kg"])]
    p = dict(V10)
    for cid, delta in (("C1", dict(usd_eur=ZV["Z90"])), ("C2", dict(aurora_commun=True)), ("C3", dict(mem_mode="ccf")),
                       ("C4", dict(cdn_edge=True)), ("C5", dict(logs_archive="gir"))):
        p = {**p, **delta}
        _, s1 = scenario(p)
        out.append(dict(id=cid, A_eur=s1["A"]["eur_an"], B_eur=s1["B"]["eur_an"], A_kg=s1["A"]["kg"], B_kg=s1["B"]["kg"]))
    return out


def strip(lines):
    return [{k: v for k, v in l.items()} for l in lines]


if __name__ == "__main__":
    r, s = scenario()
    steps, p_final = greenops()
    _, s_final = scenario(p_final)
    sens = sensitivity()
    # profil d'une journée de Black Friday et d'une journée moyenne (pour les visuels)
    payload = dict(registre_Z=[dict(id=a, categorie=b, libelle=c, valeur=d, unite=e, justification=f) for a, b, c, d, e, f in Z],
                   registre_K=[dict(id=a, categorie=b, libelle=c, valeur=d, unite=e, source=f) for a, b, c, d, e, f in K],
                   lignes=dict(A=strip(r["A"]), B=strip(r["B"])), totaux=s, simulation=r["_sim"],
                   greenops=steps, apres_greenops=dict(B=s_final["B"]), sensibilite=sens,
                   prix_source=PRIX["source"], prix_date=PRIX["extrait_le"], familles=FAMILLES, region_lib=REGION_LIB, ef=EF)
    hpy = HPM * 12
    LA, LB = {l["item"]: l for l in r["A"]}, {l["item"]: l for l in r["B"]}
    acu = LB["ACU"]["qte_an"] / hpy
    lam = LB["Go·s"]["qte_an"] / 1.792 / 3600 / hpy
    nov = SEASON[10]
    bf_load = [D1["req_s_moy"] * nov * c * HV["P02"] for c in HOURLY]
    bf_capA = [n * 2 * ZV["Z04"] / ZV["Z01"] for n in r["_sim"]["A_bf"]]
    sp = next(t for t in sens["tests"] if t["test"].startswith("Engagement"))
    payload_extra = dict(ressources=dict(
        A_vcpu=LA["m6i.large x86"]["qte_an"] * 2 / hpy + 2 + 4, A_mem=LA["m6i.large x86"]["qte_an"] * 8 / hpy + 4 + 16,
        B_vcpu=LB["vCPU"]["qte_an"] / hpy + acu / 4 + lam, B_mem=LB["mémoire"]["qte_an"] / hpy + acu * 2 + lam * 1.792),
        bf_util_A=sum(bf_load) / sum(bf_capA), savings_plans_B=1 - sp["B_eur"] / s["B"]["eur_an"],
        savings_plans_A=1 - sp["A_eur"] / s["A"]["eur_an"])
    payload.update(payload_extra)
    payload["version"] = "1.1"
    payload["corrections"] = corrections()
    _, so = scenario(dict(a_opt=True))
    pick = lambda t: dict(eur_an=t["eur_an"], kg=t["kg"], kg_op=t["kg_op"], kg_emb=t["kg_emb"], eur_mois=t["eur_mois"])
    _, sb = scenario(dict(a_opt=True, emb_burst=0.20))
    _, sog = scenario(dict(a_opt=True, poids=0.65, cache_nav=0.75, logs_go=6))
    _, sogb = scenario(dict(a_opt=True, emb_burst=0.20, poids=0.65, cache_nav=0.75, logs_go=6))
    payload["variantes"] = dict(A=pick(s["A"]), A_opt=pick(so["A"]), A_opt_burst=pick(sb["A"]), A_opt_go=pick(sog["A"]),
                                A_opt_go_burst=pick(sogb["A"]), B=pick(s["B"]), B_go=pick(s_final["B"]))
    payload["lignes_A_opt"] = strip(compute(dict(a_opt=True))["A"])
    (DATA / "resultats_s2.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in "AB":
        t = s[k]
        print(f"== {k}: {t['eur_mois']:.0f} €/mois  {t['kg_mois']:.2f} kg/mois  ({t['kg']:.1f} kg/an; op {t['kg_op']:.1f} emb {t['kg_emb']:.1f})"
              f"  {t['eur_1000s']:.2f} €/1000s  {t['g_1000s']:.1f} g/1000s  {t['eur_cmd']:.3f} €/cmd  {t['g_cmd']:.2f} g/cmd")
        for l in r[k]:
            print(f"   {l['famille'][:12]:12s} {l['composant'][:34]:34s} {l['item'][:24]:24s} {l['qte_an']:>14,.0f} {l['eur_an']/12:8.2f} €/m  {l['kg']/12*1000:8.1f} g/m")
    print("ratio €", s["ratio_eur"], "ratio kg", s["ratio_kg"])
    for st in steps: print(st["id"], st["nom"], round(st["eur_an"] / 12, 1), round(st["kg"], 2), round(st.get("d_eur", 0), 1), round(st.get("d_kg", 0), 3))
    for reg, v in sens["regions"].items(): print(reg, {k: (round(x["eur_an"] / 12), round(x["kg"], 1)) for k, x in v.items()})
    for f, v in sens["trafic"].items(): print("trafic", f, {k: (round(x["eur_an"] / 12), round(x["kg"], 1)) for k, x in v.items()})
    for t in sens["tests"]: print(f"{t['test'][:55]:55s} €B/A {t['ratio_eur']:.2f}  kgB/A {t['ratio_kg']:.2f}")
    print("sim BF A", r["_sim"]["A_bf"]); print("sim BF B", r["_sim"]["B_bf"]); print("acu", r["_sim"]["B_acu_bf"])
