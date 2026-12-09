from pydantic import Field

from app.config.env_settings import EnvSettings


class AppSettings(EnvSettings):
    title: str = Field("Fuzzy Travel Advisor", validation_alias="APP_TITLE")
    cities_csv_path: str = Field("data/processed/cities.csv", validation_alias="CITIES_CSV_PATH")
    airports_csv_path: str = Field("data/processed/airports.csv", validation_alias="AIRPORTS_CSV_PATH")
