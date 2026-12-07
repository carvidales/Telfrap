# Atajos del entorno de desarrollo (paso 1.2). Detalle en README.md.

COMPOSE := docker compose
UV_IMAGE := ghcr.io/astral-sh/uv:0.13.13
PYTHON_IMAGE := python:3.12.16-slim

# Lee una variable de .env sin ejecutar el fichero.
env = $(shell sed -n 's/^$(1)=//p' .env 2>/dev/null | tail -n 1)

.PHONY: help up down ps logs test backup lock socios

help: ## Muestra esta ayuda
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

up: ## Levanta el entorno; la primera vez crea el sitio de Frappe (unos minutos)
	$(COMPOSE) up -d --build
	@echo "CRM:      http://$(call env,LAN_IP):$(or $(call env,CRM_PORT),8080)"
	@echo "Servicio: http://$(call env,LAN_IP):$(or $(call env,BOT_PORT),8000)/health"

down: ## Para el entorno sin borrar datos
	$(COMPOSE) down

ps: ## Estado de los contenedores
	$(COMPOSE) ps

logs: ## Sigue los logs (todos, o uno con s=servicio)
	$(COMPOSE) logs -f --tail=100 $(s)

test: ## ruff y pytest del servicio, con un PostgreSQL desechable
	$(COMPOSE) --profile test run --rm --build service-test; \
	  status=$$?; $(COMPOSE) --profile test rm -fsv postgres-test >/dev/null 2>&1; exit $$status

socios: ## Socios del bot: make socios a='lista' (alta "Nombre", invitar ID, baja ID)
	$(COMPOSE) exec service python -m app.auth $(or $(a),lista)

backup: ## Copia cifrada de Frappe y PostgreSQL en BACKUP_DIR
	./infrastructure/backup.sh

lock: ## Actualiza service/uv.lock tras cambiar las dependencias
	docker run --rm --user "$$(id -u):$$(id -g)" -e HOME=/tmp -e UV_PYTHON_DOWNLOADS=never \
	  --mount type=image,source=$(UV_IMAGE),target=/opt/uv \
	  -v "$(CURDIR)/service:/w" -w /w $(PYTHON_IMAGE) /opt/uv/uv lock
