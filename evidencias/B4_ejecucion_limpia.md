# Registro de ejecución en entorno limpio (Bloque 4)

## Commit auditado y entorno

- **Commit:** `ebecebc7c9672d01c7ffecac76c0325aaad95f13` («Entregable SIS233 P26-221095A: evidencias reproducibles desde crudos V7»).
- **Fecha de la verificación:** 2026-12-27, sobre Windows, clon local separado en `C:\Users\hola\AppData\Local\Temp\opencode\sis233_clean_h1`.
- **Entorno nuevo:** `python -m venv .venv` con Python `3.13.12`, `numpy 2.5.5`, `scipy 1.18.1`, `matplotlib 3.11.2`, instalados únicamente desde `evidencias/requirements.txt`. `.gitattributes` fija `* -text` para conservar los bytes LF y que los hashes no dependan de la conversión CRLF de Windows.

## Secuencia ejecutada y resultado

```
git clone <repositorio-local> sis233_clean_h1
python -m venv .venv
.venv/Scripts/python -m pip install -r evidencias/requirements.txt
.venv/Scripts/python -I evidencias/reproducir.py
.venv/Scripts/python -I evidencias/manifest.py evidencias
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

**Verificación byte a byte:** los 11 archivos derivados (`B5_datos_procesados.csv`, `B5_bitacora.csv`, `B5_resultados.csv`, `B5_sensibilidad.csv`, `B4_resultados_brutos.csv`, `B6_fig1.png`, `B6_fig2.png` y los cuatro CSV de `datos/procesados/`) presentaron el mismo SHA-256 que los del repositorio de origen (`diferencias []`). Ningún crudo fue modificado; sus nueve huellas siguen coincidiendo con `B3_hashes_crudos.txt`.

**Qué falló y cómo se resolvió:** en el clon limpio auditado no hubo fallos. Durante la preparación previa del entregable sí se presentaron y resolvedieron cuatro incidencias, registradas aquí para trazabilidad: (1) la instalación de Playwright en un entorno temporal falló por incompatibilidad de versión del navegador, resuelta fijando `executable_path` al `chromium_headless_shell-1237` en caché; (2) `matplotlib 3.11.2` rechazó `labels=` en los boxplots, resuelto con `tick_labels=`; (3) el primer cálculo de sensibilidad agrupó incorrectamente por escenario en lugar de por política, corregido antes de fijar `B5_sensibilidad.csv`; (4) Git en Windows convertía LF a CRLF en la clonación, resuelto añadiendo `.gitattributes` con `* -text`. Ninguna corrección alteró los crudos ni los resultados validados de la tesis V7.

**Commit_id en resultados brutos:** `B4_resultados_brutos.csv` lleva `fecha_ejecucion = 2026-11-16` (de `datos/crudos/main/config.json`) y `commit_id = ebecebc7c9672d01c7ffecac76c0325aaad95f13`, correspondiente al commit cuya regeneración se auditó arriba.

**Verificación final del estado entregado:** el commit `320ea214abb1603e814db36fa5e28032a65425ce` se exportó a `analisis.bundle`, se clonó en otro directorio limpio con entorno virtual nuevo y se ejecutaron `python -I evidencias/reproducir.py` y `python -I evidencias/manifest.py evidencias --check`: `SHA-256 OK: 73 archivos; manifiesto: 29246d9671bc646edc1e6c51145dd50f08ccc2ed54a64df08301fcabcfc70b93`, idéntico al del repositorio original. La alteración posterior de este párrafo se registra en el commit siguiente con su manifiesto actualizado.
