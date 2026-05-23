import csv
from pathlib import Path

from database import Base, SessionLocal, engine
from models import SalonModel

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "soup_scraper" / "warsaw_merged.csv"


def load_salons_from_csv(csv_path: Path = CSV_PATH) -> int:
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        if session.query(SalonModel).count() > 0:
            return 0

        with csv_path.open(encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            salons = [
                SalonModel(
                    name=row.get("name", ""),
                    address=row.get("address", ""),
                    district=row.get("district", ""),
                    min_price=float(row.get("min_price", 0)),
                    max_price=float(row.get("max_price", 0)),
                    rating=float(row.get("rating", 0)),
                    review_count=int(row.get("review_count", 0)),
                    url=row.get("url", ""),
                    category=row.get("category", ""),
                )
                for row in reader
                if row.get("name")
            ]
        session.add_all(salons)
        session.commit()
        return len(salons)
    finally:
        session.close()


if __name__ == "__main__":
    count = load_salons_from_csv()
    if count:
        print(f"Loaded {count} salons into the database.")
    else:
        print("Database already contains salons; no rows imported.")
