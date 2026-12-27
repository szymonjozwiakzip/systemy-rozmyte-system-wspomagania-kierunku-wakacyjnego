# Rozmyty system wspomagania wyboru kierunku wakacyjnego

Lokalna aplikacja ocenia miasta z przygotowanej bazy i zwraca ranking dopasowania 0–1. Użytkownik podaje miesiąc, lotnisko wylotu, preferencję temperatury, budżet za noc i profil (City Break albo wypoczynek). Listy miast nie wpisuje.

Plan prac i podział zadań: [`PLAN_PROJEKTU_I_PODZIAL_ZADAN.md`](PLAN_PROJEKTU_I_PODZIAL_ZADAN.md).

## Stan prac

| Część | Osoba | Stan |
|---|---|---|
| Schemat, sterownik Mamdaniego, ranking, uzasadnienia | Szymon | działa na `data/cities_sample.csv` |
| Budowa pełnej bazy `data/cities.csv` | Dominik | do zrobienia |
| Interfejs Streamlit | Julia | do zrobienia |

Plik `cities_sample.csv` służy do rozwoju. Nie jest bazą oddawaną. Temperatury są przybliżeniem klimatu, a ceny są wartościami roboczymi do czasu danych Inside Airbnb.

## Instalacja

```powershell
python -m pip install -r requirements.txt
```

## Ranking bez interfejsu

```powershell
python -m src.cli --month 7 --airport POZ --temperature przyjemnie --budget 100 --profile city_break --top 5
```

Gdy brakuje `data/cities.csv`, ranking czyta `data/cities_sample.csv`.

Kontrakt dla UI: `src.ranking.rank_destinations(preferences)`.

Wejście `preferences`:

- `month` — 1–12, domyślnie bieżący miesiąc
- `departure_airport` — `POZ` albo `WAW`, domyślnie `POZ`
- `temperature_preference` — `chłodno` / `przyjemnie` / `gorąco`, domyślnie `przyjemnie`
- `budget_per_night` — liczba dodatnia, domyślnie mediana cen w bazie
- `profile` — `city_break` / `wypoczynek`, domyślnie `city_break`
- `top_n` — liczba wyników, domyślnie 5; `None` zwraca pełny ranking

## Testy i wykresy modelu

```powershell
python -m pytest
python -m src.figures
python -m src.sensitivity
```

Wykresy trafiają do `reports/figures/`.

## Dla zespołu

- Dominik zapisuje pełną bazę jako `data/cities.csv` zgodnie z kolumnami w `src/schema.py`. Walidacja: `python -c "from src.schema import load_cities_csv; load_cities_csv('data/cities.csv')"`.
- Julia buduje `src/app.py` i woła wyłącznie `rank_destinations`. Ocena miasta zostaje w sterowniku.
- Czas lotu liczy `src/geo.py` ze współrzędnych. To szacunek haversine: bez siatki połączeń i bez przesiadek.

## Ograniczenia danych

- pogoda to typowy miesiąc z historii, nie prognoza na konkretny wyjazd,
- cena to wartość orientacyjna, nie oferta rezerwacyjna,
- czas lotu nie potwierdza, że połączenie istnieje.
