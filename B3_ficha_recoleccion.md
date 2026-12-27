# Ficha de recolección (Bloque 3)

- **Cómo se recolectó (tres líneas):** Los registros fueron generados el `2026-11-16` por el banco de pruebas de software de `hybridmqtt` en Windows 10.0.26200 (AMD64, 16 CPU, Python 3.13.12), ejecutado por Brayan Andrés Collanqui Larico con semilla fijada `20261020` sobre Mosquitto local. La fuente es el propio artefacto de simulación (`scripts/generate_dataset.py`, `scripts/run_experiment.py`, `scripts/run_pilot.py`), no capturas de terceros ni tráfico de usuarios reales.
- **Versión:** `v1.0` (`SIS233-2026-P26-221095A-v1.0`), 30 bloques × 4 escenarios × 100 mensajes = 12 000 registros en `main`, 30 bloques × 4 políticas × 100 mensajes = 12 000 registros en `sensitivity` y 120 registros en `tamper_raw.jsonl`.
- **Integridad:** SHA-256 de los 9 archivos crudos en `B3_hashes_crudos.txt`. Ningún script de preparación o análisis escribe en `datos/crudos/`.
- **Copia de respaldo:** el original permanece intacto en `D:\UNA PUNO\UNA PUNO 2026 - X\CURSOS_UNA_PUNO\BORRADOR DE TESIS\CONTENIDO\2DA UNIDAD\results\raw\` y `...\results\tables\tamper_raw.jsonl`; la copia de entrega está en `evidencias\datos\crudos\`.
