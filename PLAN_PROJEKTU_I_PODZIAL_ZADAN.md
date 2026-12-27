# Plan realizacji i podział zadań

**Projekt:** rozmyty system wspomagania wyboru kierunku wakacyjnego i wyjazdów typu City Break  
**Przedmiot:** systemy rozmyte (fuzzy logic)  
**Zespół:** Szymon Jóźwiak, Dominik Banaszak, Julia Kuczyńska  
**Wersja dokumentu:** 1.2  
**Data:** 22.12.2026  
**Status:** obowiązujący plan prac na podstawie koncepcji z 09.12.2026

Dokument opisuje projekt od przygotowania repozytorium do oddania działającej aplikacji, raportu i prezentacji. Źródłem wymagań są pliki `KoncepcjaProjektu.pdf` oraz `09_12.md`.

Zmiany względem wersji 1.0: równiejszy podział pracy, prezentację prowadzą Szymon i Dominik, Julia może przygotować slajdy o aplikacji, role opisane zakresem zadań.

---

## 1. Cel projektu

Celem jest lokalna aplikacja w Pythonie, która na podstawie preferencji użytkownika ocenia kierunki z przygotowanej bazy miast i zwraca ranking dopasowania w skali 0–1 wraz z krótkim uzasadnieniem.

Użytkownik **nie podaje listy miast**. System sam wybiera kandydatów z bazy.

Użytkownik podaje:

| Wejście | Wartości | Wartość domyślna (jawna) |
|---|---|---|
| Miesiąc wyjazdu | 1–12 | bieżący miesiąc kalendarzowy |
| Lotnisko wylotu | np. `POZ`, `WAW` | `POZ` |
| Preferowana temperatura | chłodno / przyjemnie / gorąco | przyjemnie |
| Orientacyjny budżet za noc | liczba dodatnia, waluta zgodna z bazą | mediana cen w bazie |
| Profil podróży | City Break / wypoczynek | City Break |

Kluczowa zasada przedmiotu: **temperatura sama w sobie nie jest dobra ani zła**. System najpierw liczy zgodność pogody miasta z preferencją konkretnej osoby. Ten sam chłodny kierunek może dostać wysoką ocenę u jednej osoby i niską u innej.

Zakres minimalny obejmuje trzy kryteria:

1. zgodność pogody (typowa temperatura miesiąca),
2. zgodność ceny noclegu z budżetem,
3. zgodność czasu lotu z profilem wyjazdu.

Opady, wskaźnik atrakcji i ręczna zmiana wag pozostają rozszerzeniem. Wchodzą do planu tylko wtedy, gdy zakres minimalny jest kompletny, przetestowany i opisany.

---

## 2. Rezultat końcowy

Po zakończeniu prac zespół oddaje:

1. działającą aplikację lokalną (Streamlit),
2. gotową bazę miast w CSV, zbudowaną wcześniej, bez pobierania danych w trakcie rankingu,
3. sterownik rozmyty Mamdaniego z dwoma zestawami reguł (City Break i wypoczynek),
4. ranking kilku najlepiej dopasowanych kierunków: dane źródłowe, wynik 0–1, uzasadnienie,
5. testy preferencji, testy profili i analizę wrażliwości,
6. raport techniczny opisujący dane, funkcje przynależności, reguły, agregację i wyniki weryfikacji,
7. prezentację końcową prowadzoną przez Szymona i Dominika.

Przykład uzasadnienia, zgodny z koncepcją:

> pogoda dobrze odpowiada preferencjom i noclegi mieszczą się blisko budżetu, ale czas podróży jest mniej korzystny

---

## 3. Architektura systemu

Aplikacja działa w dwóch rozdzielonych fazach.

```text
FAZA OFFLINE (budowa bazy)
  źródła zewnętrzne → skrypty pobierania i czyszczenia → data/cities.csv

FAZA ONLINE (ranking)
  cities.csv + preferencje użytkownika
       → zgodność kryteriów (funkcje przynależności)
       → sterownik Mamdaniego
       → ranking + uzasadnienie
       → interfejs Streamlit
```

Ranking czyta wyłącznie gotowy CSV. Sieć jest używana tylko przy budowie bazy.

### 3.1. Przepływ oceny jednego miasta

1. Wczytanie rekordu miasta dla wybranego miesiąca i lotniska wylotu.
2. Wyliczenie wielkości ostrych:
   - `temp_c` — typowa temperatura miesiąca,
   - `price` — orientacyjna cena noclegu za noc,
   - `flight_hours` — szacowany czas przelotu z lotniska wylotu.
3. **Etap A.** Zamiana wielkości ostrych na stopnie zgodności z preferencją, każdy w skali 0–1:
   - `weather_fit`,
   - `price_fit`,
   - `flight_fit`.
4. **Etap B.** Trzy stopnie zgodności wchodzą do sterownika Mamdaniego. Zestaw reguł zależy od profilu.
5. **Etap C.** Agregacja aktywnych reguł i defuzyfikacja metodą środka ciężkości. Wynik: `score` ∈ [0, 1].
6. Uzasadnienie na podstawie najwyższej i najniższej zgodności kryterium.
7. Sortowanie miast malejąco po `score`.

### 3.2. Proponowana struktura repozytorium

Szymon zakłada szkielet na starcie, bo od schematu danych zależą pozostałe części. Każda osoba dopisuje kod w uzgodnionym katalogu.

```text
.
├── README.md
├── PLAN_PROJEKTU_I_PODZIAL_ZADAN.md
├── KoncepcjaProjektu.pdf
├── 09_12.md
├── requirements.txt
├── data/
│   ├── raw/                  # surowe pobrania, poza rankingiem
│   ├── cities_sample.csv     # dane próbne do pracy równoległej
│   └── cities.csv            # baza wejściowa rankingu
├── src/
│   ├── config.py             # stałe, wartości domyślne, ścieżki
│   ├── schema.py             # kontrakt kolumn cities.csv
│   ├── geo.py                # haversine i szacunek czasu lotu
│   ├── data_build/           # Dominik: pobieranie i budowa bazy
│   ├── fuzzy/                # Szymon: przynależność, reguły, sterownik
│   ├── ranking.py            # Szymon: ocena bazy i sortowanie
│   ├── explain.py            # Szymon: uzasadnienia
│   └── app.py                # Julia: Streamlit
├── tests/
│   ├── test_membership.py
│   ├── test_controller.py
│   ├── test_ranking.py
│   ├── test_schema.py
│   └── test_scenarios.py
├── reports/
│   ├── figures/
│   └── raport.md
└── slides/
```

### 3.3. Kontrakt bazy `data/cities.csv`

Jeden wiersz = jedno miasto. Kolumny obowiązkowe zakresu minimalnego:

| Kolumna | Typ | Znaczenie |
|---|---|---|
| `city_id` | tekst | stały identyfikator, np. `lisbon` |
| `city_name` | tekst | nazwa wyświetlana |
| `country` | tekst | kraj |
| `lat`, `lon` | liczba | współrzędne miasta |
| `airport_iata` | tekst | lotnisko docelowe |
| `airport_lat`, `airport_lon` | liczba | współrzędne lotniska docelowego |
| `temp_01` … `temp_12` | liczba | typowa temperatura miesiąca [°C] |
| `price_per_night` | liczba | mediana ceny noclegu |
| `price_currency` | tekst | waluta ceny, jedna dla całej bazy |
| `data_quality` | tekst | `ok` albo opis braku |

Kolumny rozszerzeń, jeśli dane będą kompletne: `precip_01` … `precip_12`, `attraction_score`.

Czas lotu **nie jest** stałą kolumną miasta, bo zależy od lotniska wylotu. Liczy go ranking ze współrzędnych lotnisk (OurAirports + haversine + założona prędkość przelotowa). Dominik dostarcza współrzędne i słownik lotnisk wylotu. Ranking korzysta z funkcji `src/geo.py`.

Do rankingu wchodzą wyłącznie miasta ze statusem `data_quality = ok`.

Do czasu oddania pełnej bazy ranking może działać na `data/cities_sample.csv`. Plik próbny służy do rozwoju sterownika i interfejsu. Nie zastępuje danych Dominika w wersji oddawanej.

---

## 4. Model rozmyty — specyfikacja sterownika

To jest rdzeń zaliczenia z systemów rozmytych. Implementacja ma być czytelna, opisana i możliwa do pokazania na wykresach.

### 4.1. Etap A — zgodność z preferencją

Wejścia sterownika **nie są** surową temperaturą, ceną ani czasem lotu. Najpierw każde kryterium dostaje stopień zgodności z tym, czego chce użytkownik.

#### Pogoda

Użytkownik wybiera jeden term preferencji: chłodno, przyjemnie, gorąco. Dla typowej temperatury miasta w wybranym miesiącu liczymy przynależność do zbioru tej preferencji.

Propozycja startowa (granice do korekty po obejrzeniu rozkładu `temp_01`…`temp_12` w bazie):

| Preferencja | Typ funkcji | Punkty charakterystyczne [°C] | Interpretacja |
|---|---|---|---|
| chłodno | trapez | pełna zgodność ok. 8–16, spadek do 0 przy ok. 4 i 22 | kierunki rześkie |
| przyjemnie | trapez | pełna zgodność ok. 20–25, spadek przy ok. 14 i 32 | komfort bez upału |
| gorąco | trapez | pełna zgodność ok. 28–34, spadek przy ok. 23 i 40 | kierunki ciepłe |

Przykład z koncepcji: przy preferencji „przyjemnie” 23°C dostaje wysoką zgodność, 34°C niską.

Wynik: `weather_fit ∈ [0, 1]`.

#### Cena

Budżet użytkownika `B` wyznacza zbiory ceny względem budżetu, nie względem sztywnej kwoty globalnej.

| Term ceny względem budżetu | Zachowanie | Wpływ na `price_fit` |
|---|---|---|
| poniżej budżetu | cena wyraźnie niższa niż `B` | zgodność wysoka |
| w budżecie | cena blisko `B` | zgodność wysoka do średniej |
| powyżej budżetu | cena wyraźnie wyższa niż `B` | zgodność niska |

`price_fit` ma być ciągłe: niewielkie przekroczenie budżetu obniża zgodność częściowo. Miasto zostaje w rankingu.

Startowa funkcja: pełna zgodność dla ceny ≤ budżet, spadek do 0 przy 1,6 × budżet.

#### Czas lotu

Czas przelotu szacujemy z odległości haversine. Wskaźnik **nie potwierdza** istnienia połączenia i nie uwzględnia przesiadek. To ograniczenie trzeba napisać w interfejsie i w raporcie.

Propozycja termów czasu lotu: krótki, średni, długi. `flight_fit` jest wysokie dla krótkiego lotu i maleje wraz z czasem. Profil **nie zmienia** tej pierwszej zgodności w zakresie minimalnym. Profil zmienia zestaw reguł Mamdaniego: City Break karze długi lot mocniej, wypoczynek traktuje go łagodniej.

Startowa funkcja: pełna zgodność do ok. 2 h, spadek do 0 przy ok. 6 h.

### 4.2. Etap B — wnioskowanie Mamdaniego

**Wejścia sterownika** (uniwersum [0, 1]):

- `weather_fit`: niska / średnia / wysoka
- `price_fit`: niska / średnia / wysoka
- `flight_fit`: niska / średnia / wysoka

**Wyjście sterownika** (uniwersum [0, 1]):

- `destination_fit`: bardzo niskie / niskie / średnie / wysokie / bardzo wysokie

Pięć termów wyjścia rozróżnia kierunki, które przy trzech termach dostawały ten sam wynik po defuzyfikacji.

Funkcje wejść i wyjścia: trójkątne lub trapezowe, zaimplementowane w `scikit-fuzzy`.

Operatory:

- AND: minimum,
- implikacja: minimum (Mamdani),
- agregacja: maksimum,
- defuzyfikacja: środek ciężkości (`centroid`).

Osobnych reguł dla każdej osoby nie ma. Dla dwóch użytkowników zmieniają się stopnie zgodności na wejściu. Dla dwóch profili zmienia się baza reguł.

#### Reguły City Break — zestaw startowy

City Break premiuje krótki dolot. Niska zgodność lotu mocno obniża wynik.

| ID | weather_fit | price_fit | flight_fit | destination_fit |
|---|---|---|---|---|
| CB1 | — | — | niska | niskie |
| CB2 | wysoka | wysoka | wysoka | wysokie |
| CB3 | wysoka | średnia | wysoka | wysokie |
| CB4 | średnia | wysoka | wysoka | wysokie |
| CB5 | wysoka | wysoka | średnia | średnie |
| CB6 | niska | — | wysoka | niskie |
| CB7 | — | niska | wysoka | niskie |
| CB8 | średnia | średnia | średnia | średnie |
| CB9 | wysoka | niska | średnia | niskie |
| CB10 | niska | wysoka | średnia | niskie |
| CB11 | średnia | wysoka | średnia | średnie |
| CB12 | wysoka | średnia | średnia | średnie |
| CB13 | niska | niska | niska | niskie |
| CB14 | wysoka | wysoka | niska | niskie |
| CB15 | średnia | średnia | wysoka | średnie |
| CB16 | średnia | niska | średnia | niskie |

Reguła CB1 i CB2 pochodzą wprost z koncepcji. Pozostałe domykają bazę tak, aby sterownik był określony dla typowych kombinacji wejść. Szymon może dopisać reguły, jeśli analiza powierzchni sterowania pokaże dziury albo nieciągłości. Każda zmiana bazy trafia do raportu.

#### Reguły wypoczynku — zestaw startowy

Wypoczynek łagodniej traktuje dłuższy lot. Pogoda i cena mają większy wpływ na wynik końcowy.

| ID | weather_fit | price_fit | flight_fit | destination_fit |
|---|---|---|---|---|
| WY1 | wysoka | wysoka | — | wysokie |
| WY2 | wysoka | wysoka | niska | średnie |
| WY3 | wysoka | średnia | średnia | wysokie |
| WY4 | średnia | wysoka | średnia | wysokie |
| WY5 | niska | — | — | niskie |
| WY6 | — | niska | — | niskie |
| WY7 | średnia | średnia | niska | średnie |
| WY8 | wysoka | niska | wysoka | niskie |
| WY9 | niska | wysoka | wysoka | niskie |
| WY10 | średnia | średnia | wysoka | średnie |
| WY11 | wysoka | średnia | niska | średnie |
| WY12 | średnia | wysoka | niska | średnie |
| WY13 | wysoka | wysoka | średnia | wysokie |
| WY14 | niska | niska | niska | niskie |
| WY15 | średnia | średnia | średnia | średnie |
| WY16 | wysoka | średnia | wysoka | wysokie |

Różnica profili musi być widoczna w teście: ten sam zestaw miast, długi lot mocniej obniża wynik City Break niż wynik wypoczynku.

### 4.3. Etap C — agregacja, ranking, uzasadnienie

1. Dla każdego miasta powstaje jedna liczba `score` po defuzyfikacji.
2. Miasta są sortowane malejąco po `score`. Przy remisie: wyższa `weather_fit`, potem wyższa `price_fit`, potem nazwa miasta.
3. Interfejs pokazuje kilka najlepszych kierunków (domyślnie 5), ich dane źródłowe, trzy zgodności i `score`.
4. Uzasadnienie wskazuje najmocniejszą i najsłabszą cechę, np. pogodę, cenę albo czas podróży.

Szablon uzasadnienia:

- cecha z `fit ≥ 0.70` — opis pozytywny,
- cecha z `fit ≤ 0.40` — opis negatywny,
- pozostałe — opis umiarkowany.

Logikę wyboru cech i złożenie zdania dostarcza `explain.py`. Julia wyświetla gotowy tekst w interfejsie.

### 4.4. Czego model nie robi w zakresie minimalnym

- nie liczy średniej ważonej zamiast sterownika Mamdaniego,
- nie odrzuca miasta ostrym progiem temperatury, ceny albo czasu lotu,
- nie udaje prognozy pogody na konkretny tydzień,
- nie gwarantuje ceny noclegu w wybranym miesiącu,
- nie potwierdza siatki połączeń lotniczych.

Średnia ważona może pojawić się w raporcie wyłącznie jako punkt odniesienia do porównania z modelem rozmytym.

---

## 5. Źródła danych

Bazę składamy przed uruchomieniem aplikacji. Do rankingu wchodzą tylko miasta z porównywalnymi danymi.

| Źródło | Adres | Co bierzemy | Czego liczba nie obiecuje |
|---|---|---|---|
| Open-Meteo Historical Weather API | https://open-meteo.com/en/docs/historical-weather-api | Dzienne temperatury i opady z kilku zakończonych lat. Typowa temperatura miesiąca = średnia ze średnich miesięcznych. Typowe opady = średnia z miesięcznych sum. | Prognozy na konkretny wyjazd. |
| Inside Airbnb | https://insideairbnb.com/get-the-data/ | Medianę cen porównywalnych ofert w miastach objętych zbiorem. | Oferty rezerwacyjnej ani ceny gwarantowanej w wybranym miesiącu. |
| OpenTripMap | https://dev.opentripmap.org/ | Liczbę i kategorie miejsc turystycznych w stałym promieniu od centrum → uproszczony wskaźnik atrakcji. | Pełnej oceny „czy warto jechać”. Poza zakresem minimalnym. |
| OurAirports | https://ourairports.com/data/ | Współrzędne lotnisk, odległość haversine, szacunek czasu przelotu. | Istnienia połączenia i przesiadek. |

### 5.1. Zasady budowy bazy

1. Najpierw lista kandydatów: miasta obecne w Inside Airbnb **oraz** mające lotnisko w OurAirports.
2. Dla każdego miasta: współrzędne, lotnisko docelowe, 12 temperatur miesięcznych, mediana ceny.
3. Odrzucenie rekordów z brakami w polach obowiązkowych.
4. Zapis `data/cities.csv` i krótki raport jakości: liczba miast, zakres temperatur, zakres cen, lista odrzuceń.
5. Surowe pliki zostają w `data/raw/` albo w opisie źródła, jeśli licencja zabrania redystrybucji pełnego zrzutu. W repozytorium zawsze zostaje przetworzony CSV potrzebny do uruchomienia aplikacji.

OpenTripMap i opady są zbierane tylko przy realizacji rozszerzenia.

---

## 6. Narzędzia

| Narzędzie | Rola | Kto używa |
|---|---|---|
| Python 3.11+ | całość aplikacji | wszyscy |
| pandas, NumPy | obróbka bazy i ranking | Dominik, Szymon |
| requests | jednorazowe pobranie danych | Dominik |
| scikit-fuzzy | funkcje przynależności i model Mamdaniego | Szymon |
| matplotlib | wykresy funkcji, reguł i powierzchni sterowania | Szymon, Julia |
| Streamlit | lokalny interfejs | Julia |
| CSV | zapis przetworzonej bazy miast | Dominik |
| pytest | testy jednostkowe i scenariuszowe | Szymon, Julia, Dominik |

---

## 7. Zakres odpowiedzialności

Praca jest podzielona możliwie równo. Szymon zaczyna pierwszy, bo schemat danych i kontrakt rankingu są potrzebne pozostałym osobom. Ma też nieco większy zakres przy modelu rozmytym i spięciu rankingu.

| Osoba | Zakres | Udział orientacyjny |
|---|---|---|
| **Szymon Jóźwiak** | szkielet startowy, kontrakty, sterownik Mamdaniego, ranking, uzasadnienia, testy modelu, rozdział raportu o modelu, prezentacja razem z Dominikiem | ok. 36% |
| **Dominik Banaszak** | źródła, pobieranie, czyszczenie, baza CSV, słownik lotnisk, jakość danych, testy danych, rozdział raportu o danych, prezentacja razem z Szymonem | ok. 32% |
| **Julia Kuczyńska** | Streamlit, wartości domyślne w UI, widok rankingu, scenariusze użytkowe, czytelność pokazu, README uruchomienia, rozdział raportu o aplikacji, slajdy o aplikacji | ok. 32% |

Każda osoba:

- pracuje na własnej gałęzi,
- oddaje działający fragment z krótkim opisem wejścia i wyjścia,
- nie zmienia cudzego kontraktu bez uzgodnienia,
- dopisuje do raportu część, za którą odpowiada.

Prezentację końcową prowadzą Szymon oraz Dominik. Julia może przygotować slajdy o aplikacji, zrzuty i wyniki scenariuszy.

---

## 8. Podział zadań od A do Z

Oznaczenia:

- **S** — Szymon
- **D** — Dominik
- **J** — Julia
- **Wejście** — czego zadanie potrzebuje, żeby ruszyć
- **Wyjście** — artefakt, który można sprawdzić

### Faza 0. Start prac — Szymon jako pierwszy

Ta faza należy do Szymona. Dominik i Julia zaczynają implementację po odbiorze kontraktów z zadań S0.3 i S0.4. Wcześniej mogą czytać źródła i przygotować środowisko.

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| S0.1 | Utworzenie struktury katalogów, `requirements.txt`, `.gitignore`, uzupełnienie `README.md` o sposób uruchomienia rankingu | S | niniejszy plan | szkielet repozytorium | da się utworzyć środowisko i zaimportować pakiet `src` |
| S0.2 | `src/config.py`: ścieżki, lista profili, wartości domyślne, stała prędkości przelotowej, liczba wyników rankingu | S | koncepcja | plik konfiguracji | wszystkie wartości domyślne są jawne i opisane |
| S0.3 | `src/schema.py`: kontrakt kolumn `cities.csv`, walidacja typów i braków | S | sekcja 3.3 | moduł walidacji | błędny CSV jest odrzucany z czytelnym komunikatem |
| S0.4 | Kontrakt funkcji rankingu: wejście preferencji, wyjście tabeli wyników | S | sekcja 3.1 | opis interfejsu w kodzie i w README | Julia może budować UI na wyniku rankingu |
| S0.5 | Przykładowy mini-CSV (5–8 miast) do pracy bez pełnej bazy | S | schemat | `data/cities_sample.csv` | Dominik i Julia mogą pracować równolegle przed pełnym pobraniem danych |
| S0.6 | Krótka notatka startowa dla zespołu: nazwy kolumn, kolejność integracji | S | S0.1–S0.5 | README | Dominik i Julia wiedzą, od czego zaczynają |

**Punkt kontrolny M0:** repozytorium ma szkielet, schemat danych i przykładowy CSV. Od tego momentu Dominik buduje bazę, Julia buduje interfejs na danych przykładowych, Szymon buduje sterownik.

### Faza 1. Dane — Dominik

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| D1.1 | Przegląd źródeł i wybór listy miast kandydackich | D | Inside Airbnb, OurAirports | lista miast + uzasadnienie wyboru | każde miasto ma szansę na komplet pól obowiązkowych |
| D1.2 | Pobranie i agregacja pogody z Open-Meteo dla 12 miesięcy | D | lista miast, współrzędne | tabela temperatur miesięcznych | dla każdego miasta jest 12 wartości `temp_MM` |
| D1.3 | Wyznaczenie mediany ceny noclegu z Inside Airbnb | D | zrzuty Inside Airbnb | `price_per_night` + waluta | jedna waluta w całej bazie, opis metody mediany |
| D1.4 | Słownik lotnisk wylotu i docelowych ze współrzędnymi OurAirports | D | OurAirports, lotniska POZ/WAW i ewentualnie inne | plik lotnisk + uzupełnione współrzędne w CSV | ranking ma współrzędne do wyliczenia czasu lotu |
| D1.5 | Złożenie `data/cities.csv`, odrzucenie rekordów niekompletnych | D | D1.2–D1.4, schemat S0.3 | finalny CSV zakresu minimalnego | walidacja schematu przechodzi bez błędu |
| D1.6 | Raport jakości danych: liczności, zakresy, braki, ograniczenia źródeł | D | D1.5 | sekcja raportu + krótki opis w README | da się obronić, skąd pochodzi każda liczba |
| D1.7 | Testy spójności bazy: komplet 12 temperatur, jedna waluta, status `ok` | D | D1.5 | testy danych | błędny rekord nie wchodzi po cichu do rankingu |
| D1.8 | Rozszerzenie opcjonalne: opady i OpenTripMap | D | wolny czas po M2 | kolumny dodatkowe | tylko gdy zakres minimalny jest zamknięty |

Dominik nie czeka na pełny sterownik. Czeka na schemat i przykładowy kontrakt walidacji. Funkcja haversine jest w `src/geo.py`; Dominik dostarcza współrzędne, z których ta funkcja korzysta.

### Faza 2. Sterownik rozmyty — Szymon

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| S2.1 | Funkcje przynależności preferencji temperatury: chłodno / przyjemnie / gorąco | S | założenia z sekcji 4.1, później rozkład danych Dominika | `src/fuzzy/membership.py` | 23°C przy „przyjemnie” ma wysoką zgodność, 34°C niską |
| S2.2 | Funkcje zgodności ceny względem budżetu użytkownika | S | sekcja 4.1 | `price_fit` | małe przekroczenie budżetu obniża wynik częściowo |
| S2.3 | Funkcje zgodności czasu lotu | S | czasy z geo.py albo wartości próbne | `flight_fit` | krótki lot ma wyższą zgodność niż długi |
| S2.4 | Kalibracja granic funkcji po otrzymaniu prawdziwego CSV | S | D1.5, D1.6 | zaktualizowane granice + uzasadnienie w raporcie | granice wynikają z założeń i z rozkładu danych |
| S2.5 | Zmienne lingwistyczne sterownika i funkcje `niska/średnia/wysoka` | S | S2.1–S2.3 | definicje wejść i wyjścia w scikit-fuzzy | wykresy funkcji da się pokazać na zajęciach |
| S2.6 | Baza reguł City Break | S | tabele z sekcji 4.2 | reguły CB | reguły z koncepcji są zaimplementowane wprost |
| S2.7 | Baza reguł wypoczynku | S | tabele z sekcji 4.2 | reguły WY | długi lot jest traktowany łagodniej niż w City Break |
| S2.8 | System Mamdaniego: AND, implikacja, agregacja, centroid | S | S2.5–S2.7 | `src/fuzzy/controller.py` | dla trzech zgodności zwraca `score` ∈ [0, 1] |
| S2.9 | Wykresy funkcji przynależności i powierzchni sterowania dla obu profili | S | S2.8 | pliki w `reports/figures/` | widać wpływ lotu na wynik w obu profilach |
| S2.10 | Testy jednostkowe przynależności i sterownika | S | S2.1–S2.8 | `tests/test_membership.py`, `tests/test_controller.py` | testy przechodzą lokalnie |

### Faza 3. Ranking i uzasadnienia — Szymon

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| S3.1 | Wczytanie CSV, wybór temperatury miesiąca, wyliczenie czasu lotu dla lotniska użytkownika | S | cities.csv albo sample, geo.py | tabela cech ostrych | zmiana miesiąca zmienia temperaturę, zmiana lotniska zmienia czas lotu |
| S3.2 | Ocena każdego miasta: etap A → B → C | S | S2, S3.1 | kolumna `score` i trzy zgodności | każde miasto `ok` dostaje wynik 0–1 |
| S3.3 | Sortowanie, remisy, wybór Top-N | S | S3.2 | `src/ranking.py` | ranking jest stabilny i powtarzalny |
| S3.4 | Generator uzasadnień: najmocniejsza i najsłabsza cecha | S | S3.2 | `src/explain.py` | da się złożyć zdanie zgodne z przykładem z koncepcji |
| S3.5 | Obsługa wartości domyślnych preferencji | S | S0.2 | ranking działa bez kompletu wyborów | brak wyboru nie wywraca aplikacji |
| S3.6 | Integracja rankingu na sample CSV oraz CLI do sprawdzenia wyniku bez UI | S | S3.1–S3.5 | jedna ścieżka `preferencje → ranking` | Julia podpina UI bez ręcznego sklejania wyników |

Kalibracja S2.4 i podmiana sample na `cities.csv` następują po oddaniu bazy przez Dominika.

### Faza 4. Interfejs — Julia

Julia może zacząć po M0 na `cities_sample.csv` i funkcji rankingu. Podmiana na pełną bazę następuje po D1.5.

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| J4.1 | Szkielet Streamlit: formularz miesiąca, lotniska, temperatury, budżetu i profilu | J | S0.2, S0.4 | `src/app.py` | da się ustawić wszystkie wejścia z koncepcji |
| J4.2 | Jawne wartości domyślne w UI | J | S0.2 | opisane defaulty przy polach | użytkownik widzi, co system przyjął |
| J4.3 | Widok rankingu: Top-N, dane źródłowe, zgodności, wynik 0–1 | J | kontrakt S0.4 | tabela / karty wyników | użytkownik nie wpisuje listy miast |
| J4.4 | Wyświetlenie uzasadnienia przy każdym kierunku | J | S3.4 | tekst przy wyniku | widać najmocniejszą i najsłabszą cechę |
| J4.5 | Komunikaty ograniczeń: pogoda historyczna, cena orientacyjna, czas lotu bez siatki połączeń | J | sekcja 5 | stałe opisy w UI | aplikacja nie obiecuje więcej, niż dają dane |
| J4.6 | Podpięcie rankingu i aktualnej bazy CSV | J | S3.6, D1.5 | działająca aplikacja | pełny przepływ z koncepcji działa lokalnie |
| J4.7 | Wykresy pomocnicze w UI: zgodności kryteriów dla wybranego miasta | J | S3.2 | prosty wykres | użytkownik widzi, skąd wziął się wynik |
| J4.8 | Dopracowanie wyglądu demonstracyjnego: kolejność pól, czytelność rankingu, stany puste i błędne | J | J4.1–J4.7 | wersja do pokazu | da się przejść scenariusz bez tłumaczenia kodu |
| J4.9 | README użytkownika: instalacja i uruchomienie aplikacji | J | działający kod | uzupełnione `README.md` | osoba spoza zespołu uruchamia aplikację według instrukcji |

### Faza 5. Weryfikacja

Koncepcja wymaga trzech grup sprawdzeń. Julia prowadzi scenariusze użytkowe. Szymon prowadzi sprawdzenia modelu. Dominik potwierdza, że dane wejściowe scenariuszy są poprawne.

| ID | Zadanie | Kto | Wejście | Wyjście | Kryterium odbioru |
|---|---|---|---|---|---|
| J5.1 | Scenariusz preferencji temperatury: chłodno → gorąco | J | działająca aplikacja | opis + zrzuty / tabela rankingu | ranking przesuwa się w przewidywalną stronę |
| J5.2 | Scenariusz profili: ten sam zestaw miast, City Break vs wypoczynek | J | dwa zestawy reguł | porównanie wyników | długi lot mocniej obniża City Break |
| J5.3 | Scenariusze budżetu: niski / średni / wysoki | J | aplikacja | tabela zmian rankingu | droższe miasta spadają przy niskim budżecie |
| J5.4 | Testy automatyczne scenariuszy użytkowych | J | S3, J5.1–J5.3 | `tests/test_scenarios.py` | kluczowe scenariusze da się uruchomić bez klikania |
| J5.5 | Zrzuty i krótki opis pokazu dla prezentacji | J | J4.8, J5.1–J5.3 | materiały do slajdów | slajdy o aplikacji da się złożyć ze zrzutów i scenariuszy |
| S5.1 | Analiza wrażliwości: mała zmiana temperatury, budżetu albo granicy funkcji | S | sterownik + ranking | wykres / tabela | brak nieuzasadnionych skoków oceny |
| S5.2 | Porównanie sterownika z prostą średnią zgodności | S | ranking | krótka sekcja raportu | widać, po co są reguły i profile |
| S5.3 | Testy rankingu: kolejność, wartości domyślne, odrzucenie miast spoza `ok` | S | S3 | `tests/test_ranking.py` | ranking jest powtarzalny |
| D5.1 | Kontrola danych w scenariuszach: czy wybrane miasta mają wiarygodne temperatury, ceny i czasy lotu | D | J5.1–J5.3, D1.5 | potwierdzenie albo korekta bazy | test nie opiera się na błędnym rekordzie |

### Faza 6. Raport i prezentacja

| ID | Zadanie | Kto | Wejście | Wyjście |
|---|---|---|---|---|
| S6.1 | Raport: model rozmyty, funkcje, reguły, agregacja, powierzchnie sterowania, wrażliwość | S | faza 2–5 | rozdziały modelu |
| D6.1 | Raport: źródła, metoda agregacji, jakość bazy, ograniczenia danych | D | faza 1 | rozdziały danych |
| J6.1 | Raport: aplikacja, scenariusze użytkowe, zrzuty, instrukcja pokazu | J | faza 4–5 | rozdziały aplikacji i testów |
| S6.2 | Złożenie raportu w jeden plik: spis treści i spójność pojęć | S | S6.1, D6.1, J6.1 | `reports/raport.md` |
| S6.3 | Slajdy: problem, model rozmyty, wyniki weryfikacji | S | S6.1 | slajdy modelu |
| D6.2 | Slajdy: źródła danych, budowa bazy, ograniczenia liczb | D | D6.1 | slajdy danych |
| J6.2 | Slajdy: aplikacja, scenariusze, zrzuty pokazu | J | J6.1, J5.5 | slajdy aplikacji |
| S6.4 | Złożenie slajdów i próba prezentacji | S + D | S6.3, D6.2, J6.2 | komplet slajdów |
| S6.5 | Próba generalna: czyste środowisko, instalacja, ranking, trzy scenariusze z koncepcji | S + D + J | wszystko | aplikacja odtwarzalna poza komputerem autora |

Prezentację prowadzą Szymon i Dominik. Julia może przygotować swoje slajdy, ale nie prowadzi wystąpienia.

---

## 9. Kolejność prac i zależności

```text
S0  szkielet, schemat, sample CSV          [Szymon startuje pierwszy]
 │
 ├──► D1  budowa bazy                      [Dominik]
 ├──► S2  sterownik na danych próbnych     [Szymon]
 └──► J4.1–J4.5  UI na sample i rankingu   [Julia]
        │
        ▼
 D1.5 prawdziwy CSV
        │
        ▼
 S2.4 kalibracja granic
 S3   ranking na pełnej bazie              [Szymon]
        │
        ▼
 J4.6–J4.9  UI na prawdziwej bazie         [Julia]
        │
        ▼
 Faza 5  testy i wrażliwość                [wszyscy]
        │
        ▼
 Faza 6  raport + slajdy całego zespołu, prezentacja Szymon/Dominik
```

Zasady zależności:

1. Dominik nie wymyśla własnych nazw kolumn. Obowiązuje `schema.py`.
2. Julia nie liczy oceny miasta w interfejsie. UI woła ranking.
3. Szymon nie czeka z modelem na pełną bazę. Najpierw sample, potem kalibracja.
4. Rozszerzenia (opady, atrakcje, ręczne wagi) startują dopiero po punkcie M3.

---

## 10. Harmonogram

Harmonogram jest względny, liczony od startu implementacji. Jeśli termin oddania jest krótszy, ścina się rozszerzenia, nie zakres minimalny.

| Okres | Szymon | Dominik | Julia | Punkt kontrolny |
|---|---|---|---|---|
| Dzień 1–2 | Faza 0 w całości | lektura źródeł, środowisko | lektura koncepcji, środowisko | **M0** szkielet i kontrakty |
| Dzień 3–6 | S2.1–S2.3, S2.5–S2.8 na sample | D1.1–D1.4 | J4.1–J4.3 | sterownik liczy sample, dane są w toku |
| Dzień 7–9 | S2.9, S2.10, S3 na sample | D1.5–D1.7, przekazanie CSV | J4.4–J4.5 | **M1** baza CSV przechodzi walidację |
| Dzień 10–12 | S2.4, kalibracja, ranking na pełnej bazie | poprawki bazy, D5.1 | J4.6–J4.9 | **M2** pełny przepływ w aplikacji |
| Dzień 13–15 | S5.1–S5.3 | korekty danych po testach | J5.1–J5.5 | **M3** zakres minimalny zweryfikowany |
| Dzień 16–18 | S6.1–S6.5 | D6.1–D6.2, S6.4 | J6.1–J6.2 | raport, slajdy, próba generalna |
| Po M3, tylko przy zapasie czasu | ewentualne wagi ręczne po stronie modelu | D1.8 opady i atrakcje | przełączniki rozszerzeń w UI | **M4** rozszerzenia |

Szymon jest potrzebny na starcie (kontrakty) i przy kalibracji po oddaniu CSV. Dominik oddaje bazę. Julia domyka aplikację, scenariusze pokazu i slajdy o aplikacji. Prezentację prowadzą Szymon i Dominik.

---

## 11. Macierz odpowiedzialności

| Obszar | Szymon | Dominik | Julia |
|---|---|---|---|
| Szkielet i kontrakty startowe | **R** | C | C |
| Baza miast i źródła | C | **R** | I |
| Funkcje przynależności | **R** | C | I |
| Sterownik Mamdaniego i reguły | **R** | I | C |
| Ranking i uzasadnienia | **R** | C | C |
| Interfejs Streamlit | C | I | **R** |
| Testy modelu | **R** | C | C |
| Testy danych | C | **R** | I |
| Scenariusze użytkowe | C | C | **R** |
| Raport — własny rozdział | **R** | **R** | **R** |
| Raport — złożenie pliku | **R** | C | C |
| Slajdy | **R** | **R** | **R** |
| Prowadzenie prezentacji | **R** | **R** | I |
| Oddanie działającej całości | **R** | **R** | **R** |

Legenda: **R** wykonuje, **C** konsultuje, **I** jest informowany.

---

## 12. Kryteria ukończenia zakresu minimalnego

Projekt jest gotowy do oddania, gdy jednocześnie spełnione są wszystkie punkty:

1. Aplikacja uruchamia się lokalnie według README.
2. Użytkownik ustawia miesiąc, lotnisko, temperaturę, budżet i profil.
3. System sam wybiera miasta z bazy i pokazuje ranking.
4. Każdy wynik ma dane źródłowe, trzy zgodności, `score` 0–1 i uzasadnienie.
5. Ocena powstaje w sterowniku Mamdaniego, nie w filtrze ostrym i nie w samej średniej.
6. City Break i wypoczynek korzystają z różnych zestawów reguł.
7. Zmiana preferencji temperatury przestawia ranking w przewidywalną stronę.
8. Długi lot mocniej obniża wynik City Break niż wynik wypoczynku.
9. Mała zmiana temperatury, budżetu albo granicy funkcji nie powoduje skoku oceny bez powodu.
10. Raport opisuje źródła, ograniczenia danych, funkcje przynależności, reguły i wyniki testów.

---

## 13. Rozszerzenia — poza ścieżką obowiązkową

Realizacja wyłącznie po M3:

| ID | Rozszerzenie | Kto prowadzi | Warunek wejścia |
|---|---|---|---|
| R1 | Opady jako dodatkowa zgodność albo kara pogodowa | D + S | komplet `precip_01`…`precip_12` |
| R2 | Wskaźnik atrakcji z OpenTripMap | D + S | stabilne pobranie dla miast z bazy |
| R3 | Ręczna zmiana wag kryteriów | S + J | zakres minimalny działa bez wag ręcznych |
| R4 | Więcej lotnisk wylotu niż POZ i WAW | D + J | słownik OurAirports już działa |

Rozszerzenie nie może zepsuć zakresu minimalnego. Jeśli brakuje czasu, rozszerzenia wypadają z oddania.

---

## 14. Ryzyka i sposób reakcji

| Ryzyko | Skutek | Reakcja | Kto reaguje |
|---|---|---|---|
| Inside Airbnb nie pokrywa dość miast | za mała baza | zawęzić listę do miast z kompletem danych; nie uzupełniać cen zgadywaniem | D |
| Open-Meteo albo sieć niedostępne przy oddaniu | brak możliwości ponownego pobrania | ranking zawsze działa z gotowego CSV | D, S |
| Granice funkcji wzięte „z głowy” bez danych | model trudny do obrony | kalibracja S2.4 po prawdziwym CSV | S |
| Zbyt mało reguł, dziury w powierzchni sterowania | niestabilny `score` | analiza S2.9 i dopisanie reguł | S |
| UI liczy wynik po swojemu | rozjazd z modelem | UI tylko wyświetla wynik rankingu | J, S |
| Czas lotu odczytany jako prawdziwy rozkład | błąd merytoryczny na obronie | stały komunikat o ograniczeniu haversine | J, D |
| Rozszerzenia rozpoczęte za wcześnie | niedomknięty zakres minimalny | wstrzymanie R1–R4 przed M3 | cały zespół |
| Niespójne nazwy kolumn | integracja staje | zmiana schematu po uzgodnieniu w zespole, zapis w `schema.py` | S |

---

## 15. Zasady współpracy

1. Jedna osoba — jedna gałąź robocza; scalanie po działającym fragmencie.
2. Zmiana kontraktu CSV, rankingu albo nazw preferencji wymaga uzgodnienia w zespole i krótkiej informacji dla pozostałych.
3. Kod bez możliwości uruchomienia nie jest oddaniem zadania.
4. Każdy wynik liczbowy w raporcie musi dać się odtworzyć z repozytorium.
5. Na zajęciach:
   - Szymon omawia sterownik, reguły, ranking i prowadzi prezentację razem z Dominikiem,
   - Dominik omawia źródła, budowę bazy, ograniczenia danych i prowadzi prezentację razem z Szymonem,
   - Julia może przygotować slajdy o aplikacji; wystąpienia nie prowadzi.
6. Spór o zakres oddania rozstrzyga cały zespół względem sekcji 12.

---

## 16. Pakiet startowy Szymona — pierwsze konkretne kroki

Szymon zaczyna w tej kolejności:

1. Założyć strukturę z sekcji 3.2 i `requirements.txt` (`pandas`, `numpy`, `requests`, `scikit-fuzzy`, `streamlit`, `matplotlib`, `pytest`).
2. Zapisać wartości domyślne i stałe w `src/config.py`.
3. Zapisać kontrakt `cities.csv` i walidację.
4. Przygotować `data/cities_sample.csv`.
5. Opisać w README, jak koledzy mają startować swoje części.
6. Zaimplementować funkcje przynależności, sterownik, ranking i testy.

Po krokach 1–5 Dominik i Julia mają wszystko, czego potrzebują, żeby pracować równolegle.

---

## 17. Ślad wymagań koncepcji

| Wymaganie z koncepcji / 09_12 | Gdzie jest realizowane |
|---|---|
| Użytkownik nie podaje listy miast | sekcja 1, J4.3 |
| Miesiąc, lotnisko, temperatura, budżet, profil | sekcja 1, J4.1 |
| Jawne wartości domyślne | sekcja 1, S0.2, J4.2 |
| Trzy kryteria w zakresie minimalnym | sekcja 1, faza 2 |
| Zgodność z preferencją, nie ocena absolutna pogody | sekcja 4.1, S2.1 |
| Mamdani, reguły JEŚLI-TO | sekcja 4.2, S2.6–S2.8 |
| Osobne reguły City Break i wypoczynku | sekcja 4.2 |
| Agregacja i wynik 0–1 | sekcja 4.3 |
| Ranking i uzasadnienie | S3, J4.3, J4.4 |
| CSV, ranking bez pobierania w locie | sekcja 3, D1.5 |
| Test temperatury, test profili, wrażliwość | faza 5 |
| Opady, atrakcje, ręczne wagi jako rozszerzenie | sekcja 13 |

---

*Koniec planu. Zmiany zakresu minimalnego wymagają aktualizacji tego pliku i informacji dla całego zespołu.*
