# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Telfrap is an investor CRM for three partners: Frappe CRM as system of record, plus a FastAPI assistant service (Telegram bot, AI, daily summary) with its own PostgreSQL. Docs, comments, UI strings and commit-facing text are in Spanish.

The repository currently holds documentation only: no code, Compose file, Makefile or CI. Earlier code was removed; do not restore or reuse it unless asked.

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

## Environment

Staging (ensayo) and production are separate Railway environments (webhook); staging is created at step 9.1 and production is duplicated from it. This machine is the development server only, reached over the private network, without proxy or HTTPS, using Telegram polling. It also hosts unrelated Docker services; touch only the `telfrap` and `telfrap-demo` Compose projects unless asked.
