# Prueba de viabilidad (paso 0.2)

Hecha el 5 de diciembre de 2026, solo con datos ficticios: las frases del acta del taller (`docs/taller-socios.md`) y una nota de voz grabada por el desarrollador. Se usaron scripts temporales fuera del repositorio.

## Frappe CRM
Hecho antes: Frappe CRM 16.6.0 en una demo local y un lead creado por API. Detalle en `docs/api-frappe.md`.

## Telegram
- Se creó el bot de desarrollo con BotFather y su token está en `.env`. Este bot sirve también para el paso 2.1.
- Por polling (`getUpdates`) recibió un texto y una nota de voz y contestó, sin abrir puertos ni configurar webhook.
- La primera petición devolvió una respuesta inválida y la siguiente funcionó. El servicio debe reintentar; aiogram ya lo hace.
- Se desactivó en BotFather que el bot pueda añadirse a grupos (`/setjoingroups`), como pide el paso 2.1. Telegram lo confirma: `can_join_groups` y `can_read_all_group_messages` valen `false`.

## OpenAI
La clave del proyecto es válida y la cuenta está a nombre del desarrollador (decisión 0009). El proyecto tiene límite de gasto (confirmado por el desarrollador).

### Transcripción
Nota de voz de 6 s con la frase 11 del acta, en español. Se borró justo después de transcribirla.

| Modelo | Tiempo | Resultado |
|---|---|---|
| `gpt-4o-transcribe` | 1,1 s | Correcta; escribe «200 mil» |
| `gpt-4o-mini-transcribe` | 0,8 s | Correcta; escribe «doscientos mil» |
| `gpt-transcribe` | 0,7 s | Correcta; escribe «200 mil» |
| `gpt-4o-transcribe` con los nombres de los proyectos como contexto | 2,8 s | Igual que sin contexto |

Los tres modelos acertaron los nombres propios. Con una sola nota no se puede elegir modelo: se elige en el paso 6.5, con las 10 notas de voz del conjunto de evaluación.

### Extracción con salida estructurada
- **Llamada:** modelo `gpt-5.4-mini` por Chat Completions, con `response_format` `json_schema` estricto y `store: false`.
- **Esquema:** borrador del de §7.5, con enumeraciones cerradas para acciones, estados, motivos, orígenes, interés y rangos.
- **Formato y coste:** todas las respuestas cumplieron el esquema. Cada mensaje tardó 1–2 s y consumió unos 1.000 tokens de entrada y 140 de salida.
- **Primer borrador de instrucciones** (solo las reglas de §7.5): 4 de las 7 frases de texto probadas dieron las acciones esperadas.
  - Puso a un cliente descartado el estado «No invierte», que es de oportunidad.
  - Ante «quiere entrar en Valencia» creó un cliente nuevo en vez de una oportunidad.
  - Ante «sube lo de Pablo Robles» hizo una búsqueda en vez de actualizar la oportunidad.
- **Con reglas de negocio añadidas, 7 de 7 frases correctas.** Las reglas añadidas:
  - qué estados son de cliente y cuáles de oportunidad;
  - un cliente nombrado se da por existente;
  - «quiere entrar en» crea una oportunidad y «sube lo de» la actualiza;
  - si el socio explica algo, se añade una nota.

  Las frases probadas fueron la 1, 13, 14, 18, 19, 29 y 30 del acta. El borrado y el intento de saltarse las reglas no generaron acciones.
- **Nota de voz:** de la frase transcrita salieron la actualización del cliente, la oportunidad de 200.000 EUR y la tarea «el viernes».

### Observaciones para la Etapa 6
- **«Cualificado» en vez de «Interesado».** Con «le interesa invertir 200 mil en el proyecto de Madrid», el modelo puso al cliente en «Cualificado», como define §6.2 (proyecto e importe orientativo); además, Frappe solo cambia el estado al convertir si existe `Qualified`. El ejemplo de §7.1 y la frase 11 del acta esperaban «Interesado»: el 5 de diciembre de 2026 se alinearon a «Cualificado».
- **Nombres de proyecto.** `project_query` llega con artículos («el proyecto de Madrid»): el código debe normalizarlo al resolver contra el catálogo (paso 6.4).
- **Campos de más.** El modelo rellena datos que la acción no necesita: la divisa sin importe, y nombre y apellidos en `update_lead`. Conviene un esquema con campos según la acción (paso 6.3).
- **Notas redundantes.** A veces añade una nota que solo repite los datos del alta (frase 1). Hay que ajustarlo en el prompt.
