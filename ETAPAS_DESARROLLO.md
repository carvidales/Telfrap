# Etapas de desarrollo

Estado a 5 de diciembre de 2026. Numeración de `PLAN_DESARROLLO_FRAPPE_CRM.md` (v2.4);
el detalle de cada etapa (pasos, horas, hitos y riesgos) está en su §11.

🟢 hecho · 🟡 en proceso · 🔴 pendiente o bloqueado · 🔵 adelanto

Hito H0 (decisiones cerradas) alcanzado el 5 de diciembre de 2026. El entorno de desarrollo
de la Etapa 1 funciona; faltan dos comprobaciones para el hito H1.

| Etapa | Estado | Notas |
|---|---|---|
| 0. Descubrimiento y decisiones | 🟢 | Cerrada el 5 de diciembre de 2026; ver abajo |
| 1. Entorno de desarrollo en red local | 🟡 | Entorno levantado y probado; falta abrir el CRM desde otro equipo y ver el CI en GitHub |
| 2. Telegram base | 🔵 | Paso 2.1 hecho: bot de desarrollo creado, token en `.env` y sin acceso a grupos |
| 3. Configuración de Frappe CRM | 🔵 | Comportamiento comprobado en `docs/api-frappe.md` |
| 4. Conexión del servicio con Frappe | 🔵 | Primeras comprobaciones de la API en `docs/api-frappe.md` |
| 5. Comandos y motor de confirmaciones | 🔴 | |
| 6. IA: lenguaje natural y voz | 🔴 | |
| 7. Resumen diario | 🔴 | |
| 8. RGPD | 🔴 | Bloquea el uso de datos reales. Responsable interno: el desarrollador; asesor externo aplazado |
| 9. Pruebas y piloto | 🔴 | Piloto interno, sin los socios; presentación antes de los datos reales (paso 9.6) |
| 10. Producción | 🔴 | |
| 11. WhatsApp | 🔴 | Entrega posterior |

## Etapa 0
- **0.1 Taller (simulado, sin los socios)** 🟢: celebrado y con el acta aprobada el 5 de diciembre de 2026
  (`docs/taller-socios.md`): estados, campos, catálogos, borrado (también los socios), resumen (lunes a viernes,
  14 días) y 30 frases de ejemplo. Los socios lo validan en la presentación de la entrega (paso 9.6).
- **0.2 Viabilidad** 🟢: hecha el 5 de diciembre de 2026 (`docs/viabilidad.md`): Frappe CRM por API, transcripción
  y extracción con OpenAI, y el bot de prueba recibiendo texto y voz. Proyecto de OpenAI con límite de gasto.
- **0.3 Decisiones** 🟢: nueve fichas en `docs/decisiones/` (permisos y estados, provisionales hasta la presentación)
  y criterios de aceptación del piloto en §13 del plan, fijados el 5 de diciembre de 2026.

## Etapa 1
Hecha el 5 de diciembre de 2026 en el servidor de desarrollo. Cómo se usa: `README.md`.
- **1.1 Servidor** 🟢: Docker 29 con Compose v5, el usuario en el grupo `docker` y hora
  sincronizada por NTP. 7,2 GB de RAM y 38 GB libres de disco.
- **1.2 Repositorio y calidad** 🟡: `.env.example`, `Makefile` (`up`, `down`, `ps`, `logs`,
  `test`, `backup`, `lock`) y CI en `.github/workflows/ci.yml` (ruff, pytest con PostgreSQL y
  validación de `compose.yml`). Las mismas comprobaciones pasan en local con `make test`; falta
  verlas en GitHub tras el primer push.
- **1.3 Frappe CRM** 🟢: `compose.yml` con Frappe CRM 16.6.0, MariaDB 11.8.10 y Redis 6.2.24.
  El sitio se crea solo la primera vez, con el planificador activado. Un lead ficticio sobrevivió
  a `make down` y `make up`.
- **1.4 Servicio** 🟢: PostgreSQL 16.16; FastAPI con `/health` (comprueba la base de datos),
  configuración por variables de entorno (acepta el `DATABASE_URL` de Railway), Alembic con la
  primera migración (la base trabaja en UTC) y logs JSON que ocultan tokens y contraseñas.
  24 pruebas.
- **1.5 Red local** 🟡: solo se publican el CRM (`LAN_IP:8080`) y el servicio (`LAN_IP:8000`), por
  HTTP; MariaDB, Redis y PostgreSQL no. Comprobado desde el propio servidor; falta abrir el CRM
  desde otro equipo de la red.
- **1.6 Copias** 🟢: `make backup` cifra con GPG la base de datos y los ficheros de Frappe y la
  base del servicio, y comprueba que se descifra. `infrastructure/restore.sh` probado.
- **Consumo:** unos 600 MB de RAM en reposo con todo levantado.
