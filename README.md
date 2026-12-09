# systemy-rozmyte-system-wspomagania-kierunku-wakacyjnego

Rozmyty system wspomagania wyboru kierunku wakacyjnego / City Break. Koncepcja: `09_12.md`.

## Struktura

- `app/` – backend FastAPI (`app/main.py`, config w `app/config`, logika rozmyta w `app/services/fuzzy`)
- `app_frontend/` – React + TypeScript + Tailwind (CRA), moduły w `src/modules`, wspólne w `src/shared`
- `data/` – baza miast (`raw/` pobrane dane, `processed/cities.csv`)
- `tests/` – testy backendu

## Uruchomienie

Docker (backend :8000 z reloadem, frontend :3000 z hot reloadem):

```bash
make env   # .env z .env.template
make dev
```

Lokalnie:

```bash
make venv && make install-frontend
make run            # backend
make run-frontend   # frontend
```

Lint / testy: `make lint`, `make format`, `make test`, `cd app_frontend && npm test`.
