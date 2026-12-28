# Registro de ejecución en entorno limpio (Bloque 4)

## Commit auditado y entorno

- **Commit de referencia de los crudos en el repositorio SIS233:** `ebecebc7c9672d01c7ffecac76c0325aaad95f13`, del 27 de diciembre de 2026. `git diff ebecebc HEAD -- evidencias/datos/crudos` permite comprobar la continuidad de los datos. No consta en `config.json` el commit del ejecutable del experimento de noviembre; queda pendiente recuperar esa referencia. El ensayo en clon reproduce el análisis a partir de los crudos, no la adquisición original.
- **Fecha de la verificación:** 2026-12-27, sobre Windows, clon local separado en `C:\Users\hola\AppData\Local\Temp\opencode\sis233_clean_h1`.
- **Entorno nuevo:** `python -m venv .venv` con Python `3.13.12`, `numpy 2.5.5`, `scipy 1.18.1`, `matplotlib 3.11.2`, instalados únicamente desde `evidencias/requirements.txt`. `.gitattributes` fija `* -text` para conservar los bytes LF y que los hashes no dependan de la conversión CRLF de Windows.

## Secuencia ejecutada y resultado

```
git clone <repositorio-local> sis233_clean_h1
python -m venv .venv
.venv/Scripts/python -m pip install -r evidencias/requirements.txt
.venv/Scripts/python -I evidencias/reproducir.py
.venv/Scripts/python -I evidencias/manifest.py evidencias --check
```

**Qué corrió:** `reproducir.py` invocó `B5_preparar_analizar.py` y `B6_generar_figuras.py` con `-I -B`, leyendo solo `evidencias/datos/crudos/`. Salida estándar íntegra:

```
tidy: 12000 filas; anomalias criticas: 0
desajustes_topico_tipo: 1348 faltantes_rss_kb: 12000
Friedman exposicion: (90.0, 2.19057e-19, 1.0)
E3 exposicion: 0.177067 vs E0: 1.0
sensibilidad: 20 filas; B4 resultados brutos: 120 filas
B6_fig1.png y B6_fig2.png generadas; registros: 12000
```

**Verificación byte a byte:** los 12 archivos derivados (`B5_datos_procesados.csv`, `B5_bitacora.csv`, `B5_supuestos.csv`, `B5_resultados.csv`, `B5_sensibilidad.csv`, `B4_resultados_brutos.csv`, `B6_fig1.png`, `B6_fig2.png` y los cuatro CSV de `datos/procesados/`) presentaron el mismo SHA-256 que los del repositorio de origen (`diferencias []`). Ningún crudo fue modificado; sus nueve huellas siguen coincidiendo con `B3_hashes_crudos.txt`.

**Qué falló y cómo se resolvió:** en el clon inicial no hubo fallos. Durante la preparación previa se resolvieron cuatro incidencias: incompatibilidad de Playwright con el navegador mediante selección de Chromium en caché; cambio de `labels` a `tick_labels` en Matplotlib; agrupación de sensibilidad por política y conservación de bytes en Git mediante `.gitattributes`. En la revisión posterior se corrigió la leyenda de la figura 2 y se añadió la comprobación automática de huellas, orden y apareamiento.

**Procedencia de B4:** `fecha_ejecucion = 2026-11-16 21:21:06` viene de `datos/crudos/main/config.json`; `commit_id` identifica la copia versionada descrita arriba. Las otras 16 columnas se cotejaron con las 120 líneas de `main/blocks.jsonl` en el orden original, interpretando las cuatro columnas de objetos como JSON y las celdas TLS vacías como nulos.

**Control de la edición del 28 de diciembre de 2026:** exportar a `analisis.bundle`, clonar en una carpeta nueva y usar un entorno virtual recién instalado. El criterio de aceptación es `SHA-256 OK: 78 archivos` tanto antes como después de `python -I evidencias/reproducir.py`, siempre con `--check` sobre el manifiesto publicado. `git status --porcelain` debe quedar vacío. Los tres archivos adicionales frente a la edición previa corresponden a la verificación de Has et al. (2024).
