from etl.extract import fetch_and_land
from etl.transform import normalize_to_silver
from etl.load import init_db, load_all
from etl.config import Config
from etl.utils import log

def main():
    """Orchestrates the ETL pipeline: Bronze → Silver → Gold."""
    cfg = Config.from_env()
    log("Starting ETL pipeline...")

    # Bronze: download and land raw JSON to landing_zone
    bronze_path = fetch_and_land(cfg)

    # Silver: normalize into tabular DataFrames and persist as Parquet
    t = normalize_to_silver(bronze_path, cfg)

    # Gold: create SQLite schema and upsert dimensions, fact and bridges
    conn = init_db(cfg)
    load_all(conn, t, cfg)

    log("ETL pipeline finished successfully.")

if __name__ == "__main__":
    main()
