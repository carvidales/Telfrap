# Asistente: servicio propio en FastAPI

- **Estado:** Decidida (5 de diciembre de 2026)
- **Fecha del plan:** 5 de diciembre de 2026 (v2.4)

## Decisión
Servicio en FastAPI con PostgreSQL 16 para el estado técnico; sustituye a n8n.

## Motivo
La lógica crítica (confirmaciones, duplicados, concurrencia) se prueba mejor en código y hay una plataforma menos que operar.

## Cuándo reconsiderarlo
El plan no fija condiciones.
