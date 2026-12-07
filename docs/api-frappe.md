# API de Frappe CRM: comprobaciones

Probado en la demo local con Frappe CRM 16.6.0 y Frappe 16.62.2, con datos ficticios: paso 0.2 y adelantos de las etapas 3 y 4.

## Verificado
- Autenticación `Authorization: token <clave>:<secreto>` por usuario.
- `POST /api/resource/CRM%20Lead` y `PUT /api/resource/CRM%20Lead/{name}`.
- El registro `Version` atribuye cada cambio de estado al usuario de la clave usada.

## Permisos (afecta a §8.4)
- `Sales User`: edita el lead del que es `lead_owner`; otro `Sales User` recibe 403 al leerlo y editarlo.
- `Sales User` que crea un lead sin `lead_owner` no puede editarlo después.
- `Sales Manager` (sin jerarquía comercial activada): lee y edita leads de otros.

## Pendiente
- Notas, tareas, oportunidades, conversión de lead y control de `modified`.
- Permiso de borrado para `Sales Manager` aplicado por script (decisión 0005), y que lo borrado queda en `Deleted Document` con su autor y es restaurable.
- Zona horaria Europe/Madrid e idioma español en `System Settings`, por script (Etapa 3): ver abajo.

## Sitio de desarrollo (Etapa 1)
Comprobado el 5 de diciembre de 2026 con el `compose.yml` del repositorio.
- `bench new-site` deja vacíos la zona horaria y el idioma de `System Settings`. Frappe usa entonces la hora de India (UTC+5:30): las copias de las 23:37 UTC salían fechadas a las 05:07 del día siguiente.
- En un sitio nuevo el planificador está desactivado. `create-site` lo activa al crear el sitio.
- `DELETE /api/resource/CRM%20Lead/{name}` respondió 202, no 200. Dos segundos después el lead ya no existía (404).
- `bench backup --with-files` y `bench restore` funcionan con la imagen fijada; los usan `infrastructure/backup.sh` y `restore.sh`.
- Sin sesión iniciada, `GET /crm` responde 403 («Not Permitted») en vez de redirigir al acceso. Se entra por `/login?redirect-to=/crm` (comprobado el 7 de diciembre de 2026).

## Imagen
`ghcr.io/frappe/crm:stable` (creada el 2026-11-04) no incluía la app `crm`. Se fija `v16.6.0`.

## Configuración del CRM (Etapa 3, Frappe CRM 16.6.0)
- Comprobado con scripts del código anterior, ya retirado; `scripts/provision_frappe.py` (§8.3) está por escribir.
- El motivo es obligatorio en estados de tipo `Lost` (`lost_reason`).
- La fecha de cierre automática solo se pone si el estado se llama `Won`: con «Invierte» hay que rellenar `closed_date`.
- Al convertir un lead, su estado solo cambia si existe `Qualified`: el bot debe fijar «Cualificado».
- Borrado: reservado a `System Manager` en clientes, oportunidades, contactos, organizaciones, tareas, notas y proyectos.
- Los socios son `Sales Manager`.
