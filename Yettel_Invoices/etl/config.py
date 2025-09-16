import os
from dataclasses import dataclass

DEFAULT_SOURCE_URL = (
    "https://raw.githubusercontent.com/SNikolovv/InvoicesTask/main/mobile_operator_invoices.json"
)

DEFAULT_ADDONS = [
    "SkyShowtime", "Storytel", "HBO MAX", "Deezer", "VOYO", "Bookmate", "IZZi", "Capital",
]
DEFAULT_ROAMING = [
    "EU daily", "EU weekly", "EU monthly", "Balkans", "UK", "World",
]

@dataclass
class Config:
    # inputs/paths
    source_url: str
    data_dir: str
    bronze_path: str
    silver_dir: str
    db_path: str

    # catalogs
    addons_catalog: list
    roaming_catalog: list

    @staticmethod
    def from_env():
        data_dir = os.getenv("DATA_DIR", "./data")
        return Config(
            source_url=os.getenv("SOURCE_URL", DEFAULT_SOURCE_URL),
            data_dir=data_dir,
            bronze_path=os.path.join("./landing_zone", os.getenv("BRONZE_FILENAME", "raw_telecom_data.json")),
            silver_dir=os.path.join(data_dir, "silver"),
            db_path=os.path.join(data_dir, "gold", os.getenv("DB_FILENAME", "warehouse.db")),
            addons_catalog=DEFAULT_ADDONS.copy(),
            roaming_catalog=DEFAULT_ROAMING.copy(),
        )

    # convenient Silver file paths
    @property
    def silver_invoices(self) -> str:
        return os.path.join(self.silver_dir, "invoices.parquet")

    @property
    def silver_addons(self) -> str:
        return os.path.join(self.silver_dir, "addons.parquet")

    @property
    def silver_roaming(self) -> str:
        return os.path.join(self.silver_dir, "roaming.parquet")


