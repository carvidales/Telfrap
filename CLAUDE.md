# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Telfrap is an investor CRM for three partners: Frappe CRM as system of record, plus a FastAPI assistant service (Telegram bot, AI, daily summary) with its own PostgreSQL. Docs, comments, UI strings and commit-facing text are in Spanish.

The repository holds the docs and the development environment: `compose.yml`, `Makefile`, the backup and restore scripts in `infrastructure/`, the service in `service/` and CI in `.github/workflows/ci.yml`. The service has the Etapa 1 skeleton (FastAPI, `/health`, Alembic, JSON logs) and the Etapa 2 bot: polling, partners signed up by invitation link, `/ayuda` and test buttons, with no CRM access. The modules of Etapa 3 onwards (§5.2) are not written yet. Earlier code was removed; do not restore or reuse it unless asked.

- `PLAN_DESARROLLO_FRAPPE_CRM.md` (v2.4) is the spec. `§N` and test IDs `T01`–`T24` refer to it. Planned layout is in §16.
- `ETAPAS_DESARROLLO.md` tracks status per stage (🟢 done, 🟡 in progress, 🔴 pending or blocked, 🔵 early work). Update it when a state changes.
- `docs/decisiones/` holds decision records; `docs/api-frappe.md` records Frappe API behaviour verified against Frappe CRM 16.6.0. Add new findings there. `docs/viabilidad.md` holds the step 0.2 results (OpenAI transcription and extraction, Telegram).

Only fictitious data: real data is blocked until the RGPD stage (Etapa 8) is closed. The partners take no part in development: the Etapa 0 workshop was simulated, with the developer approving on their behalf (`docs/taller-socios.md`, decision 0007), and the developer runs the pilot alone with three test users (decision 0008). The partners first see the finished project at a presentation on staging with fictitious data, before any real data (step 9.6); treat states, fields and catalogs as provisional until then. Provider accounts are in the developer's name (decision 0009).

## Invariants (plan §1, §7, §8)

- Frappe is the only store of client records; PostgreSQL holds technical state only.
- Every bot write is a proposal the partner confirms; confirmation is an atomic status transition, so it executes once.
- Writes use the confirming partner's own Frappe API key, never an admin key, so history attributes the change.
- Re-read `modified` before writing; on change, create a new proposal instead of overwriting.
- The AI only transcribes and extracts: it gets no CRM records or credentials and returns search text, never IDs.
- The bot never deletes.
- Business logic stays independent of Telegram (WhatsApp comes later).
- All CRM customisation is applied by script so a clean install reproduces it. Never modify Frappe's code or write to its database.
- Logs never contain tokens, audio or client records.

## Frappe behaviour that is easy to get wrong

- Partners must be `Sales Manager`: a `Sales User` can only read and edit their own leads.
- By default delete is reserved to `System Manager`. Partners may delete from the web (workshop decision): grant delete to `Sales Manager` by script, never give partners `System Manager`.
- `Lost`-type statuses require `lost_reason`.
- `closed_date` is only set automatically for a status named `Won`; fill it for «Invierte».
- Converting a lead only changes its status if `Qualified` exists, so «Cualificado» must be set explicitly.
- `ghcr.io/frappe/crm:stable` was found not to contain the `crm` app: pin versions.
- A new site has empty time zone and language (Frappe then uses UTC+5:30) and its scheduler disabled; the Etapa 3 script must set Europe/Madrid and Spanish.

## Commands

There is no Python or uv on the host: tests and locking run in containers.

- `make up` builds and starts everything; `make down` stops it. Never `docker compose down -v`: it deletes the Frappe and PostgreSQL volumes.
- `make test` runs `ruff check`, `ruff format --check` and pytest in the `service-test` container against a throwaway `postgres-test` (Compose profile `test`). One test: `docker compose --profile test run --rm --build service-test pytest tests/test_health.py -k ok`. Without `TEST_DATABASE_URL` the database tests skip.
- `make lock` after changing dependencies in `service/pyproject.toml`; the image builds with `uv sync --frozen`.
- `make backup` / `./infrastructure/restore.sh <file>`; `make logs s=service`.
- Frappe commands: `docker compose exec backend bench --site "$SITE_NAME" ...` (site `crm.telfrap.localhost`, reached by IP through nginx).
- Migrations live in `service/alembic/versions/` with numbered revisions (`0001`, `0002`, ...); write them by hand following `0001`. They run at container start (`service/start.sh`).
- Service code: identifiers in English, comments, log messages and docstrings in Spanish. Settings come only from environment variables (`service/app/config.py`), so the same image runs on Railway.
- Service layout: `app/telegram/` is the only place that imports aiogram; it turns updates into the common contract in `app/messages.py` (§7.3) and `app/assistant.py` decides the reply without knowing the channel. `tests/test_architecture.py` enforces this. New tables go in their module's `models.py` and in `app/models.py`; a test checks the models against the migrations.
- The bot runs inside `service` when `TELEGRAM_MODE=polling` (set in the development `.env`); `off` starts without it. Only one polling instance per bot token: never start a second copy of the service with the real token. Tests never connect to Telegram; they feed simulated updates from `tests/updates.py`.
- Partners are managed with `make socios a='lista'` (`alta "Nombre"`, `invitar ID`, `baja ID`), which runs `python -m app.auth` in the service container.

## Environment

Staging (ensayo) and production are separate Railway environments (webhook); staging is created at step 9.1 and production is duplicated from it. This machine is the development server only, reached over the private network, without proxy or HTTPS, using Telegram polling. It also hosts unrelated Docker services; touch only the `telfrap` and `telfrap-demo` Compose projects unless asked. `telfrap` is this repository's `compose.yml` (CRM on `LAN_IP:8080`, service on `LAN_IP:8000`, values in `.env`); `telfrap-demo` is the stopped Etapa 0 demo, whose Compose file was removed.
