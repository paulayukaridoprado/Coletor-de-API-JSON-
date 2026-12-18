import logging
from pathlib import Path
from src.client import APIClient
from src.processor import save_raw_json, validate_and_transform, save_processed_csv

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
LOG_DIR = BASE_DIR / "logs"

CITIES = [
    {"name": "Curitiba", "lat": -25.4284, "lon": -49.2733},
    {"name": "Sao Paulo", "lat": -23.5505, "lon": -46.6333},
]


def setup_logging() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_DIR / "collector.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def main() -> None:
    setup_logging()
    client = APIClient(base_url="https://api.open-meteo.com/v1")

    for city in CITIES:
        params = {
            "latitude": city["lat"],
            "longitude": city["lon"],
            "hourly": "temperature_2m,relative_humidity_2m,precipitation",
            "timezone": "America/Sao_Paulo",
            "forecast_days": 2,
        }

        payload = client.get_json("forecast", params=params)
        slug = city["name"].lower().replace(" ", "_")

        raw_path = save_raw_json(payload, RAW_DIR, prefix=slug)
        df = validate_and_transform(payload, city_name=city["name"])
        csv_path = save_processed_csv(df, PROCESSED_DIR, filename=f"{slug}_clima.csv")

        logging.info("Raw salvo em: %s", raw_path.name)
        logging.info("CSV salvo em: %s (%d linhas)", csv_path.name, len(df))


if __name__ == "__main__":
    main()