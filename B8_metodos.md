# Métodos (Bloque 8)

## 1. Diseño y unidades de análisis

El estudio es un experimento de banco de pruebas de software con diseño de bloques completos y semilla fijada `20261020` (`datos/crudos/main/config.json`). La unidad elemental es un mensaje MQTT (`12000` en la corrida principal, `3000` por escenario), agrupado en `30` bloques apareados de `100` mensajes por escenario (`120` filas en `datos/crudos/main/blocks.jsonl` y en `B4_resultados_brutos.csv`). El orden de ejecución de los bloques se conserva sin reordenar en `datos/crudos/main/order.jsonl`, de modo que cada bloque sirve como estrato de control para el efecto del escenario. Los cuatro escenarios son E0 (tráfico plano, sin protección), E1 (TLS 1.3 sin cifrado de carga), E2 (carga AES-256-GCM sin TLS) y E3 (mecanismo híbrido selectivo con política P3 y admisión estricta).

No se ejecutó ninguna campaña física nueva ni se modificaron los mecanismos ni los resultados validados de la tesis V7; los crudos proceden íntegramente de `2DA UNIDAD\results\raw\` y se conservaron sin edición en `datos/crudos/`. El objetivo de este bloque es reorganizar, auditar y contrastar esa evidencia, no generar nuevos supuestos de rendimiento de hardware.

## 2. Origen, integridad y huella de los crudos

Antes de cualquier lectura analítica se registraron las huellas SHA-256 de los nueve archivos crudos en `B3_hashes_crudos.txt`, entre ellos `datos/crudos/main/all.jsonl` (`4c7d724bc1bc963d046a9779de2430063b3b9572b903a31e40cffeb6783c504e`), `datos/crudos/main/blocks.jsonl` (`ebf8633c…`), `datos/crudos/main/config.json` (`7c16caba…`), `datos/crudos/main/order.jsonl` (`67572f3e…`), los cuatro homólogos de `sensitivity/` y `datos/crudos/tamper_raw.jsonl` (`ba01c46f…`). La copia de respaldo original permanece en `2DA UNIDAD\results\raw\main\`, `2DA UNIDAD\results\raw\sensitivity\` y `2DA UNIDAD\results\tables\tamper_raw.jsonl`, y la ficha `B3_ficha_recoleccion.md` declara la recolección en tres líneas, la versión y la verificación de integridad. `B3_plan_proteccion_datos.md` documenta que no hay datos personales: las cargas con forma de credencial son sintéticas y no contienen secretos, claves ni certificados.

## 3. Pipeline de regeneración

Todos los resultados derivados se regeneran desde la raíz del repositorio que contiene `evidencias/` con seis comandos, sin rutas absolutas ni intervención manual:

```
python -I reproducir.py
python -I manifest.py evidencias
python -I manifest.py evidencias --check
```

`reproducir.py` invoca con `sys.executable -I -B` a `B5_preparar_analizar.py` y `B6_generar_figuras.py`. El primero lee solo `datos/crudos/` y escribe `datos/procesados/tidy_mensajes.csv`, `tidy_sensibilidad.csv`, `tamper_tidy.csv`, `bloques_brutos.csv`, `B5_datos_procesados.csv`, `B5_bitacora.csv`, `B5_resultados.csv`, `B5_sensibilidad.csv` y `B4_resultados_brutos.csv`. El segundo lee `datos/procesados/` y `B5_resultados.csv` y guarda `B6_fig1.png` y `B6_fig2.png` a 300 dpi. El entorno reproducible fija `numpy==2.5.5`, `scipy==1.18.1` y `matplotlib==3.11.2` en `requirements.txt`; `LICENSE` (MIT) y `.gitignore` completan el paquete. La ejecución limpia en clon separado y entorno virtual nuevo se documenta en `B4_ejecucion_limpia.md` con el hash del commit auditado.

## 4. Reglas de decisión y limpieza declaradas antes del análisis

`B5_bitacora.csv` registra ocho decisiones con su justificación y el número de filas antes y después: lectura íntegra de los nueve crudos sin descartes; normalización de `all.jsonl` a una fila por mensaje (`12000`); conservación explícita de `rss_kb` como nulo en el `100 %` de los registros (`12000` nulos, columna declarada no instrumentada en `B2_diccionario_datos.csv`); conversión de `decrypt_ok` a nulo en `6747` filas por no aplicar a mensajes sin descifrado; conversión de `tls_version` y `tls_cipher` a nulo en `7156` filas por no aplicar a E0/E2; detección de `1348` desajustes entre tópico y tipo declarado (`337` por escenario) sin eliminarlos de la corrida principal por ser inducidos deliberadamente por la política de admisión estricta; definición previa a los resultados de la limpieza alternativa que sí los excluye (`12000 − 4 × 337 = 10652` filas); y agregación por bloque para los contrastes. No hubo anomalías críticas de integridad (`0` filas con longitud, hash o entrega inconsistentes) y la entrega fue del `100 %` con `0,0 %` de pérdida en los cuatro escenarios.

## 5. Métricas y contraste estadístico

La exposición al observador pasivo se calcula por mensaje como \(1 - \) fracción de bytes no legibles para ese observador, y la exposición frente al bróker como la fracción de metadatos de ruta no protegidos; ambas se promedian por bloque antes de comparar escenarios. La latencia se mide en el suscriptor verificado desde la publicación hasta la recepción válida; la sobrecarga es `len(payload_wire) − len(payload_utf8)` en bytes; el tiempo de CPU se agrega por bloque en milisegundos. Los intervalos del `95 %` para medias se obtienen por bootstrap estratificado por bloque con semilla fijada, y para la detección de alteraciones por el método de Wilson. Se emplea Friedman apareado por los `30` bloques para contrastar los cuatro escenarios (con `W` de Kendall como tamaño de efecto) y Wilcoxon apareado con corrección de Holm para las comparaciones posteriores de latencia. La depuración alternativa y el cambio de política se tratan como análisis de sensibilidad, no como pruebas confirmatorias independientes.

## 6. Interpretación concreta de tres resultados

**Tabla `B5_resultados.csv` (corrida principal, `30` bloques):** la exposición cae de `1,000` en E0 a `0,100` en E1, `0,650` en E2 y `0,177067` en E3 (IC 95 % `0,1756–0,1785`), con Friedman `χ² = 90,0`, `p = 2,19057e-19`, `W = 1,000`. La latencia media es `10,558198 ms` en E0, `10,347746 ms` en E1, `10,725572 ms` en E2 y `10,046163 ms` en E3 (IC 95 % `8,925923–11,215738`), sin efecto de escenario detectable (`χ² = 3,44`; `p = 0,328628`; `W = 0,0382`; `dz(E3−E0) = −0,248855`). En cambio, la CPU sí aumenta de `0,692708 ms` a `1,364583 ms` (`χ² = 16,5285`; `p = 0,000883`; `W = 0,1837`). La sobrecarga crece de `36,324 B` (E0) a `58,324 B` (E1), `68,324 B` (E2) y `73,878667 B` (E3), mientras `tamper_tidy.csv` registra `30/30` alteraciones detectadas en E1, E2 y E3 (100 %, IC 95 % Wilson `88,65–100 %`) frente a `0/30` en E0.

**Tabla `B5_sensibilidad.csv` (20 filas):** al excluir los `1348` desajustes tópico/tipo, E3 pasa a `0,178519` y E0/E1/E2 permanecen en `1,000/0,100/0,650`, por lo que la conclusión no cambia (`cambia_conclusion = no`). Entre las políticas de E3 ejecutadas con la misma semilla en una sesión independiente, P3 presenta la menor exposición (`0,177067`, IC `0,1756–0,178533`), seguida de P2 (`0,184867`), P1 (`0,1900`) y P4 (`0,32615`); P4 reduce la sobrecarga a `60,125333 B` pero eleva la exposición del bróker a `0,744033` y baja la cobertura cifrada al `36,5667 %`. Las latencias de esta sesión (~`13,24–13,31 ms`) son superiores a las de la corrida principal y no son comparables entre sesiones: solo se interpreta el orden relativo entre P1–P4 dentro de ella.

**Figuras `B6_fig1.png` y `B6_fig2.png`:** la primera superpone medias con IC del 95 % de exposición y latencia, haciendo visible el desacople entre protección y demora; la segunda muestra las distribuciones de latencia y de sobrecarga por escenario, con medias de `10,22`, `9,81`, `12,87` y `8,33 ms` y sobrecargas monotónas ya citadas. `B6_interpretacion.md` separa explícitamente lo observado de lo inferido y `B6_trazabilidad.csv` liga cada figura con su script, archivo procesado, crudo y SHA-256. La discusión, las conclusiones cualitativas y la matriz objetivo-hallazgo se consolidan en `B7_discusion_conclusiones.md` y `B7_matriz_objetivo_hallazgo.csv`.

## 7. Alcance y pendientes declarados

Se declaran como pendientes y no como resultados: la instrumentación de `rss_kb` (memoria dinámica ausente en el `100 %` de los registros), la comprobación energética, una campaña física definitiva con ESP32 y enlace inalámbrico, y el análisis bajo tráfico WAN con pérdida deliberada. El contraste emparejado cubre únicamente el banco de software de la tesis V7 sobre una máquina Windows, fecha de ejecución `2026-11-16` según `datos/crudos/main/config.json`.
