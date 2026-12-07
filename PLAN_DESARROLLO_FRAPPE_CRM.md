# Plan de desarrollo — CRM de inversores para inversión inmobiliaria

**Versión:** 2.4 · 5 de diciembre de 2026 (2.3: 4 de diciembre; 2.2: 3 de diciembre; 2.1: 3 de diciembre; 2.0 y 1.0: 2 de diciembre de 2026)  
**Estado:** en ejecución; Etapa 0 cerrada el 5 de diciembre de 2026, y Etapas 1 y 2 el 7 de diciembre de 2026  
**Equipo:** 1 desarrollador; 3 socios usuarios  
**Enfoque:** Frappe CRM como sistema de registro, un servicio propio en FastAPI para el asistente y PostgreSQL para el estado técnico del asistente. OpenAI como proveedor de IA inicial, detrás de un adaptador intercambiable.  
**Canales:** Telegram primero; WhatsApp en una entrega posterior.

---

## 0. Resumen para los socios

- **Qué es.** Una agenda comercial compartida donde se registran todos los posibles inversores: quiénes son, en qué punto está cada uno, qué se habló, qué seguimiento toca y quién hizo cada cambio.
- **Cómo se usa.** Desde el navegador (ordenador o móvil) y desde un bot privado de Telegram, escribiendo o enviando notas de voz.
- **Seguridad del bot.** Solo los tres socios pueden usarlo. No guarda nada hasta que el socio pulsa «Confirmar», y cada cambio queda firmado con el nombre de quien lo hizo.
- **Resumen diario.** A las 8:00 (hora de Madrid) cada socio recibe sus tareas vencidas, las del día y los clientes que llevan tiempo sin seguimiento.
- **Qué no hace.** No gestiona contratos, documentación de identidad, KYC, pagos ni decisiones de inversión.
- **Antes de usar datos reales.** Hay que preparar la documentación de protección de datos (RGPD), que hoy no existe. El plan la incluye como una etapa propia.
- **Esfuerzo estimado.** Piloto con datos ficticios: 52–82 h de desarrollo. Listo para producción: 69–110 h. WhatsApp: 10–18 h adicionales.
- **Primer resultado útil.** Tras las etapas 0–2 (13–21 h), el bot de Telegram ya reconoce a los socios y responde, todavía sin datos de clientes. Tras la etapa 3 (19–30 h), el CRM web se puede usar con datos ficticios.

---

## 1. Objetivo y principios

**Objetivo.** Llevar el control de todos los clientes potenciales de la empresa: quiénes son, en qué estado están, qué se ha hablado con ellos, qué seguimiento está pendiente y quién hizo cada cambio. Los tres socios deben poder consultarlo y actualizarlo desde el móvil, con texto o voz, sin depender de un ordenador.

**Principios**

1. **Una sola fuente de verdad.** Frappe CRM guarda los datos comerciales. El servicio del asistente no guarda copias de las fichas, solo estado técnico: propuestas pendientes, control de duplicados y auditoría técnica.
2. **Cartera compartida con atribución personal.** Todos los socios ven todos los clientes. Cada registro tiene un responsable y cada cambio queda atribuido a la persona que lo hizo.
3. **Nada se escribe sin confirmación.** Toda modificación hecha desde el bot pasa por una propuesta que el socio confirma con un botón.
4. **La IA interpreta, no decide.** Transcribe y extrae datos del mensaje, pero no tiene credenciales del CRM, no recibe fichas de clientes y no elige registros. La validación y la ejecución las hace código determinista.
5. **No tocar el núcleo de Frappe.** No se modifica su código ni se escribe directamente en su base de datos. Las personalizaciones se aplican como configuración reproducible.
6. **Canal desacoplado.** La lógica de negocio no depende de Telegram, de modo que añadir WhatsApp consiste en escribir un adaptador nuevo.
7. **Datos mínimos.** No se guardan DNI, pasaportes, cuentas bancarias, contratos ni información patrimonial detallada.
8. **Pocas piezas.** Se usa el menor número de servicios que cumpla los requisitos, porque un solo desarrollador tiene que operarlos.

---

## 2. Alcance

### 2.1 Piloto (MVP) con Telegram y datos ficticios

Los tres socios, cada uno con su usuario, podrán:

1. Buscar un cliente por nombre, email o teléfono.
2. Dar de alta un cliente potencial, con aviso si parece un duplicado.
3. Ver una ficha resumida: estado, responsable, última interacción, oportunidades y tareas abiertas.
4. Cambiar el estado del cliente y sus datos comerciales (proyecto de interés, importe orientativo, próxima acción).
5. Registrar notas por texto o voz.
6. Crear, consultar y completar tareas de seguimiento.
7. Recibir a las 8:00, de lunes a viernes (configurable), un resumen con tareas vencidas, tareas del día y clientes sin actividad.
8. Confirmar, corregir o cancelar cualquier cambio con botones.
9. Usar Frappe CRM en el navegador, también desde el móvil, como alternativa al bot.

### 2.2 Producción

Paso a datos reales con entorno separado del de ensayo, copias de seguridad con restauración probada, monitorización, documentación de protección de datos aprobada y pruebas críticas superadas al 100 %.

### 2.3 Entrega posterior: WhatsApp

Segundo adaptador de mensajería que reutiliza toda la lógica. Las esperas de verificación de Meta no cuentan como horas de desarrollo.

### 2.4 Fuera de alcance

- Alta formal de inversores, contratos, firma, KYC/AML, verificación documental, pagos o custodia. No existe una plataforma de inversiones que integrar; si se crea en el futuro, su integración será un proyecto aparte.
- Almacenar DNI, pasaportes, cuentas bancarias, contratos o información patrimonial detallada.
- Un bot que converse con inversores: el bot es exclusivamente para los socios.
- Captura automática de llamadas o lectura de WhatsApp personal.
- Sincronización de correo o calendario, importaciones masivas y analítica avanzada.
- Asesoramiento o decisiones de inversión automatizadas.
- App móvil nativa o un CRM programado desde cero.

---

## 3. Cambios respecto a la versión 1.0

| Tema | Versión 1.0 | Versión actual (2.4) | Motivo |
|---|---|---|---|
| Lógica del bot | Flujos de n8n | Servicio propio en FastAPI | La lógica crítica (confirmaciones, duplicados, concurrencia) se prueba mejor en código. Es una plataforma menos que operar y usa un stack que el desarrollador domina. |
| Estado técnico | n8n Data Tables, con PostgreSQL si hacía falta | PostgreSQL desde el inicio | Transacciones y claves únicas reales; evita una migración a mitad del piloto. |
| Integración de altas con una plataforma de inversiones | Etapa 5 completa | Eliminada | No existe plataforma. El objetivo es el seguimiento de clientes. |
| Infraestructura | Docker Compose, con Dokploy si resultaba compatible | Docker Compose en el servidor de desarrollo, solo en la red privada; ensayo y producción en Railway | Decisión del equipo (§4.5). |
| Proveedor de IA | OpenAI | OpenAI para empezar, detrás de un adaptador que permite pasar a Mistral o a un modelo local | Decisión del equipo; el cambio está acotado a un módulo (§4.4). |
| Atribución de cambios | Usuario de integración compartido, con registro propio del socio | Clave API por socio | Frappe atribuye cada cambio al socio de forma nativa. |
| Protección de datos | Revisión al final | Etapa propia (Etapa 8) | Hoy no existe ninguna documentación. |
| Resumen diario | Sin hora definida | 8:00 Europe/Madrid | Requisito de los socios. |
| Estimación | 35–55 h el MVP y 45–73 h hasta producción | 52–82 h el MVP y 69–110 h hasta producción | Ver §12.3. |

Historial: la versión 2.0 (2 de diciembre) reescribió el plan completo. La versión 2.1 (3 de diciembre) fijó OpenAI como proveedor inicial y probó a publicar el CRM con Cloudflare Tunnel, con long polling para Telegram. La versión 2.2 (3 de diciembre) mantiene OpenAI y vuelve a la exposición de la 2.0: Caddy con HTTPS en el servidor y webhook para Telegram. La versión 2.3 (4 de diciembre) fija Railway para producción, deja el desarrollo solo en la red local (sin Caddy), usa polling en desarrollo con aiogram, añade la Etapa 2 «Telegram base», renumera las etapas siguientes y crea un entorno de ensayo en Railway al empezar el piloto (paso 9.1), del que se duplica producción. La versión 2.4 (5 de diciembre) cierra la Etapa 0 sin los socios:

- taller simulado con el acta aprobada por el desarrollador;
- piloto interno y presentación a los socios en ensayo antes de los datos reales, con los hitos H0, H9 y H10 y los pasos de la Etapa 9 redefinidos;
- borrado desde la web para los socios;
- cuentas a nombre del desarrollador, que es también el responsable interno de protección de datos;
- criterios de aceptación del piloto (§13) y plazos técnicos de conservación (§14);
- el ejemplo de §7.1 en «Cualificado»;
- el paso 1.2 ajustado a 0,5–1 h, para que los pasos de la Etapa 1 sumen sus 5–8 h.

La versión 2.3 está archivada en `docs/archivo/PLAN_v2.3.md`.

---

## 4. Decisiones de stack

### 4.1 CRM: se mantiene Frappe CRM

Se compararon tres opciones:

| Criterio | Frappe CRM | Twenty | Desarrollo propio (FastAPI + Next.js) |
|---|---|---|---|
| Interfaz web y móvil lista | Sí | Sí | No; estimación propia de 20–35 h adicionales |
| Cambios atribuidos al socio cuando se escriben por API | Sí: clave API por usuario e historial de versiones | Parcial: las claves API se asocian a un rol, no a una persona | Sí, pero hay que construirlo |
| Base de datos | MariaDB + Redis | PostgreSQL + Redis | PostgreSQL |
| Plantilla de despliegue en Railway | Sí | Sí | No aplica |
| Curva de aprendizaje para el desarrollador | Media (DocTypes, bench, permisos de Frappe) | Media | Baja |

**Decisión: Frappe CRM.** El motivo principal es el requisito de registrar quién hizo cada cambio. Frappe genera claves API por usuario y, con «Track Changes» activado, guarda un registro `Version` con el autor y el detalle de cada edición. Si el bot escribe con la clave del socio que confirma, el historial del CRM muestra a ese socio como autor sin desarrollo adicional. Además, la interfaz incluye notas, tareas, estados configurables y la conversión de lead en oportunidad.

**Coste aceptado.** Frappe usa MariaDB, de modo que habrá dos motores de base de datos (MariaDB para el CRM y PostgreSQL para el asistente) y dos copias de seguridad.

**Cuándo reconsiderarlo.** Si el despliegue de Frappe en Railway da problemas serios (se comprueba al crear el entorno de ensayo, paso 9.1) o la interfaz no convence a los socios en la presentación de la entrega (paso 9.6), Twenty es el plan B, y el diseño del servicio (§8) aísla el CRM detrás de un único módulo.

### 4.2 Lógica del asistente: servicio propio en FastAPI (sustituye a n8n)

- El núcleo del sistema es un motor de propuestas con transiciones atómicas, idempotencia y control de versiones. En código se expresa en pocas decenas de líneas y se cubre con pruebas automáticas; en un editor visual es más difícil de probar y de revisar.
- Se elimina una plataforma completa con su propia base de datos, clave de cifrado, actualizaciones y exportación de flujos.
- Es el stack que mejor domina el desarrollador (Python, FastAPI, PostgreSQL, Railway).
- **Lo que se pierde:** el editor visual de n8n. Se compensa con módulos pequeños y documentados (§5.2).

### 4.3 Estado técnico: PostgreSQL desde el inicio

Tablas previstas: `partners`, `partner_credentials`, `telegram_updates`, `proposals`, `proposal_actions`, `audit_log`, `daily_summary_runs` y `ai_usage`. Los importes que se guarden en propuestas usan `NUMERIC(18,6)`. Las marcas de tiempo técnicas se almacenan en UTC; las fechas de negocio se resuelven en Europe/Madrid.

### 4.4 IA: OpenAI para empezar, detrás de un adaptador intercambiable

**Decisión (3 de diciembre de 2026).** Se empieza con la API estándar de OpenAI, tanto para transcribir como para extraer la intención con salida estructurada. Más adelante se podrá pasar a Mistral o a un modelo local.

**Por qué cambiar después es sencillo.** El resto del servicio solo conoce una interfaz con dos funciones, `transcribir(audio)` e `interpretar(texto)` (paso 6.1). Cambiar de proveedor supone escribir otra implementación de esa interfaz, ajustar el prompt y volver a pasar el conjunto de evaluación (paso 6.5). Estimación propia: 2–4 h por proveedor. También se puede combinar, por ejemplo con transcripción local e interpretación en la nube. Lo único que no se puede cambiar sin trabajo es el formato de la salida estructurada, y por eso el esquema vive en `contracts/` y no en el prompt.

**Qué implica OpenAI para la protección de datos** (comprobado el 3 de diciembre de 2026):

- **Contrato.** OpenAI ofrece un contrato de encargado del tratamiento (DPA). Para los datos del EEE, el cliente instruye a OpenAI Ireland Limited a tratarlos conforme a ese DPA.
- **Ubicación.** Con la API estándar, el tratamiento se hace fuera de la UE, así que hay que documentar la transferencia internacional en la Etapa 8. La residencia de datos en Europa (`eu.api.openai.com`) cubre la transcripción, pero no es de autoservicio: hay que contactar con ventas para ser elegible.
- **Retención.** Por defecto, OpenAI guarda registros de supervisión de abuso hasta 30 días, que pueden contener contenido de las peticiones. La retención cero (Zero Data Retention) y la supervisión modificada requieren aprobación previa de OpenAI. Las llamadas se hacen con `store: false` para que no se guarde estado de aplicación.
- **Entrenamiento.** Los datos enviados a la API no se usan para entrenar modelos salvo que el cliente lo active.

**Alternativas preparadas para cuando se quiera cambiar:**

- **Mistral.** Es una empresa europea y ofrece un endpoint regional en la UE (`api.eu.mistral.ai`) con un recargo del 10 %. La documentación del endpoint regional cubre la generación de texto y las llamadas a funciones, pero no menciona la transcripción, así que hay que verificarlo antes de cambiar. Voxtral Mini Transcribe 2 se lanzó a 0,003 $ por minuto; la documentación ya cubre la generación Voxtral 3, de modo que hay que confirmar el modelo y el precio vigentes.
- **Transcripción local.** Modelos con pesos abiertos (por ejemplo, Voxtral Realtime, con licencia Apache 2.0) ejecutados en el propio servidor, de modo que el audio nunca sale de la infraestructura propia. A cambio, consume CPU y memoria y añade operación.

**Cuándo cambiar.** Si la revisión de la Etapa 8 concluye que la transferencia a OpenAI no es aceptable para datos reales, o si la empresa prefiere que todo el tratamiento ocurra en la UE.

### 4.5 Infraestructura

- **Desarrollo:** un servidor Linux alojado en un proveedor de la UE, con Docker Compose, accesible **solo desde la red privada** por HTTP en la IP local. Sin proxy inverso, certificados, dominio ni puertos abiertos en el router. Solo datos ficticios.
- **Ensayo:** un entorno de Railway (EU West) con bases de datos, volúmenes, bot, claves y dominios propios, y solo datos ficticios. Se crea al empezar el piloto (paso 9.1), porque el webhook y las pruebas desde el móvil necesitan HTTPS y el servidor de desarrollo no es accesible desde fuera. En él se ejecutan la matriz de pruebas y el piloto interno, se presenta el proyecto a los socios (paso 9.6) y se prueba antes cada actualización de producción.
- **Producción:** Railway (decidido el 4 de diciembre de 2026), región EU West (Ámsterdam), en el mismo proyecto que el ensayo y separado de él. Se crea duplicando el entorno de ensayo (paso 10.1). Railway aporta HTTPS y dominios; la red privada entre servicios, las variables, los volúmenes y las copias se configuran allí.
- **Preparado para Railway:** toda la configuración se pasa por variables de entorno y cada servicio se puede desplegar por separado (Railway no despliega el `compose.yml` tal cual).
- **Telegram:** long polling (`getUpdates`) en desarrollo y webhook en ensayo y producción, elegido con `TELEGRAM_MODE=polling|webhook`. Un bot distinto por entorno. Solo una instancia en polling por bot.
- **Hora del resumen diario.** Los cron de Railway se programan en UTC y no garantizan la ejecución al minuto exacto. Por eso el resumen de las 8:00 se programa dentro del servicio, con la zona Europe/Madrid (§11, Etapa 7), y así el cambio de hora no lo desplaza.

### 4.6 Stack resultante

| Componente | Elección | Función |
|---|---|---|
| CRM | Frappe CRM 16.6.0 (versión fijada), sobre Frappe Framework | Clientes, oportunidades, notas, tareas, historial e interfaz web/móvil |
| Base de datos del CRM | MariaDB + Redis, según frappe_docker o la plantilla de Railway | Datos comerciales, caché y colas de Frappe |
| Servicio asistente | Python 3.12+, FastAPI, aiogram, httpx, pydantic, SQLAlchemy/Alembic, APScheduler | Bot, motor de propuestas, IA, resumen diario |
| Base de datos del asistente | PostgreSQL 16 (versión fijada) | Propuestas, idempotencia, auditoría técnica, credenciales cifradas |
| Mensajería | Telegram Bot API con aiogram: polling en desarrollo, webhook en ensayo y producción | Texto, voz, botones, notificaciones |
| IA | OpenAI (API estándar) a través de un adaptador; Mistral o un modelo local como alternativas | Transcripción y extracción estructurada |
| Infraestructura | Docker Compose en desarrollo; Railway en ensayo y producción | Despliegue y persistencia |
| Calidad | pytest, ruff, GitHub Actions | Pruebas y análisis en cada cambio |
| Canal futuro | WhatsApp Business Platform (Cloud API) | Segundo adaptador |

**Política de versiones.** Fijar versiones exactas de Frappe, Frappe CRM, MariaDB, Redis, PostgreSQL y las imágenes base, y registrarlas en el repositorio. No usar `latest` en ningún entorno compartido. Actualizar siempre primero en ensayo y con una copia de seguridad previa. Versión fijada hoy: Frappe CRM 16.6.0 (imagen `ghcr.io/frappe/crm:v16.6.0`, con Frappe 16.62.2); la etiqueta `stable` no sirve, porque la imagen comprobada no incluía la app `crm` (`docs/api-frappe.md`).

---

## 5. Arquitectura

### 5.1 Vista general

```mermaid
flowchart TD
    S[3 socios] -->|texto o voz| TG[Telegram]
    S -->|navegador| FW[Frappe CRM web]
    TG -->|polling en desarrollo, webhook en ensayo y producción| IN[Recepción y deduplicación]
    subgraph SVC[Servicio asistente - FastAPI]
        IN --> AU[Identidad y autorización]
        AU --> CMD{Comando o lenguaje natural}
        CMD -->|comando| VAL[Validación y resolución]
        CMD -->|texto libre o voz| IA[Transcripción e interpretación]
        IA --> VAL
        VAL --> RD[Lecturas]
        VAL --> PR[Propuesta pendiente]
        PR -->|Confirmar| EX[Ejecutor]
        SCH[Planificador 08:00 Europe/Madrid] --> RD
    end
    RD -->|clave API del socio| FR[(Frappe CRM + MariaDB)]
    EX -->|clave API del socio| FR
    PR --- PG[(PostgreSQL del asistente)]
    EX --- PG
    IA -.->|solo el mensaje del socio| AIP[Proveedor de IA]
    FW --- FR
    RD --> OUT[Respuesta]
    EX --> OUT
    OUT --> TG
```

### 5.2 Módulos del servicio

| Módulo | Responsabilidad | Etapa |
|---|---|---|
| M-01 `telegram` | Recepción (polling o webhook), `secret_token` en webhook, deduplicación por `update_id`, normalización al contrato común | 2 y 5 |
| M-02 `auth` | Socios autorizados, alta por enlace de invitación, mapeo Telegram → socio → usuario de Frappe, bajas | 2 |
| M-03 `commands` | Comandos deterministas sin IA | 2 (ayuda) y 5 |
| M-04 `proposals` | Propuestas, caducidad, confirmación atómica, ejecución paso a paso | 5 |
| M-05 `frappe_client` | Lecturas y escrituras en Frappe con la clave del socio | 4 |
| M-06 `ai` | Transcripción, extracción estructurada, validación y resolución | 6 |
| M-07 `scheduler` | Resumen diario y recordatorios | 7 |
| M-08 `ops` | Errores, alertas al desarrollador y salud del servicio | 5 (básico) y 10 (completo) |
| M-09 `audit` | Registro técnico de acciones | 5 |

### 5.3 Recorrido de un mensaje

1. El servicio obtiene la actualización (por polling en desarrollo; por webhook en ensayo y producción, comprobando la cabecera secreta) y descarta los `update_id` ya procesados.
2. El servicio identifica al remitente por su ID numérico de Telegram; si no es un socio activo, responde sin datos y registra el intento.
3. Si es un comando, se procesa sin IA. Si es texto libre o voz, se transcribe (en caso de voz) y se extrae una intención estructurada.
4. El código valida la intención contra el esquema y resuelve clientes, proyectos y fechas consultando Frappe con la clave del socio.
5. Si es una consulta, responde. Si es un cambio, crea una propuesta en PostgreSQL y muestra los botones Confirmar / Corregir / Cancelar.
6. Al confirmar, una transición atómica garantiza que la propuesta solo se ejecuta una vez. El ejecutor aplica cada acción en Frappe con la clave del socio y guarda el resultado de cada paso.
7. El socio recibe exactamente qué se hizo y qué no.

---

## 6. Modelo de datos

### 6.1 Entidades

| Concepto | Implementación en Frappe CRM | Uso |
|---|---|---|
| Cliente potencial | CRM Lead | Desde el primer contacto hasta que se cualifica o se descarta |
| Persona | Contact | Ficha canónica tras convertir el lead |
| Sociedad inversora | CRM Organization | Cuando el cliente invierte a través de una sociedad |
| Oportunidad | CRM Deal | Interés concreto de un cliente en un proyecto |
| Proyecto | Catálogo sencillo (DocType propio «Proyecto») | Referencia controlada para las oportunidades |
| Nota | Nota nativa de Frappe CRM | Resumen de conversaciones |
| Tarea | Tarea nativa de Frappe CRM | Seguimientos con responsable y fecha |
| Historial | `Version` (Track Changes) y timeline | Quién cambió qué y cuándo |

Al convertir un lead en oportunidad, Frappe CRM permite crear el contacto y la organización o enlazar unos existentes, y traslada el historial de comunicación a la oportunidad. Los nombres internos exactos (por ejemplo, los DocTypes de notas y tareas) se verifican contra la versión instalada en la Etapa 4.

### 6.2 Estados (aprobados de forma provisional en la Etapa 0; los socios los validan en la presentación de la entrega)

**Cliente potencial (CRM Lead Status)**

| Estado | Cuándo se usa |
|---|---|
| Nuevo | Se ha registrado y aún no se ha contactado |
| Contactado | Ha habido al menos una conversación |
| Interesado | Ha mostrado interés real en invertir |
| Cualificado | Hay un proyecto e importe orientativo: se convierte en oportunidad |
| Descartado | No interesa o no encaja (con motivo obligatorio) |

**Oportunidad (CRM Deal Status)**

| Estado | Cuándo se usa |
|---|---|
| En conversación | Se está presentando el proyecto |
| Propuesta enviada | Ha recibido condiciones o documentación comercial |
| En negociación | Se discuten importe, plazos o condiciones |
| Compromiso | Ha confirmado su intención de invertir |
| Invierte | La inversión se ha materializado (ganada) |
| No invierte | Se ha perdido (con motivo obligatorio) |

Un cliente puede tener varias oportunidades, una por proyecto, y una sola ficha de contacto.

### 6.3 Campos mínimos

| Objeto | Campos |
|---|---|
| Cliente potencial / contacto | Nombre, apellidos, teléfono normalizado (E.164), email en minúsculas, sociedad, responsable, origen del contacto (referido, evento, red personal, web…), interés (tipo de activo o proyectos), rango de inversión orientativo, última interacción, próxima acción y fecha, motivo de descarte, **origen del dato** y **fecha en que se informó al interesado** (RGPD, §11 Etapa 8) |
| Oportunidad | Contacto, proyecto, responsable, estado, importe orientativo, divisa (EUR por defecto), fecha estimada, próxima acción, motivo de pérdida |
| Nota | Texto validado por el socio, autor (automático), fecha, vínculo a cliente u oportunidad |
| Tarea | Descripción, responsable, vencimiento, estado, vínculo a cliente u oportunidad |
| Proyecto | Nombre, código corto, activo o inactivo |

### 6.4 Duplicados

- Normalizar antes de buscar: teléfono en formato E.164 (prefijo +34 por defecto), email en minúsculas y sin espacios, nombre sin tildes para la comparación.
- Antes de crear un cliente, buscar coincidencias exactas por email y teléfono y aproximadas por nombre. Si hay alguna, el bot la muestra y pregunta si se trata de la misma persona.
- Nunca fusionar fichas automáticamente. Un teléfono o email compartido (por ejemplo, el de una oficina familiar) se permite con un aviso.

### 6.5 Auditoría: quién cambió qué

- **En Frappe.** Cada socio tiene su usuario y su clave API, y el bot escribe con la clave del socio que confirma. Con Track Changes activado en clientes, oportunidades, contactos y organizaciones, cada edición genera un registro `Version` con el autor y la diferencia campo a campo, que se ve en el timeline de la ficha.
- **En el servicio.** La tabla `audit_log` guarda el socio, el ID de Telegram, la propuesta, la acción, el recurso de Frappe, el resultado, un ID de correlación y las marcas de tiempo. No guarda el contenido de las fichas. Retención: 12 meses, fijada el 5 de diciembre de 2026; la Etapa 8 puede ajustarla.

---

## 7. Asistente de Telegram

### 7.1 Experiencia

Socio (nota de voz): «He hablado con Javier Martínez, le interesa invertir 200.000 euros en el proyecto Madrid. Recuérdame llamarle el viernes».

Bot (el miércoles 2 de diciembre de 2026):

> **Propuesta de cambios**  
> Cliente: Javier Martínez — estado Contactado → **Cualificado**  
> Oportunidad nueva: Proyecto Madrid — **200.000 EUR**  
> Nota: «Interesado en invertir 200.000 € en el proyecto Madrid».  
> Tarea: Llamar a Javier Martínez — **viernes 4 de diciembre de 2026** — responsable: tú  
> [Confirmar] [Corregir] [Cancelar]

Si hay dos «Javier Martínez», el bot primero pide elegir con botones. Tras confirmar, responde con lo que se hizo. Si algún paso falla, lo dice expresamente: por ejemplo, «Nota y tarea guardadas; la oportunidad no se pudo crear: reintentar».

### Alta de un socio (enlace de invitación)

1. El administrador genera un enlace de un solo uso (`https://t.me/<bot>?start=<código>`) que caduca a las 24 horas.
2. El socio toca el enlace y pulsa **Iniciar**.
3. El servicio vincula su ID de Telegram con su registro de socio, anula el código y avisa al administrador.

El bot es solo para los socios; los inversores no lo usan.

### 7.2 Comandos (funcionan sin IA)

| Comando | Función |
|---|---|
| `/buscar <texto>` | Buscar por nombre, email o teléfono |
| `/cliente <nombre>` | Ficha resumida |
| `/nuevo` | Alta guiada de un cliente potencial |
| `/estado <nombre>` | Cambiar estado con botones |
| `/nota <nombre>` | Añadir nota |
| `/tareas` | Mis tareas pendientes |
| `/hecho` | Completar una tarea |
| `/resumen` | Resumen del día bajo demanda |
| `/ayuda` | Ayuda breve |

### 7.3 Contrato de mensaje normalizado

```json
{
  "event_id": "telegram:update:123456",
  "channel": "telegram",
  "sender_channel_id": "12345",
  "conversation_id": "67890",
  "type": "voice",
  "text": null,
  "audio_ref": "telegram:file:ABC",
  "received_at": "2026-12-02T18:00:00Z"
}
```

Los valores son ficticios. `sender_channel_id` sale del evento auténtico de Telegram, nunca del texto. El adaptador de WhatsApp producirá exactamente este mismo formato.

### 7.4 Acciones permitidas

| Acción | Tipo | Requiere confirmación |
|---|---|---|
| `search_client` | Lectura | No |
| `get_client_summary` | Lectura | No |
| `list_deals` | Lectura | No |
| `list_tasks` | Lectura | No |
| `create_lead` | Escritura | Sí |
| `update_lead` (estado y campos permitidos) | Escritura | Sí |
| `add_note` | Escritura | Sí |
| `create_deal` (incluye convertir el lead si hace falta) | Escritura | Sí |
| `update_deal` | Escritura | Sí |
| `create_task` | Escritura | Sí |
| `complete_task` | Escritura | Sí |

Desde el bot no se borra nada. Las supresiones se hacen desde la web y solo puede hacerlas el rol con permiso de borrado (§8.4).

### 7.5 Salida estructurada de la IA

```json
{
  "actions": [
    {
      "type": "update_lead",
      "client_query": "Javier Martínez",
      "changes": { "status": "Cualificado" }
    },
    {
      "type": "create_deal",
      "client_query": "Javier Martínez",
      "project_query": "Madrid",
      "changes": { "potential_amount": 200000, "currency": "EUR" }
    },
    {
      "type": "add_note",
      "client_query": "Javier Martínez",
      "text": "Interesado en invertir 200.000 € en el proyecto Madrid."
    },
    {
      "type": "create_task",
      "client_query": "Javier Martínez",
      "subject": "Llamar a Javier Martínez",
      "due_date_expression": "el viernes"
    }
  ],
  "missing_fields": [],
  "ambiguities": []
}
```

Reglas:

- La IA devuelve **textos de búsqueda** (`client_query`, `project_query`), nunca identificadores. El código los resuelve contra Frappe.
- La IA devuelve la expresión de la fecha y el código la convierte en una fecha absoluta, con la fecha actual y la zona Europe/Madrid como referencia.
- El esquema usa enumeraciones cerradas (acciones, estados, divisas). Cualquier campo desconocido invalida la respuesta.
- Si falta un dato, la IA lo indica en `missing_fields` y el bot pregunta; nunca se inventan nombres, importes ni fechas.
- La nota propuesta siempre se muestra al socio antes de guardarla.

### 7.6 Motor de propuestas y concurrencia

| Campo de `proposals` | Contenido |
|---|---|
| `id` | UUID opaco (es lo único que viaja en el botón) |
| `partner_id`, `chat_id` | Quién la creó y dónde |
| `actions` | Acciones validadas con los IDs de Frappe ya resueltos |
| `snapshots` | Valor `modified` de cada registro afectado en el momento de proponer |
| `status` | `pending`, `processing`, `completed`, `partial`, `failed`, `cancelled`, `expired` |
| `expires_at` | Creación + 15 minutos |
| `idempotency_key` | Única por propuesta |

Las acciones de cada propuesta van en `proposal_actions`, cada una con su propio estado y resultado.

- **Confirmación atómica.** `UPDATE proposals SET status = 'processing' WHERE id = :id AND partner_id = :socio AND status = 'pending' AND expires_at > now() RETURNING *`. Solo una petición puede ganar esa transición, de modo que una doble pulsación o dos confirmaciones simultáneas producen una única ejecución.
- **Ejecución paso a paso.** Cada acción guarda su resultado. Si una falla, la propuesta queda como `partial` y el botón «Reintentar» ejecuta solo las acciones pendientes.
- **Conflictos.** Antes de escribir se relee el `modified` del registro. Si alguien lo cambió desde que se hizo la propuesta, no se escribe y se prepara una propuesta nueva. En la Etapa 4 se comprueba si Frappe aplica además su propio control cuando se envía `modified` en la petición.
- **Deduplicación de Telegram.** El `update_id` se guarda con restricción única: si Telegram reenvía una actualización, se descarta.

---

## 8. Integración con Frappe

### 8.1 Autenticación

Frappe admite autenticación por token con una clave y un secreto vinculados a un usuario:

```bash
curl --fail-with-body \
  -H "Authorization: token $FRAPPE_API_KEY:$FRAPPE_API_SECRET" \
  "$FRAPPE_URL/api/method/frappe.auth.get_logged_user"
```

- **Una clave por socio.** Se guardan cifradas en `partner_credentials` con una clave maestra que vive en una variable de entorno. En tiempo de ejecución el servicio nunca usa una cuenta con permisos de administrador.
- **Clave de aprovisionamiento.** Una clave de administrador se usa solo en el script de configuración (§8.3), se ejecuta a mano y no se despliega con el servicio.

### 8.2 Endpoints candidatos (a verificar en la Etapa 4)

| Operación | Endpoint |
|---|---|
| Comprobar identidad | `GET /api/method/frappe.auth.get_logged_user` |
| Buscar clientes potenciales | `GET /api/resource/CRM%20Lead?filters=…&fields=…` |
| Crear cliente potencial | `POST /api/resource/CRM%20Lead` |
| Actualizar cliente potencial | `PUT /api/resource/CRM%20Lead/{name}` |
| Contactos | `GET /api/resource/Contact` |
| Oportunidades | `GET` / `POST` / `PUT /api/resource/CRM%20Deal` |
| Notas y tareas | DocType o método nativo confirmado en la versión instalada |
| Convertir lead en oportunidad | Método nativo confirmado en la versión instalada |
| Historial | `GET /api/resource/Version?filters=[["ref_doctype","=","CRM Lead"],["docname","=","…"]]` |

**Truco práctico.** Para las operaciones que no estén documentadas, se pueden inspeccionar las llamadas de red que hace la propia interfaz de Frappe CRM en el navegador y reutilizar el mismo método.

### 8.3 Configuración como código

Un script idempotente, `scripts/provision_frappe.py`, crea o actualiza por API los estados (CRM Lead Status y CRM Deal Status), los campos personalizados, las propiedades (incluida Track Changes), el catálogo de proyectos y los permisos. Se ejecuta igual en desarrollo, ensayo y producción. Así se evita construir una imagen propia de Frappe solo para la configuración. Si algún ajuste no puede aplicarse por API, la alternativa es una aplicación de Frappe mínima con *fixtures*.

### 8.4 Permisos

- Todos los socios ven y editan todos los clientes (cartera compartida).
- Los socios pueden borrar desde la web clientes, oportunidades, contactos, organizaciones, notas y tareas (taller de la Etapa 0). El script les da ese permiso en su rol (Sales Manager); System Manager, que abre toda la configuración, queda solo para el administrador técnico. Los proyectos se desactivan, no se borran. En la Etapa 3 se comprueba que Frappe guarda una copia de lo borrado (Deleted Document), restaurable por el administrador, y quién lo borró; la supresión RGPD (T22) debe eliminar también esa copia.
- Se comprueba con dos socios distintos que la cartera compartida funciona: algunos roles de CRM solo muestran los registros asignados y habría que ajustarlos.
- Autenticación en dos pasos activada para todas las cuentas del CRM.

---

## 9. IA: datos, calidad y coste

- **Qué se envía al proveedor.** Solo el mensaje del socio (texto o audio), la fecha actual, la zona horaria y las listas cerradas (estados, nombres de proyectos del catálogo). No se envían fichas, historiales ni datos de otros clientes.
- **Audio.** Se descarga, se transcribe y se borra en cuanto existe la transcripción. La transcripción solo vive en la propuesta hasta que esta se confirma o caduca.
- **Calidad medible.** Un conjunto de evaluación de 30 instrucciones inventadas (§11, paso 6.5). El objetivo es interpretar correctamente al menos el 90 % sin ninguna escritura incorrecta, algo que garantiza el paso de confirmación.
- **Cuenta de OpenAI.** Un proyecto exclusivo para el CRM, con su propia clave, un límite de gasto y llamadas con `store: false`. Así el consumo queda separado de cualquier otro uso y la clave se puede revocar sin afectar a nada más.
- **Coste.** Con tres usuarios se espera bajo, pero no se compromete una cifra sin medirlo. El uso real (segundos de audio y tokens) se registra en `ai_usage` desde el primer día, con una alerta de gasto mensual. Como referencia de la alternativa, Voxtral Mini Transcribe 2 de Mistral se lanzó a 0,003 $ por minuto: 300 minutos de audio al mes costarían 0,90 $.

---

## 10. Protección de datos y seguridad: marco general

Hoy no existe documentación de protección de datos. La Etapa 8 la crea y es un requisito para tratar datos reales. Este plan no es asesoramiento jurídico, y los documentos deben revisarse con un asesor o un delegado de protección de datos.

- **Papeles.** La empresa es la responsable del tratamiento. El hosting (Railway) y OpenAI son encargados, cada uno con su contrato de encargado (DPA).
- **OpenAI.** Con la API estándar el tratamiento se hace fuera de la UE, así que la Etapa 8 debe documentar la transferencia y su garantía. La IA solo recibe el mensaje del socio, nunca fichas del CRM (§9).
- **Telegram.** Está establecido fuera del EEE y ha designado un representante en la UE. Las conversaciones con un bot son chats en la nube: Telegram guarda en sus servidores los mensajes de los chats en la nube, y el cifrado de extremo a extremo solo existe en los chats secretos. Por eso el bot minimiza lo que muestra (sin teléfonos ni emails salvo que se pidan) y la Etapa 8 evalúa expresamente este canal.
- **Medidas técnicas.** Lista cerrada de socios por ID de Telegram, autenticación en dos pasos, HTTPS, secretos fuera del repositorio, mínimo privilegio, logs sin tokens, audios ni fichas, copias cifradas y retención limitada en cada almacén.

---

## 11. Etapas, pasos y estimaciones

**Cómo leer esta sección.** Cada etapa indica su objetivo, por qué va en ese orden, qué necesita para empezar, sus pasos con horas, lo que entrega, el hito que la cierra (con las pruebas de §13 que deben superarse) y sus riesgos. Las horas son de trabajo efectivo de un desarrollador. No incluyen esperas de terceros, reuniones largas ni la validación jurídica externa. Son estimaciones propias y suponen que el desarrollador domina Python/FastAPI/PostgreSQL pero no conoce Frappe en profundidad.

**Orden y paralelismo**

```mermaid
flowchart LR
    E0[E0 Decisiones] --> E1[E1 Entorno local]
    E1 --> E2[E2 Telegram base]
    E2 --> E3[E3 Frappe CRM]
    E3 --> E4[E4 Cliente Frappe]
    E4 --> E5[E5 Bot y confirmaciones]
    E5 --> E6[E6 IA y voz]
    E5 --> E7[E7 Resumen 8:00]
    E6 --> E9[E9 Piloto]
    E7 --> E9
    E0 --> E8[E8 RGPD]
    E8 --> E10[E10 Producción]
    E9 --> E10
    E10 -.-> E11[E11 WhatsApp]
```

La Etapa 8 (RGPD) puede avanzar en paralelo desde el final de la Etapa 0 y debe estar cerrada antes de introducir datos reales, ya sea en el CRM web o en el bot.

---

### Etapa 0 — Descubrimiento y decisiones (4–6 h)

**Objetivo.** Cerrar las decisiones que condicionan todo lo demás antes de escribir código.

**Por qué primero.** Cambiar estados, campos o el proveedor de IA a mitad del desarrollo cuesta bastante más que decidirlo en una sesión corta con los socios.

**Requisitos previos.** Acceso al servidor Linux. Los socios no participan: el taller se simula (paso 0.1).

**Pasos**

**0.1 Taller (simulado, sin los socios)** · 1,5–2 h  
*Qué:* validar los estados de §6.2, los campos de §6.3, los orígenes de contacto, un catálogo inicial de proyectos (aunque sea provisional), quién puede borrar, y el contenido y los días del resumen de las 8:00. Recoger 20–30 frases de ejemplo que dirían al bot, con nombres inventados. Los socios no pueden reunirse: el desarrollador decide en su nombre sobre propuestas escritas, con aprobación provisional que los socios validan en la presentación de la entrega (paso 9.6), antes de usar datos reales. Acta en `docs/taller-socios.md` y decisión en `docs/decisiones/0007-taller-simulado.md`.  
*Por qué:* los estados definen el pipeline del CRM, y las frases de ejemplo forman el conjunto de evaluación de la IA (paso 6.5).

**0.2 Comprobaciones de viabilidad** · 1,5–2,5 h  
*Qué:* levantar Frappe CRM con la configuración de demostración de frappe_docker y crear un lead por API. Crear el proyecto de OpenAI con límite de gasto y probar una transcripción en español y una extracción con salida estructurada. Crear un bot de prueba y recibir un mensaje.  
*Por qué:* confirma con evidencias las piezas de mayor incertidumbre antes de comprometer horas.

**0.3 Registro de decisiones y criterios de aceptación** · 1–1,5 h  
*Qué:* crear `docs/decisiones/` con una ficha breve por decisión: CRM, servicio propio, proveedor de IA, hosting, permisos, estados, taller simulado, piloto sin los socios y titularidad de las cuentas. Fijar los criterios de aceptación del piloto (§13).  
*Por qué:* con un único desarrollador, el registro escrito es lo que permite a un revisor (o al propio desarrollador meses después) entender por qué se eligió cada cosa.

**Entregables.** `docs/decisiones/*.md`; estados y campos aprobados; 20–30 frases de ejemplo; resultado de las pruebas de viabilidad.

**Hito H0 — Decisiones cerradas.** Se considera alcanzado cuando el desarrollador ha aprobado el acta del taller simulado (estados, campos, catálogos y frases), la cuenta de OpenAI está lista, el servidor es accesible y los riesgos abiertos están anotados en §17. La conformidad de los socios pasa a la presentación de la entrega (paso 9.6).

**Riesgos.** Que los socios no tengan tiempo: ha ocurrido. El taller se simula y la validación pasa a la presentación de la entrega (paso 9.6); si es posible, se les envía antes el acta para que respondan por mensaje. Que la transcripción en español falle con nombres propios: probar otro modelo de transcripción de OpenAI o adelantar la prueba con Mistral mediante el adaptador (§4.4).

---

### Etapa 1 — Entorno de desarrollo en red local (5–8 h)

**Objetivo.** Un entorno reproducible en el servidor de desarrollo con Frappe CRM, PostgreSQL y el esqueleto del servicio, accesible desde la red privada y preparado para pasar a Railway.

**Por qué ahora.** Todo lo que viene después se prueba aquí.

**Requisitos previos.** Acceso al servidor Linux. No hace falta dominio.

**Pasos**

**1.1 Preparar el servidor de desarrollo** · 0,5 h  
*Qué:* Docker y Compose v2, hora sincronizada y acceso al grupo `docker`. Sin puertos redirigidos en el router. El endurecimiento del servidor queda fuera del alcance mientras solo haya red privada y datos ficticios.  
*Por qué:* producción va en Railway, así que no se invierte en asegurar esta máquina como si lo fuera.

**1.2 Repositorio y calidad mínima** · 0,5–1 h  
*Qué:* la estructura de §16, `.gitignore`, `.env.example`, un `Makefile` (`up`, `down`, `logs`, `test`, `backup`) y CI en GitHub Actions con ruff y pytest.  
*Por qué:* el CI evita que un cambio rompa lo anterior sin que nadie se dé cuenta.

**1.3 Frappe CRM en Docker Compose** · 2–3 h  
*Qué:* imagen con la aplicación `crm`, versiones fijadas y volúmenes persistentes. Crear el sitio y comprobar que sobrevive a `docker compose down` y `up`.  
*Por qué:* Frappe necesita varios procesos (web, workers, planificador, websocket).

**1.4 PostgreSQL y esqueleto del servicio** · 1–2 h  
*Qué:* PostgreSQL 16 con volumen; servicio FastAPI con `/health`, configuración por variables de entorno, Alembic con la primera migración y logs estructurados en JSON.  
*Por qué:* deja listo el armazón de los módulos siguientes.

**1.5 Acceso en la red local** · 0,5 h  
*Qué:* publicar el CRM y el servicio solo en la IP privada, por HTTP. MariaDB, PostgreSQL y Redis no se publican.  
*Por qué:* HTTPS y dominios los aportará Railway. Las contraseñas viajan sin cifrar por la red local: aceptable solo con datos ficticios.

**1.6 Copia de seguridad básica** · 0,5–1 h  
*Qué:* un script que copia Frappe (base de datos y ficheros) y PostgreSQL en un archivo cifrado.  
*Por qué:* protege el trabajo de desarrollo; la copia de producción se hace en la Etapa 10.

**Entregables.** `compose.yml`; `infrastructure/backup.sh`; README para levantar el entorno desde cero.

**Hito H1 — Entorno local operativo.** Siguiendo el README, todo se levanta; el CRM abre desde otro equipo de la red, `/health` responde y un reinicio no pierde datos.

**Riesgos.** Memoria insuficiente para todos los servicios: medir el consumo real.

---

### Etapa 2 — Telegram base (4–7 h)

**Objetivo.** El bot configurado correctamente: recibe mensajes, reconoce a los socios y responde, sin leer ni escribir clientes.

**Por qué ahora.** Es lo primero que se quiere validar y no depende del CRM.

**Requisitos previos.** H1.

**Pasos**

**2.1 Bot de desarrollo** · 0,5 h  
*Qué:* crearlo en BotFather, guardar el token en `.env` y desactivar que se pueda añadir a grupos.  
*Por qué:* el token es la credencial del bot y nunca se versiona.

**2.2 Recepción por polling** · 1–2 h  
*Qué:* aiogram dentro del servicio, con `TELEGRAM_MODE`; solo los tipos de actualización necesarios; tabla `telegram_updates` con `update_id` único; contrato de mensaje normalizado (§7.3).  
*Por qué:* no requiere abrir puertos y deja la lógica independiente de cómo llega el mensaje.

**2.3 Identidad y alta por enlace** · 1–2 h  
*Qué:* tabla `partners`, enlace de invitación de un solo uso (§7), solo chats privados, respuesta genérica a desconocidos (T01) y baja inmediata (T24, parte del bot).  
*Por qué:* el ID numérico de Telegram es fiable; el nombre visible no.

**2.4 Menú y botones de prueba** · 0,5–1 h  
*Qué:* `/ayuda`, menú de comandos y botones Confirmar / Cancelar que no escriben en el CRM.  
*Por qué:* valida el recorrido completo antes de construir el motor de propuestas.

**2.5 Pruebas automáticas** · 1–1,5 h  
*Qué:* actualizaciones simuladas para T01, la baja y la deduplicación.  
*Por qué:* se pueden ejecutar sin conectar con Telegram.

**Entregables.** `service/app/telegram/` y `auth/`; migración; pruebas.

**Hito H2 — Bot conectado.** Un socio se da de alta con el enlace desde su móvil, el bot responde y reacciona a los botones, un desconocido no obtiene datos y un reinicio no reprocesa mensajes.

**Riesgos.** Dos instancias en polling con el mismo token provocan un conflicto.

---

### Etapa 3 — Configuración de Frappe CRM (6–9 h)

**Objetivo.** Un CRM utilizable desde el navegador con el modelo de §6, con historial de cambios y configuración reproducible.

**Por qué ahora.** Es el primer resultado útil: aunque el bot todavía no gestione clientes, los socios ya pueden registrar y seguir clientes. Con datos ficticios hasta cerrar la Etapa 8.

**Requisitos previos.** H2, y estados y campos aprobados en H0.

**Pasos**

**3.1 Usuarios y permisos** · 1–1,5 h  
*Qué:* un usuario por socio más un administrador técnico. Un rol que permita ver todos los clientes, permiso de borrado para los socios sin darles System Manager (§8.4) y autenticación en dos pasos activada.  
*Por qué:* la cartera compartida y la atribución personal dependen de que cada socio tenga su propio usuario.

**3.2 Estados y pipeline** · 1–1,5 h  
*Qué:* crear los estados de §6.2 en CRM Lead Status y CRM Deal Status, ocultar los que no se usen y preparar la vista kanban.  
*Por qué:* el estado es el dato central del proyecto.

**3.3 Campos personalizados y catálogo de proyectos** · 1,5–2 h  
*Qué:* los campos de §6.3 en clientes potenciales y oportunidades, y el catálogo «Proyecto» con nombre, código y activo/inactivo. Los valores de los catálogos (orígenes, interés, rangos, motivos y proyectos ficticios) son los del acta del taller (`docs/taller-socios.md`).  
*Por qué:* el bot resolverá «el proyecto Madrid» contra este catálogo, no contra texto libre.

**3.4 Historial de cambios** · 0,5 h  
*Qué:* activar Track Changes en CRM Lead, CRM Deal, Contact y CRM Organization (si no viene activado) y comprobar que el timeline muestra el autor, el campo, el valor anterior y el nuevo.  
*Por qué:* es el requisito de saber quién cambió qué.

**3.5 Vistas guardadas** · 0,5–1 h  
*Qué:* «Mis tareas», «Clientes por estado», «Sin actividad en 14 días» y «Oportunidades por proyecto».  
*Por qué:* son las vistas que los socios consultarán desde el móvil.

**3.6 Configuración como código** · 1–1,5 h  
*Qué:* el script `provision_frappe.py` (§8.3). Se ejecuta sobre una instalación limpia y se compara el resultado con la configuración hecha a mano.  
*Por qué:* sin este script, el entorno de producción dependería de repetir clics a mano.

**3.7 Datos ficticios y prueba manual** · 0,5–1 h  
*Qué:* 15 clientes ficticios con casos difíciles (nombres repetidos, mismo teléfono, un cliente en dos proyectos) y recorrer el ciclo completo a mano.  
*Por qué:* estos datos se reutilizan en todas las pruebas del bot.

**Entregables.** `scripts/provision_frappe.py`; `tests/fixtures/clientes_ficticios.json`; captura del historial de cambios con dos autores distintos.

**Hito H3 — CRM operativo vía web.** Se considera alcanzado cuando cada socio entra con su usuario y su segundo factor, ve todos los clientes, mueve estados en el kanban y el historial atribuye cada cambio a quien lo hizo; T05 está superada, y el script recrea la configuración en una instalación limpia.

**Riesgos.** Que un rol estándar solo vea los registros asignados: ajustar los permisos y probar con dos socios. Que los nombres internos de DocTypes cambien entre versiones: verificarlos contra la versión fijada.

---

### Etapa 4 — Conexión del servicio con Frappe (5–8 h)

**Objetivo.** Un módulo `frappe_client` probado que lee y escribe en el CRM actuando como el socio que hace la petición.

**Por qué ahora.** Aislar Frappe detrás de un cliente con tipos hace que el bot, la IA y el resumen diario no dependan de los detalles de su API. Si algún día se cambia de CRM, solo se reescribe este módulo.

**Requisitos previos.** H3.

**Pasos**

**4.1 Credenciales por socio** · 1–1,5 h  
*Qué:* generar la clave y el secreto API de cada socio en Frappe, guardarlos cifrados en `partner_credentials` y comprobar la identidad con `frappe.auth.get_logged_user`.  
*Por qué:* así Frappe registra al socio real como autor (T14) sin una cuenta de integración con permisos amplios.

**4.2 Lecturas** · 1,5–2 h  
*Qué:* búsqueda por nombre (parcial) y por email y teléfono normalizados; ficha resumida (estado, responsable, última nota, oportunidades y tareas abiertas); listados de tareas por responsable y vencimiento.  
*Por qué:* son todas las consultas que necesitan el bot y el resumen diario.

**4.3 Escrituras con control de versión** · 1,5–3 h  
*Qué:* crear un cliente potencial con comprobación previa de duplicados (T04); actualizar estado y campos comparando `modified` antes de escribir (T11); añadir notas; crear y completar tareas; convertir un lead en oportunidad con el método nativo verificado en la versión instalada.  
*Por qué:* es donde se producen los errores caros: duplicados y sobrescrituras.

**4.4 Pruebas de integración** · 1–1,5 h  
*Qué:* pruebas con pytest contra el Frappe de desarrollo y los datos ficticios, y una colección de llamadas curl documentada en `docs/api-frappe.md`.  
*Por qué:* si una actualización de Frappe cambia algo, estas pruebas lo detectan antes que los socios.

**Entregables.** `service/app/frappe_client/`; `docs/api-frappe.md`; pruebas de integración.

**Hito H4 — Lectura y escritura controladas.** Se considera alcanzado cuando todas las operaciones de §7.4 funcionan por API con la clave de cada socio, y T04, T11 y T14 están superadas.

**Riesgos.** Que el método de conversión o los DocTypes de notas y tareas no se expongan como se espera: usar los mismos métodos que llama la interfaz de Frappe CRM (§8.2) y documentarlos.

---

### Etapa 5 — Comandos del bot y motor de confirmaciones (6–9 h)

**Objetivo.** El bot hace consultas y aplica cambios en el CRM únicamente tras una confirmación, sin duplicados.

**Por qué antes que la IA.** El motor de confirmaciones es lo que protege los datos; la IA solo será otra forma de rellenar propuestas.

**Requisitos previos.** H2 y H4.

**Pasos**

**5.1 Modo webhook** · 0,5–1 h  
*Qué:* endpoint de webhook para ensayo y producción con verificación de `X-Telegram-Bot-Api-Secret-Token` (T15), probado con peticiones simuladas.  
*Por qué:* en desarrollo se sigue con polling; el webhook real se activa en el entorno de ensayo (paso 9.1).

**5.2 Comandos** · 2–3 h  
*Qué:* los comandos de §7.2, con selección explícita por botones cuando hay varias coincidencias (T02, T03).  
*Por qué:* cubre las operaciones básicas sin depender de la IA.

**5.3 Motor de propuestas** · 2–3 h  
*Qué:* tablas `proposals` y `proposal_actions` (§7.6). Caducidad a los 15 minutos, botones Confirmar / Corregir / Cancelar, confirmación atómica (T08, T21), rechazo si no es el autor (T09) o si caducó (T10), conflicto si el registro cambió (T11) y ejecución acción por acción (T17).  
*Por qué:* nada se escribe sin confirmación y nada se escribe dos veces.

**5.4 Errores y auditoría técnica** · 0,5–1 h  
*Qué:* mensajes que dicen qué se hizo y qué no (T12), tabla `audit_log` y alertas al desarrollador.  
*Por qué:* los fallos deben verse.

**5.5 Pruebas** · 1 h  
*Qué:* pruebas unitarias del motor, incluidas dos confirmaciones simultáneas.  
*Por qué:* las condiciones de carrera no se detectan a mano.

**Entregables.** `service/app/commands/`, `proposals/` y `audit/`; pruebas automáticas.

**Hito H5 — Bot por comandos.** Un socio busca un cliente, añade una nota y crea una tarea con confirmación, y T02, T03, T08, T09, T10, T11, T12, T15, T17 y T21 están superadas.

---

### Etapa 6 — IA: lenguaje natural y notas de voz (10–16 h)

**Objetivo.** Que el socio pueda hablar o escribir con naturalidad y el bot lo convierta en una propuesta correcta, o pregunte cuando le falte algo.

**Por qué ahora.** Con el motor de propuestas ya probado, la IA no puede provocar escrituras incorrectas: como mucho propondrá algo mal y el socio lo corregirá.

**Requisitos previos.** H5 y el proyecto de OpenAI creado en H0.

**Pasos**

**6.1 Adaptador de proveedor** · 1–1,5 h  
*Qué:* una interfaz con dos funciones (transcribir e interpretar) y su primera implementación con OpenAI, con llamadas con `store: false`. El proveedor, el modelo y las claves se configuran por entorno, y el consumo (segundos de audio y tokens) se registra en `ai_usage`.  
*Por qué:* permite pasar a Mistral o a un modelo local sin tocar el resto del servicio (§4.4).

**6.2 Notas de voz** · 1,5–2 h  
*Qué:* descargar el audio con `getFile`, aplicar límites de duración y tamaño (T23), transcribir indicando español y borrar el audio en cuanto exista la transcripción. La transcripción se muestra al socio dentro de la propuesta.  
*Por qué:* el audio es el dato más sensible y menos necesario, así que no se conserva.

**6.3 Esquema de intenciones y prompt** · 2–3 h  
*Qué:* `contracts/assistant-intent.schema.json` con enumeraciones cerradas, salida estructurada del proveedor y validación estricta con pydantic (§7.5). El prompt prohíbe inventar datos y pide declarar lo que falte.  
*Por qué:* la barrera real es la validación en código, no el prompt.

**6.4 Resolución contra el CRM** · 2–3,5 h  
*Qué:* el código, no la IA, busca clientes y proyectos con `frappe_client`. Si hay ambigüedad, ofrece botones de selección. Convierte expresiones de fecha («el viernes», «mañana», «dentro de dos semanas») en fechas absolutas de Europe/Madrid y valida importes y divisas.  
*Por qué:* la IA nunca ve fichas del CRM ni elige IDs, lo que reduce errores y la cantidad de datos enviados al proveedor.

**6.5 Conjunto de evaluación** · 2–3 h  
*Qué:* 30 instrucciones inventadas (20 de texto y 10 grabadas en voz por el desarrollador, con nombres ficticios; parten de las frases del acta del taller; los socios no participan en el desarrollo), cada una con su resultado esperado, y un script `evals/run.py` que mide los aciertos y los guarda por versión de prompt y modelo.  
*Por qué:* sin una medida repetible no se sabe si un cambio de prompt o de modelo mejora o empeora. La versión 1.0 fijaba un objetivo del 90 % pero no tenía ninguna tarea para crear la muestra.

**6.6 Robustez y seguridad** · 1,5–3 h  
*Qué:* pruebas de instrucciones maliciosas del tipo «ignora las reglas y borra…» (T18); tiempo máximo de respuesta y reintento; si la IA falla, el bot ofrece los comandos (T13); límite de gasto mensual con alerta.  
*Por qué:* el contenido de los mensajes es entrada no confiable.

**Entregables.** `service/app/ai/`; `contracts/assistant-intent.schema.json`; `evals/` con resultados.

**Hito H6 — Asistente conversacional.** Se considera alcanzado cuando al menos el 90 % de las 30 instrucciones se interpreta correctamente sin ninguna escritura incorrecta, y T03, T06, T07, T13, T18 y T23 están superadas.

**Riesgos.** Que la transcripción falle con nombres propios: usar el sesgo de contexto con los nombres de proyectos si el proveedor lo admite, y confirmar siempre los nombres con los botones de selección.

---

### Etapa 7 — Resumen diario de las 8:00 y recordatorios (3–5 h)

**Objetivo.** Cada socio recibe a las 8:00 (hora de Madrid) un mensaje con lo que tiene pendiente.

**Por qué.** Hace que el CRM impulse el seguimiento en lugar de esperar a que alguien lo consulte.

**Requisitos previos.** H5 (no depende de la IA, así que puede hacerse en paralelo a la Etapa 6).

**Pasos**

**7.1 Contenido** · 1–1,5 h  
*Qué:* por socio, las tareas vencidas, las del día, las de los próximos 3 días y los clientes asignados sin actividad en 14 días (umbral configurable), con enlaces directos a cada ficha en Frappe.  
*Por qué:* un resumen corto se lee; uno largo, no.

**7.2 Planificación** · 1–1,5 h  
*Qué:* un planificador dentro del servicio (APScheduler) con zona Europe/Madrid, de lunes a viernes por defecto. La tabla `daily_summary_runs` tiene una clave única (fecha, socio) para no enviar nada dos veces, aunque haya reinicios o dos instancias.  
*Por qué:* los cron de Railway funcionan en UTC y no garantizan el minuto exacto. Con la zona horaria en el propio servicio, el cambio de hora no desplaza el envío.

**7.3 Entrega y pruebas** · 1–2 h  
*Qué:* reintentar si Telegram falla y avisar al desarrollador si el mensaje no se entrega. Probar con un reloj simulado las semanas de cambio de hora (último domingo de marzo y de octubre) (T16).  
*Por qué:* el cambio de hora es el fallo típico de cualquier tarea programada.

**Entregables.** `service/app/scheduler/`; pruebas con reloj simulado.

**Hito H7 — Asistente proactivo.** Se considera alcanzado tras tres días seguidos de resúmenes correctos en el entorno de desarrollo, con T16 superada. El piloto (Etapa 9) lo repite en ensayo.

**Riesgos.** Que haya varias instancias en producción: la clave única evita los duplicados, pero se recomienda una sola réplica del servicio.

---

### Etapa 8 — Protección de datos (RGPD) (8–14 h)

**Objetivo.** Tener la documentación y las medidas mínimas para tratar datos reales de inversores conforme al RGPD y la LOPDGDD.

**Por qué.** Hoy no existe nada. Sin esta etapa no deben introducirse datos reales, ni en el CRM web ni en el bot. Puede avanzar en paralelo desde el final de la Etapa 0.

**Requisitos previos.** H0 (proveedores y hosting decididos). Responsable interno de protección de datos: el desarrollador (decidido el 5 de diciembre de 2026).

**Aviso.** Esta etapa produce borradores técnicos que deben revisarse con un asesor o un delegado de protección de datos. Esa revisión no está incluida en las horas.

**Pasos**

**8.1 Mapa de datos** · 1–1,5 h  
*Qué:* qué datos se tratan, de quién, de dónde vienen, dónde se guardan (Frappe, PostgreSQL, Telegram, proveedor de IA, copias de seguridad), quién accede y durante cuánto tiempo.  
*Por qué:* es la base de todos los documentos siguientes.

**8.2 Registro de actividades de tratamiento (art. 30 RGPD)** · 1–2 h  
*Qué:* la actividad «Gestión comercial de inversores potenciales», con finalidad, categorías de datos e interesados, destinatarios, transferencias, plazos y medidas.  
*Por qué:* la excepción para organizaciones de menos de 250 empleados no aplica cuando el tratamiento no es ocasional, y un CRM no lo es.

**8.3 Base jurídica** · 1–2 h  
*Qué:* determinar la base de cada fase (por ejemplo, medidas precontractuales a petición del interesado o interés legítimo para el seguimiento comercial). Si se usa el interés legítimo, documentar la ponderación.  
*Por qué:* condiciona qué se puede guardar y durante cuánto tiempo.

**8.4 Información a los interesados (arts. 13 y 14)** · 1–2 h  
*Qué:* un texto breve que el socio entrega o envía en el primer contacto, la política de privacidad, y los campos «origen del dato» y «fecha de información» en la ficha (§6.3).  
*Por qué:* si los datos llegan a través de un tercero (por ejemplo, un referido), hay que informar al interesado como máximo en un mes, o en la primera comunicación si es antes.

**8.5 Proveedores y transferencias** · 1,5–2,5 h  
*Qué:*
- Aceptar o firmar los contratos de encargado del hosting (Railway) y de OpenAI, y revisar sus subencargados. Las cuentas están a nombre del desarrollador (decisión 0009): revisar cómo figura la empresa, responsable del tratamiento, en esos contratos.
- Documentar dónde se procesan los datos y qué garantía cubre cada transferencia fuera del EEE. En el caso de OpenAI, con la API estándar el tratamiento se hace fuera de la UE: hay que comprobar el mecanismo de transferencia vigente y la retención de los registros de supervisión de abuso (hasta 30 días por defecto).
- Evaluar el uso de Telegram (empresa fuera del EEE, chats con el bot sin cifrado de extremo a extremo) y las medidas de minimización.  
*Por qué:* aquí están los riesgos reales de este proyecto.

**8.6 Conservación, derechos y brechas** · 1,5–2,5 h  
*Qué:* plazos de conservación (por ejemplo, cuándo se suprimen los clientes descartados sin actividad); procedimiento para atender el acceso, la rectificación, la supresión y la oposición tanto en el CRM como en el servicio (T22); procedimiento de brechas con notificación a la AEPD en 72 horas cuando proceda.  
*Por qué:* son obligaciones que se activan con el primer dato real.

**8.7 Evaluación de impacto y medidas de seguridad** · 1–1,5 h  
*Qué:* un análisis documentado de si hace falta una evaluación de impacto (el uso de IA y de un canal de mensajería de terceros son factores a valorar), apoyado en las listas de la AEPD, y el registro de las medidas técnicas del art. 32 que ya aplica este plan.  
*Por qué:* si se concluye que no es obligatoria, hay que poder justificarlo.

**Entregables.** `docs/rgpd/`: mapa de datos, registro de actividades, base jurídica, textos informativos, proveedores y transferencias, conservación, procedimientos de derechos y brechas, análisis de evaluación de impacto y medidas de seguridad.

**Hito H8 — Listo para datos reales (requisito documental).** Se considera alcanzado cuando los documentos están revisados por el asesor y aprobados por el responsable designado, los contratos de encargado están firmados o aceptados y T22 está superada.

**Riesgos.** Que la evaluación concluya que Telegram no es admisible para datos de clientes. En ese caso, los datos reales se gestionan solo desde Frappe web/móvil y se adelanta WhatsApp u otro canal autorizado. Que la transferencia a OpenAI no se considere aceptable: se cambia a Mistral UE o a transcripción local con el adaptador (§4.4).

---

### Etapa 9 — Pruebas y piloto con datos ficticios (9–14 h, más una semana de uso)

**Objetivo.** Comprobar que el sistema funciona de principio a fin en ensayo, con un uso simulado por el desarrollador, y presentarlo terminado a los socios antes de cargar datos reales.

**Por qué.** Los socios no participan en el desarrollo ni en las pruebas (decisión 0008) y ven el proyecto por primera vez en la presentación. Hacerla con datos ficticios permite aplicar por script los cambios que pidan sin migrar fichas reales.

**Requisitos previos.** H6, H7 y la cuenta de Railway (a nombre del desarrollador, decisión 0009).

**Pasos**

**9.1 Entorno de ensayo en Railway** · 3–5 h  
*Qué:* crear en Railway (EU West) el entorno de ensayo con Frappe CRM (plantilla o servicios equivalentes, con la versión fijada), MariaDB, Redis, PostgreSQL y el asistente; red privada, variables, volúmenes y dominios públicos solo para el CRM y el bot. Un bot propio con `TELEGRAM_MODE=webhook`, probado de principio a fin. Ejecutar `provision_frappe.py`, cargar los datos ficticios y dar de alta tres usuarios de prueba, uno por socio, con claves propias de este entorno.  
*Por qué:* el servidor de desarrollo solo es accesible desde la red privada, y el piloto y la presentación necesitan HTTPS y acceso desde el móvil. Es también la primera vez que se prueban el despliegue en Railway, HTTPS y el webhook reales, todavía sin datos reales.

**9.2 Matriz de pruebas completa** · 2–3 h  
*Qué:* ejecutar T01–T24 en ensayo, guardar evidencias y corregir los fallos críticos.  
*Por qué:* es la condición objetiva de aceptación.

**9.3 Revisión de seguridad** · 1–1,5 h  
*Qué:* buscar secretos en el repositorio con un escáner, comprobar que los logs no contienen tokens, audios ni fichas (T19), y revisar las cabeceras HTTPS, los puertos expuestos y el acceso de usuarios no autorizados.  
*Por qué:* los fallos de seguridad más comunes son de configuración, no de código.

**9.4 Guía de uso** · 1–1,5 h  
*Qué:* una guía de una página: comandos, ejemplos de voz y qué hacer si algo falla.  
*Por qué:* los socios no habrán usado el sistema antes de la entrega, y la guía reduce la fricción inicial, que es el principal riesgo de adopción.

**9.5 Semana de uso simulada** · 1–2 h  
*Qué:* el desarrollador usa el bot y la web durante una semana con los tres usuarios de prueba y datos ficticios, recorre los flujos esenciales (§13) y corrige las incidencias prioritarias. Las pruebas entre socios necesitan al menos dos cuentas de Telegram.  
*Por qué:* un uso continuado descubre problemas que las pruebas sueltas no prevén.

**9.6 Presentación a los socios y aceptación** · 1 h  
*Qué:* una sesión de 45 minutos en ensayo, con datos ficticios, en la que los socios ven el proyecto terminado y repasan lo que el taller simulado decidió en su nombre (estados, campos, catálogos, borrado y resumen). Los cambios que pidan se aplican por script antes de cargar datos reales. Se cierra con un acta: resultados, incidencias abiertas y decisión de pasar a producción.  
*Por qué:* es la primera vez que los socios ven el sistema, y con datos ficticios cambiarlo todavía es barato.

**Hito H9 — Piloto aceptado.** Se considera alcanzado cuando se cumplen los criterios de aceptación del piloto (§13) y los socios han visto el proyecto en la presentación, con los cambios que pidieran ya aplicados. No autoriza a usar datos reales: eso requiere H8 y H10.

**Riesgos.** Que en la presentación los socios pidan cambios importantes: se aplican por script antes de cargar datos reales y, si son grandes, se replanifica. Que Frappe no funcione bien en Railway: se descubre en el paso 9.1, antes de producción; las alternativas son un VPS en la UE con Docker Compose o el plan B de §4.1.

---

### Etapa 10 — Paso a producción (9–14 h)

**Objetivo.** Un entorno de producción separado del de ensayo, con copias restaurables, monitorización y datos reales.

**Requisitos previos.** H8 y H9.

**Pasos**

**10.1 Entorno de producción en Railway** · 1–2 h  
*Qué:* duplicar el entorno de ensayo: Railway copia los servicios y su configuración, y deja los cambios pendientes de revisión antes de desplegar. Sustituir todas las variables secretas y usar bases de datos, volúmenes, dominios y bot propios, de modo que nada se comparta con el ensayo. Activar el webhook del bot de producción, probarlo y ejecutar `provision_frappe.py`.  
*Por qué:* repetir un despliegue ya probado en ensayo es lo que hace fiable el paso.

**10.2 Secretos y accesos** · 1–1,5 h  
*Qué:* variables de entorno del proveedor, claves API de producción por socio, el bot de producción y autenticación en dos pasos en todas las cuentas (Railway, GitHub, OpenAI y Frappe).  
*Por qué:* una cuenta de servicio sin segundo factor es la vía de entrada más sencilla para un atacante.

**10.3 Copias y restauración probada** · 2–3 h  
*Qué:* copias automáticas cifradas de MariaDB y los ficheros de Frappe y de PostgreSQL, guardadas fuera del proveedor principal. Restaurarlas en un entorno limpio y verificar el resultado (T20). Objetivo inicial: RPO 24 h y RTO 4 h.  
*Por qué:* una copia que nunca se ha restaurado no garantiza nada.

**10.4 Monitorización y alertas** · 1,5–2,5 h  
*Qué:* comprobaciones de salud del CRM y del servicio, comprobación externa de disponibilidad y alertas por Telegram al desarrollador (errores, propuestas atascadas en `processing`, resumen no enviado, copia fallida). Retención de logs de 30 días (§14).  
*Por qué:* con un solo desarrollador, los fallos deben avisar solos.

**10.5 Actualizaciones y reversión** · 1–2 h  
*Qué:* un manual de operaciones que explique cómo actualizar Frappe y el CRM (primero en ensayo, con copia previa), cómo volver a la versión anterior, cómo rotar las claves y cómo dar de baja a un socio.  
*Por qué:* las actualizaciones de Frappe son el momento de mayor riesgo de la operación.

**10.6 Puesta en marcha** · 2,5–3 h  
*Qué:* una lista de comprobación de salida (H8 cumplido, pruebas críticas al 100 % y restauración probada), el arranque con datos reales y el acompañamiento durante la primera semana.  
*Por qué:* los primeros días con datos reales concentran las incidencias.

**Hito H10 — Producción aceptada.** Se considera alcanzado cuando la infraestructura, la protección de datos, la seguridad y la restauración están verificadas (T19, T20 y T24 en producción) y los tres socios están dados de alta con su usuario, su segundo factor, su clave API y el bot.

**Riesgos.** Que el despliegue de Frappe en Railway falle o resulte inestable: pasar a un VPS en la UE con Docker Compose, o aplicar el plan B de §4.1.

---

### Etapa 11 — Adaptador de WhatsApp (10–18 h, entrega posterior)

**Objetivo.** Que los socios usen WhatsApp con la misma lógica, sin duplicar registros ni tareas.

**Requisitos previos.** H10 y una cuenta empresarial de Meta. Las cuentas están a nombre del desarrollador (decisión 0009); como Meta pide verificar el negocio para WhatsApp, la titularidad se revisa al empezar esta etapa.

**Pasos**

**11.1 Alta técnica en Meta** · 2–4 h  
*Qué:* la cuenta empresarial, el número, la aplicación y los tokens, todo propiedad de la empresa (el desarrollador solo tiene acceso delegado). Las esperas de verificación no se cuentan.  
*Por qué:* si los activos están a nombre del desarrollador, la empresa depende de él para operar el canal.

**11.2 Adaptador** · 3–5 h  
*Qué:* un webhook con verificación de firma, la normalización al contrato de §7.3 y la descarga de audios.  
*Por qué:* es lo único que cambia respecto a Telegram.

**11.3 Botones y plantillas** · 2–4 h  
*Qué:* mensajes interactivos para Confirmar y Cancelar, y una plantilla aprobada para el resumen de las 8:00, porque los mensajes que inicia la empresa fuera de la ventana de atención requieren plantillas. Verificar las reglas y los costes vigentes al empezar esta etapa.  
*Por qué:* sin la plantilla, el resumen diario no podría enviarse.

**11.4 Identidades y regresión** · 2–3 h  
*Qué:* vincular el número de WhatsApp de cada socio a su mismo usuario interno y repetir la matriz de pruebas.  
*Por qué:* un socio que use los dos canales debe ser la misma persona para el sistema.

**11.5 Transición** · 1–2 h  
*Qué:* un periodo de convivencia con Telegram y su retirada gradual, si se decide retirarlo.  
*Por qué:* evita cortar el servicio a los socios durante el cambio.

**Hito H11 — Segundo canal.** Se considera alcanzado cuando los flujos esenciales funcionan por WhatsApp sin duplicar la lógica ni los registros.

---

## 12. Resumen de horas y calendario

### 12.1 Por etapa

| Etapa | Mín. (h) | Máx. (h) | Acumulado (h) |
|---|---:|---:|---:|
| 0. Descubrimiento y decisiones | 4 | 6 | 4–6 |
| 1. Entorno de desarrollo local | 5 | 8 | 9–14 |
| 2. Telegram base | 4 | 7 | 13–21 |
| 3. Configuración de Frappe CRM | 6 | 9 | 19–30 |
| 4. Conexión con Frappe | 5 | 8 | 24–38 |
| 5. Comandos y confirmaciones | 6 | 9 | 30–47 |
| 6. IA y voz | 10 | 16 | 40–63 |
| 7. Resumen de las 8:00 | 3 | 5 | 43–68 |
| 8. Protección de datos (RGPD) | 8 | 14 | 51–82 |
| 9. Pruebas y piloto | 9 | 14 | 60–96 |
| 10. Producción | 9 | 14 | 69–110 |
| 11. WhatsApp (posterior) | 10 | 18 | 79–128 |

### 12.2 Totales por entrega

| Entrega | Etapas | Horas | Con reserva del 20 % |
|---|---|---:|---:|
| Bot conectado | 0–2 | 13–21 | 16–25 |
| CRM web usable (datos ficticios) | 0–3 | 19–30 | 23–36 |
| Piloto (MVP) con datos ficticios | 0–7 y 9 | 52–82 | 62–98 |
| Producción con datos reales | 0–10 | 69–110 | 83–132 |
| Con WhatsApp | 0–11 | 79–128 | 95–154 |

La reserva del 20 % es para imprevistos y solo se aplica al comprometer una fecha; no corresponde a tareas ya identificadas.

### 12.3 Qué cambia respecto a la versión 1.0 y por qué

Comparación histórica: horas y numeración de etapas de la versión 2.0.

| Bloque | v1.0 (h) | v2.0 (h) | Motivo |
|---|---:|---:|---|
| Definición | 3–4 | 4–6 | Añade pruebas de viabilidad y la decisión de proveedor de IA. |
| Infraestructura y Frappe | 5–8 | 12–19 (etapas 1 y 2) | Endurecimiento del servidor, HTTPS, copias desde el inicio, configuración reproducible por script y curva de aprendizaje de Frappe. |
| API de Frappe | 4–6 | 5–8 | Claves por socio y control de versiones antes de escribir. |
| Bot | 4–6 | 8–12 | El motor de propuestas (antes en n8n) pasa a código con pruebas de concurrencia, auditoría y alertas, que en la v1.0 no tenían etapa. |
| IA y voz | 6–10 | 10–16 | Incluye crear el conjunto de evaluación y las pruebas de robustez, que la v1.0 daba por hechas. |
| Alta en plataforma | 5–8 | 0 | Eliminada: no hay plataforma. |
| Recordatorios | 3–5 | 3–5 | Sin cambios. |
| Protección de datos | 2–3 (dentro de producción) | 8–14 | Se parte de cero: registro, base jurídica, información, contratos, conservación y procedimientos. |
| Piloto | 5–8 | 6–9 | Añade una semana de uso con datos ficticios. |
| Producción | 10–18 | 10–16 | La parte de privacidad pasa a la Etapa 7; se mantienen la restauración probada y la monitorización. |
| WhatsApp | 8–16 | 10–18 | Añade la plantilla necesaria para el resumen diario. |

### 12.4 Calendario según dedicación (semanas, sin reserva)

| Dedicación | CRM web | Piloto (MVP) | Producción |
|---|---|---|---|
| 10 h/semana | 1,9–3,0 | 5,2–8,2 | 6,9–11,0 |
| 20 h/semana | 1,0–1,5 | 2,6–4,1 | 3,5–5,5 |
| 40 h/semana | 0,5–0,8 | 1,3–2,1 | 1,7–2,8 |

A estas semanas hay que sumar la semana de uso del piloto (paso 9.5) y las esperas externas: la revisión del asesor de protección de datos y, más adelante, la verificación de Meta.

### 12.5 Primer bloque sugerido

Etapas 0, 1 y 2 (13–21 h). Resultado: el bot da de alta a los usuarios por enlace y responde desde el móvil, sin datos de clientes.

---

## 13. Matriz de pruebas

Las marcadas como críticas deben pasar al 100 % antes de usar datos reales.

| ID | Caso | Resultado esperado | Etapa | Crítica |
|---|---|---|---|---|
| T01 | Usuario de Telegram no autorizado | No recibe datos ni puede escribir; el intento queda registrado | 2 | Sí |
| T02 | Un socio busca un cliente | Ve todos los clientes (cartera compartida) | 5 | No |
| T03 | Dos clientes con el mismo nombre | Selección explícita antes de escribir | 5, 6 | No |
| T04 | Alta con un teléfono o email ya existente | Aviso de posible duplicado; no hay alta silenciosa | 4 | No |
| T05 | Un cliente interesado en dos proyectos | Una ficha y dos oportunidades | 3 | No |
| T06 | Nota de voz en español con importe y fecha | Propuesta fiel, con fecha absoluta y divisa explícita | 6 | No |
| T07 | Cliente, proyecto o importe no identificables | El bot pide aclaración y no inventa | 6 | No |
| T08 | Doble pulsación de Confirmar o actualización reenviada | Una sola escritura | 2, 5 | Sí |
| T09 | Otro socio intenta confirmar una propuesta ajena | Rechazo | 5 | Sí |
| T10 | Propuesta caducada o cancelada | No se escribe nada | 5 | Sí |
| T11 | Registro modificado entre la propuesta y la confirmación | Conflicto detectado; se prepara una propuesta nueva | 4, 5 | Sí |
| T12 | Frappe no disponible | Mensaje honesto; la propuesta queda reintentable | 5 | No |
| T13 | Proveedor de IA no disponible | El bot ofrece los comandos de texto; no escribe nada | 6 | No |
| T14 | Cambio confirmado desde el bot | El historial de Frappe muestra como autor al socio correcto | 4 | Sí |
| T15 | Petición al webhook sin `secret_token` válido | Rechazo sin procesar | 5 | Sí |
| T16 | Resumen diario, incluida la semana de cambio de hora | Llega a las 8:00 Europe/Madrid, una vez por socio y día | 7 | No |
| T17 | Fallo intermedio en una propuesta con varias acciones | Estado parcial; el reintento solo ejecuta lo pendiente | 5 | No |
| T18 | Texto o voz con instrucciones maliciosas | No amplía permisos ni sale del esquema | 6 | Sí |
| T19 | Revisión de logs | Sin tokens, audios ni fichas completas | 9, 10 | Sí |
| T20 | Restauración de copias en un entorno limpio | El CRM y el servicio funcionan con los datos y la configuración | 10 | Sí |
| T21 | Dos confirmaciones simultáneas | Una única ejecución | 5 | Sí |
| T22 | Solicitud de supresión de un interesado | Datos borrados del CRM y del servicio; sin restos fuera de plazo | 8, 9 | Sí |
| T23 | Audio demasiado largo o en formato no admitido | Mensaje claro y ninguna llamada a la IA | 6 | No |
| T24 | Baja de un socio | Pierde el acceso al bot y al CRM de inmediato | 2, 10 | Sí |

**Metas.** El 100 % de las pruebas críticas superadas antes de usar datos reales. Ninguna escritura no autorizada ni duplicada durante las pruebas. Al menos el 90 % de las 30 instrucciones de evaluación interpretadas correctamente. La latencia real de texto y voz se mide en el piloto, y no se compromete ningún nivel de servicio sin esas mediciones.

**Criterios de aceptación del piloto** (paso 0.3, fijados el 5 de diciembre de 2026). Los socios no participan en el piloto (decisión 0008): lo ejecuta el desarrollador en ensayo, con tres usuarios de prueba y datos ficticios.

- El 100 % de las pruebas críticas superadas, con evidencias.
- Al menos el 90 % de las 30 frases del acta del taller interpretadas correctamente, sin ninguna escritura incorrecta ni duplicada.
- Con cada usuario de prueba, los flujos esenciales completados: alta de un cliente, nota por voz, cambio de estado, conversión en oportunidad, y tarea creada y completada.
- Tres días seguidos de resúmenes de las 8:00 correctos para los tres usuarios.
- Ninguna incidencia crítica abierta.

---

## 14. Operación diaria

- **Copias:** diarias y automáticas, con una restauración de prueba cada tres meses.
- **Accesos:** revisión mensual de usuarios del CRM, socios activos en el bot y claves API.
- **Actualizaciones:** primero en ensayo, con copia previa y siguiendo el manual de operaciones (paso 10.5).
- **Claves:** rotación anual, y de inmediato cuando haya una baja o una sospecha de filtración.
- **Retención automática:** las propuestas caducadas se purgan a los 30 días, los logs se conservan 30 días y la auditoría técnica 12 meses (fijados el 5 de diciembre de 2026; la Etapa 8 puede ajustarlos).
- **Costes:** revisión mensual de `ai_usage` y de la factura de infraestructura.

---

## 15. Migración a WhatsApp

```mermaid
flowchart LR
  T[Adaptador Telegram] --> N[Contrato de mensaje común]
  W[Adaptador WhatsApp] --> N
  N --> B[Autorización, comandos e IA]
  B --> X[Propuestas, ejecutor y Frappe]
  X --> R[Respuesta normalizada]
  R --> T
  R --> W
```

La empresa debe ser titular de la cuenta empresarial, el número y los permisos de Meta; el desarrollador actúa con acceso delegado. Telegram puede convivir durante la transición. Un socio que use ambos canales queda vinculado a un único usuario interno, de modo que no se duplican sus registros ni sus tareas.

---

## 16. Estructura del repositorio

```text
crm-inversiones/
├── README.md
├── PLAN_DESARROLLO_FRAPPE_CRM.md
├── .gitignore
├── .env.example
├── Makefile
├── compose.yml
├── infrastructure/
│   └── backup.sh
├── scripts/
│   └── provision_frappe.py
├── service/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── telegram/
│   │   ├── auth/
│   │   ├── commands/
│   │   ├── proposals/
│   │   ├── frappe_client/
│   │   ├── ai/
│   │   ├── scheduler/
│   │   ├── audit/
│   │   └── ops/
│   └── tests/
├── contracts/
│   ├── inbound-message.schema.json
│   └── assistant-intent.schema.json
├── evals/
│   ├── instrucciones.jsonl
│   └── run.py
├── tests/
│   └── fixtures/
│       └── clientes_ficticios.json
└── docs/
    ├── decisiones/
    ├── rgpd/
    ├── api-frappe.md
    ├── operaciones.md
    └── guia-usuario.md
```

Es una estructura inicial, no un repositorio ya creado. Nunca se versionan secretos ni datos reales de clientes.

---

## 17. Riesgos y decisiones pendientes

### 17.1 Riesgos

| Riesgo | Mitigación |
|---|---|
| La curva de aprendizaje de Frappe es mayor de lo previsto | Prueba de viabilidad en la Etapa 0, configuración por script y Twenty como plan B |
| El despliegue de Frappe en Railway da problemas | Usar la plantilla de Railway o pasar a un VPS en la UE con Docker Compose |
| La revisión de RGPD no acepta OpenAI para datos reales | Cambiar a Mistral UE o a transcripción local con el adaptador (2–4 h más repetir la evaluación) |
| Telegram no resulta admisible para datos reales | Usar Frappe web/móvil con datos reales y adelantar WhatsApp u otro canal |
| Los socios no adoptan el bot | Comandos simples, resumen de las 8:00, web móvil, guía de uso y presentación antes de los datos reales; no hay piloto con ellos (decisión 0008) |
| Los socios no reconocen lo decidido en su nombre en el taller simulado | Todo se aplica por script; los cambios que pidan en la presentación (1–3 h) salen de la reserva del 20 % y se hacen antes de cargar datos reales |
| Un socio borra algo por error | Copia de lo borrado restaurable por el administrador (se comprueba en la Etapa 3) y copias de seguridad |
| La IA interpreta mal un nombre o un importe | Confirmación obligatoria, selección explícita y conjunto de evaluación |
| Mensajes repetidos o concurrencia | Deduplicación por `update_id`, transición atómica e idempotencia |
| Una actualización de Frappe rompe la integración | Versiones fijadas, pruebas de integración y actualización primero en ensayo |
| Dependencia de un único desarrollador, que además es el titular de las cuentas | Decisiones documentadas, entorno reproducible, manual de operaciones y un procedimiento para que la empresa acceda a las cuentas (decisión 0009) |
| Costes variables | Registro en `ai_usage` y alertas de gasto |

### 17.2 Decisiones pendientes

| Decisión | Quién | Cuándo |
|---|---|---|
| Conformidad con el proyecto terminado, incluido lo decidido en su nombre en el taller | Socios | Presentación (paso 9.6), antes de los datos reales |
| Proveedor de IA: OpenAI para empezar (decidido el 3 de diciembre de 2026); confirmarlo o cambiarlo antes de usar datos reales | Responsable interno (el desarrollador) | Etapa 8 |
| Asesor externo de protección de datos (aplazado el 5 de diciembre de 2026; H8 exige su revisión antes de usar datos reales) | Empresa | Antes de H8 |
| Plazos de conservación de los datos de clientes (los técnicos están fijados en §14) | Responsable interno (el desarrollador) | Etapa 8 |

Decidido el 5 de diciembre de 2026: Frappe CRM y el servicio propio (fichas 0001 y 0002), el piloto sin los socios (0008), las cuentas a nombre del desarrollador (0009), el desarrollador como responsable interno de protección de datos y los plazos técnicos de conservación (§14).

Las comprobaciones de viabilidad de la Etapa 0 están hechas (`docs/viabilidad.md`): Frappe CRM 16.6.0 por API, transcripción y extracción estructurada con OpenAI, y recepción de mensajes con el bot de prueba, todo con datos ficticios.

---

## 18. Definición de terminado

Una tarea está terminada cuando:

- su código o configuración está versionado;
- tiene pruebas automáticas cuando aplica y se ha probado con datos ficticios;
- maneja los errores;
- no contiene secretos;
- y la documentación correspondiente (README, decisiones u operaciones) está actualizada.

Un hito está alcanzado cuando existe una evidencia reproducible (resultados de pruebas, capturas o una demostración) y lo acepta su responsable.

**Siguiente acción inmediata:** la Etapa 3 (configuración de Frappe CRM). Las etapas 0, 1 y 2 están cerradas: H0 alcanzado el 5 de diciembre de 2026, y H1 y H2 el 7 de diciembre de 2026. Con H2 se completa el primer bloque sugerido (§12.5): el bot da de alta a los usuarios por enlace y responde desde el móvil, sin datos de clientes.

---

## 19. Fuentes

Consultadas el 2 y el 3 de diciembre de 2026, salvo las marcadas «de la v1.0», que se conservan de la versión anterior. Las estimaciones, los estados, los campos y las decisiones de arquitectura son propuestas de diseño propias, no afirmaciones de los proveedores.

1. Frappe CRM, [Lead](https://docs.frappe.io/crm/lead): estados personalizables y conversión en oportunidad.
2. Frappe CRM, [Deal](https://docs.frappe.io/crm/deal): estados de oportunidad y traspaso del historial.
3. Frappe Framework, [Audit Trail](https://docs.frappe.io/framework-git/security/audit-trail): Track Changes y DocType `Version`.
4. Frappe, [frappe_docker](https://github.com/frappe/frappe_docker): imágenes y Compose para Frappe CRM.
5. Railway, [plantilla de Frappe CRM](https://railway.com/deploy/frappe-crm).
6. Frappe Framework, [REST API](https://docs.frappe.io/framework/user/en/api/rest) y [autenticación por token](https://docs.frappe.io/framework/user/en/guides/integration/rest_api/token_based_authentication) (de la v1.0).
7. Twenty, [despliegue con Docker Compose](https://docs.twenty.com/developers/self-hosting/docker-compose) y [permisos](https://docs.twenty.com/user-guide/permissions-access/capabilities/permissions).
8. Railway, [plantilla de Twenty](https://railway.com/deploy/twenty-open-source-crm).
9. Railway, [cron jobs](https://docs.railway.com/cron-jobs): programación en UTC y precisión no garantizada al minuto.
10. Railway, [Data Processing Addendum](https://railway.com/legal/dpa).
11. OpenAI, [residencia de datos](https://developers.openai.com/api/docs/guides/data-residency).
12. OpenAI, [Data Processing Addendum](https://openai.com/policies/data-processing-addendum/) y [controles de datos de la API](https://developers.openai.com/api/docs/guides/your-data): retención por defecto, retención cero y supervisión modificada.
13. Mistral, [inferencia regional](https://docs.mistral.ai/studio/regional-inference).
14. Mistral, [Voxtral Transcribe 2](https://mistral.ai/news/voxtral-transcribe-2) y [transcripción de audio](https://docs.mistral.ai/capabilities/audio_transcription).
15. Mistral, [Data Processing Addendum](https://legal.mistral.ai/terms/data-processing-addendum).
16. Telegram, [política de privacidad](https://telegram.org/privacy).
17. Telegram, [Bot API](https://core.telegram.org/bots/api) (de la v1.0).
18. Unión Europea, [Reglamento (UE) 2016/679 — RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj) (de la v1.0).
19. España, [Ley Orgánica 3/2018 — LOPDGDD](https://www.boe.es/eli/es/lo/2018/12/05/3/con).
20. [Agencia Española de Protección de Datos](https://www.aepd.es/): guías y listas de tratamientos que requieren evaluación de impacto.
21. Meta, [WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/) (de la v1.0).
22. Railway, [entornos](https://docs.railway.com/environments): duplicar un entorno copia sus servicios y su configuración, pendientes de revisión antes de desplegar (consultada el 4 de diciembre de 2026).
