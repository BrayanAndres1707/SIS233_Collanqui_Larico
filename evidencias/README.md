# Entregable SIS233 · P26-221095A

**Objetivo:** Evaluar el efecto de un mecanismo híbrido selectivo de protección frente a interceptación y su impacto en el rendimiento de Message Queuing Telemetry Transport (MQTT) en internet de las cosas, a partir de los crudos validados de la tesis V7, con evidencia reproducible y pendientes declarados.

**Estudiante:** Brayan Andrés Collanqui Larico · Código `P26-221095A` · SIS233, semestre 2026-II.

## Estructura

```
evidencias/
├── README.md, LICENSE, requirements.txt, .gitignore, MANIFEST_SHA256.txt
├── reproducir.py, manifest.py
├── datos/crudos/main/{all,blocks,order}.jsonl, config.json
├── datos/crudos/sensitivity/{all,blocks,order}.jsonl, config.json
├── datos/crudos/tamper_raw.jsonl
├── datos/procesados/{tidy_mensajes,tidy_sensibilidad,tamper_tidy,bloques_brutos}.csv
├── B1_*.{csv,md,png}          matriz, bitácora, estado del arte, verificación en vivo
├── fuentes/                   capturas, JSON y texto de las verificaciones
├── B2_*.{csv,md}              diccionario (71 filas), validez, ficha FAIR
├── B3_*.{txt,md}              hashes SHA-256, ficha de recolección, protección de datos
├── B4_*.{md,csv}              diseño, ejecución limpia, resultados brutos por bloque (18 columnas)
├── B5_*.{py,csv}              preparación, bitácora, supuestos, resultados y sensibilidad
├── B6_*.{py,png,md,csv}       figuras a 300 dpi, interpretación y trazabilidad
├── B7_*.{csv,md}              matriz objetivo-hallazgo, discusión y conclusiones
├── B8_*.{md}                  resumen/abstract, revista objetivo, métodos (263 palabras), declaración de IA
├── B9_*.{csv,md}              autoevaluación CTA y guion de sustentación
└── B10_declaracion_integridad.md  declaración de integridad con firma manual pendiente
```

## Ejecución en entorno limpio

Requiere Python 3.11 o superior. Desde la raíz que contiene `evidencias/`:

```
python -m venv .venv
.venv/Scripts/python -m pip install -r evidencias/requirements.txt   # Windows
.venv/Scripts/python -I evidencias/reproducir.py
.venv/Scripts/python -I evidencias/manifest.py evidencias
.venv/Scripts/python -I evidencias/manifest.py evidencias --check
```

En Linux/macOS sustituir `.venv/Scripts/python` por `.venv/bin/python`. `reproducir.py` regenera todos los derivados desde `datos/crudos/` sin modificar los crudos; `manifest.py` calcula o comprueba el SHA-256 de todos los archivos excepto `MANIFEST_SHA256.txt`. La verificación en un clon limpio se documenta en `B4_ejecucion_limpia.md` y el paquete portátil se distribuye como `analisis.bundle`. Repositorio remoto privado: `https://github.com/BrayanAndres1707/SIS233_Collanqui_Larico`.

## Resultados y pendientes

E3 reduce la exposición al observador de 1,000 a 0,177067 (82,29 %; IC 95 % 0,1756–0,1785) con latencia 10,046163 ms frente a 10,558198 ms de E0 (Friedman p = 0,328628) y detección 30/30 de alteraciones. Pendientes declarados: `rss_kb` instrumentado en `src/hybridmqtt/metrics.py:64-82` pero nulo en 12 000/12 000 por fallo de `GetProcessMemoryInfo` en Windows, sin campaña física definitiva con ESP32 ni tráfico WAN, y sin publicación académica; el repositorio remoto privado ya existe. Uso sustantivo de IA declarado en `B8_declaracion_IA.md`; integridad en `B10_declaracion_integridad.md`. Ver `B2_validez_confiabilidad.md`, `B7_discusion_conclusiones.md` y `B9_autoevaluacion_CTA.csv`.

## Licencia

Datos y capturas: CC BY 4.0 (`B2_ficha_FAIR.md`). Código y scripts: MIT (`LICENSE`). Sin claves, certificados ni datos personales (`B3_plan_proteccion_datos.md`).
