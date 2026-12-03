"""Gel des prix AWS publics (Price List API, à la demande, USD) -> Donnees/prix_aws.json

Usage : python prix_aws.py <dossier_fichiers_bruts>
Le dossier contient, par région, les fichiers téléchargés depuis
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/<Service>/current/<region>/index.json
plus ec2_subset.csv (lignes NAT/EBS de .../AmazonEC2/current/<region>/index.csv),
les pages tarifaires EC2 (b0.p.awsstatic.com, ec2_<Ville>.json) et les fichiers globaux
AmazonCloudFront.json et AmazonRoute53.json. C'est la même source que AWS Pricing Calculator.
"""
import csv, json, sys, datetime
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / "Donnees" / "prix_aws.json"

REGIONS = {  # code -> (préfixe usagetype, ville dans la page EC2, libellé)
    "eu-west-3":    ("EUW3", "Paris",     "Paris"),
    "eu-central-1": ("EUC1", "Frankfurt", "Francfort"),
    "eu-west-1":    ("EU",   "Ireland",   "Irlande"),
    "eu-north-1":   ("EUN1", "Stockholm", "Stockholm"),
}

# clé -> (fichier, suffixe usagetype, filtres {attribut: sous-chaîne}, libellé, unité)
SPEC = {
    "rds_m6i_large_maz": ("AmazonRDS", "Multi-AZUsage:db.m6i.large", {"databaseEngine": "MySQL", "deploymentOption": "Multi-AZ"}, "RDS MySQL db.m6i.large Multi-AZ", "h"),
    "rds_t4g_medium_maz": ("AmazonRDS", "Multi-AZUsage:db.t4g.medium", {"databaseEngine": "MySQL", "deploymentOption": "Multi-AZ"}, "RDS MySQL db.t4g.medium Multi-AZ", "h"),
    "rds_gp3_maz":       ("AmazonRDS", "RDS:Multi-AZ-GP3-Storage", {"databaseEngine": "MySQL"}, "RDS gp3 Multi-AZ (MySQL)", "Go-mois"),
    "rds_backup":        ("AmazonRDS", "RDS:ChargedBackupUsage", {"_desc_not": "Db2|Oracle|SQL Server|Outpost"}, "RDS sauvegarde au-delà du gratuit", "Go-mois"),
    "aurora_acu":        ("AmazonRDS", "Aurora:ServerlessV2Usage", {"databaseEngine": "Aurora MySQL"}, "Aurora MySQL Serverless v2", "ACU-h"),
    "aurora_storage":    ("AmazonRDS", "Aurora:StorageUsage", {"_desc_not": "PostgreSQL|Outpost"}, "Aurora stockage", "Go-mois"),
    "aurora_backup":     ("AmazonRDS", "Aurora:BackupUsage", {"_desc": "Aurora MySQL"}, "Aurora sauvegarde au-delà du gratuit", "Go-mois"),
    "ipv4":              ("AmazonVPC", "PublicIPv4:InUseAddress", {}, "Adresse IPv4 publique", "h"),
    "aurora_io":         ("AmazonRDS", "Aurora:StorageIOUsage", {"_desc_not": "PostgreSQL|Outpost"}, "Aurora E/S", "requête E/S"),
    "fargate_arm_vcpu":  ("AmazonECS", "Fargate-ARM-vCPU-Hours:perCPU", {}, "Fargate ARM vCPU", "vCPU-h"),
    "fargate_arm_gb":    ("AmazonECS", "Fargate-ARM-GB-Hours", {}, "Fargate ARM mémoire", "Go-h"),
    "lambda_arm_gbs":    ("AWSLambda", "Lambda-GB-Second-ARM", {}, "Lambda arm64 calcul", "Go-s"),
    "lambda_arm_req":    ("AWSLambda", "Request-ARM", {}, "Lambda arm64 requêtes", "requête"),
    "s3_std":            ("AmazonS3", "TimedStorage-ByteHrs", {}, "S3 Standard", "Go-mois"),
    "s3_glacier":        ("AmazonS3", "TimedStorage-GlacierByteHrs", {}, "S3 Glacier Flexible Retrieval", "Go-mois"),
    "s3_gir":            ("AmazonS3", "TimedStorage-GIR-ByteHrs", {}, "S3 Glacier Instant Retrieval", "Go-mois"),
    "s3_put":            ("AmazonS3", "Requests-Tier1", {}, "S3 PUT/COPY/POST/LIST", "requête"),
    "s3_get":            ("AmazonS3", "Requests-Tier2", {}, "S3 GET et autres", "requête"),
    "alb_h":             ("AWSELB", "LoadBalancerUsage", {"_family": "Load Balancer-Application"}, "ALB heure", "h"),
    "alb_lcu":           ("AWSELB", "LCUUsage", {"_family": "Load Balancer-Application"}, "ALB LCU", "LCU-h"),
    "efs_std":           ("AmazonEFS", "TimedStorage-ByteHrs", {}, "EFS Standard", "Go-mois"),
    "cw_ingest":         ("AmazonCloudWatch", "DataProcessing-Bytes", {"_desc": "Standard log class"}, "CloudWatch Logs ingestion", "Go"),
    "cw_store":          ("AmazonCloudWatch", "TimedStorage-ByteHrs", {}, "CloudWatch Logs stockage", "Go-mois"),
    "backup_efs":        ("AWSBackup", "WarmStorage-ByteHrs-EFS", {}, "AWS Backup EFS (chaud)", "Go-mois"),
    "backup_s3":         ("AWSBackup", "WarmStorage-ByteHrs-S3", {}, "AWS Backup S3 (chaud)", "Go-mois"),
    "sqs":               ("AWSQueueService", "Requests-Tier1", {}, "SQS standard", "requête"),
    "ses":               ("AmazonSES", "Recipients", {}, "SES e-mail sortant", "e-mail"),
    "ecr":               ("AmazonECR", "TimedStorage-ByteHrs", {}, "ECR stockage", "Go-mois"),
    "dt_out":            ("AWSDataTransfer", "DataTransfer-Out-Bytes", {}, "Transfert sortant vers Internet", "Go"),
}
CSV_SPEC = {
    "ebs_gp3": ("EBS:VolumeUsage.gp3", "EBS gp3", "Go-mois"),
    "nat_h":   ("NatGateway-Hours", "NAT Gateway heure", "h"),
    "nat_gb":  ("NatGateway-Bytes", "NAT Gateway données traitées", "Go"),
}
EC2 = {"ec2_m6i_large": ("m6i large", "EC2 m6i.large (x86, 2 vCPU, 8 Gio)"),
       "ec2_t3_medium": ("t3 medium", "EC2 t3.medium (x86, 2 vCPU, 4 Gio)"),
       "ec2_m7g_large": ("m7g large", "EC2 m7g.large (Graviton3, 2 vCPU, 8 Gio)")}


def first_tier(p_dims):
    """Prix du premier palier payant (beginRange 0, ou palier suivant le gratuit)."""
    dims = sorted(p_dims, key=lambda d: float(d.get("beginRange", 0)))
    for d in dims:
        v = float(d["pricePerUnit"]["USD"])
        if v > 0:
            return v, d["description"]
    return 0.0, dims[0]["description"]


def match(prod, filt, desc):
    a = prod["attributes"]
    for k, v in filt.items():
        if k == "_family":
            if prod.get("productFamily") != v: return False
        elif k == "_desc":
            if v not in desc: return False
        elif k == "_desc_not":
            if any(x in desc for x in v.split("|")): return False
        elif v.lower() not in str(a.get(k, "")).lower():
            return False
    return True


def extract_region(code):
    pref, city, _ = REGIONS[code]
    d = RAW / code
    out, meta = {}, {}
    cache = {}
    for key, (svc, suf, filt, lib, unit) in SPEC.items():
        if svc not in cache:
            cache[svc] = json.load(open(d / f"{svc}.json", encoding="utf-8"))
        j = cache[svc]
        ut = f"{pref}-{suf}"
        found = None
        for sku, p in j["products"].items():
            if p["attributes"].get("usagetype") != ut: continue
            for t in j["terms"]["OnDemand"].get(sku, {}).values():
                v, desc = first_tier(list(t["priceDimensions"].values()))
                if "Outpost" in desc or not match(p, filt, desc): continue
                if found is None or v > 0:
                    found = (v, desc, sku)
            if found and found[0] > 0: break
        if not found:
            raise SystemExit(f"[{code}] introuvable : {key} ({ut})")
        out[key] = found[0]
        meta[key] = {"libelle": lib, "unite": unit, "sku": found[2], "description": found[1],
                     "service": svc, "publication": j.get("publicationDate")}
    # NAT / EBS (CSV EC2)
    rows = list(csv.reader(open(d / "ec2_subset.csv", encoding="utf-8")))
    for key, (suf, lib, unit) in CSV_SPEC.items():
        ut = f"{pref}-{suf}"
        cand = [r for r in rows if r[3] == "OnDemand" and ut in r and "outposts" not in r[4].lower()]
        if not cand: raise SystemExit(f"[{code}] introuvable : {key}")
        out[key] = float(cand[0][9])
        meta[key] = {"libelle": lib, "unite": unit, "sku": cand[0][0], "description": cand[0][4], "service": "AmazonEC2"}
    # EC2 (page tarifaire)
    page = json.load(open(RAW / f"ec2_{city}.json", encoding="utf-8"))
    reg = list(page["regions"].values())[0]
    for key, (k, lib) in EC2.items():
        hit = [v for kk, v in reg.items() if kk.startswith(k + " ") and kk.endswith(" Linux")]
        out[key] = float(hit[0]["price"])
        meta[key] = {"libelle": lib, "unite": "h", "sku": hit[0]["rateCode"], "service": "AmazonEC2 (page tarifaire)"}
    return out, meta


def extract_global():
    out, meta = {}, {}
    cf = json.load(open(RAW / "AmazonCloudFront.json", encoding="utf-8"))
    r53 = json.load(open(RAW / "AmazonRoute53.json", encoding="utf-8"))
    for key, j, ut, lib, unit in [("cf_out_eu", cf, "EU-DataTransfer-Out-Bytes", "CloudFront sortie Europe", "Go"),
                                  ("cf_https", cf, "EU-Requests-Tier2-HTTPS", "CloudFront requêtes HTTPS", "requête"),
                                  ("r53_zone", r53, "HostedZone", "Route 53 zone hébergée", "zone-mois"),
                                  ("r53_query", r53, "DNS-Queries", "Route 53 requêtes standard", "requête")]:
        for sku, p in j["products"].items():
            if p["attributes"].get("usagetype") == ut:
                t = list(j["terms"]["OnDemand"][sku].values())[0]
                v, desc = first_tier(list(t["priceDimensions"].values()))
                out[key] = v
                meta[key] = {"libelle": lib, "unite": unit, "sku": sku, "description": desc,
                             "publication": j.get("publicationDate")}
                break
        else:
            raise SystemExit(f"introuvable : {key}")
    return out, meta


if __name__ == "__main__":
    res = {"source": "AWS Price List API (offers/v1.0) + pages tarifaires EC2 - à la demande, USD, hors offre gratuite",
           "extrait_le": datetime.date.today().isoformat(), "regions": {}, "global": None, "meta": {}}
    for code in REGIONS:
        try:
            p, m = extract_region(code)
        except (FileNotFoundError, IndexError, SystemExit) as e:
            print("!!", code, e); continue
        res["regions"][code] = {"libelle": REGIONS[code][2], "prix": p}
        if code == "eu-west-3": res["meta"] = m
        print(code, {k: p[k] for k in ("ec2_m6i_large", "rds_m6i_large_maz", "fargate_arm_vcpu", "aurora_acu", "nat_h", "dt_out")})
    g, gm = extract_global()
    res["global"] = g; res["meta"].update(gm)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("->", OUT, g)
