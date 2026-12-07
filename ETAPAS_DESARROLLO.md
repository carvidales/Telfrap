# Etapas de desarrollo

Estado a 7 de diciembre de 2026. Numeración de `PLAN_DESARROLLO_FRAPPE_CRM.md` (v2.4);
el detalle de cada etapa (pasos, horas, hitos y riesgos) está en su §11.

🟢 hecho · 🟡 en proceso · 🔴 pendiente o bloqueado · 🔵 adelanto

Hitos alcanzados: H0 (decisiones cerradas) el 5 de diciembre de 2026, y H1 (entorno local
operativo) y H2 (bot conectado) el 7 de diciembre de 2026. Lo siguiente es la Etapa 3.

| Etapa | Estado | Notas |
|---|---|---|
| 0. Descubrimiento y decisiones | 🟢 | Cerrada el 5 de diciembre de 2026; ver abajo |
| 1. Entorno de desarrollo en red local | 🟢 | Cerrada el 7 de diciembre de 2026; ver abajo |
| 2. Telegram base | 🟢 | Cerrada el 7 de diciembre de 2026; ver abajo |
| 3. Configuración de Frappe CRM | 🔵 | Siguiente etapa. Comportamiento comprobado en `docs/api-frappe.md` |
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
Montada el 5 de diciembre de 2026 en el servidor de desarrollo y cerrada el 7 (hito H1).
Cómo se usa: `README.md`.
- **1.1 Servidor** 🟢: Docker 29 con Compose v5, el usuario en el grupo `docker` y hora
  sincronizada por NTP. 7,2 GB de RAM y 38 GB libres de disco.
- **1.2 Repositorio y calidad** 🟢: `.env.example`, `Makefile` (`up`, `down`, `ps`, `logs`,
  `test`, `backup`, `lock`) y CI en `.github/workflows/ci.yml` (ruff, pytest con PostgreSQL y
  validación de `compose.yml`). Pasa en local con `make test` y en GitHub (PR #1).
- **1.3 Frappe CRM** 🟢: `compose.yml` con Frappe CRM 16.6.0, MariaDB 11.8.10 y Redis 6.2.24.
  El sitio se crea solo la primera vez, con el planificador activado. Un lead ficticio sobrevivió
  a `make down` y `make up`.
- **1.4 Servicio** 🟢: PostgreSQL 16.16; FastAPI con `/health` (comprueba la base de datos),
  configuración por variables de entorno (acepta el `DATABASE_URL` de Railway), Alembic con la
  primera migración (la base trabaja en UTC) y logs JSON que ocultan tokens y contraseñas.
  24 pruebas.
- **1.5 Red local** 🟢: solo se publican el CRM (`LAN_IP:8080`) y el servicio (`LAN_IP:8000`), por
  HTTP; MariaDB, Redis y PostgreSQL no. Comprobado desde el propio servidor y, el 7 de diciembre
  de 2026, desde otro equipo de la red: se inició sesión en el CRM y `/health` respondió.
- **1.6 Copias** 🟢: `make backup` cifra con GPG la base de datos y los ficheros de Frappe y la
  base del servicio, y comprueba que se descifra. `infrastructure/restore.sh` probado; desde el
  7 de diciembre vacía la base del servicio antes de cargar la copia, para que no queden tablas
  posteriores a ella.
- **Consumo:** entre 700 y 800 MB de RAM con todo levantado (medido el 7 de diciembre de 2026).

## Etapa 2
Hecha y cerrada el 7 de diciembre de 2026 en el servidor de desarrollo (hito H2). El bot no lee
ni escribe clientes.
Cómo se usa: `README.md`, sección «Bot de Telegram».
- **2.1 Bot de desarrollo** 🟢: creado en BotFather, token en `.env` y sin acceso a grupos.
- **2.2 Recepción por polling** 🟢: aiogram 3.34.0 dentro del servicio, con `TELEGRAM_MODE`
  (`off` o `polling`; el webhook llega en el paso 5.1). Solo se piden mensajes y pulsaciones de
  botón. Tabla `telegram_updates` con `update_id` como clave, sin el contenido del mensaje, y
  purga a los 30 días. Contrato normalizado en `service/app/messages.py`. El bot conecta con
  Telegram, para y arranca limpio, y recibió y contestó mensajes reales desde el móvil.
- **2.3 Identidad y alta por enlace** 🟢: tabla `partners`; enlace de un solo uso que caduca a
  las 24 horas (solo se guarda el hash del código); solo chats privados; la misma respuesta sin
  datos a desconocidos, con el intento registrado (T01); baja inmediata (T24, parte del bot).
  El administrador gestiona los socios con `make socios`. Alta real hecha desde el móvil.
- **2.4 Menú y botones de prueba** 🟢: `/ayuda`, menú de comandos y `/prueba` con los botones
  Confirmar y Cancelar, que no escriben en el CRM. Pulsados desde el móvil: el bot contesta y
  los botones desaparecen del mensaje.
- **2.5 Pruebas automáticas** 🟢: 99 pruebas (75 nuevas) con actualizaciones simuladas, sin
  conectar con Telegram: T01, la baja, la deduplicación (también tras un reinicio y con entregas
  simultáneas), el enlace de un solo uso y que la lógica común no depende de Telegram.
- **Copias:** una copia anterior a estas migraciones se restauró y el servicio las aplicó al
  arrancar.
- **Hito H2**, comprobado desde el móvil el 7 de diciembre de 2026 con el usuario de prueba 1:
  dos mensajes antes del alta recibieron la respuesta genérica y quedaron registrados; el alta
  con el enlace funcionó; el bot contestó a los comandos y a dos pulsaciones de botón; tras
  reiniciar el servicio siguió contestando y no repitió nada. Ocho actualizaciones, cada una
  atendida una sola vez y sin errores. Telegram no reenvió ninguna, así que el descarte de
  repetidas solo está comprobado con las pruebas automáticas.
- **Aviso al administrador:** `TELEGRAM_ADMIN_ID` está configurado; el aviso de alta se verá
  cuando se dé de alta un segundo usuario de prueba.
