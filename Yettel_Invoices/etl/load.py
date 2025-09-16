import sqlite3, os
from .utils import log, ensure_dir

# Minimal star schema:
# - fact_invoice (1 row per invoice, holds the JSON fields)
# - dim_addon + bridge_invoice_addon 
# - dim_roaming + bridge_invoice_roaming 

DDL = {
    "fact_invoice": """
        CREATE TABLE IF NOT EXISTS fact_invoice (
            invoice_id TEXT PRIMARY KEY,
            customer_id TEXT,          -- degenerate dimension
            billing_start TEXT,
            billing_end   TEXT,
            subscription_fee     DECIMAL(18,2),
            additional_services  DECIMAL(18,2),
            usage_charges        DECIMAL(18,2),
            vat                  DECIMAL(18,2),
            total_amount         DECIMAL(18,2),
            currency             TEXT
        );
    """,
    "dim_addon": """
        CREATE TABLE IF NOT EXISTS dim_addon (
            addon_sk   INTEGER PRIMARY KEY AUTOINCREMENT,
            addon_name TEXT UNIQUE
        );
    """,
    "dim_roaming": """
        CREATE TABLE IF NOT EXISTS dim_roaming (
            roaming_sk   INTEGER PRIMARY KEY AUTOINCREMENT,
            roaming_name TEXT UNIQUE
        );
    """,
    "bridge_invoice_addon": """
        CREATE TABLE IF NOT EXISTS bridge_invoice_addon (
            invoice_id   TEXT,
            addon_sk     INTEGER,
            addon_amount DECIMAL(18,2),
            PRIMARY KEY (invoice_id, addon_sk),
            FOREIGN KEY (invoice_id) REFERENCES fact_invoice(invoice_id),
            FOREIGN KEY (addon_sk)   REFERENCES dim_addon(addon_sk)
        );
    """,
    "bridge_invoice_roaming": """
        CREATE TABLE IF NOT EXISTS bridge_invoice_roaming (
            invoice_id     TEXT,
            roaming_sk     INTEGER,
            roaming_amount DECIMAL(18,2),
            PRIMARY KEY (invoice_id, roaming_sk),
            FOREIGN KEY (invoice_id) REFERENCES fact_invoice(invoice_id),
            FOREIGN KEY (roaming_sk) REFERENCES dim_roaming(roaming_sk)
        );
    """,
}

def init_db(cfg):
    """Initialize SQLite database with minimal schema."""
    ensure_dir(os.path.dirname(cfg.db_path))
    log(f"Opening SQLite DB at {cfg.db_path}")
    conn = sqlite3.connect(cfg.db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    # Create tables
    for ddl in DDL.values():
        conn.executescript(ddl)
    conn.commit()
    return conn

def get_or_create_sk(conn, table, key_col, key_val, sk_col):
    """Lookup surrogate key in dimension or insert new if not exists."""
    cur = conn.execute(f"SELECT {sk_col} FROM {table} WHERE {key_col} = ?", (key_val,))
    row = cur.fetchone()
    if row:
        return row[0]
    cur = conn.execute(f"INSERT INTO {table}({key_col}) VALUES (?)", (key_val,))
    return cur.lastrowid

def load_all(conn, t, cfg):
    """Load Silver DataFrames into minimal Gold schema (fact + two dims + bridges)."""
    df_inv, df_add, df_roam = t["invoices"], t["addons"], t["roaming"]

    # Upsert fact_invoice
    for _, row in df_inv.iterrows():
        conn.execute(
            """
            INSERT INTO fact_invoice(
                invoice_id, customer_id, billing_start, billing_end,
                subscription_fee, additional_services, usage_charges, vat, total_amount, currency
            ) VALUES (?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(invoice_id) DO UPDATE SET
                customer_id        = excluded.customer_id,
                billing_start      = excluded.billing_start,
                billing_end        = excluded.billing_end,
                subscription_fee   = excluded.subscription_fee,
                additional_services= excluded.additional_services,
                usage_charges      = excluded.usage_charges,
                vat                = excluded.vat,
                total_amount       = excluded.total_amount,
                currency           = excluded.currency
            """,
            (
                row.get("invoice_id"),
                row.get("customer_id"),
                row.get("billing_start"),
                row.get("billing_end"),
                float(row.get("subscription_fee") or 0),
                float(row.get("additional_services") or 0),
                float(row.get("usage_charges") or 0),
                float(row.get("vat") or 0),
                float(row.get("total_amount") or 0),
                row.get("currency", "BGN"),
            ),
        )

    # Bridges: add-ons
    for _, r in df_add.iterrows():
        addon_name = r.get("addon_name", "UNKNOWN")
        addon_sk = get_or_create_sk(conn, "dim_addon", "addon_name", addon_name, "addon_sk")
        conn.execute(
            "INSERT OR REPLACE INTO bridge_invoice_addon(invoice_id, addon_sk, addon_amount) VALUES (?,?,?)",
            (r.get("invoice_id"), addon_sk, float(r.get("amount", 0) or 0)),
        )

    # Bridges: roaming
    for _, r in df_roam.iterrows():
        roaming_name = r.get("roaming_name", "UNKNOWN")
        roaming_sk = get_or_create_sk(conn, "dim_roaming", "roaming_name", roaming_name, "roaming_sk")
        conn.execute(
            "INSERT OR REPLACE INTO bridge_invoice_roaming(invoice_id, roaming_sk, roaming_amount) VALUES (?,?,?)",
            (r.get("invoice_id"), roaming_sk, float(r.get("amount", 0) or 0)),
        )

    conn.commit()
    log("Load complete.")
