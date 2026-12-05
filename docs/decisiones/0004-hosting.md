# Hosting

- **Estado:** Decidida (4 de diciembre de 2026)
- **Fecha del plan:** 4 de diciembre de 2026 (v2.3)

## Decisión
Ensayo y producción en Railway (EU West), como dos entornos separados del mismo proyecto. El ensayo se crea al empezar el piloto (paso 9.1) y producción se crea duplicándolo (paso 10.1). El servidor Linux es solo de desarrollo, accesible únicamente desde la red privada, sin proxy ni HTTPS. Telegram: polling en desarrollo y webhook en ensayo y producción, con aiogram.

## Motivo
Railway aporta HTTPS y dominios, y evita administrar un servidor. El desarrollo no necesita exponer nada a Internet. El ensayo necesita HTTPS para probar el webhook y presentar el proyecto a los socios (paso 9.6), y probar el despliegue en ensayo hace fiable el paso a producción.

## Cuándo reconsiderarlo
Si Frappe en Railway resulta inestable o demasiado caro: VPS en la UE con Docker Compose.
