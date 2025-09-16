import json
import pandas as pd
from .utils import log, ensure_dir, to_decimal

def _get(d: dict, path: str, default=None):
    """Safe nested get: path like 'charges.total_amount'."""
    cur = d
    for p in path.split("."):
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur

def normalize_to_silver(bronze_path, cfg):
    """
    Transform step:
    - billing_period.{start_date,end_date}
    - charges.{subscription_fee, additional_services, usage_charges, vat, total_amount}
    - activated_services: [{service_name, active}]
    - roaming_packages:   [{package_name, active}]
    Saves Parquet files for invoices (fact-level), addons (bridge), roaming (bridge) into Silver.
    """
    with open(bronze_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    invoices = data["invoices"] if isinstance(data, dict) and "invoices" in data else data
    if not isinstance(invoices, list):
        invoices = []
    log(f"Loaded {len(invoices)} invoice records")

    base_rows, addon_rows, roaming_rows = [], [], []

    for rec in invoices:
        invoice_id    = rec.get("invoice_id")
        customer_id   = rec.get("customer_id")
        billing_start = _get(rec, "billing_period.start_date")
        billing_end   = _get(rec, "billing_period.end_date")

        subscription_fee     = to_decimal(_get(rec, "charges.subscription_fee") or 0)
        additional_services  = to_decimal(_get(rec, "charges.additional_services") or 0)
        usage_charges        = to_decimal(_get(rec, "charges.usage_charges") or 0)
        vat_amount           = to_decimal(_get(rec, "charges.vat") or 0)
        total_amount         = to_decimal(_get(rec, "charges.total_amount") or (
            subscription_fee + additional_services + usage_charges + vat_amount
        ))

        # Add-ons (activated services) → bridge (no per-service amounts in source)
        services = rec.get("activated_services") or []
        for s in services:
            if isinstance(s, dict):
                name = s.get("service_name") or "UNKNOWN"
            else:
                name = str(s)
            addon_rows.append({
                "invoice_id": invoice_id,
                "addon_name": name,
                "amount": 0.0  # keep zero: source does not provide per-service amounts
            })

        # Roaming packages → bridge (no amounts in source)
        roaming = rec.get("roaming_packages") or []
        for r in roaming:
            if isinstance(r, dict):
                rname = r.get("package_name") or "UNKNOWN"
            else:
                rname = str(r)
            roaming_rows.append({
                "invoice_id": invoice_id,
                "roaming_name": rname,
                "amount": 0.0
            })

        # Fact-level row: keep only what exists in JSON
        base_rows.append({
            "invoice_id":        invoice_id,
            "customer_id":       customer_id,       # degenerate dimension
            "billing_start":     billing_start,
            "billing_end":       billing_end,
            "subscription_fee":  subscription_fee,
            "additional_services": additional_services,
            "usage_charges":     usage_charges,
            "vat":               vat_amount,
            "total_amount":      total_amount,
            "currency":          "BGN",
        })

    # Create DataFrames
    df_inv = pd.DataFrame(base_rows)
    df_add = pd.DataFrame(addon_rows) if addon_rows else pd.DataFrame(columns=["invoice_id","addon_name","amount"])
    df_roam = pd.DataFrame(roaming_rows) if roaming_rows else pd.DataFrame(columns=["invoice_id","roaming_name","amount"])

    # Persist Silver
    ensure_dir(cfg.silver_dir)
    df_inv.to_parquet(cfg.silver_invoices, index=False)
    df_add.to_parquet(cfg.silver_addons, index=False)
    df_roam.to_parquet(cfg.silver_roaming, index=False)

    log(f"Saved Silver datasets to {cfg.silver_dir}")
    return {"invoices": df_inv, "addons": df_add, "roaming": df_roam}
