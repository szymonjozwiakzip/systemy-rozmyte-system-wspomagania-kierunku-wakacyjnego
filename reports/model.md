# Model rozmyty

Rozdział roboczy Szymona. Po oddaniu pełnej bazy przez Dominika granice funkcji temperatury zostaną skalibrowane na rozkładzie `temp_01`…`temp_12`.

## Etap A — zgodność z preferencją

Sterownik nie dostaje surowej temperatury, ceny ani czasu lotu. Najpierw każde kryterium jest zamieniane na stopień zgodności z preferencją użytkownika w skali 0–1.

- `weather_fit` — przynależność typowej temperatury miesiąca do zbioru `chłodno` (pełna zgodność 8–16°C), `przyjemnie` (20–25°C) albo `gorąco` (28–36°C).
- `price_fit` — pełna zgodność, gdy cena ≤ budżet; spadek do 0 przy 1,6 × budżet.
- `flight_fit` — pełna zgodność do 2 h szacowanego lotu; spadek do 0 przy 6 h.

Przykład z koncepcji: przy preferencji „przyjemnie” 23°C dostaje wysoką zgodność, 34°C niską.

## Etap B — Mamdani

Wejścia: `weather_fit`, `price_fit`, `flight_fit` z termami niska / średnia / wysoka.  
Wyjście: `destination_fit` z termami bardzo niskie / niskie / średnie / wysokie / bardzo wysokie.

Operatory: AND = minimum, implikacja Mamdaniego = minimum, agregacja = maksimum, defuzyfikacja = centroid.

City Break i wypoczynek mają osobne bazy reguł. Profil nie zmienia pierwszej zgodności lotu. Zmienia sposób, w jaki sterownik karze długi dolot.

Reguły wprost z koncepcji:

- City Break: JEŚLI zgodność lotu jest niska, TO dopasowanie jest niskie.
- City Break: JEŚLI zgodność pogody, ceny i lotu jest wysoka, TO dopasowanie jest wysokie.
- Wypoczynek: wysoka pogoda i wysoka cena dają wysokie dopasowanie także przy słabszym locie; niski lot obniża wynik do poziomu średniego, nie od razu do niskiego.

## Etap C — ranking i uzasadnienie

Miasta ze statusem `ok` są sortowane malejąco po `score`. Uzasadnienie wskazuje najmocniejszą i najsłabszą zgodność.

## Weryfikacja na danych próbnych

Testy w `tests/` sprawdzają:

- zmianę preferencji chłodno → gorąco,
- słabszy wynik długiego lotu w City Break niż na wypoczynku,
- brak skoku oceny przy małej zmianie temperatury albo wejść sterownika.

Porównanie ze średnią zgodności zapisuje `python -m src.sensitivity` do `reports/figures/controller_vs_mean.csv`.
