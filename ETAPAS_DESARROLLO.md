# Etapas de desarrollo

Estado a 5 de diciembre de 2026. Numeración de `PLAN_DESARROLLO_FRAPPE_CRM.md` (v2.4);
el detalle de cada etapa (pasos, horas, hitos y riesgos) está en su §11.

🟢 hecho · 🟡 en proceso · 🔴 pendiente o bloqueado · 🔵 adelanto

Hito H0 (decisiones cerradas) alcanzado el 5 de diciembre de 2026. Todavía no hay código en el repositorio.

| Etapa | Estado | Notas |
|---|---|---|
| 0. Descubrimiento y decisiones | 🟢 | Cerrada el 5 de diciembre de 2026; ver abajo |
| 1. Entorno de desarrollo en red local | 🔴 | Por hacer; existe `.gitignore` |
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
